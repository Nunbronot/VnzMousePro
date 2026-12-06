package com.vnz.mousepro

import android.content.Context
import android.content.pm.PackageManager
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

data class GameItem(val packageName: String, val label: String)

class GameAdapter(
    private val context: Context,
    private val items: MutableList<GameItem>,
    private val onStart: (GameItem) -> Unit
) : RecyclerView.Adapter<GameAdapter.VH>() {

    private val pm: PackageManager = context.packageManager

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val imgBg: ImageView = v.findViewById(R.id.imgBg)
        val imgIcon: ImageView = v.findViewById(R.id.imgIcon)
        val txtName: TextView = v.findViewById(R.id.txtName)
        val btnStart: TextView = v.findViewById(R.id.btnStart)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context).inflate(R.layout.item_game, parent, false)
        return VH(v)
    }

    override fun getItemCount() = items.size

    override fun onBindViewHolder(h: VH, position: Int) {
        val g = items[position]
        h.txtName.text = g.label
        try {
            val icon = pm.getApplicationIcon(g.packageName)
            h.imgIcon.setImageDrawable(icon)
            h.imgBg.setImageDrawable(icon)
        } catch (_: Throwable) {
            h.imgIcon.setImageResource(R.drawable.ic_gamepad)
            h.imgBg.setImageResource(R.drawable.ic_gamepad)
        }
        h.btnStart.setOnClickListener { onStart(g) }
    }

    fun submit(list: List<GameItem>) {
        items.clear(); items.addAll(list); notifyDataSetChanged()
    }
}
