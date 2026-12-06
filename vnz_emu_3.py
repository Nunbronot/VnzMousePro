#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VnzMousePro - Etapa 3/3 FINAL
Editor Pro + Aim Engine (Y-Boost/J-curve) + WasdEngine (SOCD/Ramp-Up) +
MacroRecorder (REC/REPLAY JSON-Base64) + KeystrokeOSD + Pintura MSI.
"""
import os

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

def read(rel):
    p = os.path.join(BASE, rel)
    return open(p, "r", encoding="utf-8").read() if os.path.isfile(p) else ""

def write(rel, content):
    with open(os.path.join(BASE, rel), "w", encoding="utf-8") as f:
        f.write(content)

print("=" * 62)
print("  VnzMousePro :: ETAPA 3/3 :: Editor + Aim + WASD + Macro")
print("=" * 62)

# =========================================================
# 1) DRAWABLES NOVOS (cursor MSI + badge)
# =========================================================
print("\n[1/12] Drawables (cursor MSI + badges)...")
wf(f"{RES}/drawable/cursor_msi.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="32dp" android:height="32dp"
    android:viewportWidth="32" android:viewportHeight="32">
    <path android:fillColor="#E60012" android:strokeColor="#B3000E" android:strokeWidth="1"
        android:pathData="M3,3 L25,15 L14,17 L10,29 Z"/>
    <path android:fillColor="#F5F5F7"
        android:pathData="M6,7 L21,15 L14,16 L11,24 Z"/>
</vector>
""")

wf(f"{RES}/drawable/bg_hud_badge.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#CC141419"/>
    <stroke android:width="1dp" android:color="#E60012"/>
    <corners android:radius="4dp"/>
</shape>
""")

wf(f"{RES}/drawable/bg_tool_window.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#E6141419"/>
    <stroke android:width="1dp" android:color="#E60012"/>
    <corners android:radius="8dp"/>
</shape>
""")

# =========================================================
# 2) LAYOUTS DO EDITOR
# =========================================================
print("\n[2/12] Layouts editor_tool_window + keystroke_osd...")
wf(f"{RES}/layout/editor_tool_window.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/toolRoot"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:background="@drawable/bg_tool_window"
    android:padding="6dp"
    android:elevation="6dp">

    <LinearLayout
        android:id="@+id/toolTitleBar"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="horizontal"
        android:gravity="center_vertical"
        android:paddingBottom="4dp">

        <TextView
            android:id="@+id/toolTitle"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:text="Tool"
            android:textColor="@color/msi_red"
            android:textSize="10sp"
            android:textStyle="bold"/>

        <TextView
            android:id="@+id/toolKey"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="0"
            android:textColor="@color/msi_text"
            android:textSize="10sp"
            android:fontFamily="monospace"
            android:paddingStart="6dp"
            android:paddingEnd="6dp"/>

        <TextView
            android:id="@+id/toolClose"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="&#x2715;"
            android:textColor="#E60012"
            android:textSize="14sp"
            android:textStyle="bold"
            android:paddingStart="4dp"/>
    </LinearLayout>

    <TextView
        android:id="@+id/toolConfig"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="X:0 Y:0"
        android:textColor="@color/msi_text_dim"
        android:textSize="9sp"
        android:fontFamily="monospace"/>
</LinearLayout>
""")

wf(f"{RES}/layout/keystroke_osd.xml", r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/osdRoot"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:background="@drawable/bg_hud_badge"
    android:padding="8dp"/>
""")

# =========================================================
# 3) ToolType (enum)
# =========================================================
print("\n[3/12] ToolType.kt (17 ferramentas)...")
wf(f"{KT}/ToolType.kt", r"""package com.vnzmouse.pro

enum class ToolType(val label: String, val tag: String) {
    TAP("Tap", "T"),
    TURBO("Turbo", "T*"),
    DPAD("D-Pad WASD", "W"),
    AIM_PAN("Mirar 360\u00B0", "A"),
    FIRE_L("Fire L", "FL"),
    FIRE_R("Fire R", "FR"),
    FREE_LOOK("Olhadinha", "F"),
    SWIPE("Swipe A\u2192B", "S"),
    QUICK_SCOPE("Quick-Scope", "QS"),
    GELO_360("Gelo 360\u00B0", "G"),
    TROCA_Q("Troca Q", "Q"),
    GRID_LOOTER("Grid Looter", "L"),
    GIRO_180("Giro 180\u00B0", "G1"),
    ZOOM_PINCA("Zoom Pin\u00E7a", "Z"),
    DOUBLE_TAP("Double Tap", "2T"),
    TOGGLE_HOLD("Toggle Hold", "TH"),
    SCRIPT_MACRO("Script/Macro", "M")
}
""")

# =========================================================
# 4) ToolConfig (serializável JSON)
# =========================================================
print("\n[4/12] ToolConfig.kt...")
wf(f"{KT}/ToolConfig.kt", r"""package com.vnzmouse.pro

import org.json.JSONObject

data class ToolConfig(
    var id: String,
    var type: ToolType,
    var x: Int,
    var y: Int,
    var keyBinding: Int,
    var radius: Int,
    var extra: MutableMap<String, Float> = mutableMapOf()
) {
    fun toJson(): String {
        val o = JSONObject()
        o.put("id", id)
        o.put("type", type.name)
        o.put("x", x)
        o.put("y", y)
        o.put("keyBinding", keyBinding)
        o.put("radius", radius)
        val e = JSONObject()
        extra.forEach { (k, v) -> e.put(k, v.toDouble()) }
        o.put("extra", e)
        return o.toString()
    }

    companion object {
        fun fromJson(s: String): ToolConfig? = try {
            val o = JSONObject(s)
            val t = ToolType.valueOf(o.getString("type"))
            val extra = mutableMapOf<String, Float>()
            val e = o.optJSONObject("extra")
            if (e != null) {
                val it = e.keys()
                while (it.hasNext()) {
                    val k = it.next()
                    extra[k] = e.getDouble(k).toFloat()
                }
            }
            ToolConfig(
                o.getString("id"), t,
                o.getInt("x"), o.getInt("y"),
                o.getInt("keyBinding"), o.getInt("radius"), extra
            )
        } catch (_: Throwable) { null }
    }
}
""")

