package com.chinotv.app

import android.annotation.SuppressLint
import android.app.Activity
import android.graphics.Color
import android.os.Bundle
import android.view.Gravity
import android.view.ViewGroup
import android.webkit.CookieManager
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat

/**
 * Pantalla nativa para iniciar sesion una sola vez en tu propia cuenta de YouTube.
 * Las cookies quedan unicamente en el almacenamiento privado de este telefono.
 */
class YouTubeLoginActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    private lateinit var statusLabel: TextView
    private lateinit var doneBtn: Button

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.parseColor("#0B0F17"))
            layoutParams = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        }

        val dp = resources.displayMetrics.density
        val padH = (12 * dp).toInt()
        val padV = (10 * dp).toInt()

        val bar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setBackgroundColor(Color.parseColor("#131A27"))
            setPadding(padH, padV, padH, padV)
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        }

        val closeBtn = Button(this).apply {
            text = "← Volver"
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.parseColor("#1E293B"))
            textSize = 13f
            setOnClickListener {
                CookieManager.getInstance().flush()
                setResult(if (isLoggedIn()) Activity.RESULT_OK else Activity.RESULT_CANCELED)
                finish()
            }
        }

        statusLabel = TextView(this).apply {
            text = "Iniciá sesión en YouTube"
            setTextColor(Color.parseColor("#E5EEFC"))
            textSize = 14f
            setPadding((10 * dp).toInt(), 0, (10 * dp).toInt(), 0)
            layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f)
        }

        doneBtn = Button(this).apply {
            text = "Listo"
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.parseColor("#E5484D"))
            textSize = 13f
            setOnClickListener {
                CookieManager.getInstance().flush()
                setResult(if (isLoggedIn()) Activity.RESULT_OK else Activity.RESULT_CANCELED)
                finish()
            }
        }

        bar.addView(closeBtn)
        bar.addView(statusLabel)
        bar.addView(doneBtn)

        webView = WebView(this).apply {
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                0,
                1f
            )
        }

        val s = webView.settings
        s.javaScriptEnabled = true
        s.domStorageEnabled = true
        s.cacheMode = WebSettings.LOAD_DEFAULT
        // Quitar "; wv" del User-Agent para que Google permita el inicio de sesion sin rechazar WebView
        val cleanUa = (s.userAgentString ?: "")
            .replace("; wv", "")
            .replace(Regex("Version/\\d+\\.\\d+\\s+"), "")
        if (cleanUa.isNotBlank()) s.userAgentString = cleanUa

        val cm = CookieManager.getInstance()
        cm.setAcceptCookie(true)
        cm.setAcceptThirdPartyCookies(webView, true)

        webView.webChromeClient = WebChromeClient()
        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                return false
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                cm.flush()
                if (isLoggedIn()) {
                    statusLabel.text = "✓ Sesión activa en YouTube"
                    statusLabel.setTextColor(Color.parseColor("#7CE07C"))
                    doneBtn.text = "✓ Continuar"
                    doneBtn.setBackgroundColor(Color.parseColor("#2E9E44"))
                    if (url != null && (url.contains("youtube.com") && !url.contains("accounts.google"))) {
                        setResult(Activity.RESULT_OK)
                        finish()
                    }
                }
            }
        }

        root.addView(bar)
        root.addView(webView)
        ViewCompat.setOnApplyWindowInsetsListener(root) { v, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.ime()
            )
            v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            insets
        }
        setContentView(root)

        webView.loadUrl(
            "https://accounts.google.com/ServiceLogin?service=youtube&uilel=3&passive=true&continue=https%3A%2F%2Fm.youtube.com%2F"
        )
    }

    private fun isLoggedIn(): Boolean {
        val cm = CookieManager.getInstance()
        val c1 = cm.getCookie("https://www.youtube.com") ?: ""
        val c2 = cm.getCookie("https://m.youtube.com") ?: ""
        val all = "$c1; $c2"
        return all.contains("SAPISID=") || all.contains("__Secure-3PAPISID=") || all.contains("HSID=")
    }

    override fun onDestroy() {
        try {
            webView.destroy()
        } catch (_: Exception) {
        }
        super.onDestroy()
    }
}
