package com.vnz.mousepro

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.LinearLayoutManager
import com.vnz.mousepro.databinding.ActivityMainBinding

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var adapter: GameAdapter
    private var overlayRunning = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setupGameList()
        setupOverlayButtons()
        updateStatus()
        requestNotificationPermission()
    }

    override fun onResume() {
        super.onResume()
        updateStatus()
        binding.btnToggleOverlay.text = if (overlayRunning)
            getString(R.string.btn_stop_overlay)
        else getString(R.string.btn_start_overlay)
    }

    // ─── Status (Overlay + Shizuku) ────────────────────────────
    private fun updateStatus() {
        val overlayOk = Settings.canDrawOverlays(this)
        val shizukuInstalled = try {
            packageManager.getPackageInfo("moe.shizuku.privileged.api", 0)
            true
        } catch (_: Exception) { false }

        val sb = StringBuilder()
        sb.append("Overlay: ").append(if (overlayOk) "✔ ATIVO" else "✘ FALTA PERMISSÃO")
        sb.append("   •   Shizuku: ").append(if (shizukuInstalled) "✔ INSTALADO" else "— NÃO INSTALADO")
        binding.tvStatus.text = sb.toString()
    }

    // ─── Botões do Hub ─────────────────────────────────────────
    private fun setupOverlayButtons() {
        binding.btnOverlayPermission.setOnClickListener {
            if (!Settings.canDrawOverlays(this)) {
                startActivity(Intent(
                    Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                    Uri.parse("package:$packageName")
                ))
            } else {
                Toast.makeText(this, "Permissão de sobreposição já concedida ✔",
                    Toast.LENGTH_SHORT).show()
            }
        }

        binding.btnToggleOverlay.setOnClickListener {
            if (!Settings.canDrawOverlays(this)) {
                Toast.makeText(this, "Conceda a permissão de sobreposição primeiro.",
                    Toast.LENGTH_LONG).show()
                return@setOnClickListener
            }
            val svc = Intent(this, OverlayService::class.java)
            if (!overlayRunning) {
                ContextCompat.startForegroundService(this, svc)
                overlayRunning = true
                binding.btnToggleOverlay.text = getString(R.string.btn_stop_overlay)
                Toast.makeText(this, "Overlay MSI ativado ✔", Toast.LENGTH_SHORT).show()
            } else {
                stopService(svc)
                overlayRunning = false
                binding.btnToggleOverlay.text = getString(R.string.btn_start_overlay)
                Toast.makeText(this, "Overlay MSI encerrado.", Toast.LENGTH_SHORT).show()
            }
        }
    }

    // ─── Lista de jogos instalados ────────────────────────────
    private fun setupGameList() {
        adapter = GameAdapter { launchGame(it) }
        binding.rvGames.layoutManager = LinearLayoutManager(this)
        binding.rvGames.adapter = adapter
        loadInstalledGames()
    }

    private fun loadInstalledGames() {
        val pm = packageManager
        val intent = Intent(Intent.ACTION_MAIN)
            .addCategory(Intent.CATEGORY_LAUNCHER)
        val apps = pm.queryIntentActivities(intent, 0)
        val myPkg = packageName

        val list = apps.mapNotNull { ri ->
            if (ri.activityInfo.packageName == myPkg) return@mapNotNull null
            GameInfo(
                name        = ri.loadLabel(pm).toString(),
                packageName = ri.activityInfo.packageName,
                icon        = ri.loadIcon(pm)
            )
        }.sortedBy { it.name.lowercase() }

        adapter.submitList(list)
    }

    private fun launchGame(game: GameInfo) {
        try {
            val i = packageManager.getLaunchIntentForPackage(game.packageName)
            if (i != null) startActivity(i)
            else Toast.makeText(this, "Não foi possível abrir ${game.name}",
                Toast.LENGTH_SHORT).show()
        } catch (e: Exception) {
            Toast.makeText(this, "Erro: ${e.message}", Toast.LENGTH_SHORT).show()
        }
    }

    // ─── POST_NOTIFICATIONS (Android 13+) ────────────────────
    private fun requestNotificationPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED) {
                requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 100)
            }
        }
    }
}
