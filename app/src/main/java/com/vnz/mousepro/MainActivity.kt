package com.vnz.mousepro

import android.app.AlertDialog
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.text.Editable
import android.text.TextWatcher
import android.view.LayoutInflater
import android.view.View
import android.view.Window
import android.view.WindowManager
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

class MainActivity : AppCompatActivity() {

    private lateinit var inputMonitor: InputDeviceMonitor
    private lateinit var gameAdapter: GameAdapter
    private val handler = Handler(Looper.getMainLooper())

    private lateinit var txtMouse: TextView
    private lateinit var txtKeyboard: TextView
    private lateinit var badgeMouse: LinearLayout
    private lateinit var badgeKeyboard: LinearLayout
    private lateinit var badgeShizuku: TextView
    private lateinit var gameRecycler: RecyclerView
    private lateinit var txtEmpty: TextView
    private lateinit var controlsPanel: View
    private lateinit var enginePanel: View
    private lateinit var tabStart: LinearLayout
    private lateinit var tabControls: LinearLayout
    private lateinit var tabEngine: LinearLayout
    private lateinit var txtShizukuDetail: TextView

    private val shizukuTick = object : Runnable {
        override fun run() { refreshShizukuBadge(); handler.postDelayed(this, 2000) }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        requestedOrientation = android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
        window.addFlags(android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN)
        requestWindowFeature(Window.FEATURE_NO_TITLE)
        window.setFlags(WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        setContentView(R.layout.activity_main)
        PrefsHelper.init(this)

        txtMouse = findViewById(R.id.txtMouseStatus)
        txtKeyboard = findViewById(R.id.txtKeyboardStatus)
        badgeMouse = findViewById(R.id.badgeMouse)
        badgeKeyboard = findViewById(R.id.badgeKeyboard)
        badgeShizuku = findViewById(R.id.badgeShizuku)
        gameRecycler = findViewById(R.id.gameRecycler)
        txtEmpty = findViewById(R.id.txtEmpty)
        controlsPanel = findViewById(R.id.controlsPanel)
        enginePanel = findViewById(R.id.enginePanel)
        tabStart = findViewById(R.id.tabStart)
        tabControls = findViewById(R.id.tabControls)
        tabEngine = findViewById(R.id.tabEngine)
        txtShizukuDetail = findViewById(R.id.txtShizukuDetail)

        gameRecycler.layoutManager = LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false)
        gameAdapter = GameAdapter(this, mutableListOf()) { launchGame(it) }
        gameRecycler.adapter = gameAdapter

        findViewById<View>(R.id.btnAddGame).setOnClickListener { showAddGameDialog() }
        badgeShizuku.setOnClickListener { onShizukuClicked() }
        tabStart.setOnClickListener { showTab(0) }
        tabControls.setOnClickListener { showTab(1) }
        tabEngine.setOnClickListener { showTab(2) }

        bindControlsPanel()
        bindEnginePanel()

        inputMonitor = InputDeviceMonitor(this) { m, k -> onInputChanged(m, k) }
        ShizukuHelper.ensureListener()
        refreshShizukuBadge()
        handler.postDelayed(shizukuTick, 2000)
        refreshLibrary()
        showTab(0)
    }

    private fun bindControlsPanel() {
        bindSeek(R.id.skSensX, R.id.txtSensX, (PrefsHelper.sensX * 100).toInt()) {
            PrefsHelper.sensX = it / 100f; "%.2fx".format(it / 100f)
        }
        bindSeek(R.id.skSensY, R.id.txtSensY, (PrefsHelper.sensY * 100).toInt()) {
            PrefsHelper.sensY = it / 100f; "%.2fx".format(it / 100f)
        }
        bindSeek(R.id.skSmooth, R.id.txtSmooth, PrefsHelper.smoothing) {
            PrefsHelper.smoothing = it; "$it%"
        }
        bindSeek(R.id.skMicro, R.id.txtMicro, PrefsHelper.microOffset) {
            PrefsHelper.microOffset = it; "$it px"
        }
    }

