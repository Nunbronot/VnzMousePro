package com.vnz.mousepro

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.view.View
import android.view.animation.LinearInterpolator

class ClickRingView(ctx: Context) : View(ctx) {

    private val paint = Paint().apply {
        color = Color.parseColor("#E60012"); style = Paint.Style.STROKE
        strokeWidth = 3f; isAntiAlias = true
    }
    private var cx = 0f; private var cy = 0f
    private var radius = 0f
    private var alpha = 0

    fun pulse(x: Float, y: Float) {
        cx = x; cy = y; radius = 0f; alpha = 255
        val anim = ValueAnimator.ofFloat(0f, 18f * resources.displayMetrics.density).apply {
            duration = 320L
            interpolator = LinearInterpolator()
            addUpdateListener {
                radius = it.animatedValue as Float
                alpha = (255 * (1f - it.animatedFraction)).toInt()
                invalidate()
            }
        }
        anim.start()
    }

    override fun onDraw(canvas: Canvas) {
        if (alpha <= 0 || radius <= 0f) return
        paint.alpha = alpha
        canvas.drawCircle(cx, cy, radius, paint)
    }
}
