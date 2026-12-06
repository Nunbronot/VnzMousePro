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

    var jitterRadiusPx: Float
        get() = sp.getFloat("jitter_radius", 3f)
        set(v) { sp.edit().putFloat("jitter_radius", v).apply() }

    var dwellMinMs: Long
        get() = sp.getLong("dwell_min", 38L)
        set(v) { sp.edit().putLong("dwell_min", v).apply() }

    var dwellMaxMs: Long
        get() = sp.getLong("dwell_max", 74L)
        set(v) { sp.edit().putLong("dwell_max", v).apply() }

    var emaAlpha: Float
        get() = sp.getFloat("ema_alpha", 0.15f)
        set(v) { sp.edit().putFloat("ema_alpha", v).apply() }

    var humanizationEnabled: Boolean
        get() = sp.getBoolean("humanization_enabled", true)
        set(v) { sp.edit().putBoolean("humanization_enabled", v).apply() }

    var feedbackSound: Boolean
        get() = sp.getBoolean("feedback_sound", false)
        set(v) { sp.edit().putBoolean("feedback_sound", v).apply() }

    var feedbackHaptic: Boolean
        get() = sp.getBoolean("feedback_haptic", true)
        set(v) { sp.edit().putBoolean("feedback_haptic", v).apply() }

    var hudAlwaysOn: Boolean
        get() = sp.getBoolean("hud_always_on", false)
        set(v) { sp.edit().putBoolean("hud_always_on", v).apply() }

    var clickRingEnabled: Boolean
        get() = sp.getBoolean("click_ring", true)
        set(v) { sp.edit().putBoolean("click_ring", v).apply() }


    var aimSensitivityX: Float
        get() = sp.getFloat("aim_sens_x", 1.0f)
        set(v) { sp.edit().putFloat("aim_sens_x", v).apply() }
    var aimSensitivityY: Float
        get() = sp.getFloat("aim_sens_y", 1.0f)
        set(v) { sp.edit().putFloat("aim_sens_y", v).apply() }
    var aimSensUp: Float
        get() = sp.getFloat("aim_sens_up", 1.0f)
        set(v) { sp.edit().putFloat("aim_sens_up", v).apply() }
    var aimSensDown: Float
        get() = sp.getFloat("aim_sens_down", 1.0f)
        set(v) { sp.edit().putFloat("aim_sens_down", v).apply() }
    var aimSensLeft: Float
        get() = sp.getFloat("aim_sens_left", 1.0f)
        set(v) { sp.edit().putFloat("aim_sens_left", v).apply() }
    var aimSensRight: Float
        get() = sp.getFloat("aim_sens_right", 1.0f)
        set(v) { sp.edit().putFloat("aim_sens_right", v).apply() }
    var aimYBoost: Float
        get() = sp.getFloat("aim_y_boost", 1.35f)
        set(v) { sp.edit().putFloat("aim_y_boost", v).apply() }
    var aimJCurve: Boolean
        get() = sp.getBoolean("aim_j_curve", true)
        set(v) { sp.edit().putBoolean("aim_j_curve", v).apply() }
    var aimDeadZone: Float
        get() = sp.getFloat("aim_dead_zone", 2f)
        set(v) { sp.edit().putFloat("aim_dead_zone", v).apply() }
    var aimFlickCap: Float
        get() = sp.getFloat("aim_flick_cap", 0f)
        set(v) { sp.edit().putFloat("aim_flick_cap", v).apply() }
    var aimAdsMul: Float
        get() = sp.getFloat("aim_ads_mul", 0.7f)
        set(v) { sp.edit().putFloat("aim_ads_mul", v).apply() }
    var aimRawInput: Boolean
        get() = sp.getBoolean("aim_raw_input", true)
        set(v) { sp.edit().putBoolean("aim_raw_input", v).apply() }
    var aimTweaks: Int
        get() = sp.getInt("aim_tweaks", 16450)
        set(v) { sp.edit().putInt("aim_tweaks", v).apply() }
    var aimEdpi: Int
        get() = sp.getInt("aim_edpi", 800)
        set(v) { sp.edit().putInt("aim_edpi", v).apply() }
    var wasdRampUpMs: Long
        get() = sp.getLong("wasd_ramp", 15L)
        set(v) { sp.edit().putLong("wasd_ramp", v).apply() }
    var wasdDecelMs: Long
        get() = sp.getLong("wasd_decel", 12L)
        set(v) { sp.edit().putLong("wasd_decel", v).apply() }
    var wasdShiftSprint: Boolean
        get() = sp.getBoolean("wasd_shift_sprint", true)
        set(v) { sp.edit().putBoolean("wasd_shift_sprint", v).apply() }
    var wasdSprintMul: Float
        get() = sp.getFloat("wasd_sprint_mul", 1.6f)
        set(v) { sp.edit().putFloat("wasd_sprint_mul", v).apply() }
    var wasdSlowWalkMul: Float
        get() = sp.getFloat("wasd_slow_mul", 0.5f)
        set(v) { sp.edit().putFloat("wasd_slow_mul", v).apply() }
    var wasdSocdPriority: String
        get() = sp.getString("wasd_socd", "last") ?: "last"
        set(v) { sp.edit().putString("wasd_socd", v).apply() }
    var macroLoopCount: Int
        get() = sp.getInt("macro_loop", 1)
        set(v) { sp.edit().putInt("macro_loop", v).apply() }
    var macroSpeedMul: Float
        get() = sp.getFloat("macro_speed", 1f)
        set(v) { sp.edit().putFloat("macro_speed", v).apply() }
    var macroVarianceMs: Long
        get() = sp.getLong("macro_variance", 30L)
        set(v) { sp.edit().putLong("macro_variance", v).apply() }
    var snapToGrid: Boolean
        get() = sp.getBoolean("snap_grid", true)
        set(v) { sp.edit().putBoolean("snap_grid", v).apply() }
    var snapGridSize: Int
        get() = sp.getInt("snap_size", 20)
        set(v) { sp.edit().putInt("snap_size", v).apply() }
    var lockLayout: Boolean
        get() = sp.getBoolean("lock_layout", false)
        set(v) { sp.edit().putBoolean("lock_layout", v).apply() }
    var humanizationRadius: Int
        get() = sp.getInt("humanize_radius", 60)
        set(v) { sp.edit().putInt("humanize_radius", v).apply() }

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
