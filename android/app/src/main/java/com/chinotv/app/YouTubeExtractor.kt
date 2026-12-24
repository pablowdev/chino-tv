package com.chinotv.app

import android.annotation.SuppressLint
import android.os.Handler
import android.os.Looper
import android.view.View
import android.view.ViewGroup
import android.webkit.CookieManager
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import kotlinx.coroutines.CancellableContinuation
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withTimeout
import org.json.JSONObject
import java.util.concurrent.atomic.AtomicInteger
import kotlin.coroutines.resume

/**
 * Extrae metadatos y subtitulos reales de YouTube usando un WebView oculto
 * que comparte exactamente la misma sesion (cookies) que YouTubeLoginActivity.
 *
 * Soporta tanto pistas directas como pistas protegidas con parametro dinamico `pot`
 * (capturado automaticamente cuando el reproductor interno activa los subtitulos).
 */
class YouTubeExtractor(private val hostContainer: ViewGroup) {

    private val mainHandler = Handler(Looper.getMainLooper())
    private val seq = AtomicInteger(1)
    private var webView: WebView? = null
    private var activeReqId: Int = 0
    private var activeCont: CancellableContinuation<JSONObject>? = null
    private var lastTargetVideoId: String = ""

    @Volatile
    private var capturedPot: String = ""

    @Volatile
    private var capturedTimedTextUrl: String = ""

    fun hasYouTubeSession(): Boolean {
        return try {
            val cm = CookieManager.getInstance()
            val c1 = cm.getCookie("https://www.youtube.com") ?: ""
            val c2 = cm.getCookie("https://m.youtube.com") ?: ""
            val all = "$c1; $c2"
            all.contains("SAPISID=") || all.contains("__Secure-3PAPISID=") || all.contains("HSID=")
        } catch (_: Exception) {
            false
        }
    }

    fun clearYouTubeSession() {
        try {
            val cm = CookieManager.getInstance()
            cm.removeAllCookies(null)
            cm.flush()
        } catch (_: Exception) {
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun ensureWebView(): WebView {
        webView?.let { return it }
        val wv = WebView(hostContainer.context)
        wv.layoutParams = ViewGroup.LayoutParams(1, 1)
        wv.visibility = View.INVISIBLE
        wv.alpha = 0f

        val s = wv.settings
        s.javaScriptEnabled = true
        s.domStorageEnabled = true
        s.mediaPlaybackRequiresUserGesture = false
        s.loadsImagesAutomatically = false
        s.blockNetworkImage = true
        s.cacheMode = WebSettings.LOAD_DEFAULT
        s.userAgentString =
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

        val cm = CookieManager.getInstance()
        cm.setAcceptCookie(true)
        cm.setAcceptThirdPartyCookies(wv, true)

        wv.addJavascriptInterface(ExtractJsBridge(), "ChinoYtExtract")
        wv.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                return false
            }

            override fun shouldInterceptRequest(
                view: WebView?,
                request: WebResourceRequest?
            ): WebResourceResponse? {
                try {
                    val uri = request?.url
                    val urlStr = uri?.toString() ?: ""
                    if (urlStr.contains("/api/timedtext")) {
                        val pot = uri?.getQueryParameter("pot") ?: ""
                        if (pot.isNotBlank()) {
                            capturedPot = pot
                            capturedTimedTextUrl = urlStr
                        } else if (capturedTimedTextUrl.isEmpty()) {
                            capturedTimedTextUrl = urlStr
                        }
                    }
                } catch (_: Exception) {
                }
                return super.shouldInterceptRequest(view, request)
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                val reqId = activeReqId
                if (reqId > 0 && url != null && url.contains("youtube.com/watch")) {
                    injectExtractionScript(view, reqId)
                }
            }
        }

        hostContainer.addView(wv)
        webView = wv
        return wv
    }

    suspend fun extract(videoId: String): JSONObject {
        lastTargetVideoId = videoId
        capturedPot = ""
        capturedTimedTextUrl = ""
        return withTimeout(38_000L) {
            suspendCancellableCoroutine { cont ->
                val reqId = seq.incrementAndGet()
                mainHandler.post {
                    activeCont?.takeIf { it.isActive }?.resume(
                        JSONObject().put("ok", false).put("reason", "CANCELLED")
                    )
                    activeReqId = reqId
                    activeCont = cont
                    val wv = ensureWebView()
                    wv.stopLoading()
                    wv.loadUrl("https://www.youtube.com/watch?v=$videoId&bpctr=9999999999&has_verified=1")
                }
                cont.invokeOnCancellation {
                    mainHandler.post {
                        if (activeReqId == reqId) {
                            activeReqId = 0
                            activeCont = null
                            webView?.stopLoading()
                            webView?.loadUrl("about:blank")
                        }
                    }
                }
            }
        }
    }

