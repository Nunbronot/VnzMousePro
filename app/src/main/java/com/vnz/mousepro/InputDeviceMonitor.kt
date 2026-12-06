package com.vnz.mousepro

import android.content.Context
import android.hardware.input.InputManager
import android.os.Handler
import android.os.Looper
import android.view.InputDevice

class InputDeviceMonitor(
    context: Context,
    private val onChange: (hasMouse: Boolean, hasKeyboard: Boolean) -> Unit
) : InputManager.InputDeviceListener {

    private val im = context.getSystemService(Context.INPUT_SERVICE) as InputManager
    private val handler = Handler(Looper.getMainLooper())

    fun start() {
        try { im.registerInputDeviceListener(this, handler) } catch (_: Throwable) {}
        notifyNow()
    }
    fun stop() { try { im.unregisterInputDeviceListener(this) } catch (_: Throwable) {} }

    private fun notifyNow() {
        var hasMouse = false; var hasKeyboard = false
        try {
            for (id in im.inputDeviceIds) {
                val d = im.getInputDevice(id) ?: continue
                val src = d.sources
                if (src and InputDevice.SOURCE_MOUSE == InputDevice.SOURCE_MOUSE) hasMouse = true
                if (src and InputDevice.SOURCE_KEYBOARD == InputDevice.SOURCE_KEYBOARD) hasKeyboard = true
                if (d.keyboardType == InputDevice.KEYBOARD_TYPE_ALPHABETIC) hasKeyboard = true
            }
        } catch (_: Throwable) {}
        onChange(hasMouse, hasKeyboard)
    }

    override fun onInputDeviceAdded(deviceId: Int) = notifyNow()
    override fun onInputDeviceRemoved(deviceId: Int) = notifyNow()
    override fun onInputDeviceChanged(deviceId: Int) = notifyNow()
}
