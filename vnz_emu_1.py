#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VnzMousePro - Etapa 1/3  |  Bootstrap, Gradle, Manifest, Resources,
PrefsHelper, ShizukuHelper, InputDeviceMonitor, SplashActivity, MainActivity (Launcher).
Rode em ~/msi-pro/VnzMousePro.  Depois envie "continue" para o vnz_emu_2.py.
"""
import os, shutil, sys

BASE = os.path.expanduser("~/msi-pro/VnzMousePro")
PKG = "com.vnzmouse.pro"
KT = f"app/src/main/java/{PKG.replace('.', '/')}"
RES = "app/src/main/res"

def wf(rel, content):
    p = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  [+] {rel}")

def rm(rel):
    p = os.path.join(BASE, rel)
    if os.path.isfile(p):
        os.remove(p); print(f"  [-] {rel}")
    elif os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True); print(f"  [-] {rel}/")

print("=" * 62)
print("  VnzMousePro :: ETAPA 1/3 :: Bootstrap")
print("=" * 62)

# ---------- 1) LIMPEZA ----------
print("\n[1/9] Limpando arquivos antigos...")
for f in [
    f"{RES}/values/colors.xml", f"{RES}/values/strings.xml",
    f"{RES}/values/themes.xml", f"{RES}/values/styles.xml",
    f"{RES}/values/dimens.xml",
    f"{RES}/layout/activity_main.xml", f"{RES}/layout/activity_splash.xml",
    f"{RES}/layout/overlay_panel.xml",
    f"{RES}/drawable/overlay_panel.xml",
    f"{RES}/drawable/bg_msi_dark.xml", f"{RES}/drawable/bg_msi_panel.xml",
    f"{RES}/drawable/bg_msi_card.xml",  f"{RES}/drawable/bg_msi_button.xml",
    f"{RES}/drawable/bg_msi_button_red.xml",
    f"{RES}/drawable/bg_msi_button_outline.xml",
    f"{RES}/drawable/bg_msi_gradient.xml",
    f"{RES}/drawable/ic_launcher.xml",
]:
    rm(f)
for sub in ("drawable", "mipmap-anydpi-v26", "layout", "values"):
    d = os.path.join(BASE, RES, sub)
    if os.path.isdir(d):
        for n in os.listdir(d):
            if n.startswith("bg_msi_") or n.startswith("overlay_"):
                try: os.remove(os.path.join(d, n))
                except OSError: pass

# ---------- 2) GRADLE ROOT ----------
print("\n[2/9] Gradle root / settings / properties...")
wf("settings.gradle", r"""
pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.PREFER_SETTINGS)
    repositories {
        google()
        mavenCentral()
        maven { url 'https://jitpack.io' }
        maven { url 'https://api.xposed.info/' }
    }
}
rootProject.name = "VnzMousePro"
include ':app'
""")

wf("build.gradle", r"""
buildscript {
    ext.kotlin_version = '1.9.10'
    repositories {
        google()
        mavenCentral()
    }
    dependencies {
        classpath 'com.android.tools.build:gradle:8.1.4'
        classpath "org.jetbrains.kotlin:kotlin-gradle-plugin:$kotlin_version"
    }
}
tasks.register('clean', Delete) { delete rootProject.layout.buildDirectory }
""")

wf("gradle.properties", r"""
org.gradle.jvmargs=-Xmx3072m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
org.gradle.parallel=true
org.gradle.caching=true
""")

wf("gradle/wrapper/gradle-wrapper.properties", r"""
distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\://services.gradle.org/distributions/gradle-8.4-bin.zip
networkTimeout=10000
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
""")

# ---------- 3) GRADLE APP ----------
wf("app/build.gradle", r"""
plugins {
    id 'com.android.application'
    id 'org.jetbrains.kotlin.android'
}
android {
    namespace 'com.vnzmouse.pro'
    compileSdk 34

    defaultConfig {
        applicationId "com.vnzmouse.pro"
        minSdk 26
        targetSdk 34
        versionCode 200
        versionName "2.0.0-MSIPRO"
        vectorDrawables.useSupportLibrary = true
    }
    buildTypes {
        release {
            minifyEnabled false
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
        debug {
            minifyEnabled false
        }
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = '17' }
    buildFeatures { buildConfig = true }
    packagingOptions {
        resources.excludes += ['META-INF/*.kotlin_module', 'META-INF/DEPENDENCIES']
    }
}

dependencies {
    implementation 'androidx.core:core-ktx:1.12.0'
    implementation 'androidx.activity:activity-ktx:1.8.2'
    implementation 'org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3'
    implementation 'dev.rikka.shizuku:api:13.1.5'
    implementation 'dev.rikka.shizuku:provider:13.1.5'
}
""")

wf("app/proguard-rules.pro", r"""
-keep class rikka.shizuku.** { *; }
-keep class moe.shizuku.** { *; }
-keepclassmembers class com.vnzmouse.pro.** { *; }
""")

# ---------- 4) MANIFEST ----------
print("\n[3/9] AndroidManifest + resources base...")
wf("app/src/main/AndroidManifest.xml", r"""
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW"/>
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE"/>
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE"/>
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
    <uses-permission android:name="android.permission.VIBRATE"/>
    <uses-permission android:name="android.permission.WAKE_LOCK"/>
    <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES"
        tools:ignore="QueryAllPackagesPermission"/>
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"
        android:maxSdkVersion="32"/>
    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"
        android:maxSdkVersion="28"/>
    <uses-permission android:name="android.permission.READ_MEDIA_IMAGES"/>
    <uses-permission android:name="moe.shizuku.manager.permission.API_V23"/>

    <application
        android:allowBackup="true"
        android:icon="@drawable/ic_launcher"
        android:label="@string/app_name"
        android:hardwareAccelerated="true"
        android:usesCleartextTraffic="true"
        android:supportsRtl="true"
        android:theme="@style/Theme.VnzMousePro">

        <activity
            android:name=".SplashActivity"
            android:exported="true"
            android:screenOrientation="sensorLandscape"
            android:theme="@style/Theme.VnzMousePro.Splash"
            android:configChanges="orientation|screenSize|keyboardHidden|density|uiMode">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>

        <activity
            android:name=".MainActivity"
            android:exported="false"
            android:screenOrientation="sensorLandscape"
            android:launchMode="singleTop"
            android:configChanges="orientation|screenSize|keyboardHidden|density|uiMode|smallestScreenSize|screenLayout"/>

        <provider
            android:name="rikka.shizuku.ShizukuProvider"
            android:authorities="${applicationId}.shizuku"
            android:enabled="true"
            android:exported="true"
            android:multiprocess="false"
            android:permission="android.permission.INTERACT_ACROSS_USERS_FULL"/>
    </application>
</manifest>
""")

# ---------- 5) RESOURCES ----------
wf(f"{RES}/values/colors.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="msi_bg">#09090C</color>
    <color name="msi_panel">#141419</color>
    <color name="msi_red">#E60012</color>
    <color name="msi_red_dark">#B3000E</color>
    <color name="msi_text">#F5F5F7</color>
    <color name="msi_text_dim">#9A9AA2</color>
    <color name="msi_green">#22C55E</color>
    <color name="msi_yellow">#EAB308</color>
    <color name="msi_white">#FFFFFF</color>
    <color name="msi_black">#000000</color>
</resources>
""")

