package com.videocomia.curso;

import android.app.Activity;
import android.content.*;
import android.content.pm.ActivityInfo;
import android.os.*;
import android.view.*;
import android.webkit.*;
import android.widget.*;

public class Tela extends Activity {
    private WebView web;
    private FrameLayout raiz;
    private View cheia;
    private WebChromeClient.CustomViewCallback fecha;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        raiz = new FrameLayout(this);
        web = new WebView(this);
        raiz.addView(web, new FrameLayout.LayoutParams(-1, -1));
        setContentView(raiz);
        // respeita a barra de status e a de navegação
        raiz.setOnApplyWindowInsetsListener((v, i) -> {
            if (cheia == null) v.setPadding(i.getSystemWindowInsetLeft(), i.getSystemWindowInsetTop(), i.getSystemWindowInsetRight(), i.getSystemWindowInsetBottom());
            else v.setPadding(0, 0, 0, 0);
            return i;
        });
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setTextZoom(100);
        s.setMediaPlaybackRequiresUserGesture(false);
        web.addJavascriptInterface(new Ponte(), "Aparelho");
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                String u = r.getUrl().toString();
                if (u.startsWith("file:///android_asset/")) return false;
                if (u.startsWith("https://")) try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (Exception e) { }
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onShowCustomView(View v, CustomViewCallback c) {
                cheia = v; fecha = c;
                v.setBackgroundColor(0xff000000);
                raiz.setPadding(0, 0, 0, 0);
                raiz.addView(v, new FrameLayout.LayoutParams(-1, -1));
                setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
                getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                raiz.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
            }
            @Override public void onHideCustomView() { sair(); }
        });
        web.loadUrl("file:///android_asset/index.html");
    }

    private void sair() {
        if (cheia == null) return;
        raiz.removeView(cheia);
        cheia = null;
        if (fecha != null) fecha.onCustomViewHidden();
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        raiz.setSystemUiVisibility(0);
        raiz.requestApplyInsets();
    }

    @Override public void onBackPressed() {
        if (cheia != null) { sair(); return; }
        web.evaluateJavascript("voltar()", r -> { if (!"true".equals(r)) finish(); });
    }
    @Override protected void onPause() { super.onPause(); web.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); }

    class Ponte {
        @JavascriptInterface public void copiar(String t) {
            runOnUiThread(() -> ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("prompt", t)));
        }
    }
}
