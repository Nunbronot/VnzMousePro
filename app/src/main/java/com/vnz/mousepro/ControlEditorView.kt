package com.vnz.mousepro

import android.app.AlertDialog
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.drawable.GradientDrawable
import android.text.InputType
import android.util.TypedValue
import android.view.Gravity
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

class ControlEditorView(ctx: Context, private val renderer: ControlRenderer) : FrameLayout(ctx) {

    var onClose: (() -> Unit)? = null

    private val toolboxWidthPx = (210 * resources.displayMetrics.density).toInt()
    private val itemByType = listOf(
        ControlType.TAP to "Tap",
        ControlType.TURBO to "Turbo",
        ControlType.DPAD to "WASD",
        ControlType.AIM_PAN to "Aim Pan",
        ControlType.FIRE to "Fire",
        ControlType.FREE_LOOK to "Free Look",
        ControlType.SWIPE to "Swipe",
        ControlType.MACRO to "Macro",
        ControlType.CROSSHAIR_LOCK to "Lock"
    )

    private var draggingType: ControlType? = null
    private var draggingX = 0f; private var draggingY = 0f

    private val paintHover = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#33E60012"); style = Paint.Style.FILL
    }

    init {
        setBackgroundColor(Color.parseColor("#66000000"))
        buildToolbox()
        buildFooter()
        renderer.editMode = true
    }

    private fun buildToolbox() {
        val toolbox = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#E6111115"))
                cornerRadius = dp(14).toFloat()
                setStroke(2, Color.parseColor("#252530"))
            }
            setPadding(dp(10), dp(10), dp(10), dp(10))
        }
        val title = TextView(context).apply {
            text = "TOOLBOX"; setTextColor(Color.parseColor("#A0A0B0"))
            textSize = 10f; letterSpacing = 0.2f
        }
        toolbox.addView(title)

        val grid = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, dp(8), 0, 0)
        }
        for (i in itemByType.indices step 2) {
            val row = LinearLayout(context).apply { orientation = LinearLayout.HORIZONTAL }
            for (j in i until minOf(i + 2, itemByType.size)) {
                val (type, label) = itemByType[j]
                val card = LinearLayout(context).apply {
                    orientation = LinearLayout.VERTICAL
                    gravity = Gravity.CENTER
                    background = GradientDrawable().apply {
                        setColor(Color.parseColor("#141419")); cornerRadius = dp(10).toFloat()
                        setStroke(1, Color.parseColor("#252530"))
                    }
                    layoutParams = LinearLayout.android.widget.GridLayout.LayoutParams().apply { width = 0; height = dp(70); columnSpec = android.widget.GridLayout.spec(android.widget.GridLayout.UNDEFINED, 1f); setMargins(0, 0, dp(4), dp(4)) }
                    isClickable = true
                    setOnTouchListener { v, ev ->
                        when (ev.actionMasked) {
                            MotionEvent.ACTION_DOWN -> { draggingType = type; draggingX = ev.rawX; draggingY = ev.rawY; true }
                            MotionEvent.ACTION_MOVE -> { draggingX = ev.rawX; draggingY = ev.rawY; true }
                            MotionEvent.ACTION_UP -> {
                                if (draggingType != null) placeControl(type, ev.rawX, ev.rawY)
                                draggingType = null; true
                            }
                            else -> false
                        }
                    }
                }
                val tv = TextView(context).apply {
                    text = label; setTextColor(Color.WHITE); textSize = 10f
                    setTypeface(null, android.graphics.Typeface.BOLD)
                }
                card.addView(tv)
                row.addView(card)
            }
            grid.addView(row)
        }
        toolbox.addView(grid)

        val lp = LayoutParams(toolboxWidthPx, -2).apply {
            gravity = Gravity.END or Gravity.TOP
            topMargin = dp(60); rightMargin = dp(16)
        }
        addView(toolbox, lp)
    }

    private fun buildFooter() {
        val bar = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#E6111115")); cornerRadius = dp(14).toFloat()
                setStroke(2, Color.parseColor("#252530"))
            }
            setPadding(dp(14), dp(8), dp(8), dp(8))
        }
        fun mkBtn(text: String, onClick: () -> Unit): TextView = TextView(context).apply {
            this.text = text; setTextColor(Color.WHITE); textSize = 10f
            setTypeface(null, android.graphics.Typeface.BOLD)
            setPadding(dp(14), dp(8), dp(14), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#141419")); cornerRadius = dp(10).toFloat()
                setStroke(1, Color.parseColor("#252530"))
            }
            setOnClickListener { onClick() }
            layoutParams = LinearLayout.LayoutParams(-2, -2).apply { marginEnd = dp(6) }
        }
        bar.addView(mkBtn("Padrão") { renderer.save(); Toast.makeText(context, "Perfil Padrão", Toast.LENGTH_SHORT).show() })
        bar.addView(mkBtn("Custom 1") { Toast.makeText(context, "Perfil Custom 1", Toast.LENGTH_SHORT).show() })
        bar.addView(mkBtn("Custom 2") { Toast.makeText(context, "Perfil Custom 2", Toast.LENGTH_SHORT).show() })
        bar.addView(mkBtn("Export") { Toast.makeText(context, "Exportado", Toast.LENGTH_SHORT).show() })
        bar.addView(mkBtn("Import") { Toast.makeText(context, "Importado", Toast.LENGTH_SHORT).show() })
        val saveBtn = TextView(context).apply {
            text = "SALVAR"; setTextColor(Color.WHITE); textSize = 10f
            setTypeface(null, android.graphics.Typeface.BOLD)
            setPadding(dp(18), dp(8), dp(18), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#E60012")); cornerRadius = dp(10).toFloat()
            }
            setOnClickListener {
                renderer.save()
                renderer.editMode = false
                onClose?.invoke()
            }
        }
        bar.addView(saveBtn)

        val lp = LayoutParams(-2, -2).apply {
            gravity = Gravity.BOTTOM or Gravity.START
            bottomMargin = dp(16); leftMargin = dp(16)
        }
        addView(bar, lp)
    }

    private fun placeControl(type: ControlType, rawX: Float, rawY: Float) {
        val loc = IntArray(2); renderer.getLocationOnScreen(loc)
        val rx = (rawX - loc[0]) / renderer.width
        val ry = (rawY - loc[1]) / renderer.height
        if (rx < 0f || rx > 1f || ry < 0f || ry > 1f) return
        val c = ControlDef(type = type, x = rx, y = ry, label = "")
        renderer.getControls().add(c)
        renderer.invalidate()
        showCaptureKeyDialog(c)
    }

    private fun showCaptureKeyDialog(c: ControlDef) {
        val dlg = AlertDialog.Builder(context, android.R.style.Theme_Material_Dialog_NoActionBar).create()
        val root = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(20), dp(20), dp(20))
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#0F0F14")); cornerRadius = dp(14).toFloat()
                setStroke(2, Color.parseColor("#252530"))
            }
        }
        root.addView(TextView(context).apply {
            text = "Pressione qualquer tecla ou botão do mouse..."; setTextColor(Color.WHITE)
            textSize = 12f; setTypeface(null, android.graphics.Typeface.BOLD)
        })
        val info = TextView(context).apply {
            text = "aguardando input"; setTextColor(Color.parseColor("#A0A0B0")); textSize = 10f
            setPadding(0, dp(10), 0, dp(10))
        }
        root.addView(info)
        val btnDel = Button(context).apply {
            text = "Excluir componente"; setTextColor(Color.WHITE)
            background = GradientDrawable().apply { setColor(Color.parseColor("#8A0010")); cornerRadius = dp(10).toFloat() }
            setOnClickListener {
                renderer.getControls().removeAll { it.id == c.id }
                renderer.invalidate(); dlg.dismiss()
            }
        }
        root.addView(btnDel)

        val catcher = object : FrameLayout(context) {
            override fun dispatchKeyEvent(ev: KeyEvent): Boolean {
                if (ev.action == KeyEvent.ACTION_DOWN && ev.keyCode != KeyEvent.KEYCODE_BACK) {
                    c.keyCode = ev.keyCode
                    c.label = KeyEvent.keyCodeToString(ev.keyCode).replace("KEYCODE_", "")
                    info.text = "Atribuído: ${c.label}"
                    renderer.invalidate()
                    postDelayed({ dlg.dismiss() }, 250)
                    return true
                }
                return super.dispatchKeyEvent(ev)
            }
            override fun dispatchGenericMotionEvent(ev: MotionEvent): Boolean {
                val b = ev.buttonState
                if (b != 0) {
                    val mb = when {
                        b and MotionEvent.BUTTON_PRIMARY != 0 -> MotionEvent.BUTTON_PRIMARY
                        b and MotionEvent.BUTTON_SECONDARY != 0 -> MotionEvent.BUTTON_SECONDARY
                        b and MotionEvent.BUTTON_TERTIARY != 0 -> MotionEvent.BUTTON_TERTIARY
                        b and MotionEvent.BUTTON_BACK != 0 -> MotionEvent.BUTTON_BACK
                        b and MotionEvent.BUTTON_FORWARD != 0 -> MotionEvent.BUTTON_FORWARD
                        else -> 0
                    }
                    if (mb != 0) { c.mouseButton = mb; c.label = "M$mb"; info.text = "Mouse $mb"; renderer.invalidate(); postDelayed({ dlg.dismiss() }, 250); return true }
                }
                return super.dispatchGenericMotionEvent(ev)
            }
        }
        catcher.isFocusableInTouchMode = true
        root.addView(catcher, LayoutParams(1, 1))
        dlg.setView(root)
        dlg.show()
        catcher.requestFocus()
    }

    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()
}
