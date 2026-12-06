package com.vnz.mousepro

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
            paintFill.alpha = if (active) (255 * opacity).toInt() else (120 * opacity).toInt()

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

    fun fetchControls(): MutableList<ControlDef> = controls
    fun save() = PrefsHelper.saveProfileBundle(targetPkg, bundle)
}
