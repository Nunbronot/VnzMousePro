package com.vnz.mousepro

import android.media.AudioManager
import android.media.ToneGenerator

class SoundFeedback {
    companion object {
        const val AIM_LOCKED = 1
        const val AIM_FREE = 2
        const val REC_START = 3
        const val REC_STOP = 4
    }
    private val tone by lazy {
        try { ToneGenerator(AudioManager.STREAM_MUSIC, 40) } catch (_: Throwable) { null }
    }
    fun beep(kind: Int) {
        if (!PrefsHelper.soundFeedback) return
        val (t, ms) = when (kind) {
            AIM_LOCKED -> ToneGenerator.TONE_PROP_BEEP to 40
            AIM_FREE -> ToneGenerator.TONE_PROP_ACK to 40
            REC_START -> ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD to 80
            REC_STOP -> ToneGenerator.TONE_CDMA_PIP to 80
            else -> ToneGenerator.TONE_PROP_BEEP to 30
        }
        try { tone?.startTone(t, ms) } catch (_: Throwable) {}
    }
}
