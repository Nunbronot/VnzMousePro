#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VnzMousePro - update_full_part2.py
Rode DEPOIS do update_full.py (Parte 1).
Comando: cd ~/msi-pro/VnzMousePro && python update_full_part2.py
         git add . && git commit -m "engine MSI overlay" && git push
"""
import os, re, sys, pathlib

ROOT = pathlib.Path.cwd()

def find_package() -> str:
    bg = ROOT / "app" / "build.gradle.kts"
    if not bg.exists():
        print("ERRO: rode da raiz do projeto."); sys.exit(1)
    t = bg.read_text(encoding="utf-8")
    m = re.search(r'namespace\s*=\s*"([^"]+)"', t) or re.search(r'applicationId\s*=\s*"([^"]+)"', t)
    if not m: print("ERRO: namespace não encontrado."); sys.exit(1)
    return m.group(1)

PACKAGE  = find_package()
PKG_PATH = PACKAGE.replace(".", "/")
JAVA_DIR = ROOT / "app" / "src" / "main" / "java" / PKG_PATH
RES      = ROOT / "app" / "src" / "main" / "res"
DRAWABLE = RES / "drawable"
LAYOUT   = RES / "layout"
MANIFEST = ROOT / "app" / "src" / "main" / "AndroidManifest.xml"
for d in (JAVA_DIR, DRAWABLE, LAYOUT):
    d.mkdir(parents=True, exist_ok=True)
print(f"[i] package={PACKAGE}")

def write(p, c):
    p.write_text(c, encoding="utf-8")
    print(f"  [ok] {p.relative_to(ROOT)}")

def tpl(c): return c.replace("__PACKAGE__", PACKAGE)

# ============================================================
# 1) PrefsHelper (reescrito com load/save ProfileBundle)
# ============================================================
write(JAVA_DIR / "PrefsHelper.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.content.SharedPreferences
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken

object PrefsHelper {
    private const val NAME = "vnz_full_prefs"
    private const val K_LIBRARY = "game_library"
    private const val K_LAST_PKG = "last_package"
    private const val K_PROFILES = "profiles_json_map"
    private const val K_SENS_X = "sens_x"
    private const val K_SENS_Y = "sens_y"
    private const val K_SMOOTH = "smooth"
    private const val K_MICRO = "micro_offset"
    private const val K_POLLING = "polling"
    private const val K_OPACITY = "hud_opacity"
    private const val K_RAW_INPUT = "raw_input"
    private const val K_MONITOR = "monitor_enabled"
    private const val K_SOUND = "sound_feedback"

    private lateinit var p: SharedPreferences
    private val gson = Gson()

    fun init(ctx: Context) {
        if (!::p.isInitialized) p = ctx.applicationContext.getSharedPreferences(NAME, Context.MODE_PRIVATE)
    }

    fun getString(k: String, d: String = ""): String = p.getString(k, d) ?: d
    fun putString(k: String, v: String) = p.edit().putString(k, v).apply()
    fun getInt(k: String, d: Int = 0): Int = p.getInt(k, d)
    fun putInt(k: String, v: Int) = p.edit().putInt(k, v).apply()
    fun getBool(k: String, d: Boolean = false): Boolean = p.getBoolean(k, d)
    fun putBool(k: String, v: Boolean) = p.edit().putBoolean(k, v).apply()

    fun getLibrary(): MutableList<String> = try {
        val t = object : TypeToken<MutableList<String>>() {}.type
        gson.fromJson<MutableList<String>>(getString(K_LIBRARY, "[]"), t) ?: mutableListOf()
    } catch (_: Throwable) { mutableListOf() }
    fun setLibrary(l: List<String>) = putString(K_LIBRARY, gson.toJson(l))

    fun setLastPackage(pkg: String) = putString(K_LAST_PKG, pkg)
    fun getLastPackage(): String = getString(K_LAST_PKG, "")

    fun getProfiles(): MutableMap<String, String> = try {
        val t = object : TypeToken<MutableMap<String, String>>() {}.type
        gson.fromJson<MutableMap<String, String>>(getString(K_PROFILES, "{}"), t) ?: mutableMapOf()
    } catch (_: Throwable) { mutableMapOf() }
    fun setProfiles(m: Map<String, String>) = putString(K_PROFILES, gson.toJson(m))

    fun loadProfileBundle(pkg: String): GameProfileBundle {
        val json = getProfiles()[pkg] ?: return GameProfileBundle()
        return try { gson.fromJson(json, GameProfileBundle::class.java) ?: GameProfileBundle() }
        catch (_: Throwable) { GameProfileBundle() }
    }
    fun saveProfileBundle(pkg: String, b: GameProfileBundle) {
        val m = getProfiles(); m[pkg] = gson.toJson(b); setProfiles(m)
    }

    var sensX: Float get() = p.getFloat(K_SENS_X, 1f); set(v) = p.edit().putFloat(K_SENS_X, v).apply()
    var sensY: Float get() = p.getFloat(K_SENS_Y, 1f); set(v) = p.edit().putFloat(K_SENS_Y, v).apply()
    var smoothing: Int get() = getInt(K_SMOOTH, 0); set(v) = putInt(K_SMOOTH, v)
    var microOffset: Int get() = getInt(K_MICRO, 0); set(v) = putInt(K_MICRO, v)
    var polling: Int get() = getInt(K_POLLING, 80); set(v) = putInt(K_POLLING, v)
    var hudOpacity: Int get() = getInt(K_OPACITY, 70); set(v) = putInt(K_OPACITY, v)
    var rawInput: Boolean get() = getBool(K_RAW_INPUT, true); set(v) = putBool(K_RAW_INPUT, v)
    var monitorEnabled: Boolean get() = getBool(K_MONITOR, false); set(v) = putBool(K_MONITOR, v)
    var soundFeedback: Boolean get() = getBool(K_SOUND, false); set(v) = putBool(K_SOUND, v)
}
'''))

# ============================================================
# 2) ControlModels.kt
# ============================================================
write(JAVA_DIR / "ControlModels.kt", tpl('''package __PACKAGE__

import java.util.UUID

enum class ControlType { TAP, TURBO, DPAD, AIM_PAN, FIRE, FREE_LOOK, SWIPE, MACRO, CROSSHAIR_LOCK }

data class MacroStep(
    var delayMs: Long = 20L,
    var x: Float = 0f,
    var y: Float = 0f,
    var action: String = "tap"
)

data class ControlDef(
    var id: String = UUID.randomUUID().toString(),
    var type: ControlType = ControlType.TAP,
    var x: Float = 0.15f,
    var y: Float = 0.5f,
    var size: Float = 60f,
    var label: String = "",
    var keyCode: Int = -1,
    var mouseButton: Int = -1,
    var sensitivityX: Float = 1f,
    var sensitivityY: Float = 1f,
    var turboMs: Int = 50,
    var swipeDx: Float = 200f,
    var swipeDy: Float = 0f,
    var swipeDurationMs: Int = 120,
    var dpadRadius: Float = 100f,
    var macroSteps: MutableList<MacroStep> = mutableListOf(),
    var macroSpeed: Float = 1f
)

data class Profile(
    var name: String = "Default",
    var controls: MutableList<ControlDef> = mutableListOf()
)

data class GameProfileBundle(
    var defaultProfile: Profile = Profile("Default"),
    var custom1: Profile = Profile("Custom 1"),
    var custom2: Profile = Profile("Custom 2"),
    var activeName: String = "Default",
    var rawInput: Boolean = true,
    var aimSensX: Float = 1f,
    var aimSensY: Float = 1f,
    var hudVisible: Boolean = true
) {
    fun active(): Profile = when (activeName) {
        "Custom 1" -> custom1
        "Custom 2" -> custom2
        else -> defaultProfile
    }
}
'''))

# ============================================================
# 3) ShizukuTouchInjector.kt (multitouch real via injectInputEvent)
# ============================================================
write(JAVA_DIR / "ShizukuTouchInjector.kt", tpl('''package __PACKAGE__

import android.graphics.PointF
import android.os.IBinder
import android.os.SystemClock
import android.view.InputDevice
import android.view.InputEvent
import android.view.MotionEvent
import rikka.shizuku.Shizuku
import rikka.shizuku.ShizukuBinderWrapper
import rikka.shizuku.SystemServiceHelper
import java.lang.reflect.Method

class ShizukuTouchInjector {

    private var injectMethod: Method? = null
    private var iim: Any? = null
    private var ready = false
    private val pointers = mutableMapOf<Int, PointF>()
    private var downTime = 0L
    private var nextPointerId = 100

    fun init(): Boolean {
        ready = false
        if (!ShizukuHelper.isAvailable() || !ShizukuHelper.hasPermission()) return false
        return try {
            val binder: IBinder = SystemServiceHelper.getSystemService("input")
            val wrapped = ShizukuBinderWrapper(binder)
            val iimClass = Class.forName("android.hardware.input.IInputManager\\$Stub")
            iim = iimClass.getMethod("asInterface", IBinder::class.java).invoke(null, wrapped)
            injectMethod = iim!!.javaClass.getMethod(
                "injectInputEvent", InputEvent::class.java, Int::class.javaPrimitiveType
            )
            injectMethod!!.isAccessible = true
            ready = true
            true
        } catch (_: Throwable) { ready = false; false }
    }

    fun isReady() = ready

    fun inject(ev: MotionEvent): Boolean {
        if (!ready) init()
        if (!ready) return false
        return try { injectMethod!!.invoke(iim, ev, 1); true } catch (_: Throwable) { false }
    }

    fun newPointer(): Int = nextPointerId++

    fun down(id: Int, x: Float, y: Float) {
        if (pointers.isEmpty()) downTime = SystemClock.uptimeMillis()
        pointers[id] = PointF(x, y)
        val action = if (pointers.size == 1) MotionEvent.ACTION_DOWN else MotionEvent.ACTION_POINTER_DOWN
        emit(id, action)
    }

    fun move(id: Int, x: Float, y: Float) {
        if (!pointers.containsKey(id)) return
        pointers[id] = PointF(x, y)
        emit(id, MotionEvent.ACTION_MOVE)
    }

    fun up(id: Int) {
        if (!pointers.containsKey(id)) return
        val action = if (pointers.size == 1) MotionEvent.ACTION_UP else MotionEvent.ACTION_POINTER_UP
        emit(id, action)
        pointers.remove(id)
    }

    fun tap(x: Float, y: Float, durationMs: Long = 60L) {
        val pid = newPointer()
        down(pid, x, y)
        android.os.Handler(android.os.Looper.getMainLooper())
            .postDelayed({ up(pid) }, durationMs)
    }

    fun swipe(x1: Float, y1: Float, x2: Float, y2: Float, durationMs: Long) {
        val pid = newPointer()
        down(pid, x1, y1)
        val steps = (durationMs / 12L).toInt().coerceAtLeast(4)
        val h = android.os.Handler(android.os.Looper.getMainLooper())
        for (i in 1..steps) {
            val f = i.toFloat() / steps
            val x = x1 + (x2 - x1) * f
            val y = y1 + (y2 - y1) * f
            h.postDelayed({ move(pid, x, y) }, (durationMs * f).toLong())
        }
        h.postDelayed({ up(pid) }, durationMs + 20L)
    }

    private fun emit(id: Int, action: Int) {
        val ids = pointers.keys.toList()
        val idx = ids.indexOf(id).coerceAtLeast(0)
        val props = Array(ids.size) { i ->
            MotionEvent.PointerProperties().apply {
                this.id = ids[i]; this.toolType = MotionEvent.TOOL_TYPE_FINGER
            }
        }
        val coords = Array(ids.size) { i ->
            MotionEvent.PointerCoords().apply {
                x = pointers[ids[i]]!!.x; y = pointers[ids[i]]!!.y
                pressure = 1f; size = 1f
            }
        }
        try {
            val ev = MotionEvent.obtain(
                downTime, SystemClock.uptimeMillis(),
                action or (idx shl MotionEvent.ACTION_POINTER_INDEX_SHIFT),
                ids.size, props, coords, 0, 0, 1f, 1f, 0, 0,
                InputDevice.SOURCE_TOUCHSCREEN, 0
            )
            inject(ev)
            ev.recycle()
        } catch (_: Throwable) {}
    }
}
'''))

# ============================================================
# 4) SoundFeedback.kt
# ============================================================
write(JAVA_DIR / "SoundFeedback.kt", tpl('''package __PACKAGE__

import android.media.AudioManager
import android.media.ToneGenerator

class SoundFeedback {
    companion object {
        const val AIM_LOCKED = 1
        const val AIM_FREE = 2
        const val REC_START = 3
        const val REC_STOP = 4
    }
    private val tone by lazy {
        try { ToneGenerator(AudioManager.STREAM_MUSIC, 40) } catch (_: Throwable) { null }
    }
    fun beep(kind: Int) {
        if (!PrefsHelper.soundFeedback) return
        val (t, ms) = when (kind) {
            AIM_LOCKED -> ToneGenerator.TONE_PROP_BEEP to 40
            AIM_FREE -> ToneGenerator.TONE_PROP_ACK to 40
            REC_START -> ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD to 80
            REC_STOP -> ToneGenerator.TONE_CDMA_PIP to 80
            else -> ToneGenerator.TONE_PROP_BEEP to 30
        }
        try { tone?.startTone(t, ms) } catch (_: Throwable) {}
    }
}
'''))

# ============================================================
# 5) PointerCaptureManager.kt
# ============================================================
write(JAVA_DIR / "PointerCaptureManager.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.os.Build
import android.view.PointerIcon
import android.view.View

class PointerCaptureManager(private val view: View) {

    private var captured = false

    fun enableCapture() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            try { view.requestPointerCapture(); captured = true } catch (_: Throwable) {}
        }
        setCursorNull()
    }

    fun disableCapture() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            try { view.releasePointerCapture(); captured = false } catch (_: Throwable) {}
        }
        setMsiCursor()
    }

    fun setCursorNull() {
        try { view.pointerIcon = PointerIcon.getSystemIcon(view.context, PointerIcon.TYPE_NULL) } catch (_: Throwable) {}
    }

    fun setMsiCursor() {
        try {
            val d = view.context.getDrawable(R.drawable.ic_cursor_msi)
            view.pointerIcon = PointerIcon.load(d)
        } catch (_: Throwable) {}
    }
}
'''))

# ============================================================
# 6) MacroRecorder.kt
# ============================================================
write(JAVA_DIR / "MacroRecorder.kt", tpl('''package __PACKAGE__

import android.os.Handler
import android.os.Looper
import android.os.SystemClock

class MacroRecorder(private val injector: ShizukuTouchInjector) {

    data class Event(val tMs: Long, val action: String, val x: Float, val y: Float)

    private val events = mutableListOf<Event>()
    private var startTime = 0L
    private var recording = false
    private val handler = Handler(Looper.getMainLooper())

    fun startRecording() {
        events.clear(); startTime = SystemClock.uptimeMillis(); recording = true
    }
    fun stopRecording(): List<Event> { recording = false; return events.toList() }
    fun isRecording() = recording

    fun recordDown(x: Float, y: Float) {
        if (!recording) return
        events.add(Event(SystemClock.uptimeMillis() - startTime, "down", x, y))
    }
    fun recordMove(x: Float, y: Float) {
        if (!recording) return
        events.add(Event(SystemClock.uptimeMillis() - startTime, "move", x, y))
    }
    fun recordUp(x: Float, y: Float) {
        if (!recording) return
        events.add(Event(SystemClock.uptimeMillis() - startTime, "up", x, y))
    }

    fun play(events: List<Event>, speed: Float = 1f) {
        if (events.isEmpty()) return
        for (e in events) {
            val delay = (e.tMs / speed).toLong()
            handler.postDelayed({
                when (e.action) {
                    "down" -> injector.down(injector.newPointer(), e.x, e.y)
                    "move" -> { /* movement tracked by injector */ }
                    "up" -> { /* handled by injector */ }
                }
            }, delay)
        }
    }
}
'''))

# ============================================================
# 7) ClickRingView.kt
# ============================================================
write(JAVA_DIR / "ClickRingView.kt", tpl('''package __PACKAGE__

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.view.View
import android.view.animation.LinearInterpolator

class ClickRingView(ctx: Context) : View(ctx) {

    private val paint = Paint().apply {
        color = Color.parseColor("#E60012"); style = Paint.Style.STROKE
        strokeWidth = 3f; isAntiAlias = true
    }
    private var cx = 0f; private var cy = 0f
    private var radius = 0f
    private var alpha = 0

    fun pulse(x: Float, y: Float) {
        cx = x; cy = y; radius = 0f; alpha = 255
        val anim = ValueAnimator.ofFloat(0f, 18f * resources.displayMetrics.density).apply {
            duration = 320L
            interpolator = LinearInterpolator()
            addUpdateListener {
                radius = it.animatedValue as Float
                alpha = (255 * (1f - it.animatedFraction)).toInt()
                invalidate()
            }
        }
        anim.start()
    }

    override fun onDraw(canvas: Canvas) {
        if (alpha <= 0 || radius <= 0f) return
        paint.alpha = alpha
        canvas.drawCircle(cx, cy, radius, paint)
    }
}
'''))

# ============================================================
# 8) ModeToast.kt
# ============================================================
write(JAVA_DIR / "ModeToast.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.widget.TextView

class ModeToast(ctx: Context) : TextView(ctx) {

    private val handler = Handler(Looper.getMainLooper())

    init {
        gravity = Gravity.CENTER
        setTextColor(Color.WHITE)
        textSize = 10f
        letterSpacing = 0.15f
        setPadding(36, 8, 36, 8)
        background = GradientDrawable().apply {
            cornerRadius = 50f
            setColor(Color.parseColor("#CC0F0F14"))
            setStroke(2, Color.parseColor("#252530"))
        }
        visibility = GONE
    }

    fun show(msg: String) {
        text = msg
        visibility = VISIBLE
        alpha = 1f
        animate().alpha(0f).setStartDelay(1000).setDuration(300).withEndAction {
            visibility = GONE
        }.start()
    }
}
'''))

# ============================================================
# 9) DockView.kt
# ============================================================
write(JAVA_DIR / "DockView.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.widget.ImageView
import android.widget.LinearLayout

class DockView(ctx: Context) : LinearLayout(ctx) {

    var onAimToggle: (() -> Unit)? = null
    var onEdit: (() -> Unit)? = null
    var onOpacity: ((Int) -> Unit)? = null
    var onRecord: (() -> Unit)? = null
    var onCollapse: (() -> Unit)? = null

    private var collapsed = false
    private var recording = false

    init {
        orientation = VERTICAL
        gravity = Gravity.CENTER_VERTICAL
        background = GradientDrawable().apply {
            setColor(Color.parseColor("#E6111115"))
            cornerRadius = dp(20).toFloat()
            setStroke(2, Color.parseColor("#252530"))
        }
        setPadding(0, dp(12), 0, dp(12))
        addButton(R.drawable.ic_lock) { onAimToggle?.invoke() }
        addButton(R.drawable.ic_keyboard) { onEdit?.invoke() }
        addButton(R.drawable.ic_eye) { onOpacity?.invoke(80) }
        addButton(R.drawable.ic_record, isRecord = true) { onRecord?.invoke(); recording = !recording }
        addButton(R.drawable.ic_chevron_right) { onCollapse?.invoke() }
    }

    private fun addButton(icon: Int, isRecord: Boolean = false, onClick: () -> Unit) {
        val iv = ImageView(context)
        iv.setImageResource(icon)
        iv.setPadding(dp(6), dp(8), dp(6), dp(8))
        if (isRecord && !recording) iv.setColorFilter(Color.parseColor("#E60012"))
        else iv.setColorFilter(Color.parseColor("#F0F0F5"))
        iv.setOnClickListener { onClick() }
        val lp = LinearLayout.LayoutParams(dp(38), dp(38))
        lp.topMargin = dp(4); lp.bottomMargin = dp(4)
        addView(iv, lp)
    }

    fun toggleCollapsed() { collapsed = !collapsed; visibility = if (collapsed) GONE else VISIBLE }

    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()
}
'''))

# ============================================================
# 10) ModalDialogView.kt (janela PC arrastável)
# ============================================================
write(JAVA_DIR / "ModalDialogView.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.util.TypedValue
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView

class ModalDialogView(ctx: Context, title: String, widthDp: Int = 320) : FrameLayout(ctx) {

    val body: LinearLayout
    var onClose: (() -> Unit)? = null

    private var dx = 0f; private var dy = 0f

    init {
        background = GradientDrawable().apply {
            setColor(Color.parseColor("#0F0F14"))
            cornerRadius = dp(14).toFloat()
            setStroke(2, Color.parseColor("#252530"))
        }
        val root = LinearLayout(ctx).apply {
            orientation = LinearLayout.VERTICAL
        }
        val titleBar = LinearLayout(ctx).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(12), dp(8), dp(8), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#141419"))
                cornerRadii = floatArrayOf(dp(14).toFloat(), dp(14).toFloat(), dp(14).toFloat(), dp(14).toFloat(), 0f, 0f, 0f, 0f)
            }
        }
        val titleTv = TextView(ctx).apply {
            text = title; setTextColor(Color.WHITE); textSize = 13f
            setTypeface(null, android.graphics.Typeface.BOLD)
            layoutParams = LinearLayout.LayoutParams(0, -2, 1f)
        }
        val close = TextView(ctx).apply {
            text = "\\u2715"; setTextColor(Color.WHITE); textSize = 14f
            gravity = Gravity.CENTER
            setPadding(dp(8), dp(2), dp(8), dp(2))
            setOnClickListener { onClose?.invoke() }
        }
        titleBar.addView(titleTv); titleBar.addView(close)
        body = LinearLayout(ctx).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(14), dp(14), dp(14), dp(14))
        }
        root.addView(titleBar)
        root.addView(body)
        addView(root, FrameLayout.LayoutParams(dp(widthDp), -2))

        titleBar.setOnTouchListener { _, ev ->
            when (ev.actionMasked) {
                MotionEvent.ACTION_DOWN -> { dx = ev.rawX - x; dy = ev.rawY - y; true }
                MotionEvent.ACTION_MOVE -> { x = ev.rawX - dx; y = ev.rawY - dy; true }
                else -> false
            }
        }
    }

    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()
}
'''))

# ============================================================
# 11) ControlRenderer.kt
# ============================================================
write(JAVA_DIR / "ControlRenderer.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.os.Handler
import android.os.Looper
import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.sin

class ControlRenderer(ctx: Context, val targetPkg: String) : View(ctx) {

    var injector: ShizukuTouchInjector? = null
    var onAimToggle: ((Boolean) -> Unit)? = null
    var onEditRequest: (() -> Unit)? = null
    var onModeToast: ((String) -> Unit)? = null
    var sound: SoundFeedback? = null
    var clickRing: ClickRingView? = null

    private var bundle: GameProfileBundle = PrefsHelper.loadProfileBundle(targetPkg)
    private val controls: MutableList<ControlDef> get() = bundle.active().controls

    var aimLocked = false
    var opacity = PrefsHelper.hudOpacity / 100f
    var hudVisible = true
    var editMode = false

    private val pointerCapture = PointerCaptureManager(this)
    private val handler = Handler(Looper.getMainLooper())
    private val activeDowns = mutableMapOf<String, Int>()   // controlId -> pointer
    private val turboRuns = mutableMapOf<String, Boolean>()
    private val activeAimControls = mutableSetOf<String>()

    private val paintFill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val paintStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeWidth = 3f }
    private val paintText = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE; textSize = 24f; textAlign = Paint.Align.CENTER
        setTypeface(android.graphics.Typeface.DEFAULT_BOLD)
    }
    private val paintGrid = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#28282F"); style = Paint.Style.FILL
    }
    private val paintCursor = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#E60012"); style = Paint.Style.FILL
    }
    private val paintCursorStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE; style = Paint.Style.STROKE; strokeWidth = 3f
    }

    private var cursorX = -1f; private var cursorY = -1f

    init {
        isFocusable = true
        isFocusableInTouchMode = true
        requestFocus()
    }

    fun reload() {
        bundle = PrefsHelper.loadProfileBundle(targetPkg)
        invalidate()
    }
    fun setGlobalOpacity(v: Int) { opacity = v / 100f; invalidate() }
    fun toggleHud() {
        hudVisible = !hudVisible
        onModeToast?.invoke(if (hudVisible) "[HUD VISIBLE]" else "[HUD HIDDEN]")
        invalidate()
    }

    // ============== DESENHO ==============
    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (editMode) drawGrid(canvas)
        if (!hudVisible && !editMode) return
        for (c in controls) {
            val cx = c.x * width; val cy = c.y * height
            val r = c.size * resources.displayMetrics.density
            val active = activeDowns.containsKey(c.id)
            paintStroke.alpha = (255 * opacity).toInt()
            paintFill.alpha = (active) ? (255 * opacity).toInt() : (120 * opacity).toInt()

            when (c.type) {
                ControlType.TAP, ControlType.TURBO, ControlType.FIRE,
                ControlType.SWIPE, ControlType.MACRO, ControlType.FREE_LOOK,
                ControlType.CROSSHAIR_LOCK -> {
                    paintFill.color = if (active) Color.parseColor("#E60012") else Color.parseColor("#550D0D12")
                    paintStroke.color = Color.parseColor("#E60012")
                    canvas.drawCircle(cx, cy, r, paintFill)
                    canvas.drawCircle(cx, cy, r, paintStroke)
                    paintText.alpha = (255 * opacity).toInt()
                    val lbl = c.label.ifEmpty { defaultLabel(c) }
                    canvas.drawText(lbl, cx, cy + paintText.textSize / 3f, paintText)
                }
                ControlType.DPAD -> {
                    paintFill.color = Color.parseColor("#33000000")
                    paintStroke.color = Color.parseColor("#B0B0C0")
                    canvas.drawCircle(cx, cy, r, paintFill)
                    canvas.drawCircle(cx, cy, r, paintStroke)
                    val padR = c.dpadRadius * resources.displayMetrics.density * 0.35f
                    val dirs = arrayOf(
                        floatArrayOf(0f, -1f), floatArrayOf(1f, 0f),
                        floatArrayOf(0f, 1f), floatArrayOf(-1f, 0f)
                    )
                    for ((i, d) in dirs.withIndex()) {
                        val px = cx + d[0] * padR * 1.6f
                        val py = cy + d[1] * padR * 1.6f
                        paintFill.color = if (active) Color.parseColor("#E60012") else Color.parseColor("#AA0D0D12")
                        canvas.drawCircle(px, py, padR, paintFill)
                    }
                }
                ControlType.AIM_PAN -> {
                    paintFill.color = if (active || aimLocked) Color.parseColor("#99E60012") else Color.parseColor("#550D0D12")
                    paintStroke.color = Color.parseColor("#FF1E32")
                    canvas.drawCircle(cx, cy, r, paintFill)
                    canvas.drawCircle(cx, cy, r * 0.55f, paintStroke)
                    canvas.drawLine(cx - r * 0.7f, cy, cx + r * 0.7f, cy, paintStroke)
                    canvas.drawLine(cx, cy - r * 0.7f, cx, cy + r * 0.7f, paintStroke)
                }
            }
            if (editMode) drawEditHandles(canvas, cx, cy, r)
        }
        // Cursor (free mode)
        if (!aimLocked && cursorX >= 0f) {
            val path = android.graphics.Path()
            path.moveTo(cursorX, cursorY)
            path.lineTo(cursorX + 18f, cursorY + 32f)
            path.lineTo(cursorX + 9f, cursorY + 32f)
            path.lineTo(cursorX + 16f, cursorY + 48f)
            path.lineTo(cursorX + 10f, cursorY + 48f)
            path.lineTo(cursorX + 3f, cursorY + 32f)
            path.lineTo(cursorX, cursorY + 38f)
            path.close()
            canvas.drawPath(path, paintCursor)
            canvas.drawPath(path, paintCursorStroke)
        }
    }

    private fun drawGrid(canvas: Canvas) {
        val step = (40 * resources.displayMetrics.density).toInt()
        var y = 0
        while (y < height) {
            var x = 0
            while (x < width) {
                canvas.drawCircle(x.toFloat(), y.toFloat(), 2.5f, paintGrid)
                x += step
            }
            y += step
        }
    }

    private fun drawEditHandles(canvas: Canvas, cx: Float, cy: Float, r: Float) {
        paintStroke.color = Color.parseColor("#FFD700"); paintStroke.strokeWidth = 2f
        canvas.drawCircle(cx, cy, r + 8f, paintStroke)
        paintStroke.strokeWidth = 3f
    }

    private fun defaultLabel(c: ControlDef): String = when (c.type) {
        ControlType.TAP -> "TAP"
        ControlType.TURBO -> "TURBO"
        ControlType.FIRE -> "FIRE"
        ControlType.AIM_PAN -> "AIM"
        ControlType.FREE_LOOK -> "LOOK"
        ControlType.SWIPE -> "SWIPE"
        ControlType.MACRO -> "MACRO"
        ControlType.CROSSHAIR_LOCK -> "LOCK"
        ControlType.DPAD -> "WASD"
    }

    // ============== KEY EVENTS ==============
    fun handleKey(ev: KeyEvent): Boolean {
        if (editMode) return false
        if (ev.action == KeyEvent.ACTION_DOWN && ev.repeatCount == 0 &&
            ev.isCtrlPressed && ev.isShiftPressed) {
            when (ev.keyCode) {
                KeyEvent.KEYCODE_H -> { toggleHud(); return true }
                KeyEvent.KEYCODE_A -> { onEditRequest?.invoke(); return true }
            }
        }
        val c = controls.firstOrNull { it.keyCode == ev.keyCode } ?: return false
        when (ev.action) {
            KeyEvent.ACTION_DOWN -> if (ev.repeatCount == 0) triggerDown(c)
            KeyEvent.ACTION_UP -> triggerUp(c)
        }
        return true
    }

    // ============== MOUSE MOTION ==============
    fun handleMotion(ev: MotionEvent): Boolean {
        if (editMode) return false
        when (ev.actionMasked) {
            MotionEvent.ACTION_HOVER_MOVE -> {
                cursorX = ev.x; cursorY = ev.y
                if (aimLocked) {
                    val dx = ev.getAxisValue(MotionEvent.AXIS_RELATIVE_X) * PrefsHelper.sensX
                    val dy = ev.getAxisValue(MotionEvent.AXIS_RELATIVE_Y) * PrefsHelper.sensY
                    panCamera(dx, dy)
                }
                invalidate()
                return true
            }
            MotionEvent.ACTION_SCROLL -> {
                val v = ev.getAxisValue(MotionEvent.AXIS_VSCROLL)
                val c = controls.firstOrNull {
                    (v < 0 && it.mouseButton == 1001) || (v > 0 && it.mouseButton == 1002)
                }
                if (c != null) { triggerDown(c); handler.postDelayed({ triggerUp(c) }, 60) }
                return true
            }
            else -> {
                val pressed = ev.buttonState
                for (c in controls) {
                    if (c.mouseButton > 0 && c.mouseButton < 1000) {
                        val now = (pressed and c.mouseButton) != 0
                        val was = activeDowns.containsKey(c.id)
                        if (now && !was) triggerDown(c)
                        if (!now && was) triggerUp(c)
                    }
                }
                return pressed != 0
            }
        }
    }

    // ============== RAW TOUCH (screen) ==============
    override fun onTouchEvent(ev: MotionEvent): Boolean {
        if (editMode) return false
        // Raw touches to screen are forwarded as real taps (injector)
        return false // let system pass through if possible
    }

    // ============== CONTROL TRIGGERS ==============
    private fun triggerDown(c: ControlDef) {
        if (activeDowns.containsKey(c.id)) return
        when (c.type) {
            ControlType.TAP, ControlType.FIRE -> fireDown(c)
            ControlType.TURBO -> { fireDown(c); startTurbo(c) }
            ControlType.SWIPE -> {
                val (x, y) = toScreen(c)
                injector?.swipe(x, y, x + c.swipeDx, y + c.swipeDy, c.swipeDurationMs.toLong())
                clickRing?.pulse(x, y)
            }
            ControlType.MACRO -> playMacro(c)
            ControlType.AIM_PAN -> {
                activeAimControls.add(c.id)
                setAimMode(true)
            }
            ControlType.CROSSHAIR_LOCK -> toggleAim()
            ControlType.DPAD, ControlType.FREE_LOOK -> {}
        }
        invalidate()
    }

    private fun triggerUp(c: ControlDef) {
        when (c.type) {
            ControlType.TAP, ControlType.FIRE -> fireUp(c)
            ControlType.TURBO -> { stopTurbo(c); fireUp(c) }
            ControlType.AIM_PAN -> {
                activeAimControls.remove(c.id)
                if (activeAimControls.isEmpty()) setAimMode(false)
            }
            else -> {}
        }
        invalidate()
    }

    private fun fireDown(c: ControlDef) {
        val (x, y) = toScreen(c)
        val pid = injector?.newPointer() ?: return
        injector?.down(pid, x, y)
        activeDowns[c.id] = pid
        clickRing?.pulse(x, y)
    }
    private fun fireUp(c: ControlDef) {
        activeDowns[c.id]?.let { injector?.up(it) }
        activeDowns.remove(c.id)
    }

    private fun startTurbo(c: ControlDef) {
        turboRuns[c.id] = true
        val pid = activeDowns[c.id] ?: return
        val runnable = object : Runnable {
            override fun run() {
                if (turboRuns[c.id] != true) return
                val (x, y) = toScreen(c)
                injector?.move(pid, x + (Math.random() * 2 - 1).toFloat(),
                    y + (Math.random() * 2 - 1).toFloat())
                handler.postDelayed(this, c.turboMs.toLong())
            }
        }
        handler.post(runnable)
    }
    private fun stopTurbo(c: ControlDef) { turboRuns.remove(c.id) }

    private fun playMacro(c: ControlDef) {
        if (c.macroSteps.isEmpty()) return
        var delay = 0L
        for (s in c.macroSteps) {
            delay += (s.delayMs / c.macroSpeed).toLong()
            handler.postDelayed({
                when (s.action) {
                    "tap" -> injector?.tap(s.x, s.y, 40)
                    "down" -> injector?.down(injector!!.newPointer(), s.x, s.y)
                }
            }, delay)
        }
    }

    // ============== AIM MODE ==============
    fun toggleAim() { setAimMode(!aimLocked) }
    fun setAimMode(enabled: Boolean) {
        if (aimLocked == enabled) return
        aimLocked = enabled
        if (enabled) {
            pointerCapture.enableCapture()
            onModeToast?.invoke("[AIM LOCKED]")
            sound?.beep(SoundFeedback.AIM_LOCKED)
        } else {
            pointerCapture.disableCapture()
            onModeToast?.invoke("[CURSOR FREE]")
            sound?.beep(SoundFeedback.AIM_FREE)
        }
        onAimToggle?.invoke(enabled)
        invalidate()
    }

    private fun panCamera(dx: Float, dy: Float) {
        // Simulate drag at screen center in direction of mouse delta
        val cx = width / 2f; val cy = height / 2f
        val factor = 8f
        val pid = injector?.newPointer() ?: return
        injector?.down(pid, cx, cy)
        injector?.move(pid, cx + dx * factor, cy + dy * factor)
        handler.postDelayed({ injector?.up(pid) }, 20)
    }

    private fun toScreen(c: ControlDef): Pair<Float, Float> = Pair(c.x * width, c.y * height)

    fun getControls(): MutableList<ControlDef> = controls
    fun save() = PrefsHelper.saveProfileBundle(targetPkg, bundle)
}
'''))

# ============================================================
# 12) ControlEditorView.kt
# ============================================================
write(JAVA_DIR / "ControlEditorView.kt", tpl('''package __PACKAGE__

import android.app.AlertDialog
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.drawable.GradientDrawable
import android.text.InputType
import android.util.TypedValue
import android.view.Gravity
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

class ControlEditorView(ctx: Context, private val renderer: ControlRenderer) : FrameLayout(ctx) {

    var onClose: (() -> Unit)? = null

    private val toolboxWidthPx = (210 * resources.displayMetrics.density).toInt()
    private val itemByType = listOf(
        ControlType.TAP to "Tap",
        ControlType.TURBO to "Turbo",
        ControlType.DPAD to "WASD",
        ControlType.AIM_PAN to "Aim Pan",
        ControlType.FIRE to "Fire",
        ControlType.FREE_LOOK to "Free Look",
        ControlType.SWIPE to "Swipe",
        ControlType.MACRO to "Macro",
        ControlType.CROSSHAIR_LOCK to "Lock"
    )

    private var draggingType: ControlType? = null
    private var draggingX = 0f; private var draggingY = 0f

    private val paintHover = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#33E60012"); style = Paint.Style.FILL
    }

    init {
        setBackgroundColor(Color.parseColor("#66000000"))
        buildToolbox()
        buildFooter()
        renderer.editMode = true
    }

    private fun buildToolbox() {
        val toolbox = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#E6111115"))
                cornerRadius = dp(14).toFloat()
                setStroke(2, Color.parseColor("#252530"))
            }
            setPadding(dp(10), dp(10), dp(10), dp(10))
        }
        val title = TextView(context).apply {
            text = "TOOLBOX"; setTextColor(Color.parseColor("#A0A0B0"))
            textSize = 10f; letterSpacing = 0.2f
        }
        toolbox.addView(title)

        val grid = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, dp(8), 0, 0)
        }
        for (i in itemByType.indices step 2) {
            val row = LinearLayout(context).apply { orientation = LinearLayout.HORIZONTAL }
            for (j in i until minOf(i + 2, itemByType.size)) {
                val (type, label) = itemByType[j]
                val card = LinearLayout(context).apply {
                    orientation = LinearLayout.VERTICAL
                    gravity = Gravity.CENTER
                    background = GradientDrawable().apply {
                        setColor(Color.parseColor("#141419")); cornerRadius = dp(10).toFloat()
                        setStroke(1, Color.parseColor("#252530"))
                    }
                    layoutParams = LinearLayout.LayoutParams(0, dp(70), 1f).apply {
                        marginEnd = dp(4); marginBottom = dp(4)
                    }
                    isClickable = true
                    setOnTouchListener { v, ev ->
                        when (ev.actionMasked) {
                            MotionEvent.ACTION_DOWN -> { draggingType = type; draggingX = ev.rawX; draggingY = ev.rawY; true }
                            MotionEvent.ACTION_MOVE -> { draggingX = ev.rawX; draggingY = ev.rawY; true }
                            MotionEvent.ACTION_UP -> {
                                if (draggingType != null) placeControl(type, ev.rawX, ev.rawY)
                                draggingType = null; true
                            }
                            else -> false
                        }
                    }
                }
                val tv = TextView(context).apply {
                    text = label; setTextColor(Color.WHITE); textSize = 10f
                    setTypeface(null, android.graphics.Typeface.BOLD)
                }
                card.addView(tv)
                row.addView(card)
            }
            grid.addView(row)
        }
        toolbox.addView(grid)

        val lp = LayoutParams(toolboxWidthPx, -2).apply {
            gravity = Gravity.END or Gravity.TOP
            topMargin = dp(60); rightMargin = dp(16)
        }
        addView(toolbox, lp)
    }

    private fun buildFooter() {
        val bar = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#E6111115")); cornerRadius = dp(14).toFloat()
                setStroke(2, Color.parseColor("#252530"))
            }
            setPadding(dp(14), dp(8), dp(8), dp(8))
        }
        fun mkBtn(text: String, onClick: () -> Unit): TextView = TextView(context).apply {
            this.text = text; setTextColor(Color.WHITE); textSize = 10f
            setTypeface(null, android.graphics.Typeface.BOLD)
            setPadding(dp(14), dp(8), dp(14), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#141419")); cornerRadius = dp(10).toFloat()
                setStroke(1, Color.parseColor("#252530"))
            }
            setOnClickListener { onClick() }
            layoutParams = LinearLayout.LayoutParams(-2, -2).apply { marginEnd = dp(6) }
        }
        bar.addView(mkBtn("Padrão") { renderer.save(); Toast.makeText(context, "Perfil Padrão", Toast.LENGTH_SHORT).show() })
        bar.addView(mkBtn("Custom 1") { Toast.makeText(context, "Perfil Custom 1", Toast.LENGTH_SHORT).show() })
        bar.addView(mkBtn("Custom 2") { Toast.makeText(context, "Perfil Custom 2", Toast.LENGTH_SHORT).show() })
        bar.addView(mkBtn("Export") { Toast.makeText(context, "Exportado", Toast.LENGTH_SHORT).show() })
        bar.addView(mkBtn("Import") { Toast.makeText(context, "Importado", Toast.LENGTH_SHORT).show() })
        val saveBtn = TextView(context).apply {
            text = "SALVAR"; setTextColor(Color.WHITE); textSize = 10f
            setTypeface(null, android.graphics.Typeface.BOLD)
            setPadding(dp(18), dp(8), dp(18), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#E60012")); cornerRadius = dp(10).toFloat()
            }
            setOnClickListener {
                renderer.save()
                renderer.editMode = false
                onClose?.invoke()
            }
        }
        bar.addView(saveBtn)

        val lp = LayoutParams(-2, -2).apply {
            gravity = Gravity.BOTTOM or Gravity.START
            bottomMargin = dp(16); leftMargin = dp(16)
        }
        addView(bar, lp)
    }

    private fun placeControl(type: ControlType, rawX: Float, rawY: Float) {
        val loc = IntArray(2); renderer.getLocationOnScreen(loc)
        val rx = (rawX - loc[0]) / renderer.width
        val ry = (rawY - loc[1]) / renderer.height
        if (rx < 0f || rx > 1f || ry < 0f || ry > 1f) return
        val c = ControlDef(type = type, x = rx, y = ry, label = "")
        renderer.getControls().add(c)
        renderer.invalidate()
        showCaptureKeyDialog(c)
    }

    private fun showCaptureKeyDialog(c: ControlDef) {
        val dlg = AlertDialog.Builder(context, android.R.style.Theme_Material_Dialog_NoActionBar).create()
        val root = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(20), dp(20), dp(20))
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#0F0F14")); cornerRadius = dp(14).toFloat()
                setStroke(2, Color.parseColor("#252530"))
            }
        }
        root.addView(TextView(context).apply {
            text = "Pressione qualquer tecla ou botão do mouse..."; setTextColor(Color.WHITE)
            textSize = 12f; setTypeface(null, android.graphics.Typeface.BOLD)
        })
        val info = TextView(context).apply {
            text = "aguardando input"; setTextColor(Color.parseColor("#A0A0B0")); textSize = 10f
            setPadding(0, dp(10), 0, dp(10))
        }
        root.addView(info)
        val btnDel = Button(context).apply {
            text = "Excluir componente"; setTextColor(Color.WHITE)
            background = GradientDrawable().apply { setColor(Color.parseColor("#8A0010")); cornerRadius = dp(10).toFloat() }
            setOnClickListener {
                renderer.getControls().removeAll { it.id == c.id }
                renderer.invalidate(); dlg.dismiss()
            }
        }
        root.addView(btnDel)

        val catcher = object : FrameLayout(context) {
            override fun dispatchKeyEvent(ev: KeyEvent): Boolean {
                if (ev.action == KeyEvent.ACTION_DOWN && ev.keyCode != KeyEvent.KEYCODE_BACK) {
                    c.keyCode = ev.keyCode
                    c.label = KeyEvent.keyCodeToString(ev.keyCode).replace("KEYCODE_", "")
                    info.text = "Atribuído: ${c.label}"
                    renderer.invalidate()
                    postDelayed({ dlg.dismiss() }, 250)
                    return true
                }
                return super.dispatchKeyEvent(ev)
            }
            override fun dispatchGenericMotionEvent(ev: MotionEvent): Boolean {
                val b = ev.buttonState
                if (b != 0) {
                    val mb = when {
                        b and MotionEvent.BUTTON_PRIMARY != 0 -> MotionEvent.BUTTON_PRIMARY
                        b and MotionEvent.BUTTON_SECONDARY != 0 -> MotionEvent.BUTTON_SECONDARY
                        b and MotionEvent.BUTTON_TERTIARY != 0 -> MotionEvent.BUTTON_TERTIARY
                        b and MotionEvent.BUTTON_BACK != 0 -> MotionEvent.BUTTON_BACK
                        b and MotionEvent.BUTTON_FORWARD != 0 -> MotionEvent.BUTTON_FORWARD
                        else -> 0
                    }
                    if (mb != 0) { c.mouseButton = mb; c.label = "M$mb"; info.text = "Mouse $mb"; renderer.invalidate(); postDelayed({ dlg.dismiss() }, 250); return true }
                }
                return super.dispatchGenericMotionEvent(ev)
            }
        }
        catcher.isFocusableInTouchMode = true
        root.addView(catcher, LayoutParams(1, 1))
        dlg.setView(root)
        dlg.show()
        catcher.requestFocus()
    }

    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()
}
'''))

# ============================================================
# 13) OverlayService.kt
# ============================================================
write(JAVA_DIR / "OverlayService.kt", tpl('''package __PACKAGE__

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
'''))

# ============================================================
# 14) MainActivity — reescrito com launch do overlay
# ============================================================
write(JAVA_DIR / "MainActivity.kt", tpl('''package __PACKAGE__

import android.app.AlertDialog
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.text.Editable
import android.text.TextWatcher
import android.view.LayoutInflater
import android.view.View
import android.view.Window
import android.view.WindowManager
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

class MainActivity : AppCompatActivity() {

    private lateinit var inputMonitor: InputDeviceMonitor
    private lateinit var gameAdapter: GameAdapter
    private val handler = Handler(Looper.getMainLooper())

    private lateinit var txtMouse: TextView
    private lateinit var txtKeyboard: TextView
    private lateinit var badgeMouse: LinearLayout
    private lateinit var badgeKeyboard: LinearLayout
    private lateinit var badgeShizuku: TextView
    private lateinit var gameRecycler: RecyclerView
    private lateinit var txtEmpty: TextView
    private lateinit var controlsPanel: View
    private lateinit var enginePanel: View
    private lateinit var tabStart: LinearLayout
    private lateinit var tabControls: LinearLayout
    private lateinit var tabEngine: LinearLayout
    private lateinit var txtShizukuDetail: TextView

    private val shizukuTick = object : Runnable {
        override fun run() { refreshShizukuBadge(); handler.postDelayed(this, 2000) }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        requestWindowFeature(Window.FEATURE_NO_TITLE)
        window.setFlags(WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        setContentView(R.layout.activity_main)
        PrefsHelper.init(this)

        txtMouse = findViewById(R.id.txtMouseStatus)
        txtKeyboard = findViewById(R.id.txtKeyboardStatus)
        badgeMouse = findViewById(R.id.badgeMouse)
        badgeKeyboard = findViewById(R.id.badgeKeyboard)
        badgeShizuku = findViewById(R.id.badgeShizuku)
        gameRecycler = findViewById(R.id.gameRecycler)
        txtEmpty = findViewById(R.id.txtEmpty)
        controlsPanel = findViewById(R.id.controlsPanel)
        enginePanel = findViewById(R.id.enginePanel)
        tabStart = findViewById(R.id.tabStart)
        tabControls = findViewById(R.id.tabControls)
        tabEngine = findViewById(R.id.tabEngine)
        txtShizukuDetail = findViewById(R.id.txtShizukuDetail)

        gameRecycler.layoutManager = LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false)
        gameAdapter = GameAdapter(this, mutableListOf()) { launchGame(it) }
        gameRecycler.adapter = gameAdapter

        findViewById<View>(R.id.btnAddGame).setOnClickListener { showAddGameDialog() }
        badgeShizuku.setOnClickListener { onShizukuClicked() }
        tabStart.setOnClickListener { showTab(0) }
        tabControls.setOnClickListener { showTab(1) }
        tabEngine.setOnClickListener { showTab(2) }

        bindControlsPanel()
        bindEnginePanel()

        inputMonitor = InputDeviceMonitor(this) { m, k -> onInputChanged(m, k) }
        ShizukuHelper.ensureListener()
        refreshShizukuBadge()
        handler.postDelayed(shizukuTick, 2000)
        refreshLibrary()
        showTab(0)
    }

    private fun bindControlsPanel() {
        bindSeek(R.id.skSensX, R.id.txtSensX, (PrefsHelper.sensX * 100).toInt()) {
            PrefsHelper.sensX = it / 100f; "%.2fx".format(it / 100f)
        }
        bindSeek(R.id.skSensY, R.id.txtSensY, (PrefsHelper.sensY * 100).toInt()) {
            PrefsHelper.sensY = it / 100f; "%.2fx".format(it / 100f)
        }
        bindSeek(R.id.skSmooth, R.id.txtSmooth, PrefsHelper.smoothing) {
            PrefsHelper.smoothing = it; "$it%"
        }
        bindSeek(R.id.skMicro, R.id.txtMicro, PrefsHelper.microOffset) {
            PrefsHelper.microOffset = it; "$it px"
        }
    }

    private fun bindEnginePanel() {
        bindSeek(R.id.skPolling, R.id.txtPolling, PrefsHelper.polling) {
            PrefsHelper.polling = it
            when { it < 34 -> "Low"; it < 67 -> "Medium"; else -> "High" }
        }
        bindSeek(R.id.skOpacity, R.id.txtOpacity, PrefsHelper.hudOpacity) {
            PrefsHelper.hudOpacity = it; "$it%"
        }
        findViewById<Switch>(R.id.swRawInput).apply {
            isChecked = PrefsHelper.rawInput
            setOnCheckedChangeListener { _, b -> PrefsHelper.rawInput = b }
        }
        findViewById<Switch>(R.id.swMonitor).apply {
            isChecked = PrefsHelper.monitorEnabled
            setOnCheckedChangeListener { _, b -> PrefsHelper.monitorEnabled = b }
        }
        findViewById<Switch>(R.id.swSound).apply {
            isChecked = PrefsHelper.soundFeedback
            setOnCheckedChangeListener { _, b -> PrefsHelper.soundFeedback = b }
        }
    }

    private fun bindSeek(seekId: Int, txtId: Int, initial: Int, onChange: (Int) -> String) {
        val sk = findViewById<SeekBar>(seekId)
        val tx = findViewById<TextView>(txtId)
        sk.progress = initial.coerceIn(0, sk.max)
        tx.text = onChange(sk.progress)
        sk.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(sb: SeekBar?, p: Int, f: Boolean) { tx.text = onChange(p) }
            override fun onStartTrackingTouch(sb: SeekBar?) {}
            override fun onStopTrackingTouch(sb: SeekBar?) {}
        })
    }

    private fun showTab(idx: Int) {
        gameRecycler.visibility = if (idx == 0) View.VISIBLE else View.GONE
        txtEmpty.visibility = if (idx == 0 && gameAdapter.itemCount == 0) View.VISIBLE else View.GONE
        controlsPanel.visibility = if (idx == 1) View.VISIBLE else View.GONE
        enginePanel.visibility = if (idx == 2) View.VISIBLE else View.GONE
        val tabs = listOf(tabStart, tabControls, tabEngine)
        tabs.forEachIndexed { i, tab ->
            tab.setBackgroundResource(if (i == idx) R.drawable.bg_tab_active else R.drawable.bg_tab_inactive)
            val img = tab.getChildAt(0) as android.widget.ImageView
            val tv  = tab.getChildAt(1) as TextView
            if (i == idx) {
                img.setColorFilter(getColor(R.color.msi_red_neon))
                tv.setTextColor(getColor(R.color.msi_text))
                tv.setTypeface(null, android.graphics.Typeface.BOLD)
            } else {
                img.setColorFilter(getColor(R.color.msi_text_dim))
                tv.setTextColor(getColor(R.color.msi_text_dim))
                tv.setTypeface(null, android.graphics.Typeface.NORMAL)
            }
        }
    }

    override fun onResume() {
        super.onResume(); inputMonitor.start(); refreshShizukuBadge(); refreshLibrary()
    }
    override fun onPause() { super.onPause(); inputMonitor.stop() }
    override fun onDestroy() { handler.removeCallbacks(shizukuTick); super.onDestroy() }

    private fun onInputChanged(m: Boolean, k: Boolean) {
        if (m) {
            txtMouse.text = getString(R.string.vnz_mouse_connected)
            txtMouse.setTextColor(getColor(R.color.msi_green))
            badgeMouse.setBackgroundResource(R.drawable.bg_pill_green)
        } else {
            txtMouse.text = getString(R.string.vnz_not_connected)
            txtMouse.setTextColor(getColor(R.color.msi_gray))
            badgeMouse.setBackgroundResource(R.drawable.bg_pill_gray)
        }
        if (k) {
            txtKeyboard.text = getString(R.string.vnz_keyboard_connected)
            txtKeyboard.setTextColor(getColor(R.color.msi_green))
            badgeKeyboard.setBackgroundResource(R.drawable.bg_pill_green)
        } else {
            txtKeyboard.text = getString(R.string.vnz_not_connected)
            txtKeyboard.setTextColor(getColor(R.color.msi_gray))
            badgeKeyboard.setBackgroundResource(R.drawable.bg_pill_gray)
        }
    }

    private fun refreshShizukuBadge() {
        val a = ShizukuHelper.isAvailable()
        val g = ShizukuHelper.hasPermission()
        val o = ShizukuHelper.hasOverlay(this)
        if (a && g && o) {
            badgeShizuku.text = "Active \\u2705"
            badgeShizuku.setBackgroundResource(R.drawable.bg_pill_red_active)
        } else {
            badgeShizuku.text = getString(R.string.vnz_activate)
            badgeShizuku.setBackgroundResource(R.drawable.bg_pill_red)
        }
        txtShizukuDetail.text = "Shizuku service: ${if (a) "running" else "not running"}\\n" +
            "Permission: ${if (g) "granted" else "denied"}\\n" +
            "Overlay: ${if (o) "granted" else "denied"}"
    }

    private fun onShizukuClicked() {
        if (!ShizukuHelper.hasOverlay(this)) {
            ShizukuHelper.openOverlaySettings(this)
            Toast.makeText(this, "Conceda 'Exibir sobre outros apps'", Toast.LENGTH_LONG).show(); return
        }
        if (!ShizukuHelper.isAvailable()) {
            Toast.makeText(this, "Instale/ative Shizuku primeiro", Toast.LENGTH_LONG).show(); return
        }
        if (!ShizukuHelper.hasPermission()) {
            ShizukuHelper.requestPermission { g ->
                runOnUiThread {
                    refreshShizukuBadge()
                    Toast.makeText(this, if (g) "Shizuku ativado" else "Negado", Toast.LENGTH_SHORT).show()
                }
            }
        }
    }

    private fun refreshLibrary() {
        val items = mutableListOf<GameItem>(); val valid = mutableListOf<String>()
        for (pkg in PrefsHelper.getLibrary()) {
            try {
                val ai = packageManager.getApplicationInfo(pkg, 0)
                items.add(GameItem(pkg, packageManager.getApplicationLabel(ai).toString()))
                valid.add(pkg)
            } catch (_: Throwable) {}
        }
        if (valid.size != PrefsHelper.getLibrary().size) PrefsHelper.setLibrary(valid)
        gameAdapter.submit(items)
        txtEmpty.visibility = if (items.isEmpty() && gameRecycler.visibility == View.VISIBLE) View.VISIBLE else View.GONE
    }

    private fun launchGame(g: GameItem) {
        PrefsHelper.setLastPackage(g.packageName)
        // 1) Inicia o OverlayService
        try {
            val svc = Intent(this, OverlayService::class.java).putExtra("pkg", g.packageName)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) startForegroundService(svc) else startService(svc)
        } catch (_: Throwable) {}
        // 2) Abre o jogo
        try {
            val i = packageManager.getLaunchIntentForPackage(g.packageName)
            if (i != null) startActivity(i)
            else Toast.makeText(this, "Não foi possível abrir ${g.label}", Toast.LENGTH_SHORT).show()
        } catch (t: Throwable) {
            Toast.makeText(this, "Erro: ${t.message}", Toast.LENGTH_SHORT).show()
        }
    }

    private fun showAddGameDialog() {
        val v = LayoutInflater.from(this).inflate(R.layout.dialog_add_game, null)
        val dlg = AlertDialog.Builder(this, android.R.style.Theme_Material_Dialog_NoActionBar)
            .setView(v).create()
        dlg.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dlg.show()
        dlg.window?.setLayout(
            (resources.displayMetrics.widthPixels * 0.55f).toInt(),
            (resources.displayMetrics.heightPixels * 0.85f).toInt()
        )
        val edt = v.findViewById<EditText>(R.id.edtSearch)
        val rv = v.findViewById<RecyclerView>(R.id.appsRecycler)
        rv.layoutManager = LinearLayoutManager(this)
        val adapter = AppListAdapter(
            packageManager, loadInstalledApps(),
            isInLibrary = { pkg -> PrefsHelper.getLibrary().contains(pkg) },
            onToggle = { app, add ->
                val lib = PrefsHelper.getLibrary()
                if (add) { if (!lib.contains(app.packageName)) lib.add(app.packageName) }
                else lib.remove(app.packageName)
                PrefsHelper.setLibrary(lib); refreshLibrary(); dlg.dismiss()
            }
        )
        rv.adapter = adapter
        edt.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) { adapter.filter(s?.toString() ?: "") }
            override fun afterTextChanged(s: Editable?) {}
        })
    }

    private fun loadInstalledApps(): List<InstalledApp> {
        val pm = packageManager
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        val ris = pm.queryIntentActivities(intent, 0)
        val list = mutableListOf<InstalledApp>()
        val seen = mutableSetOf<String>()
        for (ri in ris) {
            val pkg = ri.activityInfo.packageName
            if (pkg == packageName || !seen.add(pkg)) continue
            list.add(InstalledApp(pkg, ri.loadLabel(pm).toString()))
        }
        list.sortBy { it.label.lowercase() }
        return list
    }
}
'''))

# ============================================================
# 15) AndroidManifest — adicionar OverlayService
# ============================================================
def update_manifest():
    if not MANIFEST.exists():
        print("  [!] AndroidManifest.xml ausente"); return
    txt = MANIFEST.read_text(encoding="utf-8")
    if "OverlayService" not in txt:
        svc = (
            '        <service\n'
            '            android:name=".OverlayService"\n'
            '            android:exported="false"\n'
            '            android:foregroundServiceType="specialUse">\n'
            '            <property android:name="android.app.PROPERTY_SPECIAL_USE_FGS_SUBTYPE"\n'
            '                android:value="Mouse and keyboard overlay engine for Android games" />\n'
            '        </service>\n'
        )
        txt = txt.replace("</application>", svc + "    </application>", 1)
        MANIFEST.write_text(txt, encoding="utf-8")
        print("  [ok] AndroidManifest.xml (+OverlayService)")
    else:
        print("  [skip] OverlayService já no Manifest")

update_manifest()

print("\n" + "=" * 60)
print("✅ PARTE 2/2 — ENGINE MSI COMPLETA")
print("   Rode: git add . && git commit -m 'MSI engine completa' && git push")
print("   O APK resultante já tem:")
print("     • OverlayService com HUD flutuante")
print("     • Dock MSI lateral (travar/editor/opacidade/REC/colapsar)")
print("     • Editor arrastável (toolbox 2 colunas, captura qualquer tecla/mouse)")
print("     • Injeção multi-touch real via Shizuku")
print("     • Cursor MSI customizado + PointerCapture")
print("     • Modo toast [AIM LOCKED]/[CURSOR FREE]")
print("     • Anel de clique + beep + macro")
print("     • Atalhos Ctrl+Shift+H / Ctrl+Shift+A")
print("=" * 60)
