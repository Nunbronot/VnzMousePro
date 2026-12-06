package com.vnz.mousepro

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.util.TypedValue
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView

class ModalDialogView(ctx: Context, title: String, widthDp: Int = 320) : FrameLayout(ctx) {

    val body: LinearLayout
    var onClose: (() -> Unit)? = null

    private var dx = 0f; private var dy = 0f

    init {
        background = GradientDrawable().apply {
            setColor(Color.parseColor("#0F0F14"))
            cornerRadius = dp(14).toFloat()
            setStroke(2, Color.parseColor("#252530"))
        }
        val root = LinearLayout(ctx).apply {
            orientation = LinearLayout.VERTICAL
        }
        val titleBar = LinearLayout(ctx).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(12), dp(8), dp(8), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#141419"))
                cornerRadii = floatArrayOf(dp(14).toFloat(), dp(14).toFloat(), dp(14).toFloat(), dp(14).toFloat(), 0f, 0f, 0f, 0f)
            }
        }
        val titleTv = TextView(ctx).apply {
            text = title; setTextColor(Color.WHITE); textSize = 13f
            setTypeface(null, android.graphics.Typeface.BOLD)
            layoutParams = LinearLayout.LayoutParams(0, -2, 1f)
        }
        val close = TextView(ctx).apply {
            text = "\u2715"; setTextColor(Color.WHITE); textSize = 14f
            gravity = Gravity.CENTER
            setPadding(dp(8), dp(2), dp(8), dp(2))
            setOnClickListener { onClose?.invoke() }
        }
        titleBar.addView(titleTv); titleBar.addView(close)
        body = LinearLayout(ctx).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(14), dp(14), dp(14), dp(14))
        }
        root.addView(titleBar)
        root.addView(body)
        addView(root, FrameLayout.LayoutParams(dp(widthDp), -2))

        titleBar.setOnTouchListener { _, ev ->
            when (ev.actionMasked) {
                MotionEvent.ACTION_DOWN -> { dx = ev.rawX - x; dy = ev.rawY - y; true }
                MotionEvent.ACTION_MOVE -> { x = ev.rawX - dx; y = ev.rawY - dy; true }
                else -> false
            }
        }
    }

    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()
}