# =========================================================
# 5) MacroModels (MacroAction + Macro)
# =========================================================
print("\n[5/12] MacroModels.kt...")
wf(f"{KT}/MacroModels.kt", r"""package com.vnzmouse.pro

import org.json.JSONArray
import org.json.JSONObject

data class MacroAction(
    val type: String,
    val tMs: Long,
    val x: Float = 0f,
    val y: Float = 0f,
    val x2: Float = 0f,
    val y2: Float = 0f,
    val keyCode: Int = 0,
    val durationMs: Long = 0L
) {
    fun toJson(): JSONObject = JSONObject().apply {
        put("type", type); put("tMs", tMs)
        put("x", x.toDouble()); put("y", y.toDouble())
        put("x2", x2.toDouble()); put("y2", y2.toDouble())
        put("keyCode", keyCode); put("durationMs", durationMs)
    }

    companion object {
        fun fromJson(o: JSONObject): MacroAction = MacroAction(
            o.getString("type"), o.getLong("tMs"),
            o.optDouble("x", 0.0).toFloat(),
            o.optDouble("y", 0.0).toFloat(),
            o.optDouble("x2", 0.0).toFloat(),
            o.optDouble("y2", 0.0).toFloat(),
            o.optInt("keyCode", 0),
            o.optLong("durationMs", 0L)
        )
    }
}

data class Macro(
    var name: String,
    val actions: MutableList<MacroAction> = mutableListOf(),
    var loopCount: Int = 1,
    var speedMul: Float = 1f,
    var varianceMs: Long = 30L
) {
    fun toJson(): String {
        val o = JSONObject()
        o.put("name", name)
        o.put("loopCount", loopCount)
        o.put("speedMul", speedMul.toDouble())
        o.put("varianceMs", varianceMs)
        val arr = JSONArray()
        actions.forEach { arr.put(it.toJson()) }
        o.put("actions", arr)
        return o.toString()
    }

    companion object {
        fun fromJson(s: String): Macro? = try {
            val o = JSONObject(s)
            val arr = o.getJSONArray("actions")
            val list = mutableListOf<MacroAction>()
            for (i in 0 until arr.length()) {
                list.add(MacroAction.fromJson(arr.getJSONObject(i)))
            }
            Macro(
                o.getString("name"), list,
                o.optInt("loopCount", 1),
                o.optDouble("speedMul", 1.0).toFloat(),
                o.optLong("varianceMs", 30L)
            )
        } catch (_: Throwable) { null }
    }
}
""")

# =========================================================
# 6) AimEngine
# =========================================================
print("\n[6/12] AimEngine.kt (Y-Boost curva J + EMA + DeadZone + FlickCap)...")
wf(f"{KT}/AimEngine.kt", r"""package com.vnzmouse.pro

import kotlin.math.abs
import kotlin.math.sign
import kotlin.math.sqrt

class AimEngine {

    var sensitivityX = 1.0f
    var sensitivityY = 1.0f
    var sensitivityUp = 1.0f
    var sensitivityDown = 1.0f
    var sensitivityLeft = 1.0f
    var sensitivityRight = 1.0f
    var yBoostFactor = 1.35f
    var jCurveEnabled = true
    var jCurveKnee = 10f
    var deadZone = 2f
    var flickCap = 0f
    var adsMultiplier = 0.7f
    var rawInput = true
    var emaAlpha = 0.15f
    var tweaks = 16450
    var edpi = 800

    private var emaX = 0f
    private var emaY = 0f
    private var emaInit = false

    fun applyAll() {
        emaInit = false
        emaX = 0f
        emaY = 0f
    }

    fun computeDelta(rawDx: Float, rawDy: Float, ads: Boolean): Pair<Float, Float> {
        var dx = deadZoneApply(rawDx, deadZone)
        var dy = deadZoneApply(rawDy, deadZone)

        dx *= sensitivityX
        dy *= sensitivityY

        if (rawDy < 0f) dy *= sensitivityUp
        else if (rawDy > 0f) dy *= sensitivityDown
        if (rawDx < 0f) dx *= sensitivityLeft
        else if (rawDx > 0f) dx *= sensitivityRight

        if (jCurveEnabled) {
            val mag = abs(dy)
            val curve = if (mag < jCurveKnee) {
                mag * 0.6f
            } else {
                jCurveKnee * 0.6f + (mag - jCurveKnee) * yBoostFactor
            }
            dy = sign(dy) * curve
        }

        if (!rawInput) {
            val f = edpi.toFloat() / 800f
            dx *= f
            dy *= f
        }

        if (ads) {
            dx *= adsMultiplier
            dy *= adsMultiplier
        }

        if (flickCap > 0f) {
            val mag = sqrt(dx * dx + dy * dy)
            if (mag > flickCap) {
                val s = flickCap / mag
                dx *= s
                dy *= s
            }
        }

        if (emaInit) {
            dx = emaAlpha * dx + (1f - emaAlpha) * emaX
            dy = emaAlpha * dy + (1f - emaAlpha) * emaY
        } else {
            emaInit = true
        }
        emaX = dx
        emaY = dy

        return dx to dy
    }

    private fun deadZoneApply(v: Float, dz: Float): Float {
        val a = abs(v)
        if (a < dz) return 0f
        return v - sign(v) * dz
    }

    fun calibrate360(swipePx: Float) {
        if (swipePx <= 1f) return
        val target = 360f / swipePx
        sensitivityX = target.coerceIn(0.05f, 20f)
    }

    fun previewJCurve(samples: Int = 12, maxMag: Float = 30f): String {
        val sb = StringBuilder()
        for (i in 1..samples) {
            val mag = maxMag * i / samples
            val curve = if (mag < jCurveKnee) mag * 0.6f
                        else jCurveKnee * 0.6f + (mag - jCurveKnee) * yBoostFactor
            sb.append("y=").append(mag.toInt()).append("\u2192")
              .append(curve.toInt()).append("  ")
        }
        return sb.toString()
    }
}
""")

