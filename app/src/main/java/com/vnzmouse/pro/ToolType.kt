package com.vnzmouse.pro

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
