package com.vnz.mousepro

import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.provider.Settings
import rikka.shizuku.Shizuku

object ShizukuHelper {
    private const val REQUEST_CODE = 1001
    private var pending: ((Boolean) -> Unit)? = null
    private var listenerOn = false

    private val listener = Shizuku.OnRequestPermissionResultListener { code, result ->
        if (code == REQUEST_CODE) {
            pending?.invoke(result == PackageManager.PERMISSION_GRANTED)
            pending = null
        }
    }

    fun isAvailable(): Boolean = try { Shizuku.pingBinder() } catch (_: Throwable) { false }

    fun hasPermission(): Boolean = try {
        isAvailable() && Shizuku.checkSelfPermission() == PackageManager.PERMISSION_GRANTED
    } catch (_: Throwable) { false }

    fun ensureListener() {
        if (listenerOn) return
        try { Shizuku.addRequestPermissionResultListener(listener); listenerOn = true } catch (_: Throwable) {}
    }

    fun requestPermission(cb: (Boolean) -> Unit) {
        pending = cb
        ensureListener()
        try { Shizuku.requestPermission(REQUEST_CODE) } catch (_: Throwable) { cb(false) }
    }

    fun hasOverlay(a: Activity): Boolean = Settings.canDrawOverlays(a)

    fun openOverlaySettings(a: Activity) {
        try {
            a.startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                Uri.parse("package:${a.packageName}")))
        } catch (_: Throwable) {}
    }
}
