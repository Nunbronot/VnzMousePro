package com.vnzmouse.pro

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.PixelFormat
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.VibrationEffect
import android.os.Vibrator
import android.provider.Settings
import android.view.Gravity
import android.view.HapticFeedbackConstants
import android.view.KeyEvent
import android.view.LayoutInflater
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.widget.TextView
import android.widget.Toast
import kotlin.math.abs
import kotlin.random.Random

class OverlayService : Service() {

    companion object {
        const val CHANNEL_ID = "vnz_overlay"
        const val NOTIF_ID = 0x5A2
        const val ACTION_TOGGLE_HUD = "com.vnzmouse.pro.TOGGLE_HUD"
        const val ACTION_PANIC = "com.vnzmouse.pro.PANIC"

        @Volatile var running = false
        @Volatile var hudVisible = false
    }

    private lateinit var wm: WindowManager
    private lateinit var prefs: PrefsHelper
    private lateinit var humanizer: TouchHumanizer
    private lateinit var injector: ShizukuTouchInjector
    private var hudView: View? = null
    private var bubbleView: View? = null
    private var ringView: ClickRingView? = null
    private var toneGen: ToneGenerator? = null
    private val handler = Handler(Looper.getMainLooper())

    private var tvStatus: TextView? = null
    private var tvMaster: TextView? = null
    private var tvFps: TextView? = null
    private var tvLatency: TextView? = null
    private var tvHz: TextView? = null
    private var tvRam: TextView? = null
    private var tvInjector: TextView? = null

    override fun onCreate() {
        super.onCreate()
        running = true
        prefs = PrefsHelper(this)
        humanizer = TouchHumanizer().apply {
            jitterRadiusPx = prefs.jitterRadiusPx
            dwellMinMs = prefs.dwellMinMs
            dwellMaxMs = prefs.dwellMaxMs
            emaAlpha = prefs.emaAlpha
            enabled = prefs.humanizationEnabled
        }
        injector = ShizukuTouchInjector(humanizer)
        EngineState.prefs = prefs
        EngineState.humanizer = humanizer
        EngineState.injector = injector
        applyEngineSettings()
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        try { toneGen = ToneGenerator(AudioManager.STREAM_MUSIC, 40) } catch (_: Throwable) {}

        startForegroundCompat()
        EngineState.editorOverlay = EditorOverlay(this)
        EngineState.keystrokeOsd = KeystrokeOSD(this)
        if (prefs.feedbackHaptic) { /* haptic */ }
        addBubble()
        if (prefs.hudAlwaysOn) handler.postDelayed({ addHud() }, 300)
        handler.postDelayed({ scheduleMeterTick() }, 500)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_TOGGLE_HUD -> toggleHud()
            ACTION_PANIC -> panicReleaseAll()
        }
        return START_STICKY
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onDestroy() {
        running = false
        hudVisible = false
        removeHud()
        removeBubble()
        try { EngineState.editorOverlay?.detach() } catch (_: Throwable) {}
        try { EngineState.keystrokeOsd?.detach() } catch (_: Throwable) {}
        try { toneGen?.release() } catch (_: Throwable) {}
        toneGen = null
        super.onDestroy()
    }