# =========================================================
# 7) WasdEngine
# =========================================================
print("\n[7/12] WasdEngine.kt (Ramp-Up 15ms + Decel 12ms + SOCD)...")
wf(f"{KT}/WasdEngine.kt", r"""package com.vnzmouse.pro

import kotlin.math.abs
import kotlin.math.sqrt

class WasdEngine {

    var rampUpMs: Long = 15L
    var decelMs: Long = 12L
    var shiftSprint: Boolean = true
    var sprintMul: Float = 1.6f
    var slowWalkMul: Float = 0.5f
    var socdPriority: String = "last"
    var imeVisible: Boolean = false

    private val pressed = mutableListOf<Int>()
    private var shiftDown = false
    private var altDown = false
    private var ctrlDown = false
    private var rampStartAt = 0L
    private var decelStartAt = 0L
    private var lastMag = 0f

    fun onKeyDown(keyCode: Int) {
        when (keyCode) {
            android.view.KeyEvent.KEYCODE_SHIFT_LEFT,
            android.view.KeyEvent.KEYCODE_SHIFT_RIGHT -> shiftDown = true
            android.view.KeyEvent.KEYCODE_ALT_LEFT,
            android.view.KeyEvent.KEYCODE_ALT_RIGHT -> altDown = true
            android.view.KeyEvent.KEYCODE_CTRL_LEFT,
            android.view.KeyEvent.KEYCODE_CTRL_RIGHT -> ctrlDown = true
            android.view.KeyEvent.KEYCODE_W,
            android.view.KeyEvent.KEYCODE_A,
            android.view.KeyEvent.KEYCODE_S,
            android.view.KeyEvent.KEYCODE_D -> {
                if (!pressed.contains(keyCode)) pressed.add(keyCode)
                if (socdPriority == "last") {
                    when (keyCode) {
                        android.view.KeyEvent.KEYCODE_W ->
                            pressed.remove(android.view.KeyEvent.KEYCODE_S)
                        android.view.KeyEvent.KEYCODE_S ->
                            pressed.remove(android.view.KeyEvent.KEYCODE_W)
                        android.view.KeyEvent.KEYCODE_A ->
                            pressed.remove(android.view.KeyEvent.KEYCODE_D)
                        android.view.KeyEvent.KEYCODE_D ->
                            pressed.remove(android.view.KeyEvent.KEYCODE_A)
                    }
                }
                if (rampStartAt == 0L) rampStartAt = android.os.SystemClock.uptimeMillis()
                decelStartAt = 0L
            }
        }
    }

    fun onKeyUp(keyCode: Int) {
        when (keyCode) {
            android.view.KeyEvent.KEYCODE_SHIFT_LEFT,
            android.view.KeyEvent.KEYCODE_SHIFT_RIGHT -> shiftDown = false
            android.view.KeyEvent.KEYCODE_ALT_LEFT,
            android.view.KeyEvent.KEYCODE_ALT_RIGHT -> altDown = false
            android.view.KeyEvent.KEYCODE_CTRL_LEFT,
            android.view.KeyEvent.KEYCODE_CTRL_RIGHT -> ctrlDown = false
            android.view.KeyEvent.KEYCODE_W,
            android.view.KeyEvent.KEYCODE_A,
            android.view.KeyEvent.KEYCODE_S,
            android.view.KeyEvent.KEYCODE_D -> {
                pressed.remove(keyCode)
                if (pressed.isEmpty() && decelStartAt == 0L)
                    decelStartAt = android.os.SystemClock.uptimeMillis()
            }
        }
    }

    fun reset() {
        pressed.clear()
        shiftDown = false
        altDown = false
        ctrlDown = false
        rampStartAt = 0L
        decelStartAt = 0L
        lastMag = 0f
    }

    fun computeAxes(): Pair<Float, Float> {
        if (imeVisible || pressed.isEmpty()) {
            if (decelStartAt > 0L) {
                val el = android.os.SystemClock.uptimeMillis() - decelStartAt
                val k = (1f - el.toFloat() / decelMs.toFloat()).coerceIn(0f, 1f)
                if (k <= 0f) { lastMag = 0f; return 0f to 0f }
                return 0f to 0f
            }
            return 0f to 0f
        }
        var dx = 0f
        var dy = 0f
        for (k in pressed) {
            when (k) {
                android.view.KeyEvent.KEYCODE_W -> dy -= 1f
                android.view.KeyEvent.KEYCODE_S -> dy += 1f
                android.view.KeyEvent.KEYCODE_A -> dx -= 1f
                android.view.KeyEvent.KEYCODE_D -> dx += 1f
            }
        }
        val mag = sqrt(dx * dx + dy * dy)
        if (mag > 0.0001f) { dx /= mag; dy /= mag }

        var mult = 1f
        if (shiftDown && shiftSprint) mult = sprintMul
        else if (ctrlDown) mult = slowWalkMul

        val rampK = if (rampStartAt > 0L) {
            val el = android.os.SystemClock.uptimeMillis() - rampStartAt
            (el.toFloat() / rampUpMs.toFloat()).coerceIn(0f, 1f)
        } else 1f

        val finalMag = mult * rampK
        lastMag = finalMag
        return (dx * finalMag) to (dy * finalMag)
    }

    fun isShiftDown(): Boolean = shiftDown
    fun isAltDown(): Boolean = altDown
    fun isCtrlDown(): Boolean = ctrlDown
    fun currentMagnitude(): Float = lastMag
    fun pressedLabels(): String {
        if (pressed.isEmpty()) return "-"
        val sb = StringBuilder()
        for (k in pressed) {
            val s = when (k) {
                android.view.KeyEvent.KEYCODE_W -> "W"
                android.view.KeyEvent.KEYCODE_A -> "A"
                android.view.KeyEvent.KEYCODE_S -> "S"
                android.view.KeyEvent.KEYCODE_D -> "D"
                else -> "?"
            }
            sb.append(s)
        }
        if (shiftDown) sb.append("+SH")
        if (ctrlDown) sb.append("+CT")
        return sb.toString()
    }

    fun pressedSet(): List<Int> = pressed.toList()
    fun absMag(): Float = abs(lastMag)
}
""")

# =========================================================
# 8) KeyEventBus (singleton)
# =========================================================
print("\n[8/12] KeyEventBus.kt (ponte entre AccessibilityService e Tools)...")
wf(f"{KT}/KeyEventBus.kt", r"""package com.vnzmouse.pro

object KeyEventBus {
    interface Listener { fun onKey(keyCode: Int, down: Boolean): Boolean }
    private val listeners = mutableListOf<Listener>()

    @Volatile var imeVisible: Boolean = false

    fun register(l: Listener) { if (!listeners.contains(l)) listeners.add(l) }
    fun unregister(l: Listener) { listeners.remove(l) }

    fun dispatch(keyCode: Int, down: Boolean): Boolean {
        var consumed = false
        val snapshot = listeners.toList()
        for (l in snapshot) {
            if (l.onKey(keyCode, down)) consumed = true
        }
        return consumed
    }
}
""")

# =========================================================
# 9) MacroRecorder
# =========================================================
print("\n[9/12] MacroRecorder.kt (REC + loop + variance + Base64)...")
wf(f"{KT}/MacroRecorder.kt", r"""package com.vnzmouse.pro

import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.util.Base64
import kotlin.random.Random

class MacroRecorder {

    var recording: Boolean = false
        private set
    var playing: Boolean = false
        private set
    var progressPercent: Int = 0
        private set

    private val actions = mutableListOf<MacroAction>()
    private var startAt = 0L
    private val mainHandler = Handler(Looper.getMainLooper())

    var lastMacro: Macro? = null

    fun startRecording() {
        if (recording || playing) return
        recording = true
        actions.clear()
        startAt = SystemClock.uptimeMillis()
    }

    fun stopRecording(name: String = "Macro_${System.currentTimeMillis()}"): Macro? {
        if (!recording) return null
        recording = false
        val m = Macro(name, actions.toMutableList())
        lastMacro = m
        return m
    }

    fun recordTap(x: Float, y: Float, dwellMs: Long) {
        if (!recording) return
        actions.add(MacroAction("tap", SystemClock.uptimeMillis() - startAt,
            x = x, y = y, durationMs = dwellMs))
    }

    fun recordSwipe(x1: Float, y1: Float, x2: Float, y2: Float, durMs: Long) {
        if (!recording) return
        actions.add(MacroAction("swipe", SystemClock.uptimeMillis() - startAt,
            x = x1, y = y1, x2 = x2, y2 = y2, durationMs = durMs))
    }

    fun recordKey(keyCode: Int) {
        if (!recording) return
        actions.add(MacroAction("key", SystemClock.uptimeMillis() - startAt, keyCode = keyCode))
    }

    fun clear() { actions.clear(); progressPercent = 0 }

    fun play(
        macro: Macro,
        injector: ShizukuTouchInjector,
        onDone: () -> Unit
    ) {
        if (playing || macro.actions.isEmpty()) { onDone(); return }
        playing = true
        progressPercent = 0
        val sorted = macro.actions.sortedBy { it.tMs }
        val totalMs = sorted.lastOrNull()?.tMs ?: 0L

        fun runLoop(loopIdx: Int) {
            if (!playing) { onDone(); return }
            if (macro.loopCount >= 0 && loopIdx >= macro.loopCount) {
                playing = false
                progressPercent = 100
                onDone()
                return
            }
            var i = 0
            fun execNext() {
                if (!playing) { onDone(); return }
                if (i >= sorted.size) { runLoop(loopIdx + 1); return }
                val a = sorted[i]
                val nextT = if (i + 1 < sorted.size) sorted[i + 1].tMs else a.tMs
                val gap = (nextT - a.tMs) / macro.speedMul
                val jitter = Random.nextLong(0L, (macro.varianceMs + 1).coerceAtLeast(1L))
                when (a.type) {
                    "tap" -> injector.tap(a.x, a.y)
                    "swipe" -> injector.swipe(a.x, a.y, a.x2, a.y2, a.durationMs)
                    "key" -> injector.keyTap(a.keyCode)
                }
                progressPercent = ((i + 1) * 100 / sorted.size).coerceIn(0, 100)
                i++
                mainHandler.postDelayed({ execNext() }, (gap + jitter).coerceAtLeast(1L))
            }
            if (totalMs == 0L) { execNext(); return }
            execNext()
        }
        runLoop(0)
    }

    fun stop() {
        playing = false
        progressPercent = 0
    }

    fun exportBase64(macro: Macro): String = try {
        Base64.encodeToString(macro.toJson().toByteArray(Charsets.UTF_8),
            Base64.NO_WRAP)
    } catch (_: Throwable) { "" }

    fun importBase64(s: String): Macro? = try {
        val decoded = String(Base64.decode(s, Base64.NO_WRAP), Charsets.UTF_8)
        Macro.fromJson(decoded)
    } catch (_: Throwable) { null }

    fun timelinePreview(macro: Macro): String {
        val sb = StringBuilder()
        macro.actions.take(12).forEach { a ->
            sb.append("[").append(a.tMs).append("ms] ")
              .append(a.type)
            if (a.type == "tap") sb.append(" (").append(a.x.toInt()).append(",")
                .append(a.y.toInt()).append(")")
            if (a.type == "key") sb.append(" K").append(a.keyCode)
            sb.append("\n")
        }
        if (macro.actions.size > 12) sb.append("... +").append(macro.actions.size - 12)
        return sb.toString()
    }
}
""")

