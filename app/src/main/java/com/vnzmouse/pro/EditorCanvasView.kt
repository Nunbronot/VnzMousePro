package com.vnzmouse.pro

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.DashPathEffect
import android.graphics.Paint
import android.view.View

class EditorCanvasView(context: Context) : View(context) {

    private val gridPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#22E60012")
        strokeWidth = 1f
    }
    private val circlePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#AAE60012")
        style = Paint.Style.STROKE
        strokeWidth = 3f
        pathEffect = DashPathEffect(floatArrayOf(12f, 8f), 0f)
    }
    private val zonePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#88E60012")
        style = Paint.Style.STROKE
        strokeWidth = 4f
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (EditorState.snapToGrid) {
            val g = EditorState.snapGridSize.coerceAtLeast(4)
            var x = 0
            while (x < width) { canvas.drawLine(x.toFloat(), 0f, x.toFloat(), height.toFloat(), gridPaint); x += g }
            var y = 0
            while (y < height) { canvas.drawLine(0f, y.toFloat(), width.toFloat(), y.toFloat(), gridPaint); y += g }
        }
        val zone = EditorState.cameraZone
        if (zone != null) {
            canvas.drawRect(zone.left.toFloat(), zone.top.toFloat(),
                zone.right.toFloat(), zone.bottom.toFloat(), zonePaint)
        }
        val drag = EditorState.draggingTool
        if (drag != null) {
            canvas.drawCircle(EditorState.dragCenterX, EditorState.dragCenterY,
                EditorState.humanizationRadius.toFloat(), circlePaint)
        }
        postInvalidateOnAnimation()
    }
}
