package com.vnz.mousepro

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.widget.TextView

class ModeToast(ctx: Context) : TextView(ctx) {

    private val handler = Handler(Looper.getMainLooper())

    init {
        gravity = Gravity.CENTER
        setTextColor(Color.WHITE)
        textSize = 10f
        letterSpacing = 0.15f
        setPadding(36, 8, 36, 8)
        background = GradientDrawable().apply {
            cornerRadius = 50f
            setColor(Color.parseColor("#CC0F0F14"))
            setStroke(2, Color.parseColor("#252530"))
        }
        visibility = GONE
    }

    fun show(msg: String) {
        text = msg
        visibility = VISIBLE
        alpha = 1f
        animate().alpha(0f).setStartDelay(1000).setDuration(300).withEndAction {
            visibility = GONE
        }.start()
    }
}