# =========================================================
# 10) DraggableToolView
# =========================================================
print("\n[10/12] DraggableToolView.kt (janela arrastável + executor)...")
wf(f"{KT}/DraggableToolView.kt", r"""package com.vnzmouse.pro

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.SystemClock
import android.view.Gravity
import android.view.KeyEvent
import android.view.LayoutInflater
import android.view.MotionEvent
import android.view.View
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import kotlin.math.abs
import kotlin.random.Random

@SuppressLint("ViewConstructor")
class DraggableToolView(
    context: Context,
    val config: ToolConfig,
    private val editorMode: () -> Boolean,
    private val onRemove: (DraggableToolView) -> Unit,
    private val onUpdatePos: (DraggableToolView) -> Unit
) : FrameLayout(context), KeyEventBus.Listener {

    private lateinit var titleBar: LinearLayout
    private lateinit var tvTitle: TextView
    private lateinit var tvKey: TextView
    private lateinit var tvConfig: TextView
    private lateinit var bodySurface: View

    private var turboHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private var turboRunning = false
    private var holdRunning = false
    private var holdStartAt = 0L

    private var downX = 0f
    private var downY = 0f
    private var winX = 0
    private var winY = 0
    private var dragging = false

    init {
        inflateUi()
        bindDrag()
        bindClick()
        KeyEventBus.register(this)
    }

    private fun inflateUi() {
        val v = LayoutInflater.from(context).inflate(R.layout.editor_tool_window, this, false)
        addView(v)
        titleBar = v.findViewById(R.id.toolTitleBar)
        tvTitle = v.findViewById(R.id.toolTitle)
        tvKey = v.findViewById(R.id.toolKey)
        tvConfig = v.findViewById(R.id.toolConfig)
        v.findViewById<TextView>(R.id.toolClose).setOnClickListener {
            onRemove(this)
        }
        tvTitle.text = config.type.label
        tvKey.text = keyLabel(config.keyBinding)
        refreshConfigLabel()

        bodySurface = View(context).apply {
            setBackgroundColor(Color.parseColor("#33202028"))
        }
        val sz = config.radius * 2
        val lp = LinearLayout.LayoutParams(sz, sz)
        lp.gravity = Gravity.CENTER
        addView(bodySurface, lp)
    }

    private fun keyLabel(k: Int): String = try {
        if (k == 0) "-" else KeyEvent.keyCodeToString(k).replace("KEYCODE_", "")
    } catch (_: Throwable) { "-" }

    private fun refreshConfigLabel() {
        val extra = StringBuilder()
        config.extra.forEach { (k, v) -> extra.append(k).append("=").append(v.toInt()).append(" ") }
        tvConfig.text = "X:${config.x} Y:${config.y} R:${config.radius} $extra"
    }

    private fun bindDrag() {
        titleBar.setOnTouchListener { _, e ->
            if (!editorMode() || EditorState.lockLayout) return@setOnTouchListener false
            when (e.action) {
                MotionEvent.ACTION_DOWN -> {
                    downX = e.rawX; downY = e.rawY
                    winX = config.x; winY = config.y
                    dragging = true
                    EditorState.draggingTool = this
                    EditorState.dragCenterX = config.x + config.radius.toFloat()
                    EditorState.dragCenterY = config.y + config.radius.toFloat()
                    true
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = (e.rawX - downX).toInt()
                    val dy = (e.rawY - downY).toInt()
                    var nx = winX + dx
                    var ny = winY + dy
                    if (EditorState.snapToGrid) {
                        val g = EditorState.snapGridSize.coerceAtLeast(4)
                        nx = (nx / g) * g
                        ny = (ny / g) * g
                    }
                    config.x = nx.coerceAtLeast(0)
                    config.y = ny.coerceAtLeast(0)
                    EditorState.dragCenterX = config.x + config.radius.toFloat()
                    EditorState.dragCenterY = config.y + config.radius.toFloat()
                    refreshConfigLabel()
                    onUpdatePos(this)
                    true
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    dragging = false
                    EditorState.draggingTool = null
                    onUpdatePos(this)
                    true
                }
                else -> false
            }
        }
    }

    private fun bindClick() {
        bodySurface.setOnTouchListener { _, e ->
            if (editorMode() || !bodySurface.isEnabled) return@setOnTouchListener false
            handleGameTouch(e)
            true
        }
    }

    private fun handleGameTouch(e: MotionEvent) {
        val inj = EngineState.injector ?: return
        when (config.type) {
            ToolType.TAP -> if (e.action == MotionEvent.ACTION_DOWN) inj.tap(e.rawX, e.rawY)
            ToolType.SWIPE -> if (e.action == MotionEvent.ACTION_UP)
                inj.swipe(config.x.toFloat(), config.y.toFloat(), e.rawX, e.rawY, 220L)
            ToolType.AIM_PAN -> {
                if (e.action == MotionEvent.ACTION_MOVE) {
                    val rawDx = e.x - (config.radius.toFloat())
                    val rawDy = e.y - (config.radius.toFloat())
                    val ads = config.extra["ads"] ?: 0f > 0.5f
                    val (dx, dy) = EngineState.aimEngine.computeDelta(rawDx, rawDy, ads)
                    inj.swipe(config.x + config.radius.toFloat(), config.y + config.radius.toFloat(),
                        config.x + config.radius.toFloat() + dx,
                        config.y + config.radius.toFloat() + dy, 16L)
                }
            }
            ToolType.FIRE_L, ToolType.FIRE_R -> when (e.action) {
                MotionEvent.ACTION_DOWN -> inj.tap(e.rawX, e.rawY)
                else -> { }
            }
            else -> if (e.action == MotionEvent.ACTION_DOWN) inj.tap(e.rawX, e.rawY)
        }
    }

    override fun onKey(keyCode: Int, down: Boolean): Boolean {
        if (editorMode()) return false
        if (config.type == ToolType.DPAD) return handleWasd(keyCode, down)
        if (config.keyBinding != 0 && keyCode == config.keyBinding) {
            return runAction(down)
        }
        return false
    }

    private fun handleWasd(keyCode: Int, down: Boolean): Boolean {
        if (keyCode != KeyEvent.KEYCODE_W && keyCode != KeyEvent.KEYCODE_A &&
            keyCode != KeyEvent.KEYCODE_S && keyCode != KeyEvent.KEYCODE_D &&
            keyCode != KeyEvent.KEYCODE_SHIFT_LEFT && keyCode != KeyEvent.KEYCODE_SHIFT_RIGHT &&
            keyCode != KeyEvent.KEYCODE_CTRL_LEFT && keyCode != KeyEvent.KEYCODE_CTRL_RIGHT)
            return false
        if (down) EngineState.wasdEngine.onKeyDown(keyCode)
        else EngineState.wasdEngine.onKeyUp(keyCode)
        val inj = EngineState.injector ?: return true
        val (dx, dy) = EngineState.wasdEngine.computeAxes()
        if (abs(dx) < 0.01f && abs(dy) < 0.01f) return true
        val cx = config.x + config.radius.toFloat()
        val cy = config.y + config.radius.toFloat()
        val swipeLen = config.radius * 0.9f
        inj.swipe(cx, cy, cx + dx * swipeLen, cy + dy * swipeLen, 40L)
        return true
    }

    private fun runAction(down: Boolean): Boolean {
        val inj = EngineState.injector ?: return true
        when (config.type) {
            ToolType.TAP -> if (down) inj.tap(
                config.x + config.radius.toFloat(),
                config.y + config.radius.toFloat()
            )
            ToolType.TURBO -> if (down) startTurbo(inj) else stopTurbo()
            ToolType.QUICK_SCOPE -> if (down) {
                inj.swipe(
                    config.x + config.radius.toFloat(),
                    config.y + config.radius.toFloat(),
                    config.x + config.radius.toFloat(),
                    config.y + config.radius.toFloat(),
                    20L
                )
            }
            ToolType.GELO_360 -> if (down) {
                val cx = config.x + config.radius.toFloat()
                val cy = config.y + config.radius.toFloat()
                val r = config.radius * 0.8f
                var angle = 0.0
                while (angle <= Math.PI * 2) {
                    val tx = cx + (kotlin.math.cos(angle) * r).toFloat()
                    val ty = cy + (kotlin.math.sin(angle) * r).toFloat()
                    inj.swipe(cx, cy, tx, ty, 18L)
                    angle += Math.PI / 6
                }
            }
            ToolType.GIRO_180 -> if (down) {
                val cx = config.x + config.radius.toFloat()
                val cy = config.y + config.radius.toFloat()
                inj.swipe(cx, cy, cx + config.radius * 2f, cy, 60L)
            }
            ToolType.DOUBLE_TAP -> if (down) {
                val cx = config.x + config.radius.toFloat()
                val cy = config.y + config.radius.toFloat()
                inj.tap(cx, cy); inj.tap(cx, cy)
            }
            ToolType.TOGGLE_HOLD -> toggleHold(inj)
            ToolType.TROCA_Q -> if (down) inj.keyTap(KeyEvent.KEYCODE_Q)
            ToolType.FIRE_L, ToolType.FIRE_R -> if (down)
                inj.tap(config.x + config.radius.toFloat(), config.y + config.radius.toFloat())
            ToolType.SCRIPT_MACRO -> if (down) {
                val m = EngineState.macroRecorder.lastMacro
                if (m != null) EngineState.macroRecorder.play(m, inj) { }
            }
            else -> { }
        }
        return true
    }

    private fun startTurbo(inj: ShizukuTouchInjector) {
        if (turboRunning) return
        turboRunning = true
        val interval = (config.extra["intervalMs"] ?: 50f).toLong().coerceAtLeast(20L)
        val r = object : Runnable {
            override fun run() {
                if (!turboRunning) return
                inj.tap(config.x + config.radius.toFloat(), config.y + config.radius.toFloat())
                turboHandler.postDelayed(this, interval + Random.nextLong(0, 8))
            }
        }
        turboHandler.post(r)
    }

    private fun stopTurbo() { turboRunning = false }

    private fun toggleHold(inj: ShizukuTouchInjector) {
        if (!holdRunning) {
            holdRunning = true
            holdStartAt = SystemClock.uptimeMillis()
            inj.tap(config.x + config.radius.toFloat(), config.y + config.radius.toFloat())
        } else {
            holdRunning = false
        }
    }

    fun dispose() {
        stopTurbo()
        holdRunning = false
        try { KeyEventBus.unregister(this) } catch (_: Throwable) {}
    }
}
""")

