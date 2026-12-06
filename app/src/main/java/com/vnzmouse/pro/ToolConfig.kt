package com.vnzmouse.pro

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
