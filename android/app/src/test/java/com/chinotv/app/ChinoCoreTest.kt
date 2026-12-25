package com.chinotv.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class ChinoCoreTest {
    /** Una pagina que corta la conexion varias veces antes de terminar. Devuelve lo que se le pidio. */
    private fun cortada(data: ByteArray, sabeSeguir: Boolean, corta: Int, prueba: (String) -> Unit): List<String> {
        val pedidos = java.util.Collections.synchronizedList(mutableListOf<String>())
        java.net.ServerSocket(0, 50, java.net.InetAddress.getByName("127.0.0.1")).use { server ->
            kotlin.concurrent.thread(isDaemon = true) {
                try {
                    while (true) server.accept().use { s ->
                        val lineas = generateSequence(s.getInputStream().bufferedReader()::readLine).takeWhile { it.isNotEmpty() }.toList()
                        val rango = lineas.firstOrNull { it.startsWith("Range:") }?.substringAfter("bytes=")?.substringBefore("-")?.toInt()
                        pedidos.add(rango?.toString() ?: "todo")
                        val desde = if (sabeSeguir) rango ?: 0 else 0
                        val hasta = if (pedidos.size <= corta) desde + (data.size - desde) / 2 else data.size
                        val codigo = if (desde > 0) "206 Partial Content" else "200 OK"
                        s.getOutputStream().write("HTTP/1.1 $codigo\r\nContent-Length: ${data.size - desde}\r\nConnection: close\r\n\r\n".toByteArray())
                        s.getOutputStream().write(data, desde, hasta - desde)
                        s.getOutputStream().flush()
                        s.shutdownOutput()
                    }
                } catch (_: java.io.IOException) { // se termino la prueba
                }
            }
            prueba("http://127.0.0.1:${server.localPort}/app.apk")
        }
        return pedidos
    }

    @Test
    fun siSeCortaLaDescargaSigueDesdeDondeQuedo() {
        val data = ByteArray(400_000) { (it * 31).toByte() }
        for (sabeSeguir in listOf(true, false)) {
            val part = java.io.File.createTempFile("chinotv", ".part")
            try {
                val pedidos = cortada(data, sabeSeguir, corta = 2) { url -> AppUpdater.fetchAll(url, part, data.size.toLong(), pauseMs = 10) }
                assertTrue("sabe seguir: $sabeSeguir", part.readBytes().contentEquals(data))
                assertEquals(3, pedidos.size)
                if (sabeSeguir) assertEquals(listOf("todo", "200000", "300000"), pedidos)
            } finally {
                part.delete()
            }
        }
    }

    @Test
    fun noSigueBajandoSiSeFueDelWifi() {
        val data = ByteArray(100_000) { it.toByte() }
        val part = java.io.File.createTempFile("chinotv", ".part")
        try {
            val pedidos = cortada(data, sabeSeguir = true, corta = 1) { url ->
                try {
                    AppUpdater.fetchAll(url, part, data.size.toLong(), mayContinue = { part.length() == 0L }, pauseMs = 10)
                    org.junit.Assert.fail("tendria que haber parado")
                } catch (_: java.io.IOException) {
                }
            }
            assertEquals(listOf("todo"), pedidos)
            assertEquals(50_000L, part.length()) // lo que bajo queda guardado para la proxima
        } finally {
            part.delete()
        }
    }

    @Test
    fun laDescargaSeCompruebaIgualQueLaPublica() {
        val file = java.io.File.createTempFile("chinotv", ".apk")
        try {
            file.writeText("Chino TV 中文")
            // sha256sum del mismo texto: es como lo calcula publicar_version.py
            assertEquals("8ca01ccdfbc4b00c76ed8cdd35966ba6bbe2cf702a44f4069a156fd7c9133fed", AppUpdater.sha256(file))
        } finally {
            file.delete()
        }
    }


    @Test
    fun normalizePcUrlStripsAppAndTrailingSlash() {
        assertEquals("https://demo.example.com", LocalVideoStore.normalizePcUrl("https://demo.example.com/app/"))
        assertEquals("https://demo.example.com", LocalVideoStore.normalizePcUrl("demo.example.com/youtube/"))
        assertEquals("http://192.168.1.5:7010", LocalVideoStore.normalizePcUrl("http://192.168.1.5:7010/"))
        assertEquals("", LocalVideoStore.normalizePcUrl("   "))
    }

    @Test
    fun parsePairingQrExtractsBaseUrlAndToken() {
        val (u1, t1) = LocalVideoStore.parsePairingQr("https://demo-tunnel.trycloudflare.com/pair?k=AbCdEfGh12345678")
        assertEquals("https://demo-tunnel.trycloudflare.com", u1)
        assertEquals("AbCdEfGh12345678", t1)

        val (u2, t2) = LocalVideoStore.parsePairingQr("https://demo-tunnel.trycloudflare.com/t/MyToken12345678/app/")
        assertEquals("https://demo-tunnel.trycloudflare.com", u2)
        assertEquals("MyToken12345678", t2)

        val (u3, t3) = LocalVideoStore.parsePairingQr("https://demo-tunnel.trycloudflare.com/app/")
        assertEquals("https://demo-tunnel.trycloudflare.com", u3)
        assertEquals("", t3)
    }

    @Test
    fun isValidIdRejectsTraversalAndAcceptsYoutubeIds() {
        assertTrue(LocalVideoStore.isValidId("37Dp8U7rA0Q"))
        assertTrue(LocalVideoStore.isValidId("abc_DEF-123"))
        assertFalse(LocalVideoStore.isValidId("../secret"))
        assertFalse(LocalVideoStore.isValidId("a/b"))
        assertFalse(LocalVideoStore.isValidId(""))
    }
}
