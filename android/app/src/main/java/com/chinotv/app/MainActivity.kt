package com.chinotv.app

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Intent
import android.content.pm.ActivityInfo
import android.graphics.Color
import android.os.Bundle
import android.view.View
import android.view.ViewGroup
import android.webkit.CookieManager
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.webkit.WebViewAssetLoader
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.codescanner.GmsBarcodeScannerOptions
import com.google.mlkit.vision.codescanner.GmsBarcodeScanning
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import org.json.JSONObject

/**
 * Actividad principal de Zimu Subtitler para Android.
 * Aloja la interfaz web en origen HTTPS seguro via WebViewAssetLoader,
 * recibe enlaces compartidos desde YouTube (ACTION_SEND), escanea QR de la PC
 * y coordina el extractor de subtitulos, ML Kit Translate y la sincronizacion con PC.
 */
class MainActivity : AppCompatActivity() {

    private lateinit var rootFrame: FrameLayout
    private lateinit var webView: WebView
    private lateinit var store: LocalVideoStore
    private lateinit var pcSync: PcSyncManager
    private lateinit var mediaServer: LocalMediaServer
    private lateinit var ytExtractor: YouTubeExtractor
    private lateinit var translator: MlKitTranslator
    private lateinit var bridge: ChinoBridge

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private var customFullscreenView: View? = null
    private var customViewCallback: WebChromeClient.CustomViewCallback? = null
    private var pendingSharedText: String? = null
    private var pageReady: Boolean = false

    private val ytLoginLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        val loggedIn = ytExtractor.hasYouTubeSession() || result.resultCode == Activity.RESULT_OK
        bridge.sendEvent("yt_login_result", JSONObject().put("logged_in", loggedIn))
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        window.statusBarColor = Color.parseColor("#0B0F17")
        window.navigationBarColor = Color.parseColor("#0B0F17")

        rootFrame = FrameLayout(this).apply {
            setBackgroundColor(Color.parseColor("#0B0F17"))
            layoutParams = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        }
        ViewCompat.setOnApplyWindowInsetsListener(rootFrame) { v, insets ->
            if (customFullscreenView != null) {
                v.setPadding(0, 0, 0, 0)
            } else {
                val bars = insets.getInsets(
                    WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.ime()
                )
                v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            }
            insets
        }
        setContentView(rootFrame)

        store = LocalVideoStore(this)
        pcSync = PcSyncManager(store)
        mediaServer = LocalMediaServer(
            store = store,
            pcClientProvider = { pcSync.httpClient },
            pcBaseUrlProvider = { store.getPcUrl() },
            pcTokenProvider = { store.getPcToken() },
            pcCookieProvider = { store.getPcCookie() }
        )
        mediaServer.start()

        translator = MlKitTranslator()
        ytExtractor = YouTubeExtractor(rootFrame)

        webView = WebView(this).apply {
            setBackgroundColor(Color.parseColor("#0B0F17"))
            layoutParams = FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        }
        rootFrame.addView(webView)

        val settings = webView.settings
        settings.javaScriptEnabled = true
        settings.domStorageEnabled = true
        settings.mediaPlaybackRequiresUserGesture = false
        settings.mixedContentMode = WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE
        settings.cacheMode = WebSettings.LOAD_DEFAULT
        settings.allowFileAccess = false

        val cm = CookieManager.getInstance()
        cm.setAcceptCookie(true)
        cm.setAcceptThirdPartyCookies(webView, true)

        bridge = ChinoBridge(
            activity = this,
            webView = webView,
            scope = scope,
            store = store,
            mediaServer = mediaServer,
            pcSync = pcSync,
            ytExtractor = ytExtractor,
            translator = translator
        )
        webView.addJavascriptInterface(bridge, "ChinoAndroid")
        AppUpdater.attach(application)
        AppUpdater.onChange = { bridge.sendEvent("update_state", AppUpdater.stateJson(this)) }

