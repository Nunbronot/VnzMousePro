package com.vnz.mousepro

import android.content.Context
import android.content.SharedPreferences
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken

object PrefsHelper {
    private const val NAME = "vnz_full_prefs"
    private const val K_LIBRARY = "game_library"
    private const val K_LAST_PKG = "last_package"
    private const val K_PROFILES = "profiles_json_map"
    private const val K_SENS_X = "sens_x"
    private const val K_SENS_Y = "sens_y"
    private const val K_SMOOTH = "smooth"
    private const val K_MICRO = "micro_offset"
    private const val K_POLLING = "polling"
    private const val K_OPACITY = "hud_opacity"
    private const val K_RAW_INPUT = "raw_input"
    private const val K_MONITOR = "monitor_enabled"
    private const val K_SOUND = "sound_feedback"

    private lateinit var p: SharedPreferences
    private val gson = Gson()

    fun init(ctx: Context) {
        if (!::p.isInitialized) p = ctx.applicationContext.getSharedPreferences(NAME, Context.MODE_PRIVATE)
    }

    fun getString(k: String, d: String = ""): String = p.getString(k, d) ?: d
    fun putString(k: String, v: String) = p.edit().putString(k, v).apply()
    fun getInt(k: String, d: Int = 0): Int = p.getInt(k, d)
    fun putInt(k: String, v: Int) = p.edit().putInt(k, v).apply()
    fun getBool(k: String, d: Boolean = false): Boolean = p.getBoolean(k, d)
    fun putBool(k: String, v: Boolean) = p.edit().putBoolean(k, v).apply()

    fun getLibrary(): MutableList<String> = try {
        val t = object : TypeToken<MutableList<String>>() {}.type
        gson.fromJson<MutableList<String>>(getString(K_LIBRARY, "[]"), t) ?: mutableListOf()
    } catch (_: Throwable) { mutableListOf() }
    fun setLibrary(l: List<String>) = putString(K_LIBRARY, gson.toJson(l))

    fun setLastPackage(pkg: String) = putString(K_LAST_PKG, pkg)
    fun getLastPackage(): String = getString(K_LAST_PKG, "")

    fun getProfiles(): MutableMap<String, String> = try {
        val t = object : TypeToken<MutableMap<String, String>>() {}.type
        gson.fromJson<MutableMap<String, String>>(getString(K_PROFILES, "{}"), t) ?: mutableMapOf()
    } catch (_: Throwable) { mutableMapOf() }
    fun setProfiles(m: Map<String, String>) = putString(K_PROFILES, gson.toJson(m))

    fun loadProfileBundle(pkg: String): GameProfileBundle {
        val json = getProfiles()[pkg] ?: return GameProfileBundle()
        return try { gson.fromJson(json, GameProfileBundle::class.java) ?: GameProfileBundle() }
        catch (_: Throwable) { GameProfileBundle() }
    }
    fun saveProfileBundle(pkg: String, b: GameProfileBundle) {
        val m = getProfiles(); m[pkg] = gson.toJson(b); setProfiles(m)
    }

    var sensX: Float get() = p.getFloat(K_SENS_X, 1f); set(v) = p.edit().putFloat(K_SENS_X, v).apply()
    var sensY: Float get() = p.getFloat(K_SENS_Y, 1f); set(v) = p.edit().putFloat(K_SENS_Y, v).apply()
    var smoothing: Int get() = getInt(K_SMOOTH, 0); set(v) = putInt(K_SMOOTH, v)
    var microOffset: Int get() = getInt(K_MICRO, 0); set(v) = putInt(K_MICRO, v)
    var polling: Int get() = getInt(K_POLLING, 80); set(v) = putInt(K_POLLING, v)
    var hudOpacity: Int get() = getInt(K_OPACITY, 70); set(v) = putInt(K_OPACITY, v)
    var rawInput: Boolean get() = getBool(K_RAW_INPUT, true); set(v) = putBool(K_RAW_INPUT, v)
    var monitorEnabled: Boolean get() = getBool(K_MONITOR, false); set(v) = putBool(K_MONITOR, v)
    var soundFeedback: Boolean get() = getBool(K_SOUND, false); set(v) = putBool(K_SOUND, v)
}