    private fun bindEnginePanel() {
        bindSeek(R.id.skPolling, R.id.txtPolling, PrefsHelper.polling) {
            PrefsHelper.polling = it
            when { it < 34 -> "Low"; it < 67 -> "Medium"; else -> "High" }
        }
        bindSeek(R.id.skOpacity, R.id.txtOpacity, PrefsHelper.hudOpacity) {
            PrefsHelper.hudOpacity = it; "$it%"
        }
        findViewById<Switch>(R.id.swRawInput).apply {
            isChecked = PrefsHelper.rawInput
            setOnCheckedChangeListener { _, b -> PrefsHelper.rawInput = b }
        }
        findViewById<Switch>(R.id.swMonitor).apply {
            isChecked = PrefsHelper.monitorEnabled
            setOnCheckedChangeListener { _, b -> PrefsHelper.monitorEnabled = b }
        }
        findViewById<Switch>(R.id.swSound).apply {
            isChecked = PrefsHelper.soundFeedback
            setOnCheckedChangeListener { _, b -> PrefsHelper.soundFeedback = b }
        }
    }

    private fun bindSeek(seekId: Int, txtId: Int, initial: Int, onChange: (Int) -> String) {
        val sk = findViewById<SeekBar>(seekId)
        val tx = findViewById<TextView>(txtId)
        sk.progress = initial.coerceIn(0, sk.max)
        tx.text = onChange(sk.progress)
        sk.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(sb: SeekBar?, p: Int, f: Boolean) { tx.text = onChange(p) }
            override fun onStartTrackingTouch(sb: SeekBar?) {}
            override fun onStopTrackingTouch(sb: SeekBar?) {}
        })
    }

    private fun showTab(idx: Int) {
        gameRecycler.visibility = if (idx == 0) View.VISIBLE else View.GONE
        txtEmpty.visibility = if (idx == 0 && gameAdapter.itemCount == 0) View.VISIBLE else View.GONE
        controlsPanel.visibility = if (idx == 1) View.VISIBLE else View.GONE
        enginePanel.visibility = if (idx == 2) View.VISIBLE else View.GONE
        val tabs = listOf(tabStart, tabControls, tabEngine)
        tabs.forEachIndexed { i, tab ->
            tab.setBackgroundResource(if (i == idx) R.drawable.bg_tab_active else R.drawable.bg_tab_inactive)
            val img = tab.getChildAt(0) as android.widget.ImageView
            val tv  = tab.getChildAt(1) as TextView
            if (i == idx) {
                img.setColorFilter(getColor(R.color.msi_red_neon))
                tv.setTextColor(getColor(R.color.msi_text))
                tv.setTypeface(null, android.graphics.Typeface.BOLD)
            } else {
                img.setColorFilter(getColor(R.color.msi_text_dim))
                tv.setTextColor(getColor(R.color.msi_text_dim))
                tv.setTypeface(null, android.graphics.Typeface.NORMAL)
            }
        }
    }

    override fun onResume() {
        super.onResume(); inputMonitor.start(); refreshShizukuBadge(); refreshLibrary()
    }
    override fun onPause() { super.onPause(); inputMonitor.stop() }
    override fun onDestroy() { handler.removeCallbacks(shizukuTick); super.onDestroy() }

    private fun onInputChanged(m: Boolean, k: Boolean) {
        if (m) {
            txtMouse.text = getString(R.string.vnz_mouse_connected)
            txtMouse.setTextColor(getColor(R.color.msi_green))
            badgeMouse.setBackgroundResource(R.drawable.bg_pill_green)
        } else {
            txtMouse.text = getString(R.string.vnz_not_connected)
            txtMouse.setTextColor(getColor(R.color.msi_gray))
            badgeMouse.setBackgroundResource(R.drawable.bg_pill_gray)
        }
        if (k) {
            txtKeyboard.text = getString(R.string.vnz_keyboard_connected)
            txtKeyboard.setTextColor(getColor(R.color.msi_green))
            badgeKeyboard.setBackgroundResource(R.drawable.bg_pill_green)
        } else {
            txtKeyboard.text = getString(R.string.vnz_not_connected)
            txtKeyboard.setTextColor(getColor(R.color.msi_gray))
            badgeKeyboard.setBackgroundResource(R.drawable.bg_pill_gray)
        }
    }

    private fun refreshShizukuBadge() {
        val a = ShizukuHelper.isAvailable()
        val g = ShizukuHelper.hasPermission()
        val o = ShizukuHelper.hasOverlay(this)
        if (a && g && o) {
            badgeShizuku.text = "Active \u2705"
            badgeShizuku.setBackgroundResource(R.drawable.bg_pill_red_active)
        } else {
            badgeShizuku.text = getString(R.string.vnz_activate)
            badgeShizuku.setBackgroundResource(R.drawable.bg_pill_red)
        }
        txtShizukuDetail.text = "Shizuku service: ${if (a) "running" else "not running"}\n" +
            "Permission: ${if (g) "granted" else "denied"}\n" +
            "Overlay: ${if (o) "granted" else "denied"}"
    }

    private fun onShizukuClicked() {
        if (!ShizukuHelper.hasOverlay(this)) {
            ShizukuHelper.openOverlaySettings(this)
            Toast.makeText(this, "Conceda 'Exibir sobre outros apps'", Toast.LENGTH_LONG).show(); return
        }
        if (!ShizukuHelper.isAvailable()) {
            Toast.makeText(this, "Instale/ative Shizuku primeiro", Toast.LENGTH_LONG).show(); return
        }
        if (!ShizukuHelper.hasPermission()) {
            ShizukuHelper.requestPermission { g ->
                runOnUiThread {
                    refreshShizukuBadge()
                    Toast.makeText(this, if (g) "Shizuku ativado" else "Negado", Toast.LENGTH_SHORT).show()
                }
            }
        }
    }

    private fun refreshLibrary() {
        val items = mutableListOf<GameItem>(); val valid = mutableListOf<String>()
        for (pkg in PrefsHelper.getLibrary()) {
            try {
                val ai = packageManager.getApplicationInfo(pkg, 0)
                items.add(GameItem(pkg, packageManager.getApplicationLabel(ai).toString()))
                valid.add(pkg)
            } catch (_: Throwable) {}
        }
        if (valid.size != PrefsHelper.getLibrary().size) PrefsHelper.setLibrary(valid)
        gameAdapter.submit(items)
        txtEmpty.visibility = if (items.isEmpty() && gameRecycler.visibility == View.VISIBLE) View.VISIBLE else View.GONE
    }

    private fun launchGame(g: GameItem) {
        PrefsHelper.setLastPackage(g.packageName)
        // 1) Inicia o OverlayService
        try {
            val svc = Intent(this, OverlayService::class.java).putExtra("pkg", g.packageName)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) startForegroundService(svc) else startService(svc)
        } catch (_: Throwable) {}
        // 2) Abre o jogo
        try {
            val i = packageManager.getLaunchIntentForPackage(g.packageName)
            if (i != null) startActivity(i)
            else Toast.makeText(this, "Não foi possível abrir ${g.label}", Toast.LENGTH_SHORT).show()
        } catch (t: Throwable) {
            Toast.makeText(this, "Erro: ${t.message}", Toast.LENGTH_SHORT).show()
        }
    }

    private fun showAddGameDialog() {
        val v = LayoutInflater.from(this).inflate(R.layout.dialog_add_game, null)
        val dlg = AlertDialog.Builder(this, android.R.style.Theme_Material_Dialog_NoActionBar)
            .setView(v).create()
        dlg.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dlg.show()
        dlg.window?.setLayout(
            (resources.displayMetrics.widthPixels * 0.55f).toInt(),
            (resources.displayMetrics.heightPixels * 0.85f).toInt()
        )
        val edt = v.findViewById<EditText>(R.id.edtSearch)
        val rv = v.findViewById<RecyclerView>(R.id.appsRecycler)
        rv.layoutManager = LinearLayoutManager(this)
        val adapter = AppListAdapter(
            packageManager, loadInstalledApps(),
            isInLibrary = { pkg -> PrefsHelper.getLibrary().contains(pkg) },
            onToggle = { app, add ->
                val lib = PrefsHelper.getLibrary()
                if (add) { if (!lib.contains(app.packageName)) lib.add(app.packageName) }
                else lib.remove(app.packageName)
                PrefsHelper.setLibrary(lib); refreshLibrary(); dlg.dismiss()
            }
        )
        rv.adapter = adapter
        edt.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) { adapter.filter(s?.toString() ?: "") }
            override fun afterTextChanged(s: Editable?) {}
        })
    }

    private fun loadInstalledApps(): List<InstalledApp> {
        val pm = packageManager
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        val ris = pm.queryIntentActivities(intent, 0)
        val list = mutableListOf<InstalledApp>()
        val seen = mutableSetOf<String>()
        for (ri in ris) {
            val pkg = ri.activityInfo.packageName
            if (pkg == packageName || !seen.add(pkg)) continue
            list.add(InstalledApp(pkg, ri.loadLabel(pm).toString()))
        }
        list.sortBy { it.label.lowercase() }
        return list
    }
}
