package com.chinotv.app

import android.util.Base64
import okhttp3.Dns
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.net.InetAddress
import java.net.URLEncoder
import java.net.UnknownHostException
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.TimeUnit

/**
 * Resolvedor DNS con respaldo directo a Cloudflare (1.1.1.1) y Google (8.8.8.8) DoH.
 * Evita "Unable to resolve host *.trycloudflare.com" cuando el DNS del Wi-Fi o VPN
 * todavia no propagó el subdominio recien creado del tunel.
 */
class SmartDns : Dns {
    private data class CacheEntry(val ips: List<InetAddress>, val expiresAt: Long)

    private val cache = ConcurrentHashMap<String, CacheEntry>()
    private val dohClient: OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(6, TimeUnit.SECONDS)
        .readTimeout(6, TimeUnit.SECONDS)
        .build()

    override fun lookup(hostname: String): List<InetAddress> {
        val now = System.currentTimeMillis()
        cache[hostname]?.let { entry ->
            if (entry.expiresAt > now && entry.ips.isNotEmpty()) return entry.ips
        }

        try {
            val sys = Dns.SYSTEM.lookup(hostname)
            if (sys.isNotEmpty()) {
                cache[hostname] = CacheEntry(sys, now + 120_000L)
                return sys
            }
        } catch (_: UnknownHostException) {
            // Caer al respaldo DNS-over-HTTPS por IP directa (sin depender del DNS local)
        }

        val enc = URLEncoder.encode(hostname, "UTF-8")
        val endpoints = listOf(
            "https://1.1.1.1/dns-query?name=$enc&type=A",
            "https://8.8.8.8/resolve?name=$enc&type=A"
        )
        for (url in endpoints) {
            try {
                val req = Request.Builder()
                    .url(url)
                    .header("Accept", "application/dns-json")
                    .get()
                    .build()
                dohClient.newCall(req).execute().use { resp ->
                    if (!resp.isSuccessful) return@use
                    val body = resp.body?.string() ?: return@use
                    val obj = JSONObject(body)
                    val ans = obj.optJSONArray("Answer") ?: return@use
                    val addrs = mutableListOf<InetAddress>()
                    for (i in 0 until ans.length()) {
                        val item = ans.optJSONObject(i) ?: continue
                        if (item.optInt("type") == 1) {
                            val ip = item.optString("data").trim()
                            if (ip.isNotEmpty()) {
                                try {
                                    addrs.add(InetAddress.getByName(ip))
                                } catch (_: Exception) {
                                }
                            }
                        }
                    }
                    if (addrs.isNotEmpty()) {
                        cache[hostname] = CacheEntry(addrs, now + 120_000L)
                        return addrs
                    }
                }
            } catch (_: Exception) {
            }
        }

        throw UnknownHostException("No pude encontrar tu PC en la red ($hostname). Verificá que Zimu Subtitler esté abierto en tu PC.")
    }
}

/**
 * Cliente HTTP para sincronizar Zimu Subtitler Android con la app de PC (en dos vias)
 * mediante emparejamiento directo por QR (token automatico, sin claves manuales).
 */
class PcSyncManager(private val store: LocalVideoStore) {

    val httpClient: OkHttpClient = OkHttpClient.Builder()
        .dns(SmartDns())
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
        require(base.isNotEmpty()) { "No hay una PC vinculada." }
        val clean = if (path.startsWith("/")) path else "/$path"
        val rb = Request.Builder().url(base + clean)
        val tok = store.getPcToken()
        if (tok.isNotBlank()) {
            rb.header("X-Chino-Token", tok)
        }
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

    private fun executeJson(
        method: String,
        path: String,
        jsonBody: JSONObject? = null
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

            if (resp.code == 401) {
                throw PcAuthException(
                    parsed.optString(
                        "error",
                        "Volvé a escanear el código QR desde Zimu Subtitler en tu PC."
                    )
                )
            }
            if (!resp.isSuccessful) {
                throw RuntimeException(parsed.optString("error", "Error de conexión (${resp.code})"))
            }
            return parsed
        }
    }

    /**
     * Empareja automaticamente a partir del codigo QR escaneado (sin claves ni pasos manuales).
     * Reintenta brevemente si el tunel recien se abrio en la PC.
     */
    fun pairWithQr(rawQr: String, autoSync: Boolean): JSONObject {
        val (base, token) = LocalVideoStore.parsePairingQr(rawQr)
        if (base.isEmpty()) {
            throw RuntimeException("El código QR escaneado no corresponde a Zimu Subtitler.")
        }
        store.setPcUrl(base)
        store.setPcToken(token)
        store.setAutoSyncPc(autoSync)

        var lastErr: Exception? = null
        for (attempt in 1..3) {
            try {
                if (token.isNotEmpty()) {
                    try {
                        executeJson("POST", "/api/web/pair", JSONObject().put("token", token))
                    } catch (e: PcAuthException) {
                        throw e
                    } catch (_: Exception) {
                        // Compatibilidad con versiones anteriores de PC que no tengan /api/web/pair
                    }
                }
                return syncNow(pushLocal = autoSync)
            } catch (e: PcAuthException) {
                throw e
            } catch (e: Exception) {
                lastErr = e
                if (attempt < 3) {
                    try {
                        Thread.sleep(1500L)
                    } catch (_: InterruptedException) {
                    }
                }
            }
        }
        throw lastErr ?: RuntimeException("No pude conectar con tu PC.")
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

    /** La foto que guarda la PC (Bilibili, tu carpeta) va con la copia: sin conexion no hay de donde pedirla. */
    private fun offlineThumb(raw: String, vid: String): String {
        if (!raw.startsWith("/")) return raw.ifEmpty { "https://i.ytimg.com/vi/$vid/hqdefault.jpg" }
        return try {
            httpClient.newCall(buildReq(raw).get().build()).execute().use { resp ->
                val bytes = if (resp.isSuccessful) resp.body?.bytes() else null
                if (bytes == null || bytes.isEmpty()) "" else "data:image/jpeg;base64," + Base64.encodeToString(bytes, Base64.NO_WRAP)
            }
        } catch (_: Exception) {
            ""
        }
    }

    fun downloadPcVideoOffline(vid: String, onProgress: (Int) -> Unit): JSONObject {
        require(LocalVideoStore.isValidId(vid)) { "ID invalido" }
        onProgress(2)
        val play = fetchVideoPlayback(vid, "es")
        val videoMeta = play.optJSONObject("video") ?: throw RuntimeException("Video no encontrado en tu PC.")
        val cues = play.optJSONArray("cues") ?: JSONArray()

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
            put("thumb_url", offlineThumb(videoMeta.optString("thumb_url", ""), vid))
            put("url", videoMeta.optString("url", ""))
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
