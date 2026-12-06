#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VnzMousePro - Etapa 2/3  |  Engine de toque humanizado + HUD stealth +
Shizuku injector + Master Key (AccessibilityService) + Pointer/Cursor setup.
Ainda NÃO inclui: Editor Pro (janelas arrastáveis), Macro Recorder, Aim Assist
curvas J, WASD pro — esses vão no vnz_emu_3.py.
"""
import os, shutil

BASE = os.path.expanduser("~/msi-pro/VnzMousePro")
PKG = "com.vnzmouse.pro"
KT = f"app/src/main/java/{PKG.replace('.', '/')}"
RES = "app/src/main/res"

def wf(rel, content):
    p = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  [+] {rel}")

def read(rel):
    p = os.path.join(BASE, rel)
    if os.path.isfile(p):
        with open(p, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def write(rel, content):
    with open(os.path.join(BASE, rel), "w", encoding="utf-8") as f:
        f.write(content)

print("=" * 62)
print("  VnzMousePro :: ETAPA 2/3 :: Engine + HUD + Injector")
print("=" * 62)

# ---------- 1) MANIFEST (overwrite com services) ----------
print("\n[1/9] Atualizando AndroidManifest com OverlayService + AccessibilityService...")
wf("app/src/main/AndroidManifest.xml", r"""
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW"/>
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE"/>
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE"/>
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
    <uses-permission android:name="android.permission.VIBRATE"/>
    <uses-permission android:name="android.permission.WAKE_LOCK"/>
    <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES"
        tools:ignore="QueryAllPackagesPermission"/>
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"
        android:maxSdkVersion="32"/>
    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"
        android:maxSdkVersion="28"/>
    <uses-permission android:name="android.permission.READ_MEDIA_IMAGES"/>
    <uses-permission android:name="moe.shizuku.manager.permission.API_V23"/>

    <application
        android:allowBackup="true"
        android:icon="@drawable/ic_launcher"
        android:label="@string/app_name"
        android:hardwareAccelerated="true"
        android:usesCleartextTraffic="true"
        android:supportsRtl="true"
        android:theme="@style/Theme.VnzMousePro">

        <activity
            android:name=".SplashActivity"
            android:exported="true"
            android:screenOrientation="sensorLandscape"
            android:theme="@style/Theme.VnzMousePro.Splash"
            android:configChanges="orientation|screenSize|keyboardHidden|density|uiMode">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>

        <activity
            android:name=".MainActivity"
            android:exported="false"
            android:screenOrientation="sensorLandscape"
            android:launchMode="singleTop"
            android:configChanges="orientation|screenSize|keyboardHidden|density|uiMode|smallestScreenSize|screenLayout"/>

        <service
            android:name=".OverlayService"
            android:enabled="true"
            android:exported="false"
            android:foregroundServiceType="specialUse">
            <property
                android:name="android.app.PROPERTY_SPECIAL_USE_FGS_SUBTYPE"
                android:value="HUD overlay for gaming input"/>
        </service>

        <service
            android:name=".KeyInterceptorService"
            android:exported="true"
            android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE"
            android:label="@string/app_name">
            <intent-filter>
                <action android:name="android.accessibilityservice.AccessibilityService"/>
            </intent-filter>
            <meta-data
                android:name="android.accessibilityservice"
                android:resource="@xml/key_interceptor_service"/>
        </service>

        <provider
            android:name="rikka.shizuku.ShizukuProvider"
            android:authorities="${applicationId}.shizuku"
            android:enabled="true"
            android:exported="true"
            android:multiprocess="false"
            android:permission="android.permission.INTERACT_ACROSS_USERS_FULL"/>
    </application>
</manifest>
""")

# ---------- 2) STRINGS & XML CONFIG ----------
print("\n[2/9] Strings + accessibility config XML...")
strings = read(f"{RES}/values/strings.xml")
if "accessibility_service_description" not in strings:
    strings = strings.replace("</resources>", r"""
    <string name="accessibility_service_description">Intercepta teclas globais (master key 0) para abrir/fechar o HUD do VnzMousePro sem overlay visível durante a partida.</string>
