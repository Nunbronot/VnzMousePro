package com.vnz.mousepro

import java.util.UUID

enum class ControlType { TAP, TURBO, DPAD, AIM_PAN, FIRE, FREE_LOOK, SWIPE, MACRO, CROSSHAIR_LOCK }

data class MacroStep(
    var delayMs: Long = 20L,
    var x: Float = 0f,
    var y: Float = 0f,
    var action: String = "tap"
)

data class ControlDef(
    var id: String = UUID.randomUUID().toString(),
    var type: ControlType = ControlType.TAP,
    var x: Float = 0.15f,
    var y: Float = 0.5f,
    var size: Float = 60f,
    var label: String = "",
    var keyCode: Int = -1,
    var mouseButton: Int = -1,
    var sensitivityX: Float = 1f,
    var sensitivityY: Float = 1f,
    var turboMs: Int = 50,
    var swipeDx: Float = 200f,
    var swipeDy: Float = 0f,
    var swipeDurationMs: Int = 120,
    var dpadRadius: Float = 100f,
    var macroSteps: MutableList<MacroStep> = mutableListOf(),
    var macroSpeed: Float = 1f
)

data class Profile(
    var name: String = "Default",
    var controls: MutableList<ControlDef> = mutableListOf()
)

data class GameProfileBundle(
    var defaultProfile: Profile = Profile("Default"),
    var custom1: Profile = Profile("Custom 1"),
    var custom2: Profile = Profile("Custom 2"),
    var activeName: String = "Default",
    var rawInput: Boolean = true,
    var aimSensX: Float = 1f,
    var aimSensY: Float = 1f,
    var hudVisible: Boolean = true
) {
    fun active(): Profile = when (activeName) {
        "Custom 1" -> custom1
        "Custom 2" -> custom2
        else -> defaultProfile
    }
}
