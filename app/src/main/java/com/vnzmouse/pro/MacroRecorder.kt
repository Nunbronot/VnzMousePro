package com.vnzmouse.pro

import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.util.Base64
import kotlin.random.Random

class MacroRecorder {

    var recording: Boolean = false
        private set
    var playing: Boolean = false
        private set
    var progressPercent: Int = 0
        private set

    private val actions = mutableListOf<MacroAction>()
    private var startAt = 0L
    private val mainHandler = Handler(Looper.getMainLooper())

    var lastMacro: Macro? = null

    fun startRecording() {
        if (recording || playing) return
        recording = true
        actions.clear()
        startAt = SystemClock.uptimeMillis()
    }

    fun stopRecording(name: String = "Macro_${System.currentTimeMillis()}"): Macro? {
        if (!recording) return null
        recording = false
        val m = Macro(name, actions.toMutableList())
        lastMacro = m
        return m
    }

    fun recordTap(x: Float, y: Float, dwellMs: Long) {
        if (!recording) return
        actions.add(MacroAction("tap", SystemClock.uptimeMillis() - startAt,
            x = x, y = y, durationMs = dwellMs))
    }

    fun recordSwipe(x1: Float, y1: Float, x2: Float, y2: Float, durMs: Long) {
        if (!recording) return
        actions.add(MacroAction("swipe", SystemClock.uptimeMillis() - startAt,
            x = x1, y = y1, x2 = x2, y2 = y2, durationMs = durMs))
    }

    fun recordKey(keyCode: Int) {
        if (!recording) return
        actions.add(MacroAction("key", SystemClock.uptimeMillis() - startAt, keyCode = keyCode))
    }

    fun clear() { actions.clear(); progressPercent = 0 }

    fun play(
        macro: Macro,
        injector: ShizukuTouchInjector,
        onDone: () -> Unit
    ) {
        if (playing || macro.actions.isEmpty()) { onDone(); return }
        playing = true
        progressPercent = 0
        val sorted = macro.actions.sortedBy { it.tMs }
        val totalMs = sorted.lastOrNull()?.tMs ?: 0L

        fun runLoop(loopIdx: Int) {
            if (!playing) { onDone(); return }
            if (macro.loopCount >= 0 && loopIdx >= macro.loopCount) {
                playing = false
                progressPercent = 100
                onDone()
                return
            }
            var i = 0
            fun execNext() {
                if (!playing) { onDone(); return }
                if (i >= sorted.size) { runLoop(loopIdx + 1); return }
                val a = sorted[i]
                val nextT = if (i + 1 < sorted.size) sorted[i + 1].tMs else a.tMs
                val gap = (nextT - a.tMs) / macro.speedMul
                val jitter = Random.nextLong(0L, (macro.varianceMs + 1).coerceAtLeast(1L))
                when (a.type) {
                    "tap" -> injector.tap(a.x, a.y)
                    "swipe" -> injector.swipe(a.x, a.y, a.x2, a.y2, a.durationMs)
                    "key" -> injector.keyTap(a.keyCode)
                }
                progressPercent = ((i + 1) * 100 / sorted.size).coerceIn(0, 100)
                i++
                mainHandler.postDelayed({ execNext() }, (gap + jitter).coerceAtLeast(1L))
            }
            if (totalMs == 0L) { execNext(); return }
            execNext()
        }
        runLoop(0)
    }

    fun stop() {
        playing = false
        progressPercent = 0
    }

    fun exportBase64(macro: Macro): String = try {
        Base64.encodeToString(macro.toJson().toByteArray(Charsets.UTF_8),
            Base64.NO_WRAP)
    } catch (_: Throwable) { "" }

    fun importBase64(s: String): Macro? = try {
        val decoded = String(Base64.decode(s, Base64.NO_WRAP), Charsets.UTF_8)
        Macro.fromJson(decoded)
    } catch (_: Throwable) { null }

    fun timelinePreview(macro: Macro): String {
        val sb = StringBuilder()
        macro.actions.take(12).forEach { a ->
            sb.append("[").append(a.tMs).append("ms] ")
              .append(a.type)
            if (a.type == "tap") sb.append(" (").append(a.x.toInt()).append(",")
                .append(a.y.toInt()).append(")")
            if (a.type == "key") sb.append(" K").append(a.keyCode)
            sb.append("\n")
        }
        if (macro.actions.size > 12) sb.append("... +").append(macro.actions.size - 12)
        return sb.toString()
    }
}