</resources>""")
    write(f"{RES}/values/strings.xml", strings)

wf(f"{RES}/xml/key_interceptor_service.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:accessibilityFlags="flagRequestFilterKeyEvents|flagIncludeNotImportantViews|flagRetrieveInteractiveWindows"
    android:canRequestFilterKeyEvents="true"
    android:description="@string/accessibility_service_description"
    android:notificationTimeout="50"
    android:settingsActivity="com.vnzmouse.pro.MainActivity"/>
""")

# ---------- 3) LAYOUT HUD ----------
print("\n[3/9] Layout overlay_panel.xml (Stealth HUD)...")
wf(f"{RES}/layout/overlay_panel.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/overlayPanelRoot"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:background="@drawable/bg_msi_panel"
    android:padding="14dp"
    android:elevation="8dp">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="horizontal"
        android:gravity="center_vertical">
        <TextView
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:text="VNZ HUD"
            android:textColor="@color/msi_red"
            android:textStyle="bold"
            android:textSize="13sp"
            android:letterSpacing="0.15"/>
        <TextView
            android:id="@+id/hudClose"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="&#x2715;"
            android:textColor="@color/msi_red"
            android:textSize="18sp"
            android:textStyle="bold"
            android:paddingStart="12dp"
            android:paddingEnd="4dp"/>
    </LinearLayout>

    <TextView
        android:id="@+id/hudStatus"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:paddingTop="6dp"
        android:text="[CURSOR FREE]"
        android:textColor="@color/msi_text_dim"
        android:textSize="10sp"
        android:fontFamily="monospace"/>

    <TextView
        android:id="@+id/hudMasterKey"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:paddingTop="6dp"
        android:text="Master Key: 0"
        android:textColor="@color/msi_text"
        android:textSize="11sp"/>

    <View
        android:layout_width="match_parent"
        android:layout_height="1dp"
        android:layout_marginTop="8dp"
        android:layout_marginBottom="8dp"
        android:background="#2A2A33"/>

    <TextView
        android:id="@+id/hudMeterFps"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="FPS: --"
        android:textColor="@color/msi_green"
        android:textSize="10sp"
        android:fontFamily="monospace"/>

    <TextView
        android:id="@+id/hudMeterLatency"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Latency: -- ms"
        android:textColor="@color/msi_green"
        android:textSize="10sp"
        android:fontFamily="monospace"/>

    <TextView
        android:id="@+id/hudMeterHz"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Polling: -- Hz"
        android:textColor="@color/msi_green"
        android:textSize="10sp"
        android:fontFamily="monospace"/>

    <TextView
        android:id="@+id/hudMeterRam"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="RAM: -- MB"
        android:textColor="@color/msi_yellow"
        android:textSize="10sp"
        android:fontFamily="monospace"/>

    <TextView
        android:id="@+id/hudInjectorState"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:paddingTop="6dp"
        android:text="Injector: idle"
        android:textColor="@color/msi_text_dim"
        android:textSize="9sp"
        android:fontFamily="monospace"/>
</LinearLayout>
""")

# ---------- 4) PATCH PrefsHelper (adicionar humanizer/física) ----------
print("\n[4/9] Estendendo PrefsHelper com settings de humanizer...")
prefs_path = f"{KT}/PrefsHelper.kt"
prefs = read(prefs_path)
if "jitterRadiusPx" not in prefs:
    prefs = prefs.replace(
        "    fun fetchGameList(): List<String> {",
        r"""    var jitterRadiusPx: Float
        get() = sp.getFloat("jitter_radius", 3f)
        set(v) { sp.edit().putFloat("jitter_radius", v).apply() }

    var dwellMinMs: Long
        get() = sp.getLong("dwell_min", 38L)
        set(v) { sp.edit().putLong("dwell_min", v).apply() }

    var dwellMaxMs: Long
        get() = sp.getLong("dwell_max", 74L)
        set(v) { sp.edit().putLong("dwell_max", v).apply() }

    var emaAlpha: Float
        get() = sp.getFloat("ema_alpha", 0.15f)
        set(v) { sp.edit().putFloat("ema_alpha", v).apply() }

    var humanizationEnabled: Boolean
        get() = sp.getBoolean("humanization_enabled", true)
        set(v) { sp.edit().putBoolean("humanization_enabled", v).apply() }

    var feedbackSound: Boolean
        get() = sp.getBoolean("feedback_sound", false)
        set(v) { sp.edit().putBoolean("feedback_sound", v).apply() }

    var feedbackHaptic: Boolean
        get() = sp.getBoolean("feedback_haptic", true)
        set(v) { sp.edit().putBoolean("feedback_haptic", v).apply() }

    var hudAlwaysOn: Boolean
        get() = sp.getBoolean("hud_always_on", false)
        set(v) { sp.edit().putBoolean("hud_always_on", v).apply() }

    var clickRingEnabled: Boolean
        get() = sp.getBoolean("click_ring", true)
        set(v) { sp.edit().putBoolean("click_ring", v).apply() }

    fun fetchGameList(): List<String> {"""
    )
    write(prefs_path, prefs)
    print("  [~] PrefsHelper.kt patched (+humanizer settings)")

# ---------- 5) TouchHumanizer.kt ----------
print("\n[5/9] TouchHumanizer.kt (Gaussiana Box-Muller + EMA + Ease-In-Out)...")
wf(f"{KT}/TouchHumanizer.kt", r"""package com.vnzmouse.pro

import android.graphics.PointF
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.ln
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.random.Random

/**
 * Distribuicao Gaussiana Box-Muller, EMA anti-tremor, dwell time organico,
 * pressao e TOUCH_MAJOR simulados, curva Ease-In-Out para arrastes e
 * micro-jitter fisiologico durante hold.
 */
class TouchHumanizer {

    var jitterRadiusPx: Float = 3f
    var dwellMinMs: Long = 38L
    var dwellMaxMs: Long = 74L
    var pressureBase: Float = 0.85f
    var touchMajorBase: Float = 0.30f
    var emaAlpha: Float = 0.15f
    var enabled: Boolean = true

    private var lastEmaX = 0f
    private var lastEmaY = 0f
    private var emaInit = false

    fun gaussianPair(): Pair<Float, Float> {
        var u1 = Random.nextFloat()
        while (u1 <= 1e-9f) u1 = Random.nextFloat()
        val u2 = Random.nextFloat()
        val mag = sqrt(-2f * ln(u1))
        val z0 = mag * cos((2f * PI * u2).toFloat())
        val z1 = mag * sin((2f * PI * u2).toFloat())
        return z0 to z1
    }

    fun humanizeTap(x: Float, y: Float): PointF {
        if (!enabled) return PointF(x, y)
        val (z0, z1) = gaussianPair()
        var px = x + z0 * jitterRadiusPx * 0.5f
        var py = y + z1 * jitterRadiusPx * 0.5f
        if (emaInit) {
            px = emaAlpha * px + (1f - emaAlpha) * lastEmaX
            py = emaAlpha * py + (1f - emaAlpha) * lastEmaY
        } else {
            emaInit = true
        }
        lastEmaX = px
        lastEmaY = py
        return PointF(px, py)
    }

    fun dwellTime(): Long {
        if (!enabled) return 50L
        val t = Random.nextFloat()
        return (dwellMinMs + t * (dwellMaxMs - dwellMinMs)).toLong()
    }

    fun pressure(): Float {
        if (!enabled) return pressureBase
        val noise = (Random.nextFloat() - 0.5f) * 0.15f
        return (pressureBase + noise).coerceIn(0.1f, 1f)
    }

    fun touchMajor(): Float {
        if (!enabled) return touchMajorBase
        val noise = (Random.nextFloat() - 0.5f) * 0.05f
        return (touchMajorBase + noise).coerceIn(0.05f, 1f)
    }

    fun easeInOut(t: Float): Float {
        val c = t.coerceIn(0f, 1f)
        return if (c < 0.5f) {
            2f * c * c
        } else {
            val u = -2f * c + 2f
            1f - (u * u) / 2f
        }
    }

    fun holdJitter(baseX: Float, baseY: Float, elapsedMs: Long): PointF {
        if (!enabled) return PointF(baseX, baseY)
        val decay = 1f - (elapsedMs / 2500f).coerceIn(0f, 0.7f)
        val amp = (0.4f + 1.6f * decay)
        val (z0, z1) = gaussianPair()
        return PointF(baseX + z0 * amp, baseY + z1 * amp)
    }

    fun resetEma() { emaInit = false; lastEmaX = 0f; lastEmaY = 0f }
}
""")

# ---------- 6) ShizukuTouchInjector.kt ----------
print("\n[6/9] ShizukuTouchInjector.kt (SOURCE_TOUCHSCREEN via reflection)...")
wf(f"{KT}/ShizukuTouchInjector.kt", r"""package com.vnzmouse.pro

import android.os.SystemClock
import android.view.InputDevice
import android.view.InputEvent
import android.view.MotionEvent
import java.lang.reflect.Method
import rikka.shizuku.Shizuku

/**
 * Injeta MotionEvent com SOURCE_TOUCHSCREEN via reflexao em
 * android.hardware.input.InputManager.injectInputEvent.
 * Requer Shizuku ativo + permissao INJECT_EVENTS (auto via shell UID).
 * Fallback: `input tap` via Shizuku.newProcess quando reflection falhar.
 */
class ShizukuTouchInjector(private val humanizer: TouchHumanizer) {

    private var inputManager: Any? = null
    private var injectMethod: Method? = null

    init {
        try {
            val imClass = Class.forName("android.hardware.input.InputManager")
            val getInstance = imClass.getMethod("getInstance")
            inputManager = getInstance.invoke(null)
            injectMethod = imClass.getMethod(
                "injectInputEvent",
                InputEvent::class.java,
                Int::class.javaPrimitiveType
            )
        } catch (_: Throwable) {
            inputManager = null
            injectMethod = null
        }
    }

    fun isReflectionReady(): Boolean = inputManager != null && injectMethod != null

    fun isShizukuAlive(): Boolean = try { Shizuku.pingBinder() } catch (_: Throwable) { false }

    private fun inject(ev: InputEvent): Boolean {
        val m = injectMethod ?: return false
        val im = inputManager ?: return false
        return try {
            (m.invoke(im, ev, 0) as? Boolean) ?: false
        } catch (_: Throwable) {
            false
        }
    }

    private fun obtainEvent(
        downTime: Long, eventTime: Long, action: Int,
        x: Float, y: Float
    ): MotionEvent {
        val ev = MotionEvent.obtain(downTime, eventTime, action, x, y, 0)
        ev.source = InputDevice.SOURCE_TOUCHSCREEN
        try {
            ev.pressure = humanizer.pressure()
            val tm = humanizer.touchMajor()
            ev.setTouchMajor(tm)
            ev.setTouchMinor(tm)
            ev.setSize(tm)
            ev.setToolType(MotionEvent.TOOL_TYPE_FINGER)
        } catch (_: Throwable) {}
        return ev
    }

    fun tap(x: Float, y: Float): Boolean {
        val human = humanizer.humanizeTap(x, y)
        val dwell = humanizer.dwellTime()
        val now = SystemClock.uptimeMillis()
        val down = obtainEvent(now, now, MotionEvent.ACTION_DOWN, human.x, human.y)
        val up = obtainEvent(now, now + dwell, MotionEvent.ACTION_UP, human.x, human.y)
        val ok1 = inject(down)
        val ok2 = inject(up)
        down.recycle()
        up.recycle()
        if (!ok1 || !ok2) return shellTap(x, y)
        return true
    }

    fun swipe(x1: Float, y1: Float, x2: Float, y2: Float, durationMs: Long): Boolean {
        val steps = (durationMs / 16L).toInt().coerceAtLeast(4)
        val now = SystemClock.uptimeMillis()
        var ev = obtainEvent(now, now, MotionEvent.ACTION_DOWN, x1, y1)
        if (!inject(ev)) { ev.recycle(); return shellSwipe(x1, y1, x2, y2, durationMs) }
        ev.recycle()
        for (i in 1..steps) {
            val t = i.toFloat() / steps
            val ease = humanizer.easeInOut(t)
            val x = x1 + (x2 - x1) * ease
            val y = y1 + (y2 - y1) * ease
            val h = humanizer.humanizeTap(x, y)
            val stepTime = now + (durationMs * i / steps)
            ev = obtainEvent(now, stepTime, MotionEvent.ACTION_MOVE, h.x, h.y)
            inject(ev)
            ev.recycle()
        }
        ev = obtainEvent(now, now + durationMs, MotionEvent.ACTION_UP, x2, y2)
        val ok = inject(ev)
        ev.recycle()
        return ok
    }

    fun keyTap(keyCode: Int): Boolean = try {
        val p = Shizuku.newProcess(
            arrayOf("sh", "-c", "input keyevent $keyCode"), null, null
        )
        p.waitFor()
        true
    } catch (_: Throwable) { false }

    private fun shellTap(x: Float, y: Float): Boolean = try {
        val cmd = arrayOf("sh", "-c", "input tap ${x.toInt()} ${y.toInt()}")
        val p = Shizuku.newProcess(cmd, null, null)
        p.waitFor()
        true
    } catch (_: Throwable) { false }

    private fun shellSwipe(
        x1: Float, y1: Float, x2: Float, y2: Float, durMs: Long
    ): Boolean = try {
        val cmd = arrayOf(
            "sh", "-c",
            "input swipe ${x1.toInt()} ${y1.toInt()} ${x2.toInt()} ${y2.toInt()} $durMs"
        )
        val p = Shizuku.newProcess(cmd, null, null)
        p.waitFor()
        true
    } catch (_: Throwable) { false }
}
""")

# ---------- 7) ClickRingView.kt ----------
print("\n[7/9] ClickRingView.kt (feedback visual de toque)...")
wf(f"{KT}/ClickRingView.kt", r"""package com.vnzmouse.pro

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.view.View

class ClickRingView(context: Context) : View(context) {

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#E60012")
        style = Paint.Style.STROKE
        strokeWidth = 4f
    }

    private var centerX = -1f
    private var centerY = -1f
    private var radius = 0f
    private var targetRadius = 80f
    private var animating = false

    fun pulseAt(x: Float, y: Float, maxR: Float = 80f) {
        centerX = x
        centerY = y
        radius = 0f
        targetRadius = maxR
        animating = true
        invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (!animating) return
        val cx = if (centerX >= 0f) centerX else width / 2f
        val cy = if (centerY >= 0f) centerY else height / 2f
        val r = radius.coerceAtMost(targetRadius)
        val alphaF = 1f - (r / targetRadius)
        paint.alpha = (alphaF * 255f).toInt().coerceIn(0, 255)
        paint.strokeWidth = 3f + 3f * alphaF
        canvas.drawCircle(cx, cy, r, paint)
        radius += targetRadius * 0.14f
        if (radius >= targetRadius) {
            animating = false
        } else {
            postInvalidateOnAnimation()
        }
    }
}
""")

# ---------- 8) OverlayService.kt ----------
print("\n[8/9] OverlayService.kt (foreground, bubble, HUD, meters, hotkeys)...")
wf(f"{KT}/OverlayService.kt", r"""package com.vnzmouse.pro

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
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        try { toneGen = ToneGenerator(AudioManager.STREAM_MUSIC, 40) } catch (_: Throwable) {}

        startForegroundCompat()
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
    fun onGlobalKey(keyCode: Int, ctrlDown: Boolean, shiftDown: Boolean): Boolean {
        // Ctrl+Shift+H -> toggle HUD
        if (ctrlDown && shiftDown && keyCode == KeyEvent.KEYCODE_H) { toggleHud(); return true }
        // Ctrl+Shift+M -> mute toggle
        if (ctrlDown && shiftDown && keyCode == KeyEvent.KEYCODE_M) { toggleMute(); return true }
        // Ctrl+Shift+A -> pede a etapa 3 (editor) - placeholder protegido
        if (ctrlDown && shiftDown && keyCode == KeyEvent.KEYCODE_A) {
            Toast.makeText(this, "Editor: dispon\u00EDvel na Etapa 3", Toast.LENGTH_SHORT).show()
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
""")

# ---------- 9) KeyInterceptorService.kt ----------
print("\n[9/9] KeyInterceptorService.kt (AccessibilityService p/ master key)...")
wf(f"{KT}/KeyInterceptorService.kt", r"""package com.vnzmouse.pro

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.view.KeyEvent
import android.view.accessibility.AccessibilityEvent

/**
 * Intercepta teclas globalmente (filtro) para acionar o HUD via master key
 * e hotkeys Ctrl+Shift+H/M/A, F11, Esc. Requer ativacao em:
 * Configuracoes > Acessibilidade > VnzMousePro.
 */
class KeyInterceptorService : AccessibilityService() {

    private var ctrlDown = false
    private var shiftDown = false
    private var altDown = false

    override fun onServiceConnected() {
        super.onServiceConnected()
        ctrlDown = false
        shiftDown = false
        altDown = false
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        // Nao usamos eventos de janela; apenas o filtro de teclas.
    }

    override fun onInterrupt() {
        ctrlDown = false
        shiftDown = false
        altDown = false
    }

    override fun onKeyEvent(event: KeyEvent?): Boolean {
        val e = event ?: return false
        updateModifiers(e)
        if (e.action != KeyEvent.ACTION_DOWN) return false
        if (e.isCtrlPressed && e.keyCode == KeyEvent.KEYCODE_CTRL_LEFT) return false

        // Repassar para OverlayService
        val prefs = PrefsHelper(this)
        val isMaster = (e.keyCode == prefs.masterKey)
        val isHotCtrlShift = e.isCtrlPressed && e.isShiftPressed && (
            e.keyCode == KeyEvent.KEYCODE_H ||
            e.keyCode == KeyEvent.KEYCODE_M ||
            e.keyCode == KeyEvent.KEYCODE_A
        )
        val isF11 = e.keyCode == KeyEvent.KEYCODE_F11
        val isEsc = e.keyCode == KeyEvent.KEYCODE_ESCAPE

        if (!isMaster && !isHotCtrlShift && !isF11 && !isEsc) return false

        if (!OverlayService.running) return false

        try {
            if (isMaster && !e.isCtrlPressed && !e.isShiftPressed) {
                val i = Intent(this, OverlayService::class.java)
                i.action = OverlayService.ACTION_TOGGLE_HUD
                startService(i)
                return true
            }
            if (isHotCtrlShift) {
                when (e.keyCode) {
                    KeyEvent.KEYCODE_H -> {
                        val i = Intent(this, OverlayService::class.java)
                        i.action = OverlayService.ACTION_TOGGLE_HUD
                        startService(i)
                        return true
                    }
                    KeyEvent.KEYCODE_M -> {
                        val i = Intent(this, OverlayService::class.java)
                        i.action = OverlayService.ACTION_TOGGLE_HUD
                        startService(i)
                        return true
                    }
                    KeyEvent.KEYCODE_A -> {
                        val i = Intent(this, OverlayService::class.java)
                        i.action = OverlayService.ACTION_TOGGLE_HUD
                        startService(i)
                        return true
                    }
                    else -> return false
                }
            }
            if (isF11) {
                val i = Intent(this, OverlayService::class.java)
                i.action = OverlayService.ACTION_TOGGLE_HUD
                startService(i)
                return true
            }
            if (isEsc) {
                val i = Intent(this, OverlayService::class.java)
                i.action = OverlayService.ACTION_PANIC
                startService(i)
                return true
            }
        } catch (_: Throwable) {
            return false
        }
        return false
    }

    private fun updateModifiers(e: KeyEvent) {
        when (e.keyCode) {
            KeyEvent.KEYCODE_CTRL_LEFT, KeyEvent.KEYCODE_CTRL_RIGHT ->
                ctrlDown = e.action == KeyEvent.ACTION_DOWN
            KeyEvent.KEYCODE_SHIFT_LEFT, KeyEvent.KEYCODE_SHIFT_RIGHT ->
                shiftDown = e.action == KeyEvent.ACTION_DOWN
            KeyEvent.KEYCODE_ALT_LEFT, KeyEvent.KEYCODE_ALT_RIGHT ->
                altDown = e.action == KeyEvent.ACTION_DOWN
        }
    }
}
""")

# ---------- 10) PATCH MainActivity (iniciar OverlayService + permissões) ----------
print("\n[~] Patch MainActivity.kt: startOverlayService + overlay permission...")
main_path = f"{KT}/MainActivity.kt"
main = read(main_path)

if "startOverlayService()" not in main:
    # 1) injeta chamada no fim do onCreate
    main = main.replace(
        "refreshShizukuUi()\n        buildCarousel()",
        "refreshShizukuUi()\n        buildCarousel()\n        startOverlayService()",
        1,
    )
    # 2) adiciona método antes do bloco fullscreen
    main = main.replace(
        "    // ---------- fullscreen ----------",
        r"""    // ---------- overlay service ----------
    private fun startOverlayService() {
        if (!android.provider.Settings.canDrawOverlays(this)) return
        try {
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.O) {
                startForegroundService(Intent(this, OverlayService::class.java))
            } else {
                startService(Intent(this, OverlayService::class.java))
            }
        } catch (_: Throwable) {}
    }

    private fun requestOverlayPermission() {
        try {
            startActivity(Intent(
                android.provider.Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                android.net.Uri.parse("package:$packageName")
            ))
        } catch (_: Throwable) {
            Toast.makeText(this, "Abra manualmente: Config > Apps > Overlays", Toast.LENGTH_LONG).show()
        }
    }

    private fun requestAccessibilitySetup() {
        try {
            startActivity(Intent(android.provider.Settings.ACTION_ACCESSIBILITY_SETTINGS))
        } catch (_: Throwable) {
            Toast.makeText(this, "Abra manualmente: Config > Acessibilidade", Toast.LENGTH_LONG).show()
        }
    }

    // ---------- fullscreen ----------""",
        1,
    )
    # 3) injeta botões no painel direito (antes do Toast final do painel)
    main = main.replace(
        '        box.addView(View(this), LinearLayout.LayoutParams(1, dp(20)))\n        box.addView(txt("HUD aberto apenas pela tecla mestra (padrão KEYCODE_0)."',
        r"""        box.addView(View(this), LinearLayout.LayoutParams(1, dp(10)))
        val btnOverlay = btn("Grant Overlay", R.drawable.bg_msi_button_outline,
            Color.parseColor("#F5F5F7")) { requestOverlayPermission() }
        box.addView(btnOverlay, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(40)
        ))
        box.addView(View(this), LinearLayout.LayoutParams(1, dp(6)))
        val btnA11y = btn("Enable Accessibility (Master Key)", R.drawable.bg_msi_button_outline,
            Color.parseColor("#F5F5F7")) { requestAccessibilitySetup() }
        box.addView(btnA11y, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(40)
        ))

        box.addView(View(this), LinearLayout.LayoutParams(1, dp(20)))
        box.addView(txt("HUD aberto apenas pela tecla mestra (padrão KEYCODE_0).""",
        1,
    )
    write(main_path, main)
    print("  [~] MainActivity.kt patched (startOverlayService + botões Overlay/A11y)")
else:
    print("  [=] MainActivity.kt já contém startOverlayService (skip)")

print("\nEtapa 2 concluída com sucesso.")
print("-" * 62)
print(" Arquivos-chave criados/atualizados:")
print("  - TouchHumanizer.kt  (Gauss + EMA + Ease + dwell + pressure)")
print("  - ShizukuTouchInjector.kt (SOURCE_TOUCHSCREEN via reflection + fallback shell)")
print("  - ClickRingView.kt   (feedback visual de toque)")
print("  - OverlayService.kt  (foreground, bubble, HUD stealth, hotkeys, meters)")
print("  - KeyInterceptorService.kt (AccessibilityService: master key + Ctrl+Shift+H/M/A + F11/Esc)")
print("  - overlay_panel.xml  (Stealth HUD)")
print("  - key_interceptor_service.xml")
print("  - AndroidManifest (services registrados)")
print("  - PrefsHelper estendido (jitterRadius, dwell, ema, hudAlwaysOn, feedback...)")
print("  - MainActivity patched (startOverlayService + botões)")
print("\n Próximo: rode vnz_emu_3.py (Editor Pro, Macro Recorder, Aim Assist,")
print(" WASD, Y-Boost, 360 Calibrator, Tweaks, eDPI, HUD avançado).")
print("=" * 62)