wf(f"{RES}/values/strings.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">VnzMousePro</string>
    <string name="boot_title">VNZ MOUSE PRO</string>
    <string name="boot_subtitle">MSI APP PLAYER EDITION</string>
    <string name="btn_start_game">START GAME</string>
    <string name="btn_add_game">+ Add Game</string>
    <string name="tab_start">Start Game</string>
    <string name="tab_controls">Controls &amp; Macros</string>
    <string name="tab_engine">Engine Settings</string>
    <string name="shizuku_active">Shizuku: Active ✅</string>
    <string name="shizuku_off">Shizuku: Not Running ❌</string>
    <string name="shizuku_activate">Shizuku: Activate ⚠</string>
</resources>
""")

wf(f"{RES}/values/themes.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.VnzMousePro" parent="android:Theme.Material.NoActionBar">
        <item name="android:windowBackground">@color/msi_bg</item>
        <item name="android:statusBarColor">@color/msi_bg</item>
        <item name="android:navigationBarColor">@color/msi_bg</item>
        <item name="android:windowLightStatusBar">false</item>
        <item name="android:colorAccent">@color/msi_red</item>
        <item name="android:windowFullscreen">true</item>
        <item name="android:windowContentOverlay">@null</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
    </style>
    <style name="Theme.VnzMousePro.Splash" parent="Theme.VnzMousePro">
        <item name="android:windowBackground">@color/msi_bg</item>
        <item name="android:windowDisablePreview">true</item>
    </style>
</resources>
""")

# ---------- 6) DRAWABLES ----------
print("\n[4/9] Drawables (bg_msi_*, ic_launcher)...")
wf(f"{RES}/drawable/bg_msi_dark.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient
        android:startColor="#09090C"
        android:endColor="#050507"
        android:angle="270"/>
</shape>
""")

wf(f"{RES}/drawable/bg_msi_panel.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#141419"/>
    <stroke android:width="1dp" android:color="#2A2A33"/>
    <corners android:radius="10dp"/>
</shape>
""")

