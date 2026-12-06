package com.vnzmouse.pro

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