# =========================================================
# 11) EditorCanvasView + EditorState + EditorOverlay + KeystrokeOSD
# =========================================================
print("\n[11/12] EditorCanvasView.kt + EditorState.kt + EditorOverlay.kt + KeystrokeOSD.kt...")

wf(f"{KT}/EditorState.kt", r"""package com.vnzmouse.pro

object EditorState {
    var snapToGrid: Boolean = true
    var snapGridSize: Int = 20
    var lockLayout: Boolean = false
    var humanizationRadius: Int = 60
    var cameraZone: Rect? = null
    var draggingTool: DraggableToolView? = null
    var dragCenterX: Float = 0f
    var dragCenterY: Float = 0f
    val undoStack = mutableListOf<String>()

    data class Rect(val left: Int, val top: Int, val right: Int, val bottom: Int)

    fun pushUndo(action: String) {
        undoStack.add(action)
        if (undoStack.size > 30) undoStack.removeAt(0)
    }

    fun popUndo(): String? {
        if (undoStack.isEmpty()) return null
        return undoStack.removeAt(undoStack.size - 1)
    }
}
""")

wf(f"{KT}/EditorCanvasView.kt", r"""package com.vnzmouse.pro

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.DashPathEffect
import android.graphics.Paint
import android.view.View

class EditorCanvasView(context: Context) : View(context) {

    private val gridPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#22E60012")
        strokeWidth = 1f
    }
    private val circlePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#AAE60012")
        style = Paint.Style.STROKE
        strokeWidth = 3f
        pathEffect = DashPathEffect(floatArrayOf(12f, 8f), 0f)
    }
    private val zonePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#88E60012")
        style = Paint.Style.STROKE
        strokeWidth = 4f
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (EditorState.snapToGrid) {
            val g = EditorState.snapGridSize.coerceAtLeast(4)
            var x = 0
            while (x < width) { canvas.drawLine(x.toFloat(), 0f, x.toFloat(), height.toFloat(), gridPaint); x += g }
            var y = 0
            while (y < height) { canvas.drawLine(0f, y.toFloat(), width.toFloat(), y.toFloat(), gridPaint); y += g }
        }
        val zone = EditorState.cameraZone
        if (zone != null) {
            canvas.drawRect(zone.left.toFloat(), zone.top.toFloat(),
                zone.right.toFloat(), zone.bottom.toFloat(), zonePaint)
        }
        val drag = EditorState.draggingTool
        if (drag != null) {
            canvas.drawCircle(EditorState.dragCenterX, EditorState.dragCenterY,
                EditorState.humanizationRadius.toFloat(), circlePaint)
        }
        postInvalidateOnAnimation()
    }
}
""")

