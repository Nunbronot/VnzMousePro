package com.vnz.mousepro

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
