package com.vnz.mousepro

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.graphics.PixelFormat
import android.os.Build
import android.os.IBinder
import android.view.Gravity
import android.view.LayoutInflater
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.widget.Button
import android.widget.Toast
import androidx.core.app.NotificationCompat
import kotlin.math.abs

class OverlayService : Service() {

    private lateinit var windowManager: WindowManager
    private lateinit var iconView: View
    private lateinit var iconParams: WindowManager.LayoutParams
    private var panelView: View? = null
    private var panelParams: WindowManager.LayoutParams? = null

    private val CHANNEL_ID = "vnz_overlay_channel"
    private val NOTIF_ID = 1001

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        windowManager = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        createChannel()
        startForeground(NOTIF_ID, buildNotification())
        addFloatingIcon()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int = START_STICKY

    override fun onDestroy() {
        super.onDestroy()
        try { if (::iconView.isInitialized) windowManager.removeView(iconView) } catch (_: Exception) {}
        closePanel()
    }

    // ─── Ícone flutuante ──────────────────────────────────────
    private fun addFloatingIcon() {
        iconView = LayoutInflater.from(this).inflate(R.layout.overlay_floating, null)
        val size = dp(56)
        iconParams = WindowManager.LayoutParams(
            size, size,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = dp(8); y = dp(300)
        }
        iconView.setOnTouchListener(DragTouch())
        windowManager.addView(iconView, iconParams)
    }

    // ─── Painel lateral ────────────────────────────────────────
    private fun togglePanel() { if (panelView == null) openPanel() else closePanel() }

    private fun openPanel() {
        if (panelView != null) return
        val v = LayoutInflater.from(this).inflate(R.layout.overlay_panel, null)
        panelParams = WindowManager.LayoutParams(
            dp(280),
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.END
            x = dp(8); y = dp(160)
        }

        val toast = { msg: String -> Toast.makeText(this, msg, Toast.LENGTH_SHORT).show() }
        v.findViewById<Button>(R.id.btnEditor).setOnClickListener      { toast("Editor Visual — Fase 2") }
        v.findViewById<Button>(R.id.btnSensitivity).setOnClickListener { toast("Sensibilidade X/Y — Fase 2") }
        v.findViewById<Button>(R.id.btnOpacity).setOnClickListener     { toast("Opacidade — Fase 2") }
        v.findViewById<Button>(R.id.btnAimMode).setOnClickListener     { toast("Modo Mira/Loot — Fase 2") }
        v.findViewById<Button>(R.id.btnClose).setOnClickListener       { stopSelf() }

        windowManager.addView(v, panelParams)
        panelView = v
    }

    private fun closePanel() {
        panelView?.let { try { windowManager.removeView(it) } catch (_: Exception) {} }
        panelView = null; panelParams = null
    }

    // ─── Arrastar + tap ───────────────────────────────────────
    private inner class DragTouch : View.OnTouchListener {
        private var initX = 0; private var initY = 0
        private var downX = 0f; private var downY = 0f
        private var dragging = false

        override fun onTouch(v: View, e: MotionEvent): Boolean {
            when (e.action) {
                MotionEvent.ACTION_DOWN -> {
                    initX = iconParams.x; initY = iconParams.y
                    downX = e.rawX; downY = e.rawY
                    dragging = false; return true
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = e.rawX - downX; val dy = e.rawY - downY
                    if (abs(dx) > 15 || abs(dy) > 15) dragging = true
                    iconParams.x = initX + dx.toInt()
                    iconParams.y = initY + dy.toInt()
                    try { windowManager.updateViewLayout(iconView, iconParams) } catch (_: Exception) {}
                    return true
                }
                MotionEvent.ACTION_UP -> {
                    if (!dragging) togglePanel()
                    return true
                }
            }
            return false
        }
    }

    // ─── Notificação (FGS) ────────────────────────────────────
    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val ch = NotificationChannel(
                CHANNEL_ID, "VNZ Mouse Pro Overlay",
                NotificationManager.IMPORTANCE_LOW
            ).apply { description = "Overlay do keymapper VNZ" }
            (getSystemService(NOTIFICATION_SERVICE) as NotificationManager)
                .createNotificationChannel(ch)
        }
    }

    private fun buildNotification(): Notification {
        val pi = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("VNZ Mouse Pro")
            .setContentText("Overlay ativo • toque no ícone para abrir o painel")
            .setSmallIcon(R.drawable.ic_msi_floating)
            .setContentIntent(pi)
            .setOngoing(true)
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .build()
    }

    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
}