    private fun injectExtractionScript(view: WebView?, reqId: Int) {
        val targetId = lastTargetVideoId
        val js = """
            (function() {
              const REQ_ID = $reqId;
              const TARGET_ID = ${JSONObject.quote(targetId)};
              if (window.__chinoExtractReq === REQ_ID) return;
              window.__chinoExtractReq = REQ_ID;

              function muteVideos(pauseToo) {
                try {
                  document.querySelectorAll('video').forEach(v => {
                    v.muted = true;
                    v.volume = 0;
                    if (pauseToo) v.pause();
                  });
                } catch(e) {}
              }

              function findPlayerResponse() {
                try {
                  const mp = document.getElementById('movie_player');
                  if (mp && typeof mp.getPlayerResponse === 'function') {
                    const pr = mp.getPlayerResponse();
                    if (pr && pr.videoDetails && pr.videoDetails.videoId === TARGET_ID) return pr;
                  }
                } catch(e) {}
                try {
                  const pr = window.ytInitialPlayerResponse;
                  if (pr && pr.videoDetails && pr.videoDetails.videoId === TARGET_ID) return pr;
                } catch(e) {}
                try {
                  const scripts = document.getElementsByTagName('script');
                  for (let i = 0; i < scripts.length; i++) {
                    const txt = scripts[i].textContent || '';
                    const idx = txt.indexOf('var ytInitialPlayerResponse = ');
                    if (idx >= 0) {
                      const start = idx + 'var ytInitialPlayerResponse = '.length;
                      let depth = 0, inStr = false, esc = false, end = -1;
                      for (let j = start; j < txt.length; j++) {
                        const ch = txt[j];
                        if (inStr) {
                          if (esc) { esc = false; }
                          else if (ch === '\\') { esc = true; }
                          else if (ch === '"') { inStr = false; }
                        } else {
                          if (ch === '"') inStr = true;
                          else if (ch === '{') depth++;
                          else if (ch === '}') {
                            depth--;
                            if (depth === 0) { end = j + 1; break; }
                          }
                        }
                      }
                      if (end > start) {
                        const parsed = JSON.parse(txt.slice(start, end));
                        if (parsed && (!parsed.videoDetails || parsed.videoDetails.videoId === TARGET_ID)) {
                          return parsed;
                        }
                      }
                    }
                  }
                } catch(e) {}
                return window.ytInitialPlayerResponse || null;
              }

              function rankTrack(t, langPrefixes) {
                const code = String(t.languageCode || '').toLowerCase();
                const vss = String(t.vssId || '').toLowerCase();
                const isAsr = t.kind === 'asr' || vss.startsWith('a.');
                let idx = -1;
                for (let i = 0; i < langPrefixes.length; i++) {
                  const p = langPrefixes[i];
                  if (code === p || code.startsWith(p + '-')) { idx = i; break; }
                }
                if (idx < 0) return 9999;
                return (isAsr ? 100 : 0) + idx;
              }

              function pickBest(tracks, prefixes) {
                let best = null, bestScore = 9999;
                for (const t of tracks) {
                  const sc = rankTrack(t, prefixes);
                  if (sc < bestScore) { bestScore = sc; best = t; }
                }
                return best;
              }

              function decodeEntities(str) {
                const el = document.createElement('textarea');
                el.innerHTML = str;
                return el.value;
              }

              function parseCaptionPayload(txt) {
                if (!txt || !txt.trim()) return [];
                if (txt.trim().startsWith('{')) {
                  try {
                    const data = JSON.parse(txt);
                    const evs = data.events || [];
                    const out = [];
                    for (const ev of evs) {
                      if (!ev.segs) continue;
                      const line = ev.segs.map(s => s.utf8 || '').join('').replace(/\s+/g, ' ').trim();
                      if (!line) continue;
                      const a = Math.max(0, Number(ev.tStartMs || 0));
                      const dur = Math.max(400, Number(ev.dDurationMs || 2500));
                      out.push({ a, b: a + dur, text: line });
                    }
                    if (out.length > 0) return out;
                  } catch(e) {}
                }
                if (txt.includes('<text')) {
                  try {
                    const doc = new DOMParser().parseFromString(txt, 'text/xml');
                    const nodes = doc.getElementsByTagName('text');
                    const out = [];
                    for (let i = 0; i < nodes.length; i++) {
                      const n = nodes[i];
                      const a = Math.round((parseFloat(n.getAttribute('start') || '0') || 0) * 1000);
                      const d = Math.round((parseFloat(n.getAttribute('dur') || '2.5') || 2.5) * 1000);
                      const line = decodeEntities(n.textContent || '').replace(/\s+/g, ' ').trim();
                      if (!line) continue;
                      out.push({ a, b: a + Math.max(400, d), text: line });
                    }
                    return out;
                  } catch(e) {}
                }
                return [];
              }

              function findPotFromPerf() {
                try {
                  const entries = performance.getEntriesByType('resource') || [];
                  for (let i = entries.length - 1; i >= 0; i--) {
                    const name = entries[i].name || '';
                    if (name.includes('/api/timedtext') && name.includes('pot=')) {
                      const u = new URL(name);
                      const pot = u.searchParams.get('pot');
                      if (pot) return { pot, url: name };
                    }
                  }
                } catch(e) {}
                try {
                  const pot = ChinoYtExtract.getCapturedPot();
                  const url = ChinoYtExtract.getCapturedTimedTextUrl();
                  if (pot) return { pot, url };
                } catch(e) {}
                return null;
              }

              async function triggerPotToken(track) {
                let found = findPotFromPerf();
                if (found && found.pot) return found;
                try {
                  muteVideos(false);
                  const mp = document.getElementById('movie_player');
                  if (mp) {
                    if (typeof mp.mute === 'function') mp.mute();
                    if (typeof mp.loadModule === 'function') mp.loadModule('captions');
                    if (typeof mp.setOption === 'function') {
                      mp.setOption('captions', 'track', { languageCode: track.languageCode });
                    }
                    const ccBtn = document.querySelector('.ytp-subtitles-button');
                    if (ccBtn && ccBtn.getAttribute('aria-pressed') === 'false') {
                      ccBtn.click();
                    }
                    if (typeof mp.playVideo === 'function') mp.playVideo();
                  }
                } catch(e) {}
                for (let k = 0; k < 24; k++) {
                  muteVideos(false);
                  found = findPotFromPerf();
                  if (found && found.pot) break;
                  await new Promise(r => setTimeout(r, 250));
                }
                muteVideos(true);
                return found;
              }

              let cachedPot = '';

              async function fetchTrackCues(track, allowPotTrigger) {
                if (!track || !track.baseUrl) return [];
                const buildUrl = (fmt, pot) => {
                  let u = track.baseUrl;
                  if (fmt && !u.includes('fmt=')) u += '&fmt=' + fmt;
                  if (pot && !u.includes('pot=')) u += '&pot=' + encodeURIComponent(pot) + '&c=WEB';
                  return u;
                };

                // 1) Intento rapido directo (con pot en cache si ya lo tenemos)
                for (const url of [buildUrl('json3', cachedPot), buildUrl('', cachedPot)]) {
                  try {
                    const r = await fetch(url, { credentials: 'include' });
                    const txt = await r.text();
                    const parsed = parseCaptionPayload(txt);
                    if (parsed.length > 0) return parsed;
                  } catch(e) {}
                }

                // 2) Si YouTube devolvio 200 vacio por exp=xpe, activar captions del player para capturar pot=
                if (allowPotTrigger && !cachedPot) {
                  const captured = await triggerPotToken(track);
                  if (captured && captured.pot) {
                    cachedPot = captured.pot;
                    for (const url of [buildUrl('json3', cachedPot), buildUrl('', cachedPot)]) {
                      try {
                        const r = await fetch(url, { credentials: 'include' });
                        const txt = await r.text();
                        const parsed = parseCaptionPayload(txt);
                        if (parsed.length > 0) return parsed;
                      } catch(e) {}
                    }
                  }
                }
                return [];
              }

              async function run() {
                muteVideos(true);
                let pr = null;
                for (let attempt = 0; attempt < 36; attempt++) {
                  muteVideos(true);
                  pr = findPlayerResponse();
                  if (pr && (pr.captions || pr.playabilityStatus)) break;
                  await new Promise(r => setTimeout(r, 250));
                }

                if (!pr) {
                  ChinoYtExtract.onResult(REQ_ID, JSON.stringify({
                    ok: false, reason: 'LOAD_FAILED', message: 'No pude leer la página de YouTube.'
                  }));
                  return;
                }

                const playStatus = (pr.playabilityStatus && pr.playabilityStatus.status) || '';
                const playReason = (pr.playabilityStatus && pr.playabilityStatus.reason) || '';
                const vd = pr.videoDetails || {};
                let tracks = (pr.captions && pr.captions.playerCaptionsTracklistRenderer && pr.captions.playerCaptionsTracklistRenderer.captionTracks) || [];

                if (!tracks.length) {
                  try {
                    const mp = document.getElementById('movie_player');
                    if (mp && typeof mp.getOption === 'function') {
                      const tl = mp.getOption('captions', 'tracklist');
                      if (Array.isArray(tl) && tl.length) tracks = tl;
                    }
                  } catch(e) {}
                }

                if (!tracks.length && (playStatus === 'LOGIN_REQUIRED' || playStatus === 'SIGNIN_REQUIRED')) {
                  ChinoYtExtract.onResult(REQ_ID, JSON.stringify({
                    ok: false,
                    reason: 'LOGIN_REQUIRED',
                    video_id: TARGET_ID,
                    message: playReason || 'YouTube pide iniciar sesión para ver los subtítulos.'
                  }));
                  return;
                }

                const zhTrack = pickBest(tracks, ['zh-hans', 'zh-cn', 'zh-sg', 'zh', 'zh-hant', 'zh-tw', 'zh-hk']);
                const esTrack = pickBest(tracks, ['es-419', 'es-es', 'es']);
                const enTrack = pickBest(tracks, ['en', 'en-us', 'en-gb']);

                if (!zhTrack) {
                  const avail = tracks.map(t => t.languageCode || '').filter(Boolean);
                  ChinoYtExtract.onResult(REQ_ID, JSON.stringify({
                    ok: false,
                    reason: playStatus === 'LOGIN_REQUIRED' ? 'LOGIN_REQUIRED' : 'NO_ZH_SUBS',
                    video_id: TARGET_ID,
                    titulo: vd.title || TARGET_ID,
                    canal: vd.author || '',
                    duracion: Number(vd.lengthSeconds || 0),
                    available_langs: avail
                  }));
                  return;
                }

                const zhCues = await fetchTrackCues(zhTrack, true);
                const esCues = esTrack ? await fetchTrackCues(esTrack, false) : [];
                const enCues = enTrack ? await fetchTrackCues(enTrack, false) : [];
                muteVideos(true);

                if (!zhCues.length) {
                  ChinoYtExtract.onResult(REQ_ID, JSON.stringify({
                    ok: false,
                    reason: 'EMPTY_TRACK',
                    video_id: TARGET_ID,
                    titulo: vd.title || TARGET_ID
                  }));
                  return;
                }

                ChinoYtExtract.onResult(REQ_ID, JSON.stringify({
                  ok: true,
                  video_id: TARGET_ID,
                  titulo: vd.title || TARGET_ID,
                  canal: vd.author || '',
                  duracion: Number(vd.lengthSeconds || 0),
                  embeddable: pr.playabilityStatus ? (pr.playabilityStatus.playableInEmbed !== false) : true,
                  zh_lang: zhTrack.languageCode || 'zh',
                  zh_auto: zhTrack.kind === 'asr' || String(zhTrack.vssId || '').startsWith('a.'),
                  zh_cues: zhCues,
                  es_cues: esCues,
                  en_cues: enCues
                }));
              }

              run().catch(err => {
                muteVideos(true);
                ChinoYtExtract.onResult(REQ_ID, JSON.stringify({
                  ok: false, reason: 'JS_ERROR', message: String(err && err.message || err)
                }));
              });
            })();
        """.trimIndent()
        view?.evaluateJavascript(js, null)
    }

    private inner class ExtractJsBridge {
        @JavascriptInterface
        fun getCapturedPot(): String = capturedPot

        @JavascriptInterface
        fun getCapturedTimedTextUrl(): String = capturedTimedTextUrl

        @JavascriptInterface
        fun onResult(reqId: Int, jsonStr: String) {
            mainHandler.post {
                if (reqId != activeReqId) return@post
                val cont = activeCont
                activeReqId = 0
                activeCont = null
                webView?.stopLoading()
                webView?.loadUrl("about:blank")
                if (cont != null && cont.isActive) {
                    val obj = try {
                        JSONObject(jsonStr)
                    } catch (e: Exception) {
                        JSONObject().put("ok", false).put("reason", "PARSE_ERROR").put("message", e.message)
                    }
                    cont.resume(obj)
                }
            }
        }
    }

    fun destroy() {
        mainHandler.post {
            activeCont?.takeIf { it.isActive }?.resume(
                JSONObject().put("ok", false).put("reason", "DESTROYED")
            )
            activeCont = null
            webView?.let {
                it.stopLoading()
                hostContainer.removeView(it)
                it.destroy()
            }
            webView = null
        }
    }
}
