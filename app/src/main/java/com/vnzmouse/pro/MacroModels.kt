package com.vnzmouse.pro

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
