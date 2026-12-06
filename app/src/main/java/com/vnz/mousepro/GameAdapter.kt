package com.vnz.mousepro

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

class GameAdapter(private val onClick: (GameInfo) -> Unit) :
    RecyclerView.Adapter<GameAdapter.VH>() {

    private var items: List<GameInfo> = emptyList()

    fun submitList(list: List<GameInfo>) {
        items = list
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_game, parent, false)
        return VH(v)
    }

    override fun onBindViewHolder(holder: VH, position: Int) =
        holder.bind(items[position])

    override fun getItemCount() = items.size

    inner class VH(itemView: View) : RecyclerView.ViewHolder(itemView) {
        private val ivIcon: ImageView = itemView.findViewById(R.id.ivGameIcon)
        private val tvName: TextView = itemView.findViewById(R.id.tvGameName)
        private val tvPkg:  TextView = itemView.findViewById(R.id.tvGamePackage)
        private val btnPlay: Button  = itemView.findViewById(R.id.btnPlay)

        fun bind(game: GameInfo) {
            ivIcon.setImageDrawable(game.icon)
            tvName.text = game.name
            tvPkg.text  = game.packageName
            btnPlay.setOnClickListener { onClick(game) }
            itemView.setOnClickListener { onClick(game) }
        }
    }
}