wf(f"{KT}/EditorOverlay.kt", r"""package com.vnzmouse.pro

import android.content.Context
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.Typeface
import android.provider.Settings
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

class EditorOverlay(private val context: Context) {

    private val tools = mutableListOf<DraggableToolView>()
    private var attached = false
    private var canvasView: EditorCanvasView? = null
    private var toolbarView: LinearLayout? = null
    private var rootContainer: FrameLayout? = null
    private var wm: WindowManager? = null
    private var rootLp: WindowManager.LayoutParams? = null

    fun isAttached(): Boolean = attached

    fun attach(windowManager: WindowManager) {
        if (attached) return
        if (!Settings.canDrawOverlays(context)) {
            Toast.makeText(context, "Overlay n\u00E3o autorizado.", Toast.LENGTH_SHORT).show()
            return
        }
        wm = windowManager
        val root = FrameLayout(context)
        val cv = EditorCanvasView(context)
        root.addView(cv, ViewGroup.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT
        ))
        canvasView = cv

        val toolbar = buildToolbar()
        val tbLp = FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.WRAP_CONTENT,
            ViewGroup.LayoutParams.WRAP_CONTENT
        )
        tbLp.gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL
        tbLp.topMargin = 20
        root.addView(toolbar, tbLp)
        toolbarView = toolbar

        tools.forEach { t ->
            if (t.parent == null) root.addView(t)
        }

        val lp = WindowManager.LayoutParams(
            WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        )
        lp.gravity = Gravity.TOP or Gravity.START
        try {
            windowManager.addView(root, lp)
            rootContainer = root
            rootLp = lp
            attached = true
        } catch (_: Throwable) {}
    }

    fun detach() {
        val w = wm ?: return
        rootContainer?.let { try { w.removeView(it) } catch (_: Throwable) {} }
        tools.forEach { t ->
            t.parent?.let { p -> (p as? ViewGroup)?.removeView(t) }
            t.dispose()
        }
        rootContainer = null
        canvasView = null
        toolbarView = null
        attached = false
    }

    fun addTool(type: ToolType) {
        val inj = EngineState.injector ?: return
        val cfg = ToolConfig(
            id = "tool_${System.currentTimeMillis()}",
            type = type,
            x = 200 + (tools.size % 4) * 120,
            y = 200 + (tools.size / 4) * 120,
            keyBinding = 0,
            radius = 60,
            extra = mutableMapOf()
        )
        val tv = DraggableToolView(context, cfg, { attached },
            onRemove = { t -> removeTool(t) },
            onUpdatePos = { _ -> }
        )
        tools.add(tv)
        EditorState.pushUndo("ADD ${type.name}")
        if (attached) {
            val sz = (cfg.radius * 2) + 40
            val lp = FrameLayout.LayoutParams(sz, sz)
            lp.leftMargin = cfg.x
            lp.topMargin = cfg.y
            rootContainer?.addView(tv, lp)
        }
        Toast.makeText(context, "Tool ${type.label} adicionada.", Toast.LENGTH_SHORT).show()
    }

    fun removeTool(t: DraggableToolView) {
        EditorState.pushUndo("REMOVE ${t.config.type.name}")
        t.parent?.let { p -> (p as? ViewGroup)?.removeView(t) }
        t.dispose()
        tools.remove(t)
    }

    fun undo() {
        val action = EditorState.popUndo() ?: return
        if (action.startsWith("ADD ")) {
            val last = tools.lastOrNull() ?: return
            last.parent?.let { p -> (p as? ViewGroup)?.removeView(last) }
            last.dispose()
            tools.remove(last)
        }
    }

    fun count(): Int = tools.size

    private fun buildToolbar(): LinearLayout {
        val scroll = HorizontalScrollView(context)
        val row = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            setBackgroundResource(R.drawable.bg_msi_panel)
            setPadding(12, 10, 12, 10)
        }
        for (t in ToolType.values()) {
            val b = TextView(context).apply {
                text = t.tag
                setTextColor(Color.parseColor("#F5F5F7"))
                setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f)
                typeface = Typeface.DEFAULT_BOLD
                setBackgroundResource(R.drawable.bg_msi_button_outline)
                setPadding(20, 14, 20, 14)
                setOnClickListener { addTool(t) }
            }
            val lp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
            lp.marginEnd = 6
            row.addView(b, lp)
        }
        val undoBtn = TextView(context).apply {
            text = "\u21B6"
            setTextColor(Color.parseColor("#E60012"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 16f)
            setTypeface(null, Typeface.BOLD)
            setBackgroundResource(R.drawable.bg_msi_button_outline)
            setPadding(18, 10, 18, 10)
            setOnClickListener { undo() }
        }
        val lpUndo = LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.WRAP_CONTENT,
            ViewGroup.LayoutParams.WRAP_CONTENT
        )
        lpUndo.marginStart = 10
        row.addView(undoBtn, lpUndo)

        val lockBtn = TextView(context).apply {
            text = if (EditorState.lockLayout) "\uD83D\uDD12" else "\uD83D\uDD13"
            setTextColor(Color.parseColor("#F5F5F7"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f)
            setBackgroundResource(R.drawable.bg_msi_button_outline)
            setPadding(18, 10, 18, 10)
            setOnClickListener {
                EditorState.lockLayout = !EditorState.lockLayout
                text = if (EditorState.lockLayout) "\uD83D\uDD12" else "\uD83D\uDD13"
            }
        }
        val lpLock = LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.WRAP_CONTENT,
            ViewGroup.LayoutParams.WRAP_CONTENT
        )
        lpLock.marginStart = 6
        row.addView(lockBtn, lpLock)

        scroll.addView(row)
        return row
    }
}
""")

