package com.vnzmouse.pro

import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent

class InputDeviceMonitor {

    data class DeviceInfo(
        val id: Int, val name: String,
        val vendorId: Int, val productId: Int,
        val isKeyboard: Boolean, val isMouse: Boolean
    )

    private val blacklist = listOf(
        "sec_", "touch", "sensor", "gpio",
        "headset", "uinput", "virtual", "gpio-keys"
    )

    fun scanReal(): List<DeviceInfo> {
        val out = ArrayList<DeviceInfo>()
        for (id in InputDevice.getDeviceIds()) {
            val dev = InputDevice.getDevice(id) ?: continue
            if (dev.isVirtual) continue
            val lname = dev.name.lowercase()
            if (blacklist.any { lname.contains(it) }) continue

            val isKeyboard = dev.supportsSource(InputDevice.SOURCE_KEYBOARD) &&
                dev.keyboardType == InputDevice.KEYBOARD_TYPE_ALPHABETIC &&
                dev.hasKeys(KeyEvent.KEYCODE_A, KeyEvent.KEYCODE_Z)

            val isMouse = dev.supportsSource(InputDevice.SOURCE_MOUSE) &&
                dev.getMotionRange(MotionEvent.AXIS_X) != null &&
                dev.getMotionRange(MotionEvent.AXIS_Y) != null

            if (!isKeyboard && !isMouse) continue
            out.add(DeviceInfo(id, dev.name, dev.vendorId, dev.productId, isKeyboard, isMouse))
        }
        return out
    }

    fun hasKeyboard(): Boolean = scanReal().any { it.isKeyboard }
    fun hasMouse(): Boolean = scanReal().any { it.isMouse }
    fun hasOtpDevice(): Boolean = hasKeyboard() || hasMouse()
    fun summary(): String {
        val list = scanReal()
        if (list.isEmpty()) return "Nenhum periférico real detectado."
        return list.joinToString("\n") { d ->
            val tags = buildList {
                if (d.isKeyboard) add("KEYBOARD")
                if (d.isMouse) add("MOUSE")
            }.joinToString("+")
            "[${d.id}] ${d.name}  ($tags)"
        }
    }
}
