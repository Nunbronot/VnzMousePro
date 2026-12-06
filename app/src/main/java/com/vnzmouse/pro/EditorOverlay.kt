package com.vnzmouse.pro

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
