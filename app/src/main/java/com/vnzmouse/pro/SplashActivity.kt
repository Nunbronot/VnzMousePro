package com.vnzmouse.pro

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.TypedValue
import android.view.Gravity
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.view.WindowCompat

class SplashActivity : Activity() {

    private val bootLines = listOf(
        "[BOOT]  VnzMousePro v2.0.0-MSIPRO",
        "[INIT]  Loading Dragon Engine...",
        "[SHIZ]  Checking Shizuku binder...",
        "[INPT]  Scanning real peripherals...",
        "[HUD ]  Preheating overlay pool...",
        "[VSNY]  Syncing Choreographer V-Sync...",
        "[AIM ]  Loading ballistic curves...",
        "[READY] All systems nominal."
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.setFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN,
            WindowManager.LayoutParams.FLAG_FULLSCREEN
        )
        WindowCompat.setDecorFitsSystemWindows(window, false)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.parseColor("#09090C"))
            gravity = Gravity.CENTER
            setPadding(120, 120, 120, 120)
        }
        val title = TextView(this).apply {
            text = "VNZ MOUSE PRO"
            setTextColor(Color.parseColor("#E60012"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 42f)
            gravity = Gravity.CENTER
            typeface = Typeface.DEFAULT_BOLD
            letterSpacing = 0.06f
        }
        val sub = TextView(this).apply {
            text = "MSI APP PLAYER EDITION  \u00B7  200 FEATURES"
            setTextColor(Color.parseColor("#9A9AA2"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f)
            letterSpacing = 0.35f
            gravity = Gravity.CENTER
        }
        val log = TextView(this).apply {
            setTextColor(Color.parseColor("#22C55E"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f)
            typeface = Typeface.MONOSPACE
            setPadding(0, 48, 0, 0)
        }
        root.addView(title); root.addView(sub); root.addView(log)
        setContentView(root)

        runBoot(log)
    }

    private fun runBoot(log: TextView) {
        val h = Handler(Looper.getMainLooper())
        val totalMs = 1200L
        val step = totalMs / bootLines.size
        val sb = StringBuilder()
        var i = 0
        val r = object : Runnable {
            override fun run() {
                if (i >= bootLines.size) {
                    startActivity(Intent(this@SplashActivity, MainActivity::class.java))
                    finish()
                    return
                }
                sb.append(bootLines[i]).append('\n')
                log.text = sb.toString()
                i++
                h.postDelayed(this, step)
            }
        }
        h.post(r)
    }
}
