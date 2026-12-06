package com.vnzmouse.pro

import android.content.Context
import android.content.pm.PackageManager
import rikka.shizuku.Shizuku

class ShizukuHelper(@Suppress("unused") private val context: Context) {
    companion object { const val REQ_CODE = 0x5A1 }

    fun isAvailable(): Boolean = try { Shizuku.pingBinder() } catch (t: Throwable) { false }

    fun hasPermission(): Boolean = try {
        if (!isAvailable()) false
        else if (Shizuku.isPreV11()) true
        else Shizuku.checkSelfPermission() == PackageManager.PERMISSION_GRANTED
    } catch (t: Throwable) { false }

    fun requestPermission(listener: (Boolean) -> Unit) {
        try {
            if (!isAvailable()) { listener(false); return }
            if (hasPermission()) { listener(true); return }
            val cb = object : Shizuku.OnRequestPermissionResultListener {
                override fun onRequestPermissionResult(requestCode: Int, grantResult: Int) {
                    Shizuku.removeRequestPermissionResultListener(this)
                    listener(grantResult == PackageManager.PERMISSION_GRANTED)
                }
            }
            Shizuku.addRequestPermissionResultListener(cb)
            Shizuku.requestPermission(REQ_CODE)
        } catch (t: Throwable) { listener(false) }
    }

    fun statusText(): String = when {
        !isAvailable() -> "Shizuku: Not Running \u274C"
        hasPermission() -> "Shizuku: Active \u2705"
        else -> "Shizuku: Activate \u26A0"
    }
}
