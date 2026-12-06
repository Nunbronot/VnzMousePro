package com.vnzmouse.pro

object KeyEventBus {
    interface Listener { fun onKey(keyCode: Int, down: Boolean): Boolean }
    private val listeners = mutableListOf<Listener>()

    @Volatile var imeVisible: Boolean = false

    fun register(l: Listener) { if (!listeners.contains(l)) listeners.add(l) }
    fun unregister(l: Listener) { listeners.remove(l) }

    fun dispatch(keyCode: Int, down: Boolean): Boolean {
        var consumed = false
        val snapshot = listeners.toList()
        for (l in snapshot) {
            if (l.onKey(keyCode, down)) consumed = true
        }
        return consumed
    }
}
