package com.vnz.mousepro

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.widget.ImageView
import android.widget.LinearLayout

class DockView(ctx: Context) : LinearLayout(ctx) {

    var onAimToggle: (() -> Unit)? = null
    var onEdit: (() -> Unit)? = null
    var onOpacity: ((Int) -> Unit)? = null
    var onRecord: (() -> Unit)? = null
    var onCollapse: (() -> Unit)? = null

    private var collapsed = false
    private var recording = false

    init {
        orientation = VERTICAL
        gravity = Gravity.CENTER_VERTICAL
        background = GradientDrawable().apply {
            setColor(Color.parseColor("#E6111115"))
            cornerRadius = dp(20).toFloat()
            setStroke(2, Color.parseColor("#252530"))
        }
        setPadding(0, dp(12), 0, dp(12))
        addButton(R.drawable.ic_lock) { onAimToggle?.invoke() }
        addButton(R.drawable.ic_keyboard) { onEdit?.invoke() }
        addButton(R.drawable.ic_eye) { onOpacity?.invoke(80) }
        addButton(R.drawable.ic_record, isRecord = true) { onRecord?.invoke(); recording = !recording }
        addButton(R.drawable.ic_chevron_right) { onCollapse?.invoke() }
    }

    private fun addButton(icon: Int, isRecord: Boolean = false, onClick: () -> Unit) {
        val iv = ImageView(context)
        iv.setImageResource(icon)
        iv.setPadding(dp(6), dp(8), dp(6), dp(8))
        if (isRecord && !recording) iv.setColorFilter(Color.parseColor("#E60012"))
        else iv.setColorFilter(Color.parseColor("#F0F0F5"))
        iv.setOnClickListener { onClick() }
        val lp = LinearLayout.LayoutParams(dp(38), dp(38))
        lp.topMargin = dp(4); lp.bottomMargin = dp(4)
        addView(iv, lp)
    }

    fun toggleCollapsed() { collapsed = !collapsed; visibility = if (collapsed) GONE else VISIBLE }

    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()
}