wf(f"{KT}/KeystrokeOSD.kt", r"""package com.vnzmouse.pro

import android.content.Context
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.Typeface
import android.provider.Settings
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView

class KeystrokeOSD(private val context: Context) : KeyEventBus.Listener {

    private var attached = false
    private var wm: WindowManager? = null
    private var root: LinearLayout? = null
    private var lp: WindowManager.LayoutParams? = null
    private val active = mutableListOf<Int>()

    fun attach(windowManager: WindowManager) {
        if (attached) return
        if (!Settings.canDrawOverlays(context)) return
        wm = windowManager
        val box = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            setBackgroundResource(R.drawable.bg_hud_badge)
            setPadding(14, 8, 14, 8)
        }
        val p = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE,
            PixelFormat.TRANSLUCENT
        )
        p.gravity = Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL
        p.y = 80
        try {
            windowManager.addView(box, p)
            root = box
            lp = p
            attached = true
            KeyEventBus.register(this)
        } catch (_: Throwable) {}
    }

    fun detach() {
        KeyEventBus.unregister(this)
        root?.let { v -> wm?.let { w -> try { w.removeView(v) } catch (_: Throwable) {} } }
        root = null
        attached = false
    }

    override fun onKey(keyCode: Int, down: Boolean): Boolean {
        if (!attached) return false
        if (!isTracked(keyCode)) return false
        if (down) { if (!active.contains(keyCode)) active.add(keyCode) }
        else active.remove(keyCode)
        render()
        return false
    }

    private fun isTracked(k: Int): Boolean {
        return k in listOf(
            android.view.KeyEvent.KEYCODE_W,
            android.view.KeyEvent.KEYCODE_A,
            android.view.KeyEvent.KEYCODE_S,
            android.view.KeyEvent.KEYCODE_D,
            android.view.KeyEvent.KEYCODE_SHIFT_LEFT,
            android.view.KeyEvent.KEYCODE_SHIFT_RIGHT,
            android.view.KeyEvent.KEYCODE_CTRL_LEFT,
            android.view.KeyEvent.KEYCODE_CTRL_RIGHT,
            android.view.KeyEvent.KEYCODE_ALT_LEFT,
            android.view.KeyEvent.KEYCODE_ALT_RIGHT
        )
    }

    private fun render() {
        val r = root ?: return
        r.removeAllViews()
        if (active.isEmpty()) {
            val tv = TextView(context).apply {
                text = "KEYS: -"
                setTextColor(Color.parseColor("#9A9AA2"))
                setTextSize(TypedValue.COMPLEX_UNIT_SP, 10f)
                typeface = Typeface.MONOSPACE
            }
            r.addView(tv)
            return
        }
        for (k in active) {
            val label = android.view.KeyEvent.keyCodeToString(k)
                .replace("KEYCODE_", "").replace("_LEFT", "").replace("_RIGHT", "")
            val tv = TextView(context).apply {
                text = label
                setTextColor(Color.parseColor("#E60012"))
                setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f)
                typeface = Typeface.DEFAULT_BOLD
                setPadding(10, 4, 10, 4)
            }
            val l = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
            l.marginEnd = 4
            r.addView(tv, l)
        }
    }

    fun isAttached(): Boolean = attached
}
""")

# =========================================================
# 12) EngineState (singleton)
# =========================================================
print("\n[12/12] EngineState.kt + patches...")
wf(f"{KT}/EngineState.kt", r"""package com.vnzmouse.pro

object EngineState {
    var prefs: PrefsHelper? = null
    var humanizer: TouchHumanizer? = null
    var injector: ShizukuTouchInjector? = null
    val aimEngine: AimEngine = AimEngine()
    val wasdEngine: WasdEngine = WasdEngine()
    val macroRecorder: MacroRecorder = MacroRecorder()
    var editorOverlay: EditorOverlay? = null
    var keystrokeOsd: KeystrokeOSD? = null
    var editorMode: Boolean = false
}
""")

# =========================================================
# PATCH PrefsHelper (Aim / Wasd / Macro / Editor)
# =========================================================
print("\n[~] PrefsHelper.kt :: add Aim/Wasd/Macro/Editor settings...")
prefs_p = f"{KT}/PrefsHelper.kt"
prefs = read(prefs_p)
if "aimSensitivityX" not in prefs:
    insertion = r"""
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

    fun fetchGameList(): List<String> {"""
    prefs = prefs.replace("    fun fetchGameList(): List<String> {", insertion, 1)
    write(prefs_p, prefs)
    print("  [~] PrefsHelper.kt patched (+aim/wasd/macro/editor)")
else:
    print("  [=] PrefsHelper já estendido (skip)")

# =========================================================
# PATCH KeyInterceptorService (dispatch para KeyEventBus + IME)
# =========================================================
print("\n[~] KeyInterceptorService.kt :: dispatch para KeyEventBus + IME detect...")
ki_p = f"{KT}/KeyInterceptorService.kt"
ki = read(ki_p)
if "KeyEventBus.dispatch" not in ki:
    ki = ki.replace(
        "    override fun onAccessibilityEvent(event: AccessibilityEvent?) {\n        // Nao usamos eventos de janela; apenas o filtro de teclas.\n    }",
        r"""    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        val e = event ?: return
        if (e.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) {
            val pkg = e.packageName?.toString() ?: ""
            val cls = e.className?.toString() ?: ""
            val combined = (pkg + " " + cls).lowercase()
            val isIme = combined.contains("inputmethod") ||
                combined.contains("ime") ||
                combined.contains("keyboard") ||
                combined.contains("gboard") ||
                combined.contains("swiftkey")
            KeyEventBus.imeVisible = isIme
            EngineState.wasdEngine.imeVisible = isIme
        }
    }""",
        1,
    )
    ki = ki.replace(
        "        if (!isMaster && !isHotCtrlShift && !isF11 && !isEsc) return false",
        r"""        try { KeyEventBus.dispatch(e.keyCode, true) } catch (_: Throwable) {}
        if (!isMaster && !isHotCtrlShift && !isF11 && !isEsc) return false""",
        1,
    )
    ki = ki.replace(
        "    override fun onKeyEvent(event: KeyEvent?): Boolean {",
        r"""    override fun onKeyEvent(event: KeyEvent?): Boolean {
        try { event?.let { if (it.action == KeyEvent.ACTION_UP) KeyEventBus.dispatch(it.keyCode, false) } } catch (_: Throwable) {}""",
        1,
    )
    write(ki_p, ki)
    print("  [~] KeyInterceptorService.kt patched (KeyEventBus + IME)")
else:
    print("  [=] KeyInterceptorService já patchado (skip)")

# =========================================================
# PATCH OverlayService (EngineState + editor + wasd dispatch + osd)
# =========================================================
print("\n[~] OverlayService.kt :: EngineState + editor + WASD + OSD...")
ov_p = f"{KT}/OverlayService.kt"
ov = read(ov_p)