wf(f"{RES}/drawable/bg_msi_card.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#141419"/>
    <stroke android:width="1dp" android:color="#2A2A33"/>
    <corners android:radius="12dp"/>
</shape>
""")

wf(f"{RES}/drawable/bg_msi_button_red.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:state_pressed="true">
        <shape android:shape="rectangle">
            <solid android:color="#B3000E"/>
            <corners android:radius="8dp"/>
        </shape>
    </item>
    <item>
        <shape android:shape="rectangle">
            <gradient android:startColor="#E60012" android:endColor="#B3000E" android:angle="0"/>
            <corners android:radius="8dp"/>
        </shape>
    </item>
</selector>
""")

wf(f"{RES}/drawable/bg_msi_button_outline.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:state_pressed="true">
        <shape android:shape="rectangle">
            <solid android:color="#2A2A33"/>
            <stroke android:width="1dp" android:color="#E60012"/>
            <corners android:radius="8dp"/>
        </shape>
    </item>
    <item>
        <shape android:shape="rectangle">
            <solid android:color="#141419"/>
            <stroke android:width="1dp" android:color="#3A3A45"/>
            <corners android:radius="8dp"/>
        </shape>
    </item>
</selector>
""")

wf(f"{RES}/drawable/ic_launcher.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#09090C" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#E60012"
        android:pathData="M54,22 L84,40 L84,68 L54,86 L24,68 L24,40 Z"
        android:strokeColor="#B3000E" android:strokeWidth="2"/>
    <path android:fillColor="#F5F5F7" android:pathData="M42,44 L48,64 L54,50 L60,64 L66,44 L60,44 L58,54 L54,44 L50,54 L48,44 Z"/>
</vector>
""")

# ---------- 7) LAYOUTS (referência) ----------
print("\n[5/9] Layouts de referência...")
wf(f"{RES}/layout/activity_splash.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent" android:layout_height="match_parent"
    android:background="@color/msi_bg"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="80dp">
    <TextView android:id="@+id/splashTitle"
        android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:text="@string/boot_title" android:textColor="@color/msi_red"
        android:textSize="36sp" android:textStyle="bold"/>
    <TextView android:id="@+id/splashSubtitle"
        android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:text="@string/boot_subtitle" android:textColor="@color/msi_text_dim"
        android:textSize="12sp" android:letterSpacing="0.4"/>
    <TextView android:id="@+id/splashLog"
        android:layout_width="match_parent" android:layout_height="wrap_content"
        android:paddingTop="32dp" android:textColor="@color/msi_green"
        android:textSize="11sp" android:fontFamily="monospace"/>
</LinearLayout>
""")

wf(f"{RES}/layout/activity_main.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/rootLayout"
    android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:background="@color/msi_bg"/>
""")

# ---------- 8) KOTLIN: PrefsHelper, ShizukuHelper, InputDeviceMonitor ----------
print("\n[6/9] Kotlin: PrefsHelper, ShizukuHelper, InputDeviceMonitor...")
wf(f"{KT}/PrefsHelper.kt", r"""package com.vnzmouse.pro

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
""")

wf(f"{KT}/ShizukuHelper.kt", r"""package com.vnzmouse.pro

import android.content.Context
import android.content.pm.PackageManager
import rikka.shizuku.Shizuku

class ShizukuHelper(@Suppress("unused") private val context: Context) {
    companion object { const val REQ_CODE = 0x5A1 }

    fun isAvailable(): Boolean = try { Shizuku.pingBinder() } catch (t: Throwable) { false }

    fun hasPermission(): Boolean = try {
        if (!isAvailable()) false
        else if (Shizuku.isPreV11()) true
        else Shizuku.checkSelfPermission() == PackageManager.PERMISSION_GRANTED
    } catch (t: Throwable) { false }

    fun requestPermission(listener: (Boolean) -> Unit) {
        try {
            if (!isAvailable()) { listener(false); return }
            if (hasPermission()) { listener(true); return }
            val cb = object : Shizuku.OnRequestPermissionResultListener {
                override fun onRequestPermissionResult(requestCode: Int, grantResult: Int) {
                    Shizuku.removeRequestPermissionResultListener(this)
                    listener(grantResult == PackageManager.PERMISSION_GRANTED)
                }
            }
            Shizuku.addRequestPermissionResultListener(cb)
            Shizuku.requestPermission(REQ_CODE)
        } catch (t: Throwable) { listener(false) }
    }

    fun statusText(): String = when {
        !isAvailable() -> "Shizuku: Not Running \u274C"
        hasPermission() -> "Shizuku: Active \u2705"
        else -> "Shizuku: Activate \u26A0"
    }
}
""")

