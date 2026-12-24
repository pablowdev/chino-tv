package com.chinotv.app

import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.net.URLEncoder
import java.util.concurrent.TimeUnit

/**
 * Cliente HTTP para sincronizar Chino TV Android con la app de PC (en dos vias):
 * - Inicia sesion con clave personal (guarda cookie de sesion).
 * - Sincroniza biblioteca en dos vias via POST /api/web/sync.
 * - Descarga videos MP4 + subtitulos triples + tarjetas HSK directo al almacenamiento nativo.
 */
class PcSyncManager(private val store: LocalVideoStore) {

    val httpClient: OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(12, TimeUnit.SECONDS)
        .readTimeout(45, TimeUnit.SECONDS)
        .writeTimeout(30, TimeUnit.SECONDS)
        .followRedirects(true)
        .build()

    private val downloadClient: OkHttpClient = httpClient.newBuilder()
        .readTimeout(5, TimeUnit.MINUTES)
        .build()

    private val jsonMediaType = "application/json; charset=utf-8".toMediaType()

    private fun baseUrl(): String = store.getPcUrl()

    private fun buildReq(path: String): Request.Builder {
        val base = baseUrl()
        require(base.isNotEmpty()) { "No hay una PC configurada." }
        val clean = if (path.startsWith("/")) path else "/$path"
        val rb = Request.Builder().url(base + clean)
        val cookie = store.getPcCookie()
        if (cookie.isNotBlank()) {
            rb.header("Cookie", cookie)
        }
        return rb
    }

    private fun captureSessionCookie(setCookies: List<String>) {
        for (sc in setCookies) {
            val pair = sc.substringBefore(";").trim()
            if (pair.startsWith("chinotv_session=")) {
                val value = pair.substringAfter("=")
                if (value.isNotEmpty()) {
                    store.setPcCookie(pair)
                }
            }
        }
    }

    private fun loginWithSavedPassword(): Boolean {
        val pwd = store.getPcPassword()
        if (pwd.isEmpty() || baseUrl().isEmpty()) return false
        val body = JSONObject().apply {
            put("password", pwd)
            put("remember", true)
        }.toString().toRequestBody(jsonMediaType)

        val req = Request.Builder()
            .url("${baseUrl()}/api/web/auth/login")
            .post(body)
            .build()
        httpClient.newCall(req).execute().use { resp ->
            if (resp.isSuccessful) {
                captureSessionCookie(resp.headers("Set-Cookie"))
                return true
            }
            return false
        }
    }

    private fun executeJson(
        method: String,
        path: String,
        jsonBody: JSONObject? = null,
        retryAuth: Boolean = true
    ): JSONObject {
        val rb = buildReq(path)
        if (method == "POST") {
            val payload = (jsonBody ?: JSONObject()).toString().toRequestBody(jsonMediaType)
            rb.post(payload)
        } else {
            rb.get()
        }

        httpClient.newCall(rb.build()).execute().use { resp ->
            captureSessionCookie(resp.headers("Set-Cookie"))
            val raw = resp.body?.string() ?: "{}"
            val parsed = try {
                JSONObject(raw)
            } catch (_: Exception) {
                JSONObject().put("error", "Respuesta inesperada (${resp.code})")
            }

            if (resp.code == 401 && retryAuth && store.getPcPassword().isNotEmpty()) {
                if (loginWithSavedPassword()) {
                    return executeJson(method, path, jsonBody, retryAuth = false)
                }
            }

            if (resp.code == 401) {
                throw PcAuthException(parsed.optString("error", "Esta PC pide tu clave personal."))
            }
            if (!resp.isSuccessful) {
                throw RuntimeException(parsed.optString("error", "Error HTTP ${resp.code}"))
            }
            return parsed
        }
    }

    fun connect(pcUrl: String, password: String, autoSync: Boolean): JSONObject {
        val normalized = LocalVideoStore.normalizePcUrl(pcUrl)
        if (normalized.isEmpty()) {
            store.clearPcConfig()
            return JSONObject().put("ok", true).put("connected", false)
        }
        store.setPcUrl(normalized)
        store.setAutoSyncPc(autoSync)
        if (password.isNotEmpty()) {
            store.setPcPassword(password)
        }

        // Revisar estado de autenticacion
        val authStatus = executeJson("GET", "/api/web/auth/status", retryAuth = false)
        if (authStatus.optBoolean("active") && !authStatus.optBoolean("authenticated")) {
            val pwd = store.getPcPassword()
            if (pwd.isEmpty()) {
                throw PcAuthException("Tu PC tiene clave personal activa. Escribila abajo para conectar.")
            }
            val loggedIn = loginWithSavedPassword()
            if (!loggedIn) {
                throw PcAuthException("Clave incorrecta para tu PC.")
            }
        }
        return syncNow(pushLocal = autoSync)
    }

    fun syncNow(pushLocal: Boolean = store.isAutoSyncPc()): JSONObject {
        if (baseUrl().isEmpty()) {
            return JSONObject().put("ok", false).put("connected", false)
        }
        val localArr = store.listSummaries()
        val toPush = JSONArray()
        if (pushLocal) {
            for (i in 0 until localArr.length()) {
                val item = localArr.optJSONObject(i) ?: continue
                if (item.optString("source") == "youtube") {
                    val id = item.optString("id")
                    if (id.length == 11) {
                        toPush.put(JSONObject().apply {
                            put("id", id)
                            put("url", "https://www.youtube.com/watch?v=$id")
                            put("titulo", item.optString("titulo"))
                        })
                    }
                }
            }
        }

        val payload = JSONObject().apply {
            put("videos", toPush)
            put("auto_download", pushLocal)
        }

        val syncRes = try {
            executeJson("POST", "/api/web/sync", payload)
        } catch (e: PcAuthException) {
            throw e
        } catch (_: Exception) {
            // Respaldo para servidores PC de una version anterior sin /api/web/sync
            val ov = executeJson("GET", "/api/web/overview")
            JSONObject().apply {
                put("ok", true)
                put("queued_on_pc", JSONArray())
                put("already_on_pc", JSONArray())
                put("overview", ov)
            }
        }

        val syncedIds = mutableListOf<String>()
        val queued = syncRes.optJSONArray("queued_on_pc")
        if (queued != null) {
            for (i in 0 until queued.length()) syncedIds.add(queued.optString(i))
        }
        val already = syncRes.optJSONArray("already_on_pc")
        if (already != null) {
            for (i in 0 until already.length()) syncedIds.add(already.optString(i))
        }
        store.markSyncedToPc(syncedIds)
        syncRes.put("connected", true)
        return syncRes
    }

