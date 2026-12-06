package com.vnz.mousepro

import android.content.Context
import android.os.Build
import android.view.PointerIcon
import android.view.View

class PointerCaptureManager(private val view: View) {

    private var captured = false

    fun enableCapture() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            try { view.requestPointerCapture(); captured = true } catch (_: Throwable) {}
        }
        setCursorNull()
    }

    fun disableCapture() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            try { view.releasePointerCapture(); captured = false } catch (_: Throwable) {}
        }
        setMsiCursor()
    }

    fun setCursorNull() {
        try { view.pointerIcon = PointerIcon.getSystemIcon(view.context, PointerIcon.TYPE_NULL) } catch (_: Throwable) {}
    }

    fun setMsiCursor() {
        try {
            val d = view.context.getDrawable(R.drawable.ic_cursor_msi)
            view.pointerIcon = PointerIcon.load(view.context.resources, R.drawable.ic_cursor_msi)
        } catch (_: Throwable) {}
    }
}