        // Dominio HTTPS publico valido para evitar YouTube Error 153 en reproductor embebido
        val assetLoader = WebViewAssetLoader.Builder()
            .setDomain("pablowdev.github.io")
            .addPathHandler("/android-app/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(
                view: WebView,
                request: WebResourceRequest
            ): WebResourceResponse? {
                val uri = request.url
                if (uri.host == "pablowdev.github.io" && (uri.path ?: "").startsWith("/android-app/")) {
                    return assetLoader.shouldInterceptRequest(uri)
                }
                return super.shouldInterceptRequest(view, request)
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                if (url != null && url.contains("/android-app/")) {
                    pageReady = true
                    flushSharedIntent()
                }
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onShowCustomView(view: View?, callback: CustomViewCallback?) {
                if (view == null) return
                if (customFullscreenView != null) {
                    callback?.onCustomViewHidden()
                    return
                }
                customFullscreenView = view
                customViewCallback = callback
                rootFrame.addView(
                    view,
                    FrameLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT,
                        ViewGroup.LayoutParams.MATCH_PARENT
                    )
                )
                rootFrame.setPadding(0, 0, 0, 0)
                setSystemBarsHidden(true)
                requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
            }

            override fun onHideCustomView() {
                exitCustomFullscreen()
            }
        }

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (customFullscreenView != null) {
                    exitCustomFullscreen()
                    return
                }
                webView.evaluateJavascript("window.__chinoHandleBack ? window.__chinoHandleBack() : false") { res ->
                    if (res != "true") {
                        isEnabled = false
                        onBackPressedDispatcher.onBackPressed()
                        isEnabled = true
                    }
                }
            }
        })

        captureSharedIntent(intent)
        webView.loadUrl("https://pablowdev.github.io/android-app/index.html")
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        captureSharedIntent(intent)
        flushSharedIntent()
    }

    private fun captureSharedIntent(intent: Intent?) {
        if (intent?.action == Intent.ACTION_SEND && intent.type == "text/plain") {
            val shared = intent.getStringExtra(Intent.EXTRA_TEXT)
            if (!shared.isNullOrBlank()) {
                pendingSharedText = shared
            }
        }
    }

    private fun flushSharedIntent() {
        val text = pendingSharedText ?: return
        if (!pageReady) return
        pendingSharedText = null
        bridge.sendEvent("shared_link", JSONObject().put("text", text))
    }

    fun launchYouTubeLogin() {
        ytLoginLauncher.launch(Intent(this, YouTubeLoginActivity::class.java))
    }

    fun launchQrScanner() {
        try {
            val options = GmsBarcodeScannerOptions.Builder()
                .setBarcodeFormats(Barcode.FORMAT_QR_CODE)
                .enableAutoZoom()
                .build()
            val scanner = GmsBarcodeScanning.getClient(this, options)
            scanner.startScan()
                .addOnSuccessListener { barcode ->
                    val raw = barcode.rawValue ?: ""
                    if (raw.isNotBlank()) {
                        bridge.sendEvent("qr_scanned", JSONObject().put("value", raw))
                    }
                }
                .addOnFailureListener { e ->
                    bridge.sendEvent(
                        "qr_error",
                        JSONObject().put("message", e.localizedMessage ?: "No pude abrir el lector QR.")
                    )
                }
        } catch (e: Exception) {
            bridge.sendEvent(
                "qr_error",
                JSONObject().put("message", e.localizedMessage ?: "No pude abrir el lector QR.")
            )
        }
    }

    private fun exitCustomFullscreen() {
        customFullscreenView?.let { rootFrame.removeView(it) }
        customFullscreenView = null
        customViewCallback?.onCustomViewHidden()
        customViewCallback = null
        setSystemBarsHidden(false)
        requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
        ViewCompat.requestApplyInsets(rootFrame)
    }

    private fun setSystemBarsHidden(hidden: Boolean) {
        val ctrl = WindowCompat.getInsetsController(window, window.decorView)
        if (hidden) {
            ctrl.hide(WindowInsetsCompat.Type.systemBars())
            ctrl.systemBarsBehavior =
                WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        } else {
            ctrl.show(WindowInsetsCompat.Type.systemBars())
        }
    }

    override fun onStart() {
        super.onStart()
        AppUpdater.onOpen(this)
    }

    override fun onStop() {
        AppUpdater.onLeave(this)
        super.onStop()
    }

    override fun onDestroy() {
        AppUpdater.onChange = null
        scope.cancel()
        mediaServer.stop()
        ytExtractor.destroy()
        translator.close()
        try {
            webView.destroy()
        } catch (_: Exception) {
        }
        super.onDestroy()
    }
}
