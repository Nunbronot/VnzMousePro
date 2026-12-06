package com.vnzmouse.pro

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.view.View

class ClickRingView(context: Context) : View(context) {

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#E60012")
        style = Paint.Style.STROKE
        strokeWidth = 4f
    }

    private var centerX = -1f
    private var centerY = -1f
    private var radius = 0f
    private var targetRadius = 80f
    private var animating = false

    fun pulseAt(x: Float, y: Float, maxR: Float = 80f) {
        centerX = x
        centerY = y
        radius = 0f
        targetRadius = maxR
        animating = true
        invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (!animating) return
        val cx = if (centerX >= 0f) centerX else width / 2f
        val cy = if (centerY >= 0f) centerY else height / 2f
        val r = radius.coerceAtMost(targetRadius)
        val alphaF = 1f - (r / targetRadius)
        paint.alpha = (alphaF * 255f).toInt().coerceIn(0, 255)
        paint.strokeWidth = 3f + 3f * alphaF
        canvas.drawCircle(cx, cy, r, paint)
        radius += targetRadius * 0.14f
        if (radius >= targetRadius) {
            animating = false
        } else {
            postInvalidateOnAnimation()
        }
    }
}
