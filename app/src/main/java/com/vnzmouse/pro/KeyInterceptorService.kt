package com.vnzmouse.pro

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.view.KeyEvent
import android.view.accessibility.AccessibilityEvent

/**
 * Intercepta teclas globalmente (filtro) para acionar o HUD via master key
 * e hotkeys Ctrl+Shift+H/M/A, F11, Esc. Requer ativacao em:
 * Configuracoes > Acessibilidade > VnzMousePro.
 */
class KeyInterceptorService : AccessibilityService() {

    private var ctrlDown = false
    private var shiftDown = false
    private var altDown = false

    override fun onServiceConnected() {
        super.onServiceConnected()
        ctrlDown = false
        shiftDown = false
        altDown = false
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        val e = event ?: return
        if (e.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) {
            val pkg = e.packageName?.toString() ?: ""
            val cls = e.className?.toString() ?: ""
            val combined = (pkg + " " + cls).lowercase()
            val isIme = combined.contains("inputmethod") ||
                combined.contains("ime") ||
                combined.contains("keyboard") ||
                combined.contains("gboard") ||
                combined.contains("swiftkey")
            KeyEventBus.imeVisible = isIme
            EngineState.wasdEngine.imeVisible = isIme
        }
    }

    override fun onInterrupt() {
        ctrlDown = false
        shiftDown = false
        altDown = false
    }

    override fun onKeyEvent(event: KeyEvent?): Boolean {
        try { event?.let { if (it.action == KeyEvent.ACTION_UP) KeyEventBus.dispatch(it.keyCode, false) } } catch (_: Throwable) {}
        val e = event ?: return false
        updateModifiers(e)
        if (e.action != KeyEvent.ACTION_DOWN) return false
        if (e.isCtrlPressed && e.keyCode == KeyEvent.KEYCODE_CTRL_LEFT) return false

        // Repassar para OverlayService
        val prefs = PrefsHelper(this)
        val isMaster = (e.keyCode == prefs.masterKey)
        val isHotCtrlShift = e.isCtrlPressed && e.isShiftPressed && (
            e.keyCode == KeyEvent.KEYCODE_H ||
            e.keyCode == KeyEvent.KEYCODE_M ||
            e.keyCode == KeyEvent.KEYCODE_A
        )
        val isF11 = e.keyCode == KeyEvent.KEYCODE_F11
        val isEsc = e.keyCode == KeyEvent.KEYCODE_ESCAPE

        try { KeyEventBus.dispatch(e.keyCode, true) } catch (_: Throwable) {}
        if (!isMaster && !isHotCtrlShift && !isF11 && !isEsc) return false

        if (!OverlayService.running) return false

        try {
            if (isMaster && !e.isCtrlPressed && !e.isShiftPressed) {
                val i = Intent(this, OverlayService::class.java)
                i.action = OverlayService.ACTION_TOGGLE_HUD
                startService(i)
                return true
            }
            if (isHotCtrlShift) {
                when (e.keyCode) {
                    KeyEvent.KEYCODE_H -> {
                        val i = Intent(this, OverlayService::class.java)
                        i.action = OverlayService.ACTION_TOGGLE_HUD
                        startService(i)
                        return true
                    }
                    KeyEvent.KEYCODE_M -> {
                        val i = Intent(this, OverlayService::class.java)
                        i.action = OverlayService.ACTION_TOGGLE_HUD
                        startService(i)
                        return true
                    }
                    KeyEvent.KEYCODE_A -> {
                        val i = Intent(this, OverlayService::class.java)
                        i.action = OverlayService.ACTION_TOGGLE_HUD
                        startService(i)
                        return true
                    }
                    else -> return false
                }
            }
            if (isF11) {
                val i = Intent(this, OverlayService::class.java)
                i.action = OverlayService.ACTION_TOGGLE_HUD
                startService(i)
                return true
            }
            if (isEsc) {
                val i = Intent(this, OverlayService::class.java)
                i.action = OverlayService.ACTION_PANIC
                startService(i)
                return true
            }
        } catch (_: Throwable) {
            return false
        }
        return false
    }

    private fun updateModifiers(e: KeyEvent) {
        when (e.keyCode) {
            KeyEvent.KEYCODE_CTRL_LEFT, KeyEvent.KEYCODE_CTRL_RIGHT ->
                ctrlDown = e.action == KeyEvent.ACTION_DOWN
            KeyEvent.KEYCODE_SHIFT_LEFT, KeyEvent.KEYCODE_SHIFT_RIGHT ->
                shiftDown = e.action == KeyEvent.ACTION_DOWN
            KeyEvent.KEYCODE_ALT_LEFT, KeyEvent.KEYCODE_ALT_RIGHT ->
                altDown = e.action == KeyEvent.ACTION_DOWN
        }
    }
}