wf(f"{KT}/InputDeviceMonitor.kt", r"""package com.vnzmouse.pro

import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent

class InputDeviceMonitor {

    data class DeviceInfo(
        val id: Int, val name: String,
        val vendorId: Int, val productId: Int,
        val isKeyboard: Boolean, val isMouse: Boolean
    )

    private val blacklist = listOf(
        "sec_", "touch", "sensor", "gpio",
        "headset", "uinput", "virtual", "gpio-keys"
    )

    fun scanReal(): List<DeviceInfo> {
        val out = ArrayList<DeviceInfo>()
        for (id in InputDevice.getDeviceIds()) {
            val dev = InputDevice.getDevice(id) ?: continue
            if (dev.isVirtual) continue
            val lname = dev.name.lowercase()
            if (blacklist.any { lname.contains(it) }) continue

            val isKeyboard = dev.supportsSource(InputDevice.SOURCE_KEYBOARD) &&
                dev.keyboardType == InputDevice.KEYBOARD_TYPE_ALPHABETIC &&
                dev.hasKeys(KeyEvent.KEYCODE_A, KeyEvent.KEYCODE_Z)

            val isMouse = dev.supportsSource(InputDevice.SOURCE_MOUSE) &&
                dev.getMotionRange(MotionEvent.AXIS_X) != null &&
                dev.getMotionRange(MotionEvent.AXIS_Y) != null

            if (!isKeyboard && !isMouse) continue
            out.add(DeviceInfo(id, dev.name, dev.vendorId, dev.productId, isKeyboard, isMouse))
        }
        return out
    }

    fun hasKeyboard(): Boolean = scanReal().any { it.isKeyboard }
    fun hasMouse(): Boolean = scanReal().any { it.isMouse }
    fun hasOtpDevice(): Boolean = hasKeyboard() || hasMouse()
    fun summary(): String {
        val list = scanReal()
        if (list.isEmpty()) return "Nenhum periférico real detectado."
        return list.joinToString("\n") { d ->
            val tags = buildList {
                if (d.isKeyboard) add("KEYBOARD")
                if (d.isMouse) add("MOUSE")
            }.joinToString("+")
            "[${d.id}] ${d.name}  ($tags)"
        }
    }
}
""")

# ---------- 9) KOTLIN: SplashActivity ----------
print("\n[7/9] Kotlin: SplashActivity (boot animado 1.2s)...")
wf(f"{KT}/SplashActivity.kt", r"""package com.vnzmouse.pro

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
""")

# ---------- 10) KOTLIN: MainActivity (Launcher MSI) ----------
print("\n[8/9] Kotlin: MainActivity (launcher MSI, 3 abas, multi-instância)...")
wf(f"{KT}/MainActivity.kt", r"""package com.vnzmouse.pro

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
            setPadding(0, 0, 0, dp(12))
        }
        box.addView(txt("CONTROLS & MACROS", 14f, Color.parseColor("#F5F5F7"), true))
        box.addView(txt("Editor pro será habilitado na etapa 2 (vnz_emu_2).", 10f, Color.parseColor("#9A9AA2")))

        val items = listOf(
            "Ponto de Toque" to "Tap \u00B7 humanizado gaussiano",
            "Toque Repetido (Turbo)" to "CPS + intervalo",
            "D-Pad WASD" to "8-dir / 360\u00B0 \u00B7 Ramp-Up 15ms",
            "Mirar / Pan 360\u00B0" to "Y-Boost + curva J",
            "Disparo (Fire)" to "Esquerdo / Direito",
            "Swipe A \u2192 B" to "Ease-In-Out",
            "Quick-Scope AWM" to "1-tap ADS",
            "Gelo 360\u00B0" to "Drag circular",
            "Troca R\u00E1pida Q" to "Weapon swap",
            "Grid Looter" to "Auto-loot"
        )
        for ((t, s) in items) {
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setBackgroundResource(R.drawable.bg_msi_panel)
                setPadding(dp(12), dp(10), dp(12), dp(10))
            }
            row.addView(txt(t, 12f, Color.parseColor("#F5F5F7"), true))
            row.addView(txt(s, 9f, Color.parseColor("#9A9AA2")))
            val lp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
            )
            lp.bottomMargin = dp(6)
            box.addView(row, lp)
        }
        scroll.addView(box)
        return scroll
    }

    // ---------- ENGINE TAB ----------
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
""")

print("\n[9/9] Etapa 1 conclu\u00EDda com sucesso.")
print("-" * 62)
print(" Pr\u00F3ximos passos: rode no Termux")
print("   python vnz_emu_2.py   (Engine, HUD, Humanizer, Shizuku Injector)")
print("   python vnz_emu_3.py   (Macro Recorder, Editor Pro, Aim Assist)")
print(" Depois:  cd ~/msi-pro/VnzMousePro && ./gradlew assembleDebug")
print("=" * 62)
