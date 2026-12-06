package com.vnzmouse.pro

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.SystemClock
import android.view.Gravity
import android.view.KeyEvent
import android.view.LayoutInflater
import android.view.MotionEvent
import android.view.View
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import kotlin.math.abs
import kotlin.random.Random

@SuppressLint("ViewConstructor")
class DraggableToolView(
    context: Context,
    val config: ToolConfig,
    private val editorMode: () -> Boolean,
    private val onRemove: (DraggableToolView) -> Unit,
    private val onUpdatePos: (DraggableToolView) -> Unit
) : FrameLayout(context), KeyEventBus.Listener {

    private lateinit var titleBar: LinearLayout
    private lateinit var tvTitle: TextView
    private lateinit var tvKey: TextView
    private lateinit var tvConfig: TextView
    private lateinit var bodySurface: View

    private var turboHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private var turboRunning = false
    private var holdRunning = false
    private var holdStartAt = 0L

    private var downX = 0f
    private var downY = 0f
    private var winX = 0
    private var winY = 0
    private var dragging = false

    init {
        inflateUi()
        bindDrag()
        bindClick()
        KeyEventBus.register(this)
    }

    private fun inflateUi() {
        val v = LayoutInflater.from(context).inflate(R.layout.editor_tool_window, this, false)
        addView(v)
        titleBar = v.findViewById(R.id.toolTitleBar)
        tvTitle = v.findViewById(R.id.toolTitle)
        tvKey = v.findViewById(R.id.toolKey)
        tvConfig = v.findViewById(R.id.toolConfig)
        v.findViewById<TextView>(R.id.toolClose).setOnClickListener {
            onRemove(this)
        }
        tvTitle.text = config.type.label
        tvKey.text = keyLabel(config.keyBinding)
        refreshConfigLabel()

        bodySurface = View(context).apply {
            setBackgroundColor(Color.parseColor("#33202028"))
        }
        val sz = config.radius * 2
        val lp = LinearLayout.LayoutParams(sz, sz)
        lp.gravity = Gravity.CENTER
        addView(bodySurface, lp)
    }

    private fun keyLabel(k: Int): String = try {
        if (k == 0) "-" else KeyEvent.keyCodeToString(k).replace("KEYCODE_", "")
    } catch (_: Throwable) { "-" }

    private fun refreshConfigLabel() {
        val extra = StringBuilder()
        config.extra.forEach { (k, v) -> extra.append(k).append("=").append(v.toInt()).append(" ") }
        tvConfig.text = "X:${config.x} Y:${config.y} R:${config.radius} $extra"
    }

    private fun bindDrag() {
        titleBar.setOnTouchListener { _, e ->
            if (!editorMode() || EditorState.lockLayout) return@setOnTouchListener false
            when (e.action) {
                MotionEvent.ACTION_DOWN -> {
                    downX = e.rawX; downY = e.rawY
                    winX = config.x; winY = config.y
                    dragging = true
                    EditorState.draggingTool = this
                    EditorState.dragCenterX = config.x + config.radius.toFloat()
                    EditorState.dragCenterY = config.y + config.radius.toFloat()
                    true
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = (e.rawX - downX).toInt()
                    val dy = (e.rawY - downY).toInt()
                    var nx = winX + dx
                    var ny = winY + dy
                    if (EditorState.snapToGrid) {
                        val g = EditorState.snapGridSize.coerceAtLeast(4)
                        nx = (nx / g) * g
                        ny = (ny / g) * g
                    }
                    config.x = nx.coerceAtLeast(0)
                    config.y = ny.coerceAtLeast(0)
                    EditorState.dragCenterX = config.x + config.radius.toFloat()
                    EditorState.dragCenterY = config.y + config.radius.toFloat()
                    refreshConfigLabel()
                    onUpdatePos(this)
                    true
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    dragging = false
                    EditorState.draggingTool = null
                    onUpdatePos(this)
                    true
                }
                else -> false
            }
        }
    }

    private fun bindClick() {
        bodySurface.setOnTouchListener { _, e ->
            if (editorMode() || !bodySurface.isEnabled) return@setOnTouchListener false
            handleGameTouch(e)
            true
        }
    }

    private fun handleGameTouch(e: MotionEvent) {
        val inj = EngineState.injector ?: return
        when (config.type) {
            ToolType.TAP -> if (e.action == MotionEvent.ACTION_DOWN) inj.tap(e.rawX, e.rawY)
            ToolType.SWIPE -> if (e.action == MotionEvent.ACTION_UP)
                inj.swipe(config.x.toFloat(), config.y.toFloat(), e.rawX, e.rawY, 220L)
            ToolType.AIM_PAN -> {
                if (e.action == MotionEvent.ACTION_MOVE) {
                    val rawDx = e.x - (config.radius.toFloat())
                    val rawDy = e.y - (config.radius.toFloat())
                    val ads = config.extra["ads"] ?: 0f > 0.5f
                    val (dx, dy) = EngineState.aimEngine.computeDelta(rawDx, rawDy, ads)
                    inj.swipe(config.x + config.radius.toFloat(), config.y + config.radius.toFloat(),
                        config.x + config.radius.toFloat() + dx,
                        config.y + config.radius.toFloat() + dy, 16L)
                }
            }
            ToolType.FIRE_L, ToolType.FIRE_R -> when (e.action) {
                MotionEvent.ACTION_DOWN -> inj.tap(e.rawX, e.rawY)
                else -> { }
            }
            else -> if (e.action == MotionEvent.ACTION_DOWN) inj.tap(e.rawX, e.rawY)
        }
    }

    override fun onKey(keyCode: Int, down: Boolean): Boolean {
        if (editorMode()) return false
        if (config.type == ToolType.DPAD) return handleWasd(keyCode, down)
        if (config.keyBinding != 0 && keyCode == config.keyBinding) {
            return runAction(down)
        }
        return false
    }

    private fun handleWasd(keyCode: Int, down: Boolean): Boolean {
        if (keyCode != KeyEvent.KEYCODE_W && keyCode != KeyEvent.KEYCODE_A &&
            keyCode != KeyEvent.KEYCODE_S && keyCode != KeyEvent.KEYCODE_D &&
            keyCode != KeyEvent.KEYCODE_SHIFT_LEFT && keyCode != KeyEvent.KEYCODE_SHIFT_RIGHT &&
            keyCode != KeyEvent.KEYCODE_CTRL_LEFT && keyCode != KeyEvent.KEYCODE_CTRL_RIGHT)
            return false
        if (down) EngineState.wasdEngine.onKeyDown(keyCode)
        else EngineState.wasdEngine.onKeyUp(keyCode)
        val inj = EngineState.injector ?: return true
        val (dx, dy) = EngineState.wasdEngine.computeAxes()
        if (abs(dx) < 0.01f && abs(dy) < 0.01f) return true
        val cx = config.x + config.radius.toFloat()
        val cy = config.y + config.radius.toFloat()
        val swipeLen = config.radius * 0.9f
        inj.swipe(cx, cy, cx + dx * swipeLen, cy + dy * swipeLen, 40L)
        return true
    }

    private fun runAction(down: Boolean): Boolean {
        val inj = EngineState.injector ?: return true
        when (config.type) {
            ToolType.TAP -> if (down) inj.tap(
                config.x + config.radius.toFloat(),
                config.y + config.radius.toFloat()
            )
            ToolType.TURBO -> if (down) startTurbo(inj) else stopTurbo()
            ToolType.QUICK_SCOPE -> if (down) {
                inj.swipe(
                    config.x + config.radius.toFloat(),
                    config.y + config.radius.toFloat(),
                    config.x + config.radius.toFloat(),
                    config.y + config.radius.toFloat(),
                    20L
                )
            }
            ToolType.GELO_360 -> if (down) {
                val cx = config.x + config.radius.toFloat()
                val cy = config.y + config.radius.toFloat()
                val r = config.radius * 0.8f
                var angle = 0.0
                while (angle <= Math.PI * 2) {
                    val tx = cx + (kotlin.math.cos(angle) * r).toFloat()
                    val ty = cy + (kotlin.math.sin(angle) * r).toFloat()
                    inj.swipe(cx, cy, tx, ty, 18L)
                    angle += Math.PI / 6
                }
            }
            ToolType.GIRO_180 -> if (down) {
                val cx = config.x + config.radius.toFloat()
                val cy = config.y + config.radius.toFloat()
                inj.swipe(cx, cy, cx + config.radius * 2f, cy, 60L)
            }
            ToolType.DOUBLE_TAP -> if (down) {
                val cx = config.x + config.radius.toFloat()
                val cy = config.y + config.radius.toFloat()
                inj.tap(cx, cy); inj.tap(cx, cy)
            }
            ToolType.TOGGLE_HOLD -> toggleHold(inj)
            ToolType.TROCA_Q -> if (down) inj.keyTap(KeyEvent.KEYCODE_Q)
            ToolType.FIRE_L, ToolType.FIRE_R -> if (down)
                inj.tap(config.x + config.radius.toFloat(), config.y + config.radius.toFloat())
            ToolType.SCRIPT_MACRO -> if (down) {
                val m = EngineState.macroRecorder.lastMacro
                if (m != null) EngineState.macroRecorder.play(m, inj) { }
            }
            else -> { }
        }
        return true
    }

    private fun startTurbo(inj: ShizukuTouchInjector) {
        if (turboRunning) return
        turboRunning = true
        val interval = (config.extra["intervalMs"] ?: 50f).toLong().coerceAtLeast(20L)
        val r = object : Runnable {
            override fun run() {
                if (!turboRunning) return
                inj.tap(config.x + config.radius.toFloat(), config.y + config.radius.toFloat())
                turboHandler.postDelayed(this, interval + Random.nextLong(0, 8))
            }
        }
        turboHandler.post(r)
    }

    private fun stopTurbo() { turboRunning = false }

    private fun toggleHold(inj: ShizukuTouchInjector) {
        if (!holdRunning) {
            holdRunning = true
            holdStartAt = SystemClock.uptimeMillis()
            inj.tap(config.x + config.radius.toFloat(), config.y + config.radius.toFloat())
        } else {
            holdRunning = false
        }
    }

    fun dispose() {
        stopTurbo()
        holdRunning = false
        try { KeyEventBus.unregister(this) } catch (_: Throwable) {}
    }
}
