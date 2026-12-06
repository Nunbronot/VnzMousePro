package com.vnzmouse.pro

import kotlin.math.abs
import kotlin.math.sign
import kotlin.math.sqrt

class AimEngine {

    var sensitivityX = 1.0f
    var sensitivityY = 1.0f
    var sensitivityUp = 1.0f
    var sensitivityDown = 1.0f
    var sensitivityLeft = 1.0f
    var sensitivityRight = 1.0f
    var yBoostFactor = 1.35f
    var jCurveEnabled = true
    var jCurveKnee = 10f
    var deadZone = 2f
    var flickCap = 0f
    var adsMultiplier = 0.7f
    var rawInput = true
    var emaAlpha = 0.15f
    var tweaks = 16450
    var edpi = 800

    private var emaX = 0f
    private var emaY = 0f
    private var emaInit = false

    fun applyAll() {
        emaInit = false
        emaX = 0f
        emaY = 0f
    }

    fun computeDelta(rawDx: Float, rawDy: Float, ads: Boolean): Pair<Float, Float> {
        var dx = deadZoneApply(rawDx, deadZone)
        var dy = deadZoneApply(rawDy, deadZone)

        dx *= sensitivityX
        dy *= sensitivityY

        if (rawDy < 0f) dy *= sensitivityUp
        else if (rawDy > 0f) dy *= sensitivityDown
        if (rawDx < 0f) dx *= sensitivityLeft
        else if (rawDx > 0f) dx *= sensitivityRight

        if (jCurveEnabled) {
            val mag = abs(dy)
            val curve = if (mag < jCurveKnee) {
                mag * 0.6f
            } else {
                jCurveKnee * 0.6f + (mag - jCurveKnee) * yBoostFactor
            }
            dy = sign(dy) * curve
        }

        if (!rawInput) {
            val f = edpi.toFloat() / 800f
            dx *= f
            dy *= f
        }

        if (ads) {
            dx *= adsMultiplier
            dy *= adsMultiplier
        }

        if (flickCap > 0f) {
            val mag = sqrt(dx * dx + dy * dy)
            if (mag > flickCap) {
                val s = flickCap / mag
                dx *= s
                dy *= s
            }
        }

        if (emaInit) {
            dx = emaAlpha * dx + (1f - emaAlpha) * emaX
            dy = emaAlpha * dy + (1f - emaAlpha) * emaY
        } else {
            emaInit = true
        }
        emaX = dx
        emaY = dy

        return dx to dy
    }

    private fun deadZoneApply(v: Float, dz: Float): Float {
        val a = abs(v)
        if (a < dz) return 0f
        return v - sign(v) * dz
    }

    fun calibrate360(swipePx: Float) {
        if (swipePx <= 1f) return
        val target = 360f / swipePx
        sensitivityX = target.coerceIn(0.05f, 20f)
    }

    fun previewJCurve(samples: Int = 12, maxMag: Float = 30f): String {
        val sb = StringBuilder()
        for (i in 1..samples) {
            val mag = maxMag * i / samples
            val curve = if (mag < jCurveKnee) mag * 0.6f
                        else jCurveKnee * 0.6f + (mag - jCurveKnee) * yBoostFactor
            sb.append("y=").append(mag.toInt()).append("\u2192")
              .append(curve.toInt()).append("  ")
        }
        return sb.toString()
    }
}
