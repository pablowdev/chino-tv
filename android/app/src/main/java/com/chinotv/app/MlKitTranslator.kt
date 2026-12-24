package com.chinotv.app

import com.google.android.gms.tasks.Task
import com.google.mlkit.common.model.DownloadConditions
import com.google.mlkit.nl.translate.TranslateLanguage
import com.google.mlkit.nl.translate.Translation
import com.google.mlkit.nl.translate.Translator
import com.google.mlkit.nl.translate.TranslatorOptions
import kotlinx.coroutines.suspendCancellableCoroutine
import java.util.concurrent.ConcurrentHashMap
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException

/**
 * Traductor local 100% en el dispositivo usando Google ML Kit Translate (gratis, sin API keys).
 * Descarga el paquete zh->es o zh->en una sola vez (~30 MB) y traduce offline en milisegundos.
 */
class MlKitTranslator {

    private val clients = ConcurrentHashMap<String, Translator>()

    private fun getClient(targetLang: String): Translator {
        val key = if (targetLang.lowercase() == "en") "en" else "es"
        return clients.getOrPut(key) {
            val target = if (key == "en") TranslateLanguage.ENGLISH else TranslateLanguage.SPANISH
            val opts = TranslatorOptions.Builder()
                .setSourceLanguage(TranslateLanguage.CHINESE)
                .setTargetLanguage(target)
                .build()
            Translation.getClient(opts)
        }
    }

    suspend fun translateLines(
        lines: List<String>,
        targetLang: String,
        onStatus: ((String, Int) -> Unit)? = null
    ): List<String> {
        if (lines.isEmpty()) return emptyList()
        val translator = getClient(targetLang)

        // Descargar modelo local si todavia no esta en el dispositivo (permite Wi-Fi y datos moviles)
        onStatus?.invoke("model", 5)
        val conditions = DownloadConditions.Builder().build()
        translator.downloadModelIfNeeded(conditions).awaitTask()

        val out = ArrayList<String>(lines.size)
        val total = lines.size
        for (i in lines.indices) {
            val text = lines[i].trim()
            if (text.isEmpty()) {
                out.add("")
            } else {
                val translated = try {
                    translator.translate(text).awaitTask()
                } catch (_: Exception) {
                    ""
                }
                out.add(translated)
            }
            if (i % 15 == 0 || i == total - 1) {
                val pct = 15 + ((i + 1) * 85) / total
                onStatus?.invoke("translating", pct.coerceIn(15, 100))
            }
        }
        return out
    }

    fun close() {
        for (c in clients.values) {
            try {
                c.close()
            } catch (_: Exception) {
            }
        }
        clients.clear()
    }

    private suspend fun <T> Task<T>.awaitTask(): T = suspendCancellableCoroutine { cont ->
        addOnSuccessListener { res ->
            if (cont.isActive) cont.resume(res)
        }
        addOnFailureListener { exc ->
            if (cont.isActive) cont.resumeWithException(exc)
        }
    }
}