if "EngineState" not in ov:
    ov = ov.replace(
        "        injector = ShizukuTouchInjector(humanizer)",
        r"""        injector = ShizukuTouchInjector(humanizer)
        EngineState.prefs = prefs
        EngineState.humanizer = humanizer
        EngineState.injector = injector
        applyEngineSettings()""",
        1,
    )
    ov = ov.replace(
        "        startForegroundCompat()\n        addBubble()",
        r"""        startForegroundCompat()
        EngineState.editorOverlay = EditorOverlay(this)
        EngineState.keystrokeOsd = KeystrokeOSD(this)
        if (prefs.feedbackHaptic) { /* haptic */ }
        addBubble()""",
        1,
    )
    # dispatch key events para WASD + tools
    ov = ov.replace(
        "    fun onGlobalKey(keyCode: Int, ctrlDown: Boolean, shiftDown: Boolean): Boolean {",
        r"""    private fun applyEngineSettings() {
        val aim = EngineState.aimEngine
        aim.sensitivityX = prefs.aimSensitivityX
        aim.sensitivityY = prefs.aimSensitivityY
        aim.sensitivityUp = prefs.aimSensUp
        aim.sensitivityDown = prefs.aimSensDown
        aim.sensitivityLeft = prefs.aimSensLeft
        aim.sensitivityRight = prefs.aimSensRight
        aim.yBoostFactor = prefs.aimYBoost
        aim.jCurveEnabled = prefs.aimJCurve
        aim.deadZone = prefs.aimDeadZone
        aim.flickCap = prefs.aimFlickCap
        aim.adsMultiplier = prefs.aimAdsMul
        aim.rawInput = prefs.aimRawInput
        aim.tweaks = prefs.aimTweaks
        aim.edpi = prefs.aimEdpi

        val w = EngineState.wasdEngine
        w.rampUpMs = prefs.wasdRampUpMs
        w.decelMs = prefs.wasdDecelMs
        w.shiftSprint = prefs.wasdShiftSprint
        w.sprintMul = prefs.wasdSprintMul
        w.slowWalkMul = prefs.wasdSlowWalkMul
        w.socdPriority = prefs.wasdSocdPriority

        EditorState.snapToGrid = prefs.snapToGrid
        EditorState.snapGridSize = prefs.snapGridSize
        EditorState.lockLayout = prefs.lockLayout
        EditorState.humanizationRadius = prefs.humanizationRadius

        val mr = EngineState.macroRecorder
        mr.lastMacro?.let {
            it.loopCount = prefs.macroLoopCount
            it.speedMul = prefs.macroSpeedMul
            it.varianceMs = prefs.macroVarianceMs
        }
    }

    fun showEditor() {
        if (EngineState.editorMode) return
        val eo = EngineState.editorOverlay ?: return
        eo.attach(wm)
        EngineState.editorMode = true
        if (!(EngineState.keystrokeOsd?.isAttached() ?: false)) {
            EngineState.keystrokeOsd?.attach(wm)
        }
        Toast.makeText(this, "EDITOR ON  \u00B7  Ctrl+Shift+A para sair", Toast.LENGTH_SHORT).show()
    }

    fun hideEditor() {
        if (!EngineState.editorMode) return
        val eo = EngineState.editorOverlay ?: return
        eo.detach()
        EngineState.editorMode = false
        Toast.makeText(this, "EDITOR OFF", Toast.LENGTH_SHORT).show()
    }

    private fun toggleEditor() {
        if (EngineState.editorMode) hideEditor() else showEditor()
    }

    fun onGlobalKey(keyCode: Int, ctrlDown: Boolean, shiftDown: Boolean): Boolean {""",
        1,
    )
    # Ctrl+Shift+A agora abre editor real
    ov = ov.replace(
        '        if (ctrlDown && shiftDown && keyCode == KeyEvent.KEYCODE_A) {\n            Toast.makeText(this, "Editor: dispon\\u00EDvel na Etapa 3", Toast.LENGTH_SHORT).show()\n            return true\n        }',
        r"""        if (ctrlDown && shiftDown && keyCode == KeyEvent.KEYCODE_A) {
            toggleEditor()
            return true
        }""",
        1,
    )
    # no onDestroy, desanexa overlays extras
    ov = ov.replace(
        "        try { toneGen?.release() } catch (_: Throwable) {}",
        r"""        try { EngineState.editorOverlay?.detach() } catch (_: Throwable) {}
        try { EngineState.keystrokeOsd?.detach() } catch (_: Throwable) {}
        try { toneGen?.release() } catch (_: Throwable) {}""",
        1,
    )
    write(ov_p, ov)
    print("  [~] OverlayService.kt patched (editor + wasd + osd)")
else:
    print("  [=] OverlayService já patchado (skip)")

# =========================================================
# PATCH MainActivity (Controls expandido + Aim/WASD/Macro sliders)
# =========================================================
print("\n[~] MainActivity.kt :: expansão da aba Controls & Macros...")
ma_p = f"{KT}/MainActivity.kt"
ma = read(ma_p)

if "AIM ASSIST" not in ma:
    start = ma.find("    private fun buildControlsTab(): View {")
    end = ma.find("    private fun buildEngineTab(): View {")
    if start < 0 or end < 0:
        print("  [!] Não localizei buildControlsTab — pulando patch (usar estrutura original)")
    else:
        new_block = r'''    private fun buildControlsTab(): View {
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

'''
        ma = ma[:start] + new_block + ma[end:]
        write(ma_p, ma)
        print("  [~] MainActivity.kt patched (Controls expandido)")
else:
    print("  [=] MainActivity já expandido (skip)")

# =========================================================
# PATCH OverlayService :: import para OverlayService.ACTION_* no MainActivity
# =========================================================
print("\n[~] MainActivity.kt :: garantir import de ACTION constants...")
ma = read(ma_p)
if "ACTION_TOGGLE_HUD" in ma and "OverlayService" in ma:
    print("  [=] referência a OverlayService.ACTION_TOGGLE_HUD já presente (ok)")

print("\n" + "=" * 62)
print("  ETAPA 3 CONCLUÍDA  \u00B7  VnzMousePro v2.0.0-MSIPRO COMPLETO")
print("=" * 62)
print("\nArquivos criados/atualizados nesta etapa:")
print("  + ToolType.kt              (17 ferramentas)")
print("  + ToolConfig.kt            (serialização JSON)")
print("  + MacroModels.kt           (MacroAction + Macro)")
print("  + MacroRecorder.kt         (REC/REPLAY/Base64/loop/variance)")
print("  + AimEngine.kt             (Y-Boost curva J + EMA + deadZone + flickCap + eDPI)")
print("  + WasdEngine.kt            (Ramp-Up 15ms + Decel 12ms + SOCD + Sprint/Slow)")
print("  + KeyEventBus.kt           (ponte A11y -> Tools)")
print("  + DraggableToolView.kt     (janela arrastável + executor)")
print("  + EditorState.kt           (undo/snap/lock/camera)")
print("  + EditorCanvasView.kt      (grid + círculo + zona câmera)")
print("  + EditorOverlay.kt         (toolbar + FrameLayout root)")
print("  + KeystrokeOSD.kt          (OSD de teclas pressionadas)")
print("  + EngineState.kt           (singleton)")
print("  ~ PrefsHelper.kt           (+aim/wasd/macro/editor props)")
print("  ~ KeyInterceptorService.kt (+KeyEventBus dispatch + IME detect)")
print("  ~ OverlayService.kt        (+EngineState + editor toggle + WASD + OSD)")
print("  ~ MainActivity.kt          (+Controls expandido: Tools/Aim/WASD/Macro)")
print("\nPr\u00F3ximo passo:")
print("  cd ~/msi-pro/VnzMousePro && ./gradlew assembleDebug")
print("  (ou push para GitHub Actions)")
print("=" * 62)