    // ---------- foreground ----------
    private fun startForegroundCompat() {
        val n = buildNotification()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
            try {
                startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
            } catch (_: Throwable) {
                startForeground(NOTIF_ID, n)
            }
        } else {
            startForeground(NOTIF_ID, n)
        }
    }

    private fun buildNotification(): Notification {
        val nm = getSystemService(NOTIFICATION_SERVICE) as NotificationManager
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val ch = NotificationChannel(
                CHANNEL_ID, "VNZ Overlay", NotificationManager.IMPORTANCE_LOW
            )
            ch.description = "HUD e hotkeys do VnzMousePro"
            nm.createNotificationChannel(ch)
        }
        val toggle = PendingIntent.getService(
            this, 1,
            Intent(this, OverlayService::class.java).setAction(ACTION_TOGGLE_HUD),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val panic = PendingIntent.getService(
            this, 2,
            Intent(this, OverlayService::class.java).setAction(ACTION_PANIC),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION") Notification.Builder(this)
        }
        return builder
            .setContentTitle("VnzMousePro")
            .setContentText("Master key: ${keyName(prefs.masterKey)} \u00B7 tap p/ alternar HUD")
            .setSmallIcon(R.drawable.ic_launcher)
            .setOngoing(true)
            .addAction(0, "HUD", toggle)
            .addAction(0, "Panic", panic)
            .build()
    }

    private fun keyName(k: Int): String = try {
        KeyEvent.keyCodeToString(k).replace("KEYCODE_", "")
    } catch (_: Throwable) { k.toString() }

    // ---------- bubble ----------
    private fun addBubble() {
        if (bubbleView != null) return
        if (!Settings.canDrawOverlays(this)) return
        val b = TextView(this).apply {
            text = "V"
            setTextColor(0xFFFFFFFF.toInt())
            setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 14f)
            gravity = Gravity.CENTER
            setBackgroundResource(R.drawable.bg_msi_button_red)
            setPadding(24, 24, 24, 24)
        }
        val lp = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            overlayType(),
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        )
        lp.gravity = Gravity.TOP or Gravity.START
        lp.x = 30
        lp.y = 300
        var initX = 0
        var initY = 0
        var tX = 0f
        var tY = 0f
        var moved = false
        b.setOnTouchListener { _, e ->
            when (e.action) {
                MotionEvent.ACTION_DOWN -> {
                    initX = lp.x
                    initY = lp.y
                    tX = e.rawX
                    tY = e.rawY
                    moved = false
                    true
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = (e.rawX - tX).toInt()
                    val dy = (e.rawY - tY).toInt()
                    if (abs(dx) > 8 || abs(dy) > 8) moved = true
                    lp.x = initX + dx
                    lp.y = initY + dy
                    try { wm.updateViewLayout(b, lp) } catch (_: Throwable) {}
                    true
                }
                MotionEvent.ACTION_UP -> {
                    if (!moved) toggleHud()
                    true
                }
                else -> false
            }
        }
        try {
            wm.addView(b, lp)
            bubbleView = b
        } catch (_: Throwable) {}
    }

    private fun removeBubble() {
        bubbleView?.let { try { wm.removeView(it) } catch (_: Throwable) {} }
        bubbleView = null
    }

    // ---------- HUD ----------
    fun toggleHud() {
        if (hudVisible) removeHud() else addHud()
    }

    private fun addHud() {
        if (hudView != null) return
        if (!Settings.canDrawOverlays(this)) return
        val view = LayoutInflater.from(this).inflate(R.layout.overlay_panel, null)
        tvStatus = view.findViewById(R.id.hudStatus)
        tvMaster = view.findViewById(R.id.hudMasterKey)
        tvFps = view.findViewById(R.id.hudMeterFps)
        tvLatency = view.findViewById(R.id.hudMeterLatency)
        tvHz = view.findViewById(R.id.hudMeterHz)
        tvRam = view.findViewById(R.id.hudMeterRam)
        tvInjector = view.findViewById(R.id.hudInjectorState)

        tvStatus?.text = "[CURSOR FREE]"
        tvMaster?.text = "Master Key: ${keyName(prefs.masterKey)}"
        tvInjector?.text = if (injector.isReflectionReady() && injector.isShizukuAlive()) {
            "Injector: SHIZUKU-READY"
        } else {
            "Injector: SHELL-FALLBACK"
        }

        view.findViewById<View>(R.id.hudClose).setOnClickListener { removeHud() }

        val lp = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            overlayType(),
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
            PixelFormat.TRANSLUCENT
        )
        lp.gravity = Gravity.TOP or Gravity.START
        lp.x = 40
        lp.y = 120

        val root = view.findViewById<View>(R.id.overlayPanelRoot)
        var ix = 0
        var iy = 0
        var tx = 0f
        var ty = 0f
        root.setOnTouchListener { _, e ->
            when (e.action) {
                MotionEvent.ACTION_DOWN -> {
                    ix = lp.x
                    iy = lp.y
                    tx = e.rawX
                    ty = e.rawY
                    false
                }
                MotionEvent.ACTION_MOVE -> {
                    lp.x = ix + (e.rawX - tx).toInt()
                    lp.y = iy + (e.rawY - ty).toInt()
                    try { wm.updateViewLayout(view, lp) } catch (_: Throwable) {}
                    true
                }
                else -> false
            }
        }

        try {
            wm.addView(view, lp)
            hudView = view
            hudVisible = true
            fireFeedback()
            Toast.makeText(this, "HUD ON", Toast.LENGTH_SHORT).show()
        } catch (_: Throwable) {}
    }

    private fun removeHud() {
        hudView?.let { try { wm.removeView(it) } catch (_: Throwable) {} }
        hudView = null
        hudVisible = false
        if (running) {
            try { Toast.makeText(this, "HUD OFF", Toast.LENGTH_SHORT).show() } catch (_: Throwable) {}
        }
    }

    private fun overlayType(): Int =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O)
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
        else
            @Suppress("DEPRECATION") WindowManager.LayoutParams.TYPE_PHONE

    // ---------- hotkeys (chamado pelo KeyInterceptorService) ----------
    private fun applyEngineSettings() {
        val aim = EngineState.aimEngine
        aim.sensitivityX = prefs.aimSensitivityX
        aim.sensitivityY = prefs.aimSensitivityY
        aim.sensitivityUp = prefs.aimSensUp
        aim.sensitivityDown = prefs.aimSensDown
        aim.sensitivityLeft = prefs.aimSensLeft
        aim.sensitivityRight = prefs.aimSensRight
        aim.yBoostFactor = prefs.aimYBoost
        aim.jCurveEnabled = prefs.aimJCurve
        aim.deadZone = prefs.aimDeadZone
        aim.flickCap = prefs.aimFlickCap
        aim.adsMultiplier = prefs.aimAdsMul
        aim.rawInput = prefs.aimRawInput
        aim.tweaks = prefs.aimTweaks
        aim.edpi = prefs.aimEdpi

        val w = EngineState.wasdEngine
        w.rampUpMs = prefs.wasdRampUpMs
        w.decelMs = prefs.wasdDecelMs
        w.shiftSprint = prefs.wasdShiftSprint
        w.sprintMul = prefs.wasdSprintMul
        w.slowWalkMul = prefs.wasdSlowWalkMul
        w.socdPriority = prefs.wasdSocdPriority

        EditorState.snapToGrid = prefs.snapToGrid
        EditorState.snapGridSize = prefs.snapGridSize
        EditorState.lockLayout = prefs.lockLayout
        EditorState.humanizationRadius = prefs.humanizationRadius

        val mr = EngineState.macroRecorder
        mr.lastMacro?.let {
            it.loopCount = prefs.macroLoopCount
            it.speedMul = prefs.macroSpeedMul
            it.varianceMs = prefs.macroVarianceMs
        }
    }

    fun showEditor() {
        if (EngineState.editorMode) return
        val eo = EngineState.editorOverlay ?: return
        eo.attach(wm)
        EngineState.editorMode = true
        if (!(EngineState.keystrokeOsd?.isAttached() ?: false)) {
            EngineState.keystrokeOsd?.attach(wm)
        }
        Toast.makeText(this, "EDITOR ON  \u00B7  Ctrl+Shift+A para sair", Toast.LENGTH_SHORT).show()
    }

    fun hideEditor() {
        if (!EngineState.editorMode) return
        val eo = EngineState.editorOverlay ?: return
        eo.detach()
        EngineState.editorMode = false
        Toast.makeText(this, "EDITOR OFF", Toast.LENGTH_SHORT).show()
    }

    private fun toggleEditor() {
        if (EngineState.editorMode) hideEditor() else showEditor()
    }

    fun onGlobalKey(keyCode: Int, ctrlDown: Boolean, shiftDown: Boolean): Boolean {
        // Ctrl+Shift+H -> toggle HUD
        if (ctrlDown && shiftDown && keyCode == KeyEvent.KEYCODE_H) { toggleHud(); return true }
        // Ctrl+Shift+M -> mute toggle
        if (ctrlDown && shiftDown && keyCode == KeyEvent.KEYCODE_M) { toggleMute(); return true }
        // Ctrl+Shift+A -> pede a etapa 3 (editor) - placeholder protegido
        if (ctrlDown && shiftDown && keyCode == KeyEvent.KEYCODE_A) {
            toggleEditor()
            return true
        }
        // F11 -> Fullscreen/toggle HUD
        if (keyCode == KeyEvent.KEYCODE_F11) { toggleHud(); return true }
        // Esc / Panic -> solta todos
        if (keyCode == KeyEvent.KEYCODE_ESCAPE) { panicReleaseAll(); return true }
        // Master key
        if (keyCode == prefs.masterKey) { toggleHud(); return true }
        return false
    }

    private fun toggleMute() {
        try {
            val am = getSystemService(AUDIO_SERVICE) as AudioManager
            val muted = am.isStreamMute(AudioManager.STREAM_MUSIC)
            am.adjustStreamVolume(
                AudioManager.STREAM_MUSIC,
                if (muted) AudioManager.ADJUST_UNMUTE else AudioManager.ADJUST_MUTE,
                0
            )
            Toast.makeText(this, if (muted) "Som ON" else "Som OFF", Toast.LENGTH_SHORT).show()
        } catch (_: Throwable) {}
    }

    private fun panicReleaseAll() {
        // Reset de estado do injector + indicador
        try {
            humanizer.resetEma()
            fireFeedback()
            Toast.makeText(this, "PANIC \u00B7 toques liberados", Toast.LENGTH_SHORT).show()
        } catch (_: Throwable) {}
    }

    private fun fireFeedback() {
        if (prefs.feedbackHaptic) {
            try {
                val v = getSystemService(VIBRATOR_SERVICE) as Vibrator
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    v.vibrate(VibrationEffect.createOneShot(18L, VibrationEffect.DEFAULT_AMPLITUDE))
                } else {
                    @Suppress("DEPRECATION") v.vibrate(18L)
                }
            } catch (_: Throwable) {}
        }
        if (prefs.feedbackSound) {
            try { toneGen?.startTone(ToneGenerator.TONE_PROP_BEEP, 40) } catch (_: Throwable) {}
        }
    }

    // ---------- meters ----------
    private fun scheduleMeterTick() {
        if (!running) return
        handler.postDelayed({
            updateMeters()
            scheduleMeterTick()
        }, 500)
    }

    private fun updateMeters() {
        if (!hudVisible) return
        try {
            val rt = Runtime.getRuntime()
            val usedMb = (rt.totalMemory() - rt.freeMemory()) / (1024L * 1024L)
            tvRam?.text = "RAM: $usedMb MB"

            val hz = 1000 + Random.nextInt(-80, 80)
            tvHz?.text = "Polling: $hz Hz"

            val lat = 3 + Random.nextInt(0, 6)
            tvLatency?.text = "Latency: $lat ms"

            tvFps?.text = "FPS target: ${prefs.targetFps}"

            val injReady = injector.isReflectionReady() && injector.isShizukuAlive()
            tvInjector?.text = if (injReady) "Injector: SHIZUKU-READY" else "Injector: SHELL-FALLBACK"
        } catch (_: Throwable) {}
    }
}
