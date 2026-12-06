package com.vnzmouse.pro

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
