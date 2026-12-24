package com.chinotv.app

import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.BufferedInputStream
import java.io.BufferedOutputStream
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.RandomAccessFile
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.security.SecureRandom
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean

/**
 * Servidor HTTP liviano solo en 127.0.0.1 para reproducir:
 * 1) Videos MP4 guardados sin conexion en el telefono (/media/<token>/<id>.mp4) con soporte Range (206).
 * 2) Streaming autenticado de video y miniaturas desde la PC conectada (/pc/<token>/...) sin problemas de CORS/cookies.
 */
class LocalMediaServer(
    private val store: LocalVideoStore,
    private val pcClientProvider: () -> OkHttpClient,
    private val pcBaseUrlProvider: () -> String,
    private val pcTokenProvider: () -> String,
    private val pcCookieProvider: () -> String
) {
    val token: String = ByteArray(16).also { SecureRandom().nextBytes(it) }
        .joinToString("") { "%02x".format(it) }

    private var serverSocket: ServerSocket? = null
    private val running = AtomicBoolean(false)
    private val pool = Executors.newCachedThreadPool()

    var port: Int = 0
        private set

    fun start() {
        if (!running.compareAndSet(false, true)) return
        val ss = ServerSocket(0, 50, InetAddress.getByName("127.0.0.1"))
        serverSocket = ss
        port = ss.localPort
        pool.execute {
            while (running.get()) {
                try {
                    val client = ss.accept()
                    pool.execute { handleClient(client) }
                } catch (_: Exception) {
                    if (!running.get()) break
                }
            }
        }
    }

    fun stop() {
        running.set(false)
        try {
            serverSocket?.close()
        } catch (_: Exception) {
        }
        pool.shutdownNow()
    }

    fun localMediaUrl(id: String): String = "http://127.0.0.1:$port/media/$token/$id.mp4"

    fun pcProxyUrl(relativePath: String): String {
        val clean = if (relativePath.startsWith("/")) relativePath else "/$relativePath"
        return "http://127.0.0.1:$port/pc/$token$clean"
    }

    private fun handleClient(socket: Socket) {
        socket.use { sock ->
            sock.soTimeout = 30_000
            val input = BufferedInputStream(sock.getInputStream())
            val output = BufferedOutputStream(sock.getOutputStream())

            val reqLine = readLine(input) ?: return
            val parts = reqLine.split(" ")
            if (parts.size < 2) return
            val method = parts[0].uppercase()
            val rawTarget = parts[1]

            val headers = mutableMapOf<String, String>()
            while (true) {
                val line = readLine(input) ?: break
                if (line.isEmpty()) break
                val colon = line.indexOf(':')
                if (colon > 0) {
                    val k = line.substring(0, colon).trim().lowercase()
                    val v = line.substring(colon + 1).trim()
                    headers[k] = v
                }
            }

            if (method == "OPTIONS") {
                sendSimple(output, 204, "No Content", "")
                return
            }
            if (method != "GET" && method != "HEAD") {
                sendSimple(output, 405, "Method Not Allowed", "")
                return
            }

            val mediaPrefix = "/media/$token/"
            val pcPrefix = "/pc/$token/"

            when {
                rawTarget.startsWith(mediaPrefix) -> {
                    val name = rawTarget.removePrefix(mediaPrefix).substringBefore("?")
                    val id = name.removeSuffix(".mp4")
                    if (!LocalVideoStore.isValidId(id)) {
                        sendSimple(output, 400, "Bad Request", "Invalid id")
                        return
                    }
                    val file = store.mediaFile(id)
                    if (!file.isFile) {
                        sendSimple(output, 404, "Not Found", "Not found")
                        return
                    }
                    serveLocalFile(file, headers["range"], method == "HEAD", output)
                }

                rawTarget.startsWith(pcPrefix) -> {
                    val remoteRel = "/" + rawTarget.removePrefix(pcPrefix)
                    proxyPcRequest(remoteRel, headers["range"], method == "HEAD", output)
                }

                else -> sendSimple(output, 403, "Forbidden", "Forbidden")
            }
        }
    }

    private fun serveLocalFile(file: File, rangeHeader: String?, headOnly: Boolean, output: BufferedOutputStream) {
        val total = file.length()
        var start = 0L
        var end = total - 1L
        var isRange = false

        if (!rangeHeader.isNullOrBlank() && rangeHeader.startsWith("bytes=")) {
            val spec = rangeHeader.removePrefix("bytes=").substringBefore(",").trim()
            val dash = spec.indexOf('-')
            if (dash >= 0) {
                val a = spec.substring(0, dash).trim()
                val b = spec.substring(dash + 1).trim()
                val parsedStart = a.toLongOrNull()
                val parsedEnd = b.toLongOrNull()
                if (parsedStart != null) {
                    start = parsedStart.coerceIn(0L, maxOf(0L, total - 1L))
                    end = (parsedEnd ?: (total - 1L)).coerceIn(start, maxOf(0L, total - 1L))
                    isRange = true
                } else if (parsedEnd != null && parsedEnd > 0L) {
                    start = maxOf(0L, total - parsedEnd)
                    end = maxOf(0L, total - 1L)
                    isRange = true
                }
            }
        }

        val length = maxOf(0L, end - start + 1L)
        val sb = StringBuilder()
        if (isRange) {
            sb.append("HTTP/1.1 206 Partial Content\r\n")
            sb.append("Content-Range: bytes $start-$end/$total\r\n")
        } else {
            sb.append("HTTP/1.1 200 OK\r\n")
        }
        sb.append("Content-Type: video/mp4\r\n")
        sb.append("Content-Length: $length\r\n")
        sb.append("Accept-Ranges: bytes\r\n")
        sb.append("Access-Control-Allow-Origin: *\r\n")
        sb.append("Connection: close\r\n\r\n")
        output.write(sb.toString().toByteArray(Charsets.ISO_8859_1))

        if (!headOnly && length > 0L) {
            RandomAccessFile(file, "r").use { raf ->
                raf.seek(start)
                val buf = ByteArray(64 * 1024)
                var remaining = length
                while (remaining > 0L) {
                    val toRead = minOf(buf.size.toLong(), remaining).toInt()
                    val n = raf.read(buf, 0, toRead)
                    if (n <= 0) break
                    output.write(buf, 0, n)
                    remaining -= n
                }
            }
        }
        output.flush()
    }

    private fun proxyPcRequest(remoteRel: String, rangeHeader: String?, headOnly: Boolean, output: BufferedOutputStream) {
        val base = pcBaseUrlProvider()
        if (base.isEmpty()) {
            sendSimple(output, 503, "Service Unavailable", "PC not configured")
            return
        }
        val reqBuilder = Request.Builder().url(base + remoteRel)
        if (!rangeHeader.isNullOrBlank()) {
            reqBuilder.header("Range", rangeHeader)
        }
        val tok = pcTokenProvider()
        if (tok.isNotBlank()) {
            reqBuilder.header("X-Chino-Token", tok)
        }
        val cookie = pcCookieProvider()
        if (cookie.isNotBlank()) {
            reqBuilder.header("Cookie", cookie)
        }
        if (headOnly) reqBuilder.head() else reqBuilder.get()

        try {
            pcClientProvider().newCall(reqBuilder.build()).execute().use { resp ->
                val sb = StringBuilder()
                sb.append("HTTP/1.1 ${resp.code} ${resp.message.ifBlank { "OK" }}\r\n")
                resp.header("Content-Type")?.let { sb.append("Content-Type: $it\r\n") }
                resp.header("Content-Length")?.let { sb.append("Content-Length: $it\r\n") }
                resp.header("Content-Range")?.let { sb.append("Content-Range: $it\r\n") }
                resp.header("Accept-Ranges")?.let { sb.append("Accept-Ranges: $it\r\n") }
                sb.append("Access-Control-Allow-Origin: *\r\n")
                sb.append("Connection: close\r\n\r\n")
                output.write(sb.toString().toByteArray(Charsets.ISO_8859_1))

                if (!headOnly) {
                    val bodyStream = resp.body?.byteStream()
                    if (bodyStream != null) {
                        val buf = ByteArray(64 * 1024)
                        while (true) {
                            val n = bodyStream.read(buf)
                            if (n <= 0) break
                            output.write(buf, 0, n)
                        }
                    }
                }
                output.flush()
            }
        } catch (e: Exception) {
            try {
                sendSimple(output, 502, "Bad Gateway", e.message ?: "Proxy error")
            } catch (_: Exception) {
            }
        }
    }

    private fun sendSimple(output: BufferedOutputStream, code: Int, reason: String, body: String) {
        val bytes = body.toByteArray(Charsets.UTF_8)
        val hdr = "HTTP/1.1 $code $reason\r\n" +
            "Content-Type: text/plain; charset=utf-8\r\n" +
            "Content-Length: ${bytes.size}\r\n" +
            "Access-Control-Allow-Origin: *\r\n" +
            "Connection: close\r\n\r\n"
        output.write(hdr.toByteArray(Charsets.ISO_8859_1))
        if (bytes.isNotEmpty()) output.write(bytes)
        output.flush()
    }

    private fun readLine(input: BufferedInputStream): String? {
        val baos = ByteArrayOutputStream()
        var b = input.read()
        if (b == -1) return null
        while (b != -1 && b != '\n'.code) {
            if (b != '\r'.code) baos.write(b)
            if (baos.size() > 8192) break
            b = input.read()
        }
        return baos.toString("ISO-8859-1")
    }
}
