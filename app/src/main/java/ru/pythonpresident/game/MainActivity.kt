package ru.pythonpresident.game

import android.app.Activity
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.webkit.WebViewClient
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

class MainActivity : Activity() {
    private lateinit var webView: WebView
    private lateinit var engine: com.chaquo.python.PyObject

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!Python.isStarted()) Python.start(AndroidPlatform(this))
        engine = Python.getInstance().getModule("game_engine")
        engine.callAttr("initialize", filesDir.absolutePath)

        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.settings.domStorageEnabled = true
        webView.settings.allowFileAccess = true
        webView.settings.allowContentAccess = false
        webView.webViewClient = WebViewClient()
        webView.webChromeClient = WebChromeClient()
        webView.addJavascriptInterface(GameBridge(), "Android")
        setContentView(webView)
        webView.loadUrl("file:///android_asset/index.html")
    }

    inner class GameBridge {
        @JavascriptInterface
        fun runPython(code: String): String = try {
            engine.callAttr("run_code", code).toString()
        } catch (_: Exception) {
            """{"ok":false,"output":"","error":"Ошибка запуска Python"}"""
        }

        @JavascriptInterface
        fun getState(): String = engine.callAttr("get_state_json").toString()

        @JavascriptInterface
        fun getLessons(): String = engine.callAttr("get_lessons_json").toString()
    }

    @Deprecated("Deprecated in Android")
    override fun onBackPressed() {
        if (::webView.isInitialized && webView.canGoBack()) webView.goBack() else super.onBackPressed()
    }
}
