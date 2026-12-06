package com.vnzmouse.pro

import kotlin.math.abs
import kotlin.math.sqrt

class WasdEngine {

    var rampUpMs: Long = 15L
    var decelMs: Long = 12L
    var shiftSprint: Boolean = true
    var sprintMul: Float = 1.6f
    var slowWalkMul: Float = 0.5f
    var socdPriority: String = "last"
    var imeVisible: Boolean = false

    private val pressed = mutableListOf<Int>()
    private var shiftDown = false
    private var altDown = false
    private var ctrlDown = false
    private var rampStartAt = 0L
    private var decelStartAt = 0L
    private var lastMag = 0f

    fun onKeyDown(keyCode: Int) {
        when (keyCode) {
            android.view.KeyEvent.KEYCODE_SHIFT_LEFT,
            android.view.KeyEvent.KEYCODE_SHIFT_RIGHT -> shiftDown = true
            android.view.KeyEvent.KEYCODE_ALT_LEFT,
            android.view.KeyEvent.KEYCODE_ALT_RIGHT -> altDown = true
            android.view.KeyEvent.KEYCODE_CTRL_LEFT,
            android.view.KeyEvent.KEYCODE_CTRL_RIGHT -> ctrlDown = true
            android.view.KeyEvent.KEYCODE_W,
            android.view.KeyEvent.KEYCODE_A,
            android.view.KeyEvent.KEYCODE_S,
            android.view.KeyEvent.KEYCODE_D -> {
                if (!pressed.contains(keyCode)) pressed.add(keyCode)
                if (socdPriority == "last") {
                    when (keyCode) {
                        android.view.KeyEvent.KEYCODE_W ->
                            pressed.remove(android.view.KeyEvent.KEYCODE_S)
                        android.view.KeyEvent.KEYCODE_S ->
                            pressed.remove(android.view.KeyEvent.KEYCODE_W)
                        android.view.KeyEvent.KEYCODE_A ->
                            pressed.remove(android.view.KeyEvent.KEYCODE_D)
                        android.view.KeyEvent.KEYCODE_D ->
                            pressed.remove(android.view.KeyEvent.KEYCODE_A)
                    }
                }
                if (rampStartAt == 0L) rampStartAt = android.os.SystemClock.uptimeMillis()
                decelStartAt = 0L
            }
        }
    }

    fun onKeyUp(keyCode: Int) {
        when (keyCode) {
            android.view.KeyEvent.KEYCODE_SHIFT_LEFT,
            android.view.KeyEvent.KEYCODE_SHIFT_RIGHT -> shiftDown = false
            android.view.KeyEvent.KEYCODE_ALT_LEFT,
            android.view.KeyEvent.KEYCODE_ALT_RIGHT -> altDown = false
            android.view.KeyEvent.KEYCODE_CTRL_LEFT,
            android.view.KeyEvent.KEYCODE_CTRL_RIGHT -> ctrlDown = false
            android.view.KeyEvent.KEYCODE_W,
            android.view.KeyEvent.KEYCODE_A,
            android.view.KeyEvent.KEYCODE_S,
            android.view.KeyEvent.KEYCODE_D -> {
                pressed.remove(keyCode)
                if (pressed.isEmpty() && decelStartAt == 0L)
                    decelStartAt = android.os.SystemClock.uptimeMillis()
            }
        }
    }

    fun reset() {
        pressed.clear()
        shiftDown = false
        altDown = false
        ctrlDown = false
        rampStartAt = 0L
        decelStartAt = 0L
        lastMag = 0f
    }

    fun computeAxes(): Pair<Float, Float> {
        if (imeVisible || pressed.isEmpty()) {
            if (decelStartAt > 0L) {
                val el = android.os.SystemClock.uptimeMillis() - decelStartAt
                val k = (1f - el.toFloat() / decelMs.toFloat()).coerceIn(0f, 1f)
                if (k <= 0f) { lastMag = 0f; return 0f to 0f }
                return 0f to 0f
            }
            return 0f to 0f
        }
        var dx = 0f
        var dy = 0f
        for (k in pressed) {
            when (k) {
                android.view.KeyEvent.KEYCODE_W -> dy -= 1f
                android.view.KeyEvent.KEYCODE_S -> dy += 1f
                android.view.KeyEvent.KEYCODE_A -> dx -= 1f
                android.view.KeyEvent.KEYCODE_D -> dx += 1f
            }
        }
        val mag = sqrt(dx * dx + dy * dy)
        if (mag > 0.0001f) { dx /= mag; dy /= mag }

        var mult = 1f
        if (shiftDown && shiftSprint) mult = sprintMul
        else if (ctrlDown) mult = slowWalkMul

        val rampK = if (rampStartAt > 0L) {
            val el = android.os.SystemClock.uptimeMillis() - rampStartAt
            (el.toFloat() / rampUpMs.toFloat()).coerceIn(0f, 1f)
        } else 1f

        val finalMag = mult * rampK
        lastMag = finalMag
        return (dx * finalMag) to (dy * finalMag)
    }

    fun isShiftDown(): Boolean = shiftDown
    fun isAltDown(): Boolean = altDown
    fun isCtrlDown(): Boolean = ctrlDown
    fun currentMagnitude(): Float = lastMag
    fun pressedLabels(): String {
        if (pressed.isEmpty()) return "-"
        val sb = StringBuilder()
        for (k in pressed) {
            val s = when (k) {
                android.view.KeyEvent.KEYCODE_W -> "W"
                android.view.KeyEvent.KEYCODE_A -> "A"
                android.view.KeyEvent.KEYCODE_S -> "S"
                android.view.KeyEvent.KEYCODE_D -> "D"
                else -> "?"
            }
            sb.append(s)
        }
        if (shiftDown) sb.append("+SH")
        if (ctrlDown) sb.append("+CT")
        return sb.toString()
    }

    fun pressedSet(): List<Int> = pressed.toList()
    fun absMag(): Float = abs(lastMag)
}
