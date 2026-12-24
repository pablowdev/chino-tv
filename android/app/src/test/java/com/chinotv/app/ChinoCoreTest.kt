package com.chinotv.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class ChinoCoreTest {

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
