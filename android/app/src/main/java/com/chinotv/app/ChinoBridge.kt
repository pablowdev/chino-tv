package com.chinotv.app

import android.content.Intent
import android.net.Uri
import android.webkit.JavascriptInterface
import android.webkit.WebView
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject

/**
 * Puente JavaScript <-> Kotlin (window.ChinoAndroid) para la interfaz de Zimu Subtitler Android.
 */
class ChinoBridge(
    private val activity: MainActivity,
    private val webView: WebView,
    private val scope: CoroutineScope,
    private val store: LocalVideoStore,
    private val mediaServer: LocalMediaServer,
    private val pcSync: PcSyncManager,
    private val ytExtractor: YouTubeExtractor,
    private val translator: MlKitTranslator
) {

    fun sendEvent(eventName: String, payload: JSONObject) {
        val js = "window.__chinoEvent && window.__chinoEvent(${JSONObject.quote(eventName)}, ${payload});"
        activity.runOnUiThread {
            webView.evaluateJavascript(js, null)
        }
    }

    private fun resolveCb(cbId: Int, ok: Boolean, payload: Any?) {
        val jsonVal = when (payload) {
            is JSONObject -> payload.toString()
            is JSONArray -> payload.toString()
            is String -> JSONObject.quote(payload)
            is Number, is Boolean -> payload.toString()
            null -> "null"
            else -> JSONObject.quote(payload.toString())
        }
        val js = "window.__chinoResolve && window.__chinoResolve($cbId, $ok, $jsonVal);"
        activity.runOnUiThread {
            webView.evaluateJavascript(js, null)
        }
    }

    private fun runAsync(cbId: Int, block: suspend () -> Any?) {
        scope.launch(Dispatchers.IO) {
            AppUpdater.working.incrementAndGet()
            try {
                val res = block()
                resolveCb(cbId, true, res)
            } catch (e: PcAuthException) {
                resolveCb(cbId, false, JSONObject().put("auth_required", true).put("message", e.message ?: "Requiere clave"))
            } catch (e: Exception) {
                resolveCb(cbId, false, JSONObject().put("message", e.message ?: "Error inesperado"))
            } finally {
                AppUpdater.working.decrementAndGet()
            }
        }
    }

    @JavascriptInterface
    fun getEnvSync(): String {
        return JSONObject().apply {
            put("version", AppUpdater.installedName(activity))
            put("media_base", "http://127.0.0.1:${mediaServer.port}")
            put("media_token", mediaServer.token)
            put("yt_logged_in", ytExtractor.hasYouTubeSession())
            put("pc", store.getPcConfigJson())
        }.toString()
    }

    @JavascriptInterface
    fun getUpdateState(): String = AppUpdater.stateJson(activity).toString()

    @JavascriptInterface
    fun updateApp() {
        activity.runOnUiThread { AppUpdater.update(activity) }
    }

    @JavascriptInterface
    fun getLocalLibrary(cbId: Int) = runAsync(cbId) {
        store.listSummaries()
    }

    @JavascriptInterface
    fun getLocalVideo(cbId: Int, videoId: String) = runAsync(cbId) {
        val summary = store.getSummary(videoId)
            ?: throw RuntimeException("Video no encontrado en este dispositivo.")
        val cuesObj = store.getCuesPayload(videoId) ?: JSONObject()
        val hasMp4 = store.hasMediaFile(videoId)
        JSONObject().apply {
            put("summary", summary)
            put("cues", cuesObj.optJSONArray("cues") ?: JSONArray())
            put("vocab", cuesObj.optJSONObject("vocab") ?: JSONObject.NULL)
            put("has_en", cuesObj.optBoolean("has_en", false))
            put("has_mp4", hasMp4)
            put("media_url", if (hasMp4) mediaServer.localMediaUrl(videoId) else "")
        }
    }

    @JavascriptInterface
    fun saveLocalVideo(cbId: Int, metaJson: String, cuesJson: String) = runAsync(cbId) {
        val meta = JSONObject(metaJson)
        val cues = if (cuesJson.isNotBlank()) JSONObject(cuesJson) else null
        store.saveVideo(meta, cues)
    }

    @JavascriptInterface
    fun deleteLocalVideo(cbId: Int, videoId: String, keepYoutube: Boolean) = runAsync(cbId) {
        store.deleteVideo(videoId, keepYoutube)
        JSONObject().put("ok", true)
    }

    @JavascriptInterface
    fun extractYouTube(cbId: Int, videoId: String) = runAsync(cbId) {
        ytExtractor.extract(videoId)
    }

    @JavascriptInterface
    fun translateLines(cbId: Int, linesJson: String, targetLang: String) = runAsync(cbId) {
        val arr = JSONArray(linesJson)
        val lines = ArrayList<String>(arr.length())
        for (i in 0 until arr.length()) {
            lines.add(arr.optString(i, ""))
        }
        val translated = translator.translateLines(lines, targetLang) { stage, pct ->
            sendEvent("translate_progress", JSONObject().apply {
                put("stage", stage)
                put("lang", targetLang)
                put("pct", pct)
            })
        }
        val out = JSONArray()
        translated.forEach { out.put(it) }
        out
    }

    @JavascriptInterface
    fun openYouTubeLogin() {
        activity.runOnUiThread {
            activity.launchYouTubeLogin()
        }
    }

    @JavascriptInterface
    fun logoutYouTube(cbId: Int) = runAsync(cbId) {
        ytExtractor.clearYouTubeSession()
        JSONObject().put("ok", true).put("yt_logged_in", false)
    }

    @JavascriptInterface
    fun scanQrForPc() {
        activity.runOnUiThread {
            activity.launchQrScanner()
        }
    }

    @JavascriptInterface
    fun pairWithQr(cbId: Int, rawQr: String, autoSync: Boolean) = runAsync(cbId) {
        pcSync.pairWithQr(rawQr, autoSync)
    }

    @JavascriptInterface
    fun disconnectPc(cbId: Int) = runAsync(cbId) {
        store.clearPcConfig()
        JSONObject().put("ok", true)
    }

    @JavascriptInterface
    fun setAutoSyncPc(enabled: Boolean) {
        store.setAutoSyncPc(enabled)
    }

    @JavascriptInterface
    fun syncWithPc(cbId: Int, pushLocal: Boolean) = runAsync(cbId) {
        pcSync.syncNow(pushLocal)
    }

    @JavascriptInterface
    fun fetchPcVideo(cbId: Int, vid: String, lang: String) = runAsync(cbId) {
        val data = pcSync.fetchVideoPlayback(vid, lang)
        val video = data.optJSONObject("video")
        if (video != null) {
            val vUrl = video.optString("video_url", "")
            if (vUrl.startsWith("/")) {
                video.put("video_url", mediaServer.pcProxyUrl(vUrl))
            }
            val tUrl = video.optString("thumb_url", "")
            if (tUrl.startsWith("/")) {
                video.put("thumb_url", mediaServer.pcProxyUrl(tUrl))
            }
        }
        data
    }

    @JavascriptInterface
    fun fetchPcVideoEn(cbId: Int, vid: String) = runAsync(cbId) {
        pcSync.fetchVideoEn(vid)
    }

    @JavascriptInterface
    fun fetchPcVocab(cbId: Int, vid: String, lang: String) = runAsync(cbId) {
        pcSync.fetchVideoVocab(vid, lang)
    }

    @JavascriptInterface
    fun lookupOnPc(cbId: Int, text: String) = runAsync(cbId) {
        pcSync.lookupText(text)
    }

    @JavascriptInterface
    fun sendVideoToPc(cbId: Int, url: String, quality: String) = runAsync(cbId) {
        pcSync.addVideoToPc(url, quality)
    }

    @JavascriptInterface
    fun deleteOnPc(cbId: Int, vid: String) = runAsync(cbId) {
        pcSync.deleteOnPc(vid)
    }

    @JavascriptInterface
    fun sendToAnki(cbId: Int, vid: String) = runAsync(cbId) {
        pcSync.sendToAnki(vid)
    }

    @JavascriptInterface
    fun downloadPcOffline(cbId: Int, vid: String) = runAsync(cbId) {
        pcSync.downloadPcVideoOffline(vid) { pct ->
            sendEvent("offline_dl_progress", JSONObject().put("id", vid).put("pct", pct))
        }
    }

    @JavascriptInterface
    fun openExternalUrl(url: String) {
        activity.runOnUiThread {
            try {
                val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                activity.startActivity(intent)
            } catch (_: Exception) {
            }
        }
    }
}
