package com.vnz.mousepro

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
            val iimClass = Class.forName("android.hardware.input.IInputManager\$Stub")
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
