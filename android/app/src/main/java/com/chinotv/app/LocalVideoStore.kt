package com.chinotv.app

import android.content.Context
import android.content.SharedPreferences
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/**
 * Almacenamiento local nativo en el telefono (biblioteca, subtitulos procesados,
 * videos MP4 guardados sin conexion y configuracion de sincronizacion con PC).
 */
class LocalVideoStore(context: Context) {

    private val rootDir = File(context.filesDir, "chinotv").apply { mkdirs() }
    private val cuesDir = File(rootDir, "cues").apply { mkdirs() }
    private val mediaDir = File(rootDir, "media").apply { mkdirs() }
    private val libraryFile = File(rootDir, "library.json")
    private val prefs: SharedPreferences =
        context.getSharedPreferences("chinotv_prefs", Context.MODE_PRIVATE)

    private val lock = Any()

    // ---- Configuracion de PC ----
    fun getPcUrl(): String = (prefs.getString("pc_url", "") ?: "").trim().trimEnd('/')

    fun setPcUrl(url: String) {
        val cleaned = normalizePcUrl(url)
        prefs.edit().putString("pc_url", cleaned).apply()
    }

    fun getPcPassword(): String = prefs.getString("pc_password", "") ?: ""

    fun setPcPassword(password: String) {
        prefs.edit().putString("pc_password", password).apply()
    }

    fun getPcToken(): String = (prefs.getString("pc_token", "") ?: "").trim()

    fun setPcToken(token: String) {
        prefs.edit().putString("pc_token", token.trim()).apply()
    }

    fun getPcCookie(): String = prefs.getString("pc_cookie", "") ?: ""

    fun setPcCookie(cookie: String) {
        prefs.edit().putString("pc_cookie", cookie).apply()
    }

    fun isAutoSyncPc(): Boolean = prefs.getBoolean("auto_sync_pc", true)

    fun setAutoSyncPc(enabled: Boolean) {
        prefs.edit().putBoolean("auto_sync_pc", enabled).apply()
    }

    fun clearPcConfig() {
        prefs.edit()
            .remove("pc_url")
            .remove("pc_password")
            .remove("pc_token")
            .remove("pc_cookie")
            .apply()
    }

    fun getPcConfigJson(): JSONObject = JSONObject().apply {
        put("pc_url", getPcUrl())
        put("has_token", getPcToken().isNotEmpty())
        put("auto_sync_pc", isAutoSyncPc())
    }

    companion object {
        private val SAFE_ID_RE = Regex("^[A-Za-z0-9_-]{3,40}$")
        private val PAIR_TOKEN_RE = Regex("[?&]k=([A-Za-z0-9_-]{8,96})")
        private val PATH_TOKEN_RE = Regex("/t/([A-Za-z0-9_-]{12,64})(/.*)?$")

        fun parsePairingQr(raw: String): Pair<String, String> {
            val trimmed = raw.trim()
            if (trimmed.isEmpty()) return Pair("", "")
            var token = ""
            PAIR_TOKEN_RE.find(trimmed)?.let { token = it.groupValues[1] }
            var withoutQuery = trimmed.substringBefore("?").substringBefore("#")
            if (token.isEmpty()) {
                PATH_TOKEN_RE.find(withoutQuery)?.let {
                    token = it.groupValues[1]
                    withoutQuery = withoutQuery.substring(0, it.range.first)
                }
            }
            withoutQuery = withoutQuery.replace(Regex("/(pair|app|youtube|instalar)/?$", RegexOption.IGNORE_CASE), "")
            val base = normalizePcUrl(withoutQuery)
            return Pair(base, token)
        }

        fun normalizePcUrl(raw: String): String {
            var s = raw.trim()
            if (s.isEmpty()) return ""
            s = s.substringBefore("?").substringBefore("#")
            if (!s.startsWith("http://", ignoreCase = true) && !s.startsWith("https://", ignoreCase = true)) {
                s = "https://$s"
            }
            s = s.replace(Regex("/(pair|app|youtube|instalar)/?$", RegexOption.IGNORE_CASE), "")
            return s.trimEnd('/')
        }

        fun isValidId(id: String): Boolean = SAFE_ID_RE.matches(id)
    }

    // ---- Archivos de media y subtitulos ----
    fun mediaFile(id: String): File {
        require(isValidId(id)) { "ID invalido" }
        return File(mediaDir, "$id.mp4")
    }

    fun hasMediaFile(id: String): Boolean {
        if (!isValidId(id)) return false
        val f = mediaFile(id)
        return f.isFile && f.length() > 1024L
    }

    private fun cuesFile(id: String): File {
        require(isValidId(id)) { "ID invalido" }
        return File(cuesDir, "$id.json")
    }

