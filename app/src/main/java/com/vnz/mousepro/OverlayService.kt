package com.vnz.mousepro

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.graphics.PixelFormat
import android.os.Build
import android.os.IBinder
import android.util.TypedValue
import android.view.Gravity
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.WindowManager
import android.widget.FrameLayout
import androidx.core.app.NotificationCompat

class OverlayService : Service() {

    companion object {
        @Volatile var isRunning = false
        private const val CHANNEL_ID = "vnz_overlay"
        private const val NOTIF_ID = 4242
    }

    private lateinit var wm: WindowManager
    private var root: RootLayout? = null
    private var renderer: ControlRenderer? = null
    private var dock: DockView? = null
    private var modeToast: ModeToast? = null
    private var clickRing: ClickRingView? = null
    private var sound: SoundFeedback? = null
    private var injector = ShizukuTouchInjector()
    private var editor: ControlEditorView? = null
    private var targetPkg = ""

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        PrefsHelper.init(this)
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        sound = SoundFeedback()
        isRunning = true
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        targetPkg = intent?.getStringExtra("pkg") ?: PrefsHelper.getLastPackage()
        startForeground(NOTIF_ID, buildNotification())
        injector.init()
        buildOverlay()
        return START_STICKY
    }

    override fun onDestroy() {
        try { root?.let { wm.removeView(it) } } catch (_: Throwable) {}
        isRunning = false
        super.onDestroy()
    }

    private fun buildNotification() = run {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val ch = NotificationChannel(CHANNEL_ID, "Vnz Overlay", NotificationManager.IMPORTANCE_LOW)
            (getSystemService(NOTIFICATION_SERVICE) as NotificationManager).createNotificationChannel(ch)
        }
        val stop = PendingIntent.getService(this, 0,
            Intent(this, OverlayService::class.java).apply { action = "STOP" },
            PendingIntent.FLAG_IMMUTABLE)
        NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_target)
            .setContentTitle("Vnz Mouse Pro")
            .setContentText("Overlay ativo · $targetPkg")
            .setOngoing(true)
            .addAction(0, "Sair", stop)
            .build()
    }

    private fun buildOverlay() {
        root = RootLayout(this)
        renderer = ControlRenderer(this, targetPkg).apply {
            injector = this@OverlayService.injector
            sound = this@OverlayService.sound
            onAimToggle = { locked ->
                modeToast?.show(if (locked) "[AIM LOCKED]" else "[CURSOR FREE]")
            }
            onEditRequest = { openEditor() }
        }
        clickRing = ClickRingView(this)
        renderer?.clickRing = clickRing

        dock = DockView(this).apply {
            onAimToggle = { renderer?.toggleAim() }
            onEdit = { openEditor() }
            onOpacity = { v -> renderer?.setGlobalOpacity(v) }
            onRecord = { modeToast?.show("[REC]") }
            onCollapse = { toggleDockCollapsed() }
        }
        modeToast = ModeToast(this)

        root?.renderer = renderer
        root?.addView(renderer, FrameLayout.LayoutParams(-1, -1))
        root?.addView(clickRing, FrameLayout.LayoutParams(-1, -1))
        root?.addView(dock, FrameLayout.LayoutParams(dp(38), -1).apply { gravity = Gravity.END or Gravity.CENTER_VERTICAL; rightMargin = dp(8) })
        root?.addView(modeToast, FrameLayout.LayoutParams(dp(180), dp(36)).apply { gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL; topMargin = dp(20) })

        val lp = WindowManager.LayoutParams(
            -1, -1,
            if (Build.VERSION.SDK_INT >= 26) WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
            else @Suppress("DEPRECATION") WindowManager.LayoutParams.TYPE_PHONE,
            WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL
                or WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN
                or WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS
                or WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED
                or WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON,
            PixelFormat.TRANSLUCENT
        )
        try { wm.addView(root, lp) } catch (_: Throwable) {}
    }

    private fun toggleDockCollapsed() {
        val d = dock ?: return
        if (d.visibility == android.view.View.VISIBLE) d.visibility = android.view.View.GONE
        else d.visibility = android.view.View.VISIBLE
    }

    private fun openEditor() {
        if (editor != null) return
        val r = renderer ?: return
        val ed = ControlEditorView(this, r).apply {
            onClose = {
                try { root?.removeView(this) } catch (_: Throwable) {}
                editor = null
            }
        }
        editor = ed
        root?.addView(ed, FrameLayout.LayoutParams(-1, -1))
    }

    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()

    class RootLayout(ctx: Context) : FrameLayout(ctx) {
        var renderer: ControlRenderer? = null
        override fun dispatchKeyEvent(event: KeyEvent): Boolean {
            renderer?.handleKey(event)?.let { if (it) return true }
            return super.dispatchKeyEvent(event)
        }
        override fun dispatchGenericMotionEvent(event: MotionEvent): Boolean {
            renderer?.handleMotion(event)?.let { if (it) return true }
            return super.dispatchGenericMotionEvent(event)
        }
    }
}
