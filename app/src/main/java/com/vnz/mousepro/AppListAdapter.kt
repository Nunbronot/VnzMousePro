package com.vnz.mousepro

import android.content.pm.PackageManager
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

data class InstalledApp(val packageName: String, val label: String)

class AppListAdapter(
    private val pm: PackageManager,
    private var items: List<InstalledApp>,
    private val isInLibrary: (String) -> Boolean,
    private val onToggle: (InstalledApp, Boolean) -> Unit
) : RecyclerView.Adapter<AppListAdapter.VH>() {

    private var full: List<InstalledApp> = items

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val icon: ImageView = v.findViewById(R.id.imgAppIcon)
        val label: TextView = v.findViewById(R.id.txtAppLabel)
        val pkg: TextView = v.findViewById(R.id.txtAppPkg)
        val toggle: TextView = v.findViewById(R.id.btnToggle)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context).inflate(R.layout.item_app, parent, false)
        return VH(v)
    }
    override fun getItemCount() = items.size

    override fun onBindViewHolder(h: VH, position: Int) {
        val a = items[position]
        h.label.text = a.label
        h.pkg.text = a.packageName
        try { h.icon.setImageDrawable(pm.getApplicationIcon(a.packageName)) }
        catch (_: Throwable) { h.icon.setImageResource(R.drawable.ic_gamepad) }

        val inLib = isInLibrary(a.packageName)
        if (inLib) {
            h.toggle.text = "REMOVE"
            h.toggle.setBackgroundResource(R.drawable.bg_pill_green)
        } else {
            h.toggle.text = "ADD"
            h.toggle.setBackgroundResource(R.drawable.bg_pill_red)
        }
        h.toggle.setOnClickListener { onToggle(a, !inLib) }
    }

    fun filter(q: String) {
        items = if (q.isBlank()) full else full.filter {
            it.label.contains(q, true) || it.packageName.contains(q, true)
        }
        notifyDataSetChanged()
    }

    fun setData(list: List<InstalledApp>) { full = list; items = list; notifyDataSetChanged() }
}
