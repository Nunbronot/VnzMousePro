package com.vnzmouse.pro

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.BatteryManager
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.TypedValue
import android.view.Choreographer
import android.view.Gravity
import android.view.KeyEvent
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.Button
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.core.view.WindowCompat
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class MainActivity : Activity() {

    // ---------- state ----------
    private lateinit var prefs: PrefsHelper
    private lateinit var shizuku: ShizukuHelper
    private lateinit var monitor: InputDeviceMonitor
    private val handler = Handler(Looper.getMainLooper())
    private val dateFmt = SimpleDateFormat("HH:mm:ss", Locale.getDefault())

    // status bar
    private lateinit var tvTime: TextView
    private lateinit var tvBattery: TextView
    private lateinit var tvTemp: TextView
    private lateinit var tvShizuku: TextView

    // tabs
    private lateinit var navStart: TextView
    private lateinit var navControls: TextView
    private lateinit var navEngine: TextView
    private lateinit var tabStart: View
    private lateinit var tabControls: View
    private lateinit var tabEngine: View
    private var currentTab = 0

    // right panel
    private lateinit var tvProfile: TextView
    private lateinit var tvDpi: TextView
    private lateinit var tvFps: TextView
    private lateinit var tvTheme: TextView
    private lateinit var btnStart: Button
    private lateinit var btnShizuku: Button

    // carousel
    private lateinit var carouselRow: LinearLayout
    private var carouselIndex = 0

    // engine tab widgets
    private lateinit var testerOutput: TextView

    // fps meter
    private var frameCount = 0
    private var lastFpsTime = 0L
    private var displayFps = 0
    private var lastClockTick = 0L
    private var lastBatteryTick = 0L

    // ---------- lifecycle ----------
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        goFullscreen()
        prefs = PrefsHelper(this)
        shizuku = ShizukuHelper(this)
        monitor = InputDeviceMonitor()

        setContentView(buildRoot())
        bindTabs()
        switchTab(0)
        refreshProfileUi()
        refreshShizukuUi()
        buildCarousel()
        startOverlayService()
        startChoreographerTick()

        if (!prefs.wizardDone) handler.postDelayed({ showWizard() }, 350)
        if (prefs.ramBoost) boostRam()
    }

    override fun onResume() { super.onResume(); refreshShizukuUi() }

    override fun onKeyDown(keyCode: Int, event: KeyEvent): Boolean {
        if (keyCode == KeyEvent.KEYCODE_BACK && currentTab != 0) {
            switchTab(0); return true
        }
        if (keyCode == KeyEvent.KEYCODE_ESCAPE) { finish(); return true }
        return super.onKeyDown(keyCode, event)
    }

    // ---------- overlay service ----------
    private fun startOverlayService() {
        if (!android.provider.Settings.canDrawOverlays(this)) return
        try {
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.O) {
                startForegroundService(Intent(this, OverlayService::class.java))
            } else {
                startService(Intent(this, OverlayService::class.java))
            }
        } catch (_: Throwable) {}
    }

    private fun requestOverlayPermission() {
        try {
            startActivity(Intent(
                android.provider.Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                android.net.Uri.parse("package:$packageName")
            ))
        } catch (_: Throwable) {
            Toast.makeText(this, "Abra manualmente: Config > Apps > Overlays", Toast.LENGTH_LONG).show()
        }
    }

    private fun requestAccessibilitySetup() {
        try {
            startActivity(Intent(android.provider.Settings.ACTION_ACCESSIBILITY_SETTINGS))
        } catch (_: Throwable) {
            Toast.makeText(this, "Abra manualmente: Config > Acessibilidade", Toast.LENGTH_LONG).show()
        }
    }

    // ---------- fullscreen ----------
    private fun goFullscreen() {
        window.setFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN,
            WindowManager.LayoutParams.FLAG_FULLSCREEN
        )
        WindowCompat.setDecorFitsSystemWindows(window, false)
        window.decorView.systemUiVisibility =
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE or
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or
            View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
            View.SYSTEM_UI_FLAG_FULLSCREEN
    }

    // ---------- helpers ----------
    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()

    private fun txt(s: String, size: Float, color: Int, bold: Boolean = false): TextView =
        TextView(this).apply {
            text = s
            setTextSize(TypedValue.COMPLEX_UNIT_SP, size)
            setTextColor(color)
            if (bold) typeface = Typeface.DEFAULT_BOLD
        }

    private fun btn(label: String, bg: Int, fg: Int, onClick: () -> Unit): Button =
        Button(this).apply {
            text = label
            setTextColor(fg)
            textSize = 12f
            isAllCaps = false
            setBackgroundResource(bg)
            setOnClickListener { onClick() }
        }

    private fun panel(): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        setBackgroundResource(R.drawable.bg_msi_panel)
        setPadding(dp(12), dp(10), dp(12), dp(10))
    }

    // ---------- root ----------
    private fun buildRoot(): View {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.parseColor("#09090C"))
        }
        root.addView(buildStatusBar(), LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(34)
        ))

        val body = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
        }

        // sidebar
        val side = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.parseColor("#0F0F14"))
            setPadding(dp(10), dp(12), dp(10), dp(12))
        }
        val logo = txt("VNZ", 22f, Color.parseColor("#E60012"), true).apply {
            letterSpacing = 0.15f
        }
        val tag = txt("MOUSE PRO", 8f, Color.parseColor("#9A9AA2")).apply { letterSpacing = 0.3f }
        side.addView(logo); side.addView(tag)

        val spacer = View(this); side.addView(spacer, LinearLayout.LayoutParams(1, dp(24)))

        navStart = navItem("Start Game"); navControls = navItem("Controls"); navEngine = navItem("Engine")
        side.addView(navStart); side.addView(navControls); side.addView(navEngine)

        side.addView(View(this), LinearLayout.LayoutParams(1, 0, 1f))

        val version = txt("v2.0.0", 9f, Color.parseColor("#9A9AA2"))
        side.addView(version)

        body.addView(side, LinearLayout.LayoutParams(dp(150), ViewGroup.LayoutParams.MATCH_PARENT))

        // content
        val content = FrameLayout(this).apply {
            setPadding(dp(12), dp(12), dp(12), dp(12))
        }
        tabStart = buildStartTab()
        tabControls = buildControlsTab()
        tabEngine = buildEngineTab()
        content.addView(tabStart); content.addView(tabControls); content.addView(tabEngine)
        body.addView(content, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.MATCH_PARENT, 1f))

        // right panel
        val right = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.parseColor("#0F0F14"))
            setPadding(dp(12), dp(12), dp(12), dp(12))
        }
        right.addView(buildRightPanel())
        body.addView(right, LinearLayout.LayoutParams(dp(260), ViewGroup.LayoutParams.MATCH_PARENT))

        root.addView(body, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f
        ))
        return root
    }

    private fun navItem(label: String): TextView = TextView(this).apply {
        text = label
        setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f)
        setTextColor(Color.parseColor("#9A9AA2"))
        setPadding(dp(8), dp(10), dp(8), dp(10))
    }

    private fun bindTabs() {
        navStart.setOnClickListener { switchTab(0) }
        navControls.setOnClickListener { switchTab(1) }
        navEngine.setOnClickListener { switchTab(2) }
    }

    private fun switchTab(idx: Int) {
        currentTab = idx
        tabStart.visibility = if (idx == 0) View.VISIBLE else View.GONE
        tabControls.visibility = if (idx == 1) View.VISIBLE else View.GONE
        tabEngine.visibility = if (idx == 2) View.VISIBLE else View.GONE
        listOf(navStart to 0, navControls to 1, navEngine to 2).forEach { (tv, i) ->
            tv.setTextColor(if (i == idx) Color.parseColor("#E60012") else Color.parseColor("#9A9AA2"))
            tv.setTypeface(null, if (i == idx) Typeface.BOLD else Typeface.NORMAL)
        }
    }

    // ---------- status bar ----------
    private fun buildStatusBar(): View {
        val bar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            setBackgroundColor(Color.parseColor("#141419"))
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(14), 0, dp(14), 0)
        }
        tvShizuku = txt("Shizuku: ...", 10f, Color.parseColor("#9A9AA2"))
        bar.addView(tvShizuku, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))

        tvTime = txt("--:--:--", 10f, Color.parseColor("#F5F5F7")).apply {
            typeface = Typeface.MONOSPACE
        }
        tvBattery = txt("BAT --%", 10f, Color.parseColor("#22C55E")).apply {
            setPadding(dp(14), 0, 0, 0)
        }
        tvTemp = txt("--\u00B0C", 10f, Color.parseColor("#EAB308")).apply {
            setPadding(dp(14), 0, 0, 0)
        }
        bar.addView(tvTime)
        bar.addView(tvBattery)
        bar.addView(tvTemp)
        return bar
    }

    // ---------- START TAB ----------
    private fun buildStartTab(): View {
        val scroll = ScrollView(this).apply { fillViewport = true }
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, 0, 0, dp(12))
        }
        box.addView(txt("BIBLIOTECA DE JOGOS", 14f, Color.parseColor("#F5F5F7"), true))
        box.addView(txt("Carrossel multi-instância  \u00B7  toque para iniciar", 10f, Color.parseColor("#9A9AA2")))

        val carWrap = HorizontalScrollView(this).apply {
            isHorizontalScrollBarEnabled = false
            setPadding(0, dp(12), 0, dp(12))
        }
        carouselRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
        }
        carWrap.addView(carouselRow)
        box.addView(carWrap, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(190)
        ))

        val addRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val addBtn = btn("+ Add Game", R.drawable.bg_msi_button_outline,
            Color.parseColor("#F5F5F7")) { pickGame() }
        addRow.addView(addBtn, LinearLayout.LayoutParams(dp(150), dp(44)))
        addRow.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
        box.addView(addRow)

        scroll.addView(box)
        return scroll
    }

    private fun buildCarousel() {
        carouselRow.removeAllViews()
        val games = prefs.fetchGameList()
        if (games.isEmpty()) {
            // demo card
            carouselRow.addView(cardMock("Free Fire MAX", "com.dts.freefiremax"))
            carouselRow.addView(cardMock("PUBG Mobile", "com.tencent.ig"))
            carouselRow.addView(cardMock("COD Mobile", "com.activision.callofduty.shooter"))
            carouselRow.addView(cardMock("Blood Strike", "com.netease.bloodstrike"))
        } else {
            games.forEach { carouselRow.addView(cardMock(it, it)) }
        }
        updateStartButtonState()
    }

    private fun cardMock(title: String, pkg: String): View {
        val card = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundResource(R.drawable.bg_msi_card)
            setPadding(dp(12), dp(12), dp(12), dp(12))
            setOnClickListener {
                prefs.lastGamePkg = pkg
                updateStartButtonState()
                Toast.makeText(this@MainActivity, "Selecionado: $title", Toast.LENGTH_SHORT).show()
            }
        }
        val cover = ImageView(this).apply {
            setBackgroundColor(Color.parseColor("#1B1B22"))
        }
        card.addView(cover, LinearLayout.LayoutParams(dp(180), dp(100)))
        card.addView(txt(title, 12f, Color.parseColor("#F5F5F7"), true).apply {
            setPadding(0, dp(8), 0, 0)
        })
        card.addView(txt(pkg, 9f, Color.parseColor("#9A9AA2")))
        val lp = LinearLayout.LayoutParams(dp(196), dp(170))
        lp.marginEnd = dp(12)
        card.layoutParams = lp
        return card
    }

    private fun pickGame() {
        val dlg = AlertDialog.Builder(this)
        dlg.setTitle("Adicionar jogo por pacote")
        val edit = android.widget.EditText(this).apply {
            hint = "com.exemplo.jogo"
            setTextColor(Color.WHITE)
            setHintTextColor(Color.parseColor("#9A9AA2"))
        }
        dlg.setView(edit)
        dlg.setPositiveButton("Adicionar") { _, _ ->
            val pkg = edit.text.toString().trim()
            if (pkg.isNotBlank()) {
                prefs.addGame(pkg)
                buildCarousel()
                Toast.makeText(this, "Adicionado: $pkg", Toast.LENGTH_SHORT).show()
            }
        }
        dlg.setNegativeButton("Cancelar", null)
        dlg.show()
    }

    private fun updateStartButtonState() {
        if (::btnStart.isInitialized) {
            val has = prefs.lastGamePkg.isNotBlank()
            btnStart.isEnabled = has
            btnStart.alpha = if (has) 1f else 0.5f
        }
    }

    // ---------- CONTROLS TAB ----------
    private fun buildControlsTab(): View {
        val scroll = ScrollView(this).apply { fillViewport = true }
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, 0, 0, dp(24))
        }
        box.addView(txt("CONTROLS & MACROS", 14f, Color.parseColor("#F5F5F7"), true))
        box.addView(txt("Editor pro (Ctrl+Shift+A) \u00B7 Master Key (padr\u00E3o 0) para HUD",
            10f, Color.parseColor("#9A9AA2")))

        // ---- TOOLS ----
        box.addView(sectionTitle("TOOLS \u00B7 Editor Pro"))
        val toolsGrid = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val toolTypes = listOf(
            ToolType.TAP to "Tap \u00B7 humanizado",
            ToolType.TURBO to "Turbo \u00B7 CPS",
            ToolType.DPAD to "D-Pad WASD \u00B7 8-dir",
            ToolType.AIM_PAN to "Mirar/Pan 360\u00B0",
            ToolType.FIRE_L to "Fire L",
            ToolType.FIRE_R to "Fire R",
            ToolType.FREE_LOOK to "Free Look",
            ToolType.SWIPE to "Swipe A\u2192B",
            ToolType.QUICK_SCOPE to "Quick-Scope AWM",
            ToolType.GELO_360 to "Gelo 360\u00B0",
            ToolType.TROCA_Q to "Troca Q",
            ToolType.GRID_LOOTER to "Grid Looter",
            ToolType.GIRO_180 to "Giro 180\u00B0",
            ToolType.ZOOM_PINCA to "Zoom Pin\u00E7a",
            ToolType.DOUBLE_TAP to "Double Tap",
            ToolType.TOGGLE_HOLD to "Toggle Hold",
            ToolType.SCRIPT_MACRO to "Script/Macro"
        )
        // duas colunas via LinearLayout (sem GridLayout.LayoutParams)
        val rows = (toolTypes.size + 1) / 2
        for (r in 0 until rows) {
            val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            for (c in 0..1) {
                val idx = r * 2 + c
                if (idx >= toolTypes.size) { row.addView(View(this),
                    LinearLayout.LayoutParams(0, 1, 1f)); continue }
                val (tt, desc) = toolTypes[idx]
                val cell = LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    setBackgroundResource(R.drawable.bg_msi_panel)
                    setPadding(dp(10), dp(8), dp(10), dp(8))
                }
                cell.addView(txt(tt.label, 11f, Color.parseColor("#F5F5F7"), true))
                cell.addView(txt(desc, 9f, Color.parseColor("#9A9AA2")))
                cell.setOnClickListener {
                    OverlayService.running.let {
                        try {
                            val svcIntent = Intent(this, OverlayService::class.java)
                            svcIntent.action = OverlayService.ACTION_TOGGLE_HUD
                            startService(svcIntent)
                        } catch (_: Throwable) {}
                    }
                    addToolViaService(tt)
                }
                val lp = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f)
                lp.marginEnd = dp(6); lp.bottomMargin = dp(6)
                row.addView(cell, lp)
            }
            toolsGrid.addView(row)
        }
        box.addView(toolsGrid)
        val openEditorBtn = btn("Abrir Editor Pro", R.drawable.bg_msi_button_red, Color.WHITE) {
            openEditorDirect()
        }
        box.addView(openEditorBtn, LinearLayout.LayoutParams(dp(220), dp(46)))

        // ---- AIM ASSIST ----
        box.addView(sectionTitle("AIM ASSIST \u00B7 Bal\u00EDstica"))
        box.addView(sliderRow("Sens X", prefs.aimSensitivityX, 0.05f, 5f, 0.05f) {
            prefs.aimSensitivityX = it
        })
        box.addView(sliderRow("Sens Y", prefs.aimSensitivityY, 0.05f, 5f, 0.05f) {
            prefs.aimSensitivityY = it
        })
        box.addView(sliderRow("Y-Boost (curva J)", prefs.aimYBoost, 0.5f, 3f, 0.05f) {
            prefs.aimYBoost = it
        })
        box.addView(toggleRow("Curva J ativa", prefs.aimJCurve) { prefs.aimJCurve = it })
        box.addView(toggleRow("Raw Input 1:1 (desliga = Curva Windows)", prefs.aimRawInput) {
            prefs.aimRawInput = it
        })
        box.addView(sliderRow("Zona Morta", prefs.aimDeadZone, 0f, 20f, 0.5f) {
            prefs.aimDeadZone = it
        })
        box.addView(sliderRow("Flick Cap", prefs.aimFlickCap, 0f, 200f, 5f) {
            prefs.aimFlickCap = it
        })
        box.addView(sliderRow("ADS/Scope Mul", prefs.aimAdsMul, 0.1f, 1.5f, 0.05f) {
            prefs.aimAdsMul = it
        })
        box.addView(sliderRow("eDPI", prefs.aimEdpi.toFloat(), 400f, 3200f, 50f) {
            prefs.aimEdpi = it.toInt()
        })
        box.addView(txt("Atalhos r\u00E1pidos de sensibilidade: F2 Rush  \u00B7  F3 AR  \u00B7  F4 AWM",
            9f, Color.parseColor("#9A9AA2")).apply { setPadding(0, dp(6), 0, 0) })
        val presetsRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        listOf("Rush (F2)" to 0.8f, "AR (F3)" to 1.0f, "AWM (F4)" to 0.6f).forEach { (lbl, mul) ->
            val b = btn(lbl, R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
                prefs.aimSensitivityX = mul
                prefs.aimSensitivityY = mul
                Toast.makeText(this, "Preset $lbl aplicado", Toast.LENGTH_SHORT).show()
            }
            val lp = LinearLayout.LayoutParams(0, dp(40), 1f); lp.marginEnd = dp(6)
            presetsRow.addView(b, lp)
        }
        box.addView(presetsRow)
        val calBtn = btn("Calibrar 360\u00B0 (1 clique)", R.drawable.bg_msi_button_outline,
            Color.parseColor("#F5F5F7")) {
            EngineState.aimEngine.calibrate360(640f)
            prefs.aimSensitivityX = EngineState.aimEngine.sensitivityX
            Toast.makeText(this, "Calibrado: ${String.format("%.2f", prefs.aimSensitivityX)}",
                Toast.LENGTH_SHORT).show()
        }
        box.addView(calBtn, LinearLayout.LayoutParams(dp(240), dp(42)))
        box.addView(txt("Tweaks: ${prefs.aimTweaks}   \u00B7   eDPI: ${prefs.aimEdpi}",
            10f, Color.parseColor("#E60012")).apply { setPadding(0, dp(8), 0, 0) })

        // ---- WASD PRO ----
        box.addView(sectionTitle("WASD PRO \u00B7 Movimenta\u00E7\u00E3o"))
        box.addView(sliderRow("Ramp-Up (ms)", prefs.wasdRampUpMs.toFloat(), 0f, 60f, 1f) {
            prefs.wasdRampUpMs = it.toLong()
        })
        box.addView(sliderRow("Desacel. (ms)", prefs.wasdDecelMs.toFloat(), 0f, 60f, 1f) {
            prefs.wasdDecelMs = it.toLong()
        })
        box.addView(sliderRow("Sprint Mul (Shift)", prefs.wasdSprintMul, 1f, 3f, 0.05f) {
            prefs.wasdSprintMul = it
        })
        box.addView(sliderRow("Slow Walk Mul", prefs.wasdSlowWalkMul, 0.1f, 1f, 0.05f) {
            prefs.wasdSlowWalkMul = it
        })
        box.addView(toggleRow("Shift Sprint", prefs.wasdShiftSprint) { prefs.wasdShiftSprint = it })
        box.addView(toggleRow("SOCD = 'Last Key' (desliga = prioridade Up)", prefs.wasdSocdPriority == "last") {
            prefs.wasdSocdPriority = if (it) "last" else "up"
        })

        // ---- MACRO RECORDER ----
        box.addView(sectionTitle("MACRO RECORDER"))
        val recRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val btnRec = btn("\u25CF REC", R.drawable.bg_msi_button_red, Color.WHITE) {
            if (EngineState.macroRecorder.recording) {
                val m = EngineState.macroRecorder.stopRecording()
                if (m != null) {
                    Toast.makeText(this, "Macro salva: ${m.actions.size} a\u00E7\u00F5es",
                        Toast.LENGTH_SHORT).show()
                }
            } else {
                EngineState.macroRecorder.startRecording()
                Toast.makeText(this, "Gravando...", Toast.LENGTH_SHORT).show()
            }
        }
        recRow.addView(btnRec, LinearLayout.LayoutParams(0, dp(44), 1f))
        val btnStop = btn("STOP", R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
            EngineState.macroRecorder.stop()
        }
        val lpStop = LinearLayout.LayoutParams(0, dp(44), 1f); lpStop.marginStart = dp(6)
        recRow.addView(btnStop, lpStop)
        val btnPlay = btn("\u25B6 PLAY", R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
            val m = EngineState.macroRecorder.lastMacro ?: return@btn
            val inj = EngineState.injector ?: return@btn
            EngineState.macroRecorder.play(m, inj) { }
        }
        val lpPlay = LinearLayout.LayoutParams(0, dp(44), 1f); lpPlay.marginStart = dp(6)
        recRow.addView(btnPlay, lpPlay)
        box.addView(recRow)
        box.addView(sliderRow("Loop N (0=infinito)", prefs.macroLoopCount.toFloat(), 0f, 20f, 1f) {
            prefs.macroLoopCount = if (it <= 0f) -1 else it.toInt()
        })
        box.addView(sliderRow("Velocidade (0.5x - 2x)", prefs.macroSpeedMul, 0.5f, 2f, 0.05f) {
            prefs.macroSpeedMul = it
        })
        box.addView(sliderRow("Vari\u00E2ncia \u00B1ms", prefs.macroVarianceMs.toFloat(), 0f, 200f, 1f) {
            prefs.macroVarianceMs = it.toLong()
        })
        val ioTools = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val btnExp = btn("Exportar B64", R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
            val m = EngineState.macroRecorder.lastMacro ?: return@btn
            val b64 = EngineState.macroRecorder.exportBase64(m)
            try {
                val cm = getSystemService(CLIPBOARD_SERVICE) as android.content.ClipboardManager
                cm.setPrimaryClip(android.content.ClipData.newPlainText("macro_b64", b64))
                Toast.makeText(this, "B64 copiado para clipboard", Toast.LENGTH_SHORT).show()
            } catch (_: Throwable) {}
        }
        ioTools.addView(btnExp, LinearLayout.LayoutParams(0, dp(42), 1f))
        val btnImp = btn("Importar B64", R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
            try {
                val cm = getSystemService(CLIPBOARD_SERVICE) as android.content.ClipboardManager
                val text = cm.primaryClip?.getItemAt(0)?.text?.toString() ?: return@btn
                val m = EngineState.macroRecorder.importBase64(text)
                if (m != null) {
                    EngineState.macroRecorder.lastMacro = m
                    Toast.makeText(this, "Importado: ${m.actions.size} a\u00E7\u00F5es",
                        Toast.LENGTH_SHORT).show()
                } else Toast.makeText(this, "B64 inv\u00E1lido", Toast.LENGTH_SHORT).show()
            } catch (_: Throwable) {}
        }
        val lpImp = LinearLayout.LayoutParams(0, dp(42), 1f); lpImp.marginStart = dp(6)
        ioTools.addView(btnImp, lpImp)
        box.addView(ioTools)

        // ---- EDITOR SETTINGS ----
        box.addView(sectionTitle("EDITOR SETTINGS"))
        box.addView(toggleRow("Snap-to-grid", prefs.snapToGrid) { prefs.snapToGrid = it })
        box.addView(sliderRow("Tamanho do grid (px)", prefs.snapGridSize.toFloat(), 4f, 60f, 1f) {
            prefs.snapGridSize = it.toInt()
        })
        box.addView(toggleRow("Lock Layout", prefs.lockLayout) { prefs.lockLayout = it })
        box.addView(sliderRow("Raio de humaniza\u00E7\u00E3o (px)", prefs.humanizationRadius.toFloat(), 10f, 200f, 1f) {
            prefs.humanizationRadius = it.toInt()
        })

        scroll.addView(box)
        return scroll
    }

    private fun addToolViaService(t: ToolType) {
        try {
            val svc = Intent(this, OverlayService::class.java)
            svc.action = OverlayService.ACTION_TOGGLE_HUD
            val overlay = EngineState.editorOverlay
            if (overlay != null) overlay.addTool(t)
            else {
                openEditorDirect()
                handler.postDelayed({ EngineState.editorOverlay?.addTool(t) }, 400)
            }
        } catch (_: Throwable) {}
    }

    private fun openEditorDirect() {
        try {
            if (!OverlayService.running) {
                startOverlayService()
                handler.postDelayed({
                    val wm = getSystemService(WINDOW_SERVICE) as android.view.WindowManager
                    EngineState.editorOverlay?.attach(wm)
                    EngineState.editorMode = true
                }, 600)
            } else {
                val wm = getSystemService(WINDOW_SERVICE) as android.view.WindowManager
                EngineState.editorOverlay?.attach(wm)
                EngineState.editorMode = true
            }
        } catch (t: Throwable) {
            Toast.makeText(this, "Erro: ${t.message}", Toast.LENGTH_SHORT).show()
        }
    }

    private fun sliderRow(
        label: String, current: Float, min: Float, max: Float, step: Float,
        onChange: (Float) -> Unit
    ): View {
        val wrap = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundResource(R.drawable.bg_msi_panel)
            setPadding(dp(12), dp(8), dp(12), dp(8))
        }
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        header.addView(txt(label, 11f, Color.parseColor("#F5F5F7")),
            LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        val tv = txt(fmt(current), 11f, Color.parseColor("#E60012"), true)
        header.addView(tv)
        wrap.addView(header)
        val sb = android.widget.SeekBar(this).apply {
            this.max = ((max - min) / step).toInt().coerceAtLeast(1)
            progress = ((current - min) / step).toInt().coerceIn(0, this.max)
            setOnSeekBarChangeListener(object : android.widget.SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(s: android.widget.SeekBar?, p: Int, fromUser: Boolean) {
                    val v = min + p * step
                    tv.text = fmt(v)
                    if (fromUser) onChange(v)
                }
                override fun onStartTrackingTouch(s: android.widget.SeekBar?) { }
                override fun onStopTrackingTouch(s: android.widget.SeekBar?) { }
            })
        }
        wrap.addView(sb)
        val lp = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        lp.bottomMargin = dp(6)
        wrap.layoutParams = lp
        return wrap
    }

    private fun fmt(v: Float): String =
        if (v == v.toInt().toFloat()) v.toInt().toString()
        else String.format(Locale.getDefault(), "%.2f", v)

    private fun buildEngineTab(): View {
        val scroll = ScrollView(this).apply { fillViewport = true }
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, 0, 0, dp(12))
        }
        box.addView(txt("ENGINE SETTINGS", 14f, Color.parseColor("#F5F5F7"), true))

        // multi-instance
        box.addView(sectionTitle("Multi-Inst\u00E2ncia / Perfil de Dispositivo"))
        val profileRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (p in listOf("ROG Phone 8", "S24 Ultra", "OnePlus 12")) {
            val b = btn(p, R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
                prefs.deviceProfile = p
                refreshProfileUi()
            }
            val lp = LinearLayout.LayoutParams(0, dp(40), 1f)
            lp.marginEnd = dp(6)
            profileRow.addView(b, lp)
        }
        box.addView(profileRow)

        // DPI
        box.addView(sectionTitle("DPI Virtual"))
        val dpiRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (d in listOf(160, 240, 320)) {
            val b = btn("$d", R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
                prefs.virtualDpi = d; refreshProfileUi()
            }
            val lp = LinearLayout.LayoutParams(0, dp(40), 1f); lp.marginEnd = dp(6)
            dpiRow.addView(b, lp)
        }
        box.addView(dpiRow)

        // FPS
        box.addView(sectionTitle("Target FPS (Choreographer V-Sync)"))
        val fpsRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (f in listOf(60, 90, 120, 240)) {
            val b = btn("$f", R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
                prefs.targetFps = f; refreshProfileUi()
            }
            val lp = LinearLayout.LayoutParams(0, dp(40), 1f); lp.marginEnd = dp(6)
            fpsRow.addView(b, lp)
        }
        box.addView(fpsRow)

        // Theme
        box.addView(sectionTitle("Tema MSI"))
        val thRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (t in listOf("MSI Dragon Red", "Stealth Matte Black", "Cyber Crimson")) {
            val b = btn(t, R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
                prefs.themeId = t; refreshProfileUi()
            }
            val lp = LinearLayout.LayoutParams(0, dp(40), 1f); lp.marginEnd = dp(6)
            thRow.addView(b, lp)
        }
        box.addView(thRow)

        // Input Tester
        box.addView(sectionTitle("Input Tester \u00B7 Perif\u00E9ricos Reais"))
        val testerBox = panel()
        testerOutput = txt("Aguardando scan...", 10f, Color.parseColor("#22C55E")).apply {
            typeface = Typeface.MONOSPACE
        }
        testerBox.addView(testerOutput)
        val scanBtn = btn("Re-scan", R.drawable.bg_msi_button_red, Color.WHITE) { runInputScan() }
        testerBox.addView(scanBtn, LinearLayout.LayoutParams(dp(120), dp(36)))
        box.addView(testerBox)

        // Preferences toggles
        box.addView(sectionTitle("Prefer\u00EAncias"))
        box.addView(toggleRow("Auto-launch OTG", prefs.autoLaunchOtp) { prefs.autoLaunchOtp = it })
        box.addView(toggleRow("RAM Boost ao iniciar", prefs.ramBoost) { prefs.ramBoost = it })

        // Wizard reset
        val wiz = btn("Refazer Wizard", R.drawable.bg_msi_button_outline, Color.parseColor("#F5F5F7")) {
            prefs.wizardDone = false; showWizard()
        }
        box.addView(wiz, LinearLayout.LayoutParams(dp(200), dp(40)))

        scroll.addView(box)
        handler.postDelayed({ runInputScan() }, 250)
        return scroll
    }

    private fun sectionTitle(s: String): TextView = txt(s, 11f, Color.parseColor("#E60012"), true).apply {
        setPadding(0, dp(14), 0, dp(6))
    }

    private fun toggleRow(label: String, initial: Boolean, onChange: (Boolean) -> Unit): View {
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setBackgroundResource(R.drawable.bg_msi_panel)
            setPadding(dp(12), dp(10), dp(12), dp(10))
        }
        row.addView(txt(label, 12f, Color.parseColor("#F5F5F7")),
            LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        val sw = android.widget.Switch(this).apply {
            isChecked = initial
            setOnCheckedChangeListener { _, v -> onChange(v) }
        }
        row.addView(sw)
        val lp = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        lp.bottomMargin = dp(6)
        row.layoutParams = lp
        return row
    }

    // ---------- RIGHT PANEL ----------
    private fun buildRightPanel(): View {
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
        }
        box.addView(txt("INSTANCE", 10f, Color.parseColor("#E60012"), true))
        tvProfile = txt("--", 11f, Color.parseColor("#F5F5F7"), true)
        box.addView(tvProfile)
        tvDpi = txt("--", 10f, Color.parseColor("#9A9AA2"))
        box.addView(tvDpi)
        tvFps = txt("--", 10f, Color.parseColor("#9A9AA2"))
        box.addView(tvFps)
        tvTheme = txt("--", 10f, Color.parseColor("#9A9AA2"))
        box.addView(tvTheme)

        box.addView(View(this), LinearLayout.LayoutParams(1, dp(20)))

        btnStart = btn("START GAME", R.drawable.bg_msi_button_red, Color.WHITE) { launchGame() }
        box.addView(btnStart, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(52)
        ))

        box.addView(View(this), LinearLayout.LayoutParams(1, dp(10)))
        btnShizuku = btn("Activate Shizuku", R.drawable.bg_msi_button_outline,
            Color.parseColor("#F5F5F7")) { requestShizuku() }
        box.addView(btnShizuku, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(44)
        ))

        box.addView(View(this), LinearLayout.LayoutParams(1, dp(20)))
        box.addView(txt("HUD aberto apenas pela tecla mestra (padr\u00E3o KEYCODE_0).",
            9f, Color.parseColor("#9A9AA2")))
        return box
    }

    // ---------- refresh ----------
    private fun refreshProfileUi() {
        if (!::tvProfile.isInitialized) return
        tvProfile.text = prefs.deviceProfile
        tvDpi.text = "DPI: ${prefs.virtualDpi}"
        tvFps.text = "FPS: ${prefs.targetFps}"
        tvTheme.text = "Tema: ${prefs.themeId}"
    }

    private fun refreshShizukuUi() {
        if (!::tvShizuku.isInitialized) return
        tvShizuku.text = shizuku.statusText()
        tvShizuku.setTextColor(
            when {
                shizuku.hasPermission() -> Color.parseColor("#22C55E")
                shizuku.isAvailable() -> Color.parseColor("#EAB308")
                else -> Color.parseColor("#E60012")
            }
        )
        if (::btnShizuku.isInitialized) {
            btnShizuku.text = when {
                shizuku.hasPermission() -> "Shizuku Active \u2705"
                shizuku.isAvailable() -> "Activate Shizuku"
                else -> "Abrir Shizuku"
            }
        }
    }

    private fun requestShizuku() {
        if (!shizuku.isAvailable()) {
            try {
                val pm = packageManager
                val intent = pm.getLaunchIntentForPackage("moe.shizuku.privileged.api")
                if (intent != null) startActivity(intent)
                else Toast.makeText(this, "Shizuku n\u00E3o instalado.", Toast.LENGTH_SHORT).show()
            } catch (_: Throwable) {
                Toast.makeText(this, "Falha ao abrir Shizuku.", Toast.LENGTH_SHORT).show()
            }
            return
        }
        shizuku.requestPermission { granted ->
            runOnUiThread {
                refreshShizukuUi()
                Toast.makeText(
                    this,
                    if (granted) "Shizuku autorizado \u2705" else "Permiss\u00E3o negada",
                    Toast.LENGTH_SHORT
                ).show()
            }
        }
    }

    private fun launchGame() {
        val pkg = prefs.lastGamePkg
        if (pkg.isBlank()) {
            Toast.makeText(this, "Selecione um jogo primeiro.", Toast.LENGTH_SHORT).show()
            return
        }
        try {
            val intent = packageManager.getLaunchIntentForPackage(pkg)
            if (intent != null) startActivity(intent)
            else Toast.makeText(this, "App n\u00E3o instalado: $pkg", Toast.LENGTH_SHORT).show()
        } catch (t: Throwable) {
            Toast.makeText(this, "Erro: ${t.message}", Toast.LENGTH_SHORT).show()
        }
    }

    // ---------- input scan ----------
    private fun runInputScan() {
        if (!::testerOutput.isInitialized) return
        val summary = monitor.summary()
        testerOutput.text = summary
    }

    // ---------- choreographer tick ----------
    private fun startChoreographerTick() {
        lastFpsTime = System.nanoTime()
        val cb = object : Choreographer.FrameCallback {
            override fun doFrame(frameTimeNanos: Long) {
                frameCount++
                val now = System.nanoTime()
                val dt = now - lastFpsTime
                if (dt >= 1_000_000_000L) {
                    displayFps = (frameCount * 1_000_000_000L / dt).toInt()
                    frameCount = 0
                    lastFpsTime = now
                }
                val tNow = System.currentTimeMillis()
                if (tNow - lastClockTick > 500) {
                    lastClockTick = tNow
                    if (::tvTime.isInitialized) tvTime.text = dateFmt.format(Date())
                    if (::tvFps.isInitialized) {
                        tvFps.text = "FPS: ${prefs.targetFps} (real $displayFps)"
                    }
                }
                if (tNow - lastBatteryTick > 2500) {
                    lastBatteryTick = tNow
                    refreshBattery()
                }
                Choreographer.getInstance().postFrameCallback(this)
            }
        }
        Choreographer.getInstance().postFrameCallback(cb)
    }

    private fun refreshBattery() {
        try {
            val bm = getSystemService(BATTERY_SERVICE) as BatteryManager
            val level = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY)
            if (::tvBattery.isInitialized) tvBattery.text = "BAT $level%"
        } catch (_: Throwable) {}
    }

    // ---------- wizard ----------
    private fun showWizard() {
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(16), dp(20), dp(16))
        }
        box.addView(txt("Bem-vindo ao VnzMousePro", 16f, Color.parseColor("#E60012"), true))
        box.addView(txt(
            "1) Autorize overlay (SYSTEM_ALERT_WINDOW).\n" +
            "2) Instale/ative Shizuku para inje\u00E7\u00E3o rootless.\n" +
            "3) Conecte teclado+mouse via OTG ou BT.\n" +
            "4) Toque no n\u00FAmero 0 (padr\u00E3o) para abrir o HUD durante o jogo.",
            11f, Color.parseColor("#F5F5F7")
        ).apply { setPadding(0, dp(10), 0, dp(10)) })
        box.addView(txt(
            "Este launcher \u00E9 apenas o in\u00EDcio. Nada de overlay \u00E9 exibido antes de um jogo.",
            9f, Color.parseColor("#9A9AA2")
        ))
        AlertDialog.Builder(this)
            .setView(box)
            .setPositiveButton("Entendi") { _, _ ->
                prefs.wizardDone = true
            }
            .setCancelable(false)
            .show()
    }

    // ---------- ram boost ----------
    private fun boostRam() {
        try {
            System.gc()
            Runtime.getRuntime().gc()
        } catch (_: Throwable) {}
    }
}
