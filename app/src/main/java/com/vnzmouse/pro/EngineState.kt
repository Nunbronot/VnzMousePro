package com.vnzmouse.pro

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