    fun fetchOverview(): JSONObject = executeJson("GET", "/api/web/overview")

    fun fetchVideoPlayback(vid: String, lang: String): JSONObject {
        val q = if (lang == "en") "?lang=en" else ""
        return executeJson("GET", "/api/web/video/$vid$q")
    }

    fun fetchVideoEn(vid: String): JSONObject = executeJson("GET", "/api/web/video/$vid/en")

    fun fetchVideoVocab(vid: String, lang: String): JSONObject {
        val q = if (lang == "en") "&lang=en" else ""
        return executeJson("GET", "/api/web/video/$vid/vocab?hsk_max=9$q")
    }

    fun lookupText(text: String): JSONObject {
        val enc = URLEncoder.encode(text, "UTF-8")
        return executeJson("GET", "/api/web/lookup?text=$enc")
    }

    fun addVideoToPc(url: String, quality: String = "Full HD 1080p (MP4 - Recomendado)"): JSONObject {
        val body = JSONObject().apply {
            put("url", url)
            put("quality", quality)
        }
        return executeJson("POST", "/api/web/add", body)
    }

    fun deleteOnPc(vid: String): JSONObject =
        executeJson("POST", "/api/web/videos/delete", JSONObject().put("id", vid))

    fun sendToAnki(vid: String): JSONObject =
        executeJson("POST", "/api/web/video/$vid/anki", JSONObject())

    fun downloadPcVideoOffline(vid: String, onProgress: (Int) -> Unit): JSONObject {
        require(LocalVideoStore.isValidId(vid)) { "ID invalido" }
        onProgress(2)
        val play = fetchVideoPlayback(vid, "es")
        val videoMeta = play.optJSONObject("video") ?: throw RuntimeException("Video no encontrado en tu PC.")
        val cues = play.optJSONArray("cues") ?: JSONArray()

        // Intentar traer ingles si ya esta disponible o generarlo
        var hasEn = play.optBoolean("has_en", false)
        if (!hasEn && cues.length() > 0) {
            try {
                val enObj = fetchVideoEn(vid)
                val enArr = enObj.optJSONArray("en")
                if (enArr != null) {
                    for (i in 0 until minOf(cues.length(), enArr.length())) {
                        val enText = enArr.optString(i, "")
                        if (enText.isNotEmpty()) {
                            cues.optJSONObject(i)?.put("en", enText)
                            hasEn = true
                        }
                    }
                }
            } catch (_: Exception) {
            }
        }
        onProgress(10)

        val vocab = try {
            fetchVideoVocab(vid, "es")
        } catch (_: Exception) {
            null
        }
        onProgress(15)

        val mp4Dest = store.mediaFile(vid)
        val tmpFile = File(mp4Dest.parentFile, "$vid.mp4.part")
        if (videoMeta.optBoolean("has_video", false)) {
            val req = buildReq("/api/web/video/$vid/download/mp4").get().build()
            downloadClient.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) {
                    throw RuntimeException("No pude bajar el video desde la PC (HTTP ${resp.code}).")
                }
                val body = resp.body ?: throw RuntimeException("Video vacio.")
                val total = body.contentLength()
                var downloaded = 0L
                var lastPct = 15
                body.byteStream().use { input ->
                    FileOutputStream(tmpFile).use { fos ->
                        val buf = ByteArray(64 * 1024)
                        while (true) {
                            val n = input.read(buf)
                            if (n <= 0) break
                            fos.write(buf, 0, n)
                            downloaded += n
                            if (total > 0L) {
                                val pct = 15 + ((downloaded * 80L) / total).toInt()
                                if (pct > lastPct) {
                                    lastPct = pct.coerceIn(15, 95)
                                    onProgress(lastPct)
                                }
                            }
                        }
                    }
                }
            }
            if (mp4Dest.exists()) mp4Dest.delete()
            if (!tmpFile.renameTo(mp4Dest)) {
                tmpFile.copyTo(mp4Dest, overwrite = true)
                tmpFile.delete()
            }
        }

        val savedMeta = JSONObject().apply {
            put("id", vid)
            put("titulo", videoMeta.optString("titulo", vid))
            put("canal", videoMeta.optString("canal", ""))
            put("duracion", videoMeta.optInt("duracion", 0))
            put("thumb_url", "https://i.ytimg.com/vi/$vid/hqdefault.jpg")
            put("source", "pc_offline")
            put("origen_chino", videoMeta.optString("origen_chino", "PC"))
            put("synced_to_pc", true)
            put("pending_pc_sync", false)
            put("saved_at", System.currentTimeMillis())
        }
        val cuesPayload = JSONObject().apply {
            put("cues", cues)
            put("has_en", hasEn)
            if (vocab != null) put("vocab", vocab)
        }
        val stored = store.saveVideo(savedMeta, cuesPayload)
        onProgress(100)
        return stored
    }
}

class PcAuthException(message: String) : Exception(message)
