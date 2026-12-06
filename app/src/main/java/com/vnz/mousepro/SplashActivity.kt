package com.vnz.mousepro

import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Window
import android.view.WindowManager
import android.view.animation.AlphaAnimation
import android.widget.ImageView
import android.widget.ProgressBar
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

class SplashActivity : AppCompatActivity() {

    private val handler = Handler(Looper.getMainLooper())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        requestWindowFeature(Window.FEATURE_NO_TITLE)
        window.setFlags(WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        setContentView(R.layout.activity_splash)

        PrefsHelper.init(this)

        val logo = findViewById<ImageView>(R.id.imgLogo)
        val progress = findViewById<ProgressBar>(R.id.progress)
        val txtStatus = findViewById<TextView>(R.id.txtStatus)

        val anim = AlphaAnimation(0f, 1f).apply { duration = 400; fillAfter = true }
        logo.startAnimation(anim)

        val steps = listOf(
            Triple(0, 35, R.string.vnz_splash_status1),
            Triple(35, 72, R.string.vnz_splash_status2),
            Triple(72, 100, R.string.vnz_splash_status3),
            Triple(100, 100, R.string.vnz_splash_status4)
        )
        val stepMs = 300L

        for ((idx, s) in steps.withIndex()) {
            val delay = stepMs * idx
            handler.postDelayed({
                progress.progress = s.second
                txtStatus.setText(s.third)
            }, delay)
        }

        handler.postDelayed({
            startActivity(Intent(this, MainActivity::class.java))
            finish()
        }, 1250L)
    }

    override fun onDestroy() {
        handler.removeCallbacksAndMessages(null)
        super.onDestroy()
    }
}