    // ---- Biblioteca local ----
    private fun readLibraryUnlocked(): MutableList<JSONObject> {
        if (!libraryFile.isFile) return mutableListOf()
        return try {
            val arr = JSONArray(libraryFile.readText(Charsets.UTF_8))
            val out = mutableListOf<JSONObject>()
            for (i in 0 until arr.length()) {
                val obj = arr.optJSONObject(i)
                if (obj != null && obj.optString("id").isNotEmpty()) {
                    out.add(obj)
                }
            }
            out
        } catch (_: Exception) {
            mutableListOf()
        }
    }

    private fun writeLibraryUnlocked(items: List<JSONObject>) {
        val arr = JSONArray()
        items.forEach { arr.put(it) }
        val tmp = File(rootDir, "library.json.tmp")
        tmp.writeText(arr.toString(), Charsets.UTF_8)
        if (!tmp.renameTo(libraryFile)) {
            libraryFile.writeText(arr.toString(), Charsets.UTF_8)
            tmp.delete()
        }
    }

    fun listSummaries(): JSONArray = synchronized(lock) {
        val items = readLibraryUnlocked()
        items.sortByDescending { it.optLong("saved_at", 0L) }
        val arr = JSONArray()
        for (item in items) {
            val id = item.optString("id")
            val mp4 = if (isValidId(id)) mediaFile(id) else null
            val hasMp4 = mp4 != null && mp4.isFile && mp4.length() > 1024L
            item.put("has_mp4", hasMp4)
            if (hasMp4 && mp4 != null) {
                item.put("tamano", mp4.length())
            }
            arr.put(item)
        }
        arr
    }

    fun getSummary(id: String): JSONObject? = synchronized(lock) {
        readLibraryUnlocked().firstOrNull { it.optString("id") == id }
    }

    fun saveVideo(meta: JSONObject, cuesPayload: JSONObject?): JSONObject = synchronized(lock) {
        val id = meta.optString("id").trim()
        require(isValidId(id)) { "ID de video invalido: $id" }

        val items = readLibraryUnlocked()
        val existing = items.firstOrNull { it.optString("id") == id }
        val merged = JSONObject(existing?.toString() ?: "{}")

        val keys = meta.keys()
        while (keys.hasNext()) {
            val k = keys.next()
            merged.put(k, meta.get(k))
        }
        if (merged.optLong("saved_at", 0L) <= 0L) {
            merged.put("saved_at", System.currentTimeMillis())
        }
        val mp4 = mediaFile(id)
        val hasMp4 = mp4.isFile && mp4.length() > 1024L
        merged.put("has_mp4", hasMp4)
        if (hasMp4) merged.put("tamano", mp4.length())

        if (cuesPayload != null) {
            val cArr = cuesPayload.optJSONArray("cues")
            merged.put("has_subs", cArr != null && cArr.length() > 0)
            merged.put("cues_count", cArr?.length() ?: 0)
            merged.put("has_en", cuesPayload.optBoolean("has_en", merged.optBoolean("has_en", false)))
            val cf = cuesFile(id)
            val tmp = File(cuesDir, "$id.json.tmp")
            tmp.writeText(cuesPayload.toString(), Charsets.UTF_8)
            if (!tmp.renameTo(cf)) {
                cf.writeText(cuesPayload.toString(), Charsets.UTF_8)
                tmp.delete()
            }
        }

        items.removeAll { it.optString("id") == id }
        items.add(0, merged)
        writeLibraryUnlocked(items)
        merged
    }

    fun getCuesPayload(id: String): JSONObject? = synchronized(lock) {
        if (!isValidId(id)) return null
        val cf = cuesFile(id)
        if (!cf.isFile) return null
        try {
            JSONObject(cf.readText(Charsets.UTF_8))
        } catch (_: Exception) {
            null
        }
    }

    fun markSyncedToPc(ids: Collection<String>) = synchronized(lock) {
        if (ids.isEmpty()) return
        val idSet = ids.toSet()
        val items = readLibraryUnlocked()
        var changed = false
        for (item in items) {
            if (item.optString("id") in idSet) {
                item.put("pending_pc_sync", false)
                item.put("synced_to_pc", true)
                changed = true
            }
        }
        if (changed) writeLibraryUnlocked(items)
    }

    fun deleteVideo(id: String, keepEntryIfYoutube: Boolean = false) = synchronized(lock) {
        if (!isValidId(id)) return
        val mp4 = mediaFile(id)
        if (mp4.exists()) mp4.delete()

        val items = readLibraryUnlocked()
        if (keepEntryIfYoutube) {
            val entry = items.firstOrNull { it.optString("id") == id }
            if (entry != null && entry.optString("source") == "youtube") {
                entry.put("has_mp4", false)
                entry.put("tamano", 0)
                writeLibraryUnlocked(items)
                return
            }
        }
        val cf = cuesFile(id)
        if (cf.exists()) cf.delete()
        items.removeAll { it.optString("id") == id }
        writeLibraryUnlocked(items)
    }
}
