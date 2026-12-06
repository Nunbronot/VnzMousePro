package com.vnzmouse.pro

import android.content.Context
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.Typeface
import android.provider.Settings
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView

class KeystrokeOSD(private val context: Context) : KeyEventBus.Listener {

    private var attached = false
    private var wm: WindowManager? = null
    private var root: LinearLayout? = null
    private var lp: WindowManager.LayoutParams? = null
    private val active = mutableListOf<Int>()

    fun attach(windowManager: WindowManager) {
        if (attached) return
        if (!Settings.canDrawOverlays(context)) return
        wm = windowManager
        val box = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            setBackgroundResource(R.drawable.bg_hud_badge)
            setPadding(14, 8, 14, 8)
        }
        val p = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE,
            PixelFormat.TRANSLUCENT
        )
        p.gravity = Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL
        p.y = 80
        try {
            windowManager.addView(box, p)
            root = box
            lp = p
            attached = true
            KeyEventBus.register(this)
        } catch (_: Throwable) {}
    }

    fun detach() {
        KeyEventBus.unregister(this)
        root?.let { v -> wm?.let { w -> try { w.removeView(v) } catch (_: Throwable) {} } }
        root = null
        attached = false
    }

    override fun onKey(keyCode: Int, down: Boolean): Boolean {
        if (!attached) return false
        if (!isTracked(keyCode)) return false
        if (down) { if (!active.contains(keyCode)) active.add(keyCode) }
        else active.remove(keyCode)
        render()
        return false
    }

    private fun isTracked(k: Int): Boolean {
        return k in listOf(
            android.view.KeyEvent.KEYCODE_W,
            android.view.KeyEvent.KEYCODE_A,
            android.view.KeyEvent.KEYCODE_S,
            android.view.KeyEvent.KEYCODE_D,
            android.view.KeyEvent.KEYCODE_SHIFT_LEFT,
            android.view.KeyEvent.KEYCODE_SHIFT_RIGHT,
            android.view.KeyEvent.KEYCODE_CTRL_LEFT,
            android.view.KeyEvent.KEYCODE_CTRL_RIGHT,
            android.view.KeyEvent.KEYCODE_ALT_LEFT,
            android.view.KeyEvent.KEYCODE_ALT_RIGHT
        )
    }

    private fun render() {
        val r = root ?: return
        r.removeAllViews()
        if (active.isEmpty()) {
            val tv = TextView(context).apply {
                text = "KEYS: -"
                setTextColor(Color.parseColor("#9A9AA2"))
                setTextSize(TypedValue.COMPLEX_UNIT_SP, 10f)
                typeface = Typeface.MONOSPACE
            }
            r.addView(tv)
            return
        }
        for (k in active) {
            val label = android.view.KeyEvent.keyCodeToString(k)
                .replace("KEYCODE_", "").replace("_LEFT", "").replace("_RIGHT", "")
            val tv = TextView(context).apply {
                text = label
                setTextColor(Color.parseColor("#E60012"))
                setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f)
                typeface = Typeface.DEFAULT_BOLD
                setPadding(10, 4, 10, 4)
            }
            val l = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
            l.marginEnd = 4
            r.addView(tv, l)
        }
    }

    fun isAttached(): Boolean = attached
}
