package com.vnzmouse.pro

import android.content.Context
import android.content.SharedPreferences
import android.view.KeyEvent

class PrefsHelper(context: Context) {
    private val sp: SharedPreferences =
        context.getSharedPreferences("vnz_prefs", Context.MODE_PRIVATE)

    var deviceProfile: String
        get() = sp.getString("device_profile", "ROG Phone 8") ?: "ROG Phone 8"
        set(v) { sp.edit().putString("device_profile", v).apply() }

    var virtualDpi: Int
        get() = sp.getInt("virtual_dpi", 320)
        set(v) { sp.edit().putInt("virtual_dpi", v).apply() }

    var targetFps: Int
        get() = sp.getInt("target_fps", 120)
        set(v) { sp.edit().putInt("target_fps", v).apply() }

    var themeId: String
        get() = sp.getString("theme_id", "MSI Dragon Red") ?: "MSI Dragon Red"
        set(v) { sp.edit().putString("theme_id", v).apply() }

    var masterKey: Int
        get() = sp.getInt("master_key", KeyEvent.KEYCODE_0)
        set(v) { sp.edit().putInt("master_key", v).apply() }

    var autoLaunchOtp: Boolean
        get() = sp.getBoolean("auto_launch_otg", false)
        set(v) { sp.edit().putBoolean("auto_launch_otg", v).apply() }

    var ramBoost: Boolean
        get() = sp.getBoolean("ram_boost", true)
        set(v) { sp.edit().putBoolean("ram_boost", v).apply() }

    var wizardDone: Boolean
        get() = sp.getBoolean("wizard_done", false)
        set(v) { sp.edit().putBoolean("wizard_done", v).apply() }

    var lastGamePkg: String
        get() = sp.getString("last_game", "") ?: ""
        set(v) { sp.edit().putString("last_game", v).apply() }

    fun fetchGameList(): List<String> {
        val raw = sp.getString("game_list", "") ?: ""
        if (raw.isBlank()) return emptyList()
        return raw.split("|").filter { it.isNotBlank() }
    }

    fun saveGameList(list: List<String>) {
        sp.edit().putString("game_list", list.joinToString("|")).apply()
    }

    fun addGame(pkg: String) {
        val cur = fetchGameList().toMutableList()
        if (!cur.contains(pkg)) { cur.add(pkg); saveGameList(cur) }
    }

    fun removeGame(pkg: String) {
        val cur = fetchGameList().toMutableList()
        if (cur.remove(pkg)) saveGameList(cur)
    }
}
