package com.vnzmouse.pro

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
