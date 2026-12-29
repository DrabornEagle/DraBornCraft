package com.draborneagle.craft;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.PendingIntent;
import android.content.ActivityNotFoundException;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageInfo;
import android.content.pm.PackageInstaller;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.provider.Settings;
import android.text.InputType;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.window.OnBackInvokedDispatcher;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Oyunu tam ekran açan ince kabuk: dosyaları yerelden sunar, güncellemeyi Patcher ile GitHub'dan kurar. */
public class MainActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net", BASE = "https://" + HOST + "/", DEPO = "https://raw.githubusercontent.com/DrabornEagle/DraBornCraft/HEAD/dist/", APK = "https://github.com/DrabornEagle/DraBornCraft/releases/latest/download/DraBornCraft.apk", KUR = "com.draborneagle.craft.KURULUM";
    private static final Pattern ARALIK = Pattern.compile("bytes=(\\d+)-(\\d*)");
    private static final int[] YON = {ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE, ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT, ActivityInfo.SCREEN_ORIENTATION_FULL_USER};

    private WebView web;
    private FrameLayout kok;
    private Patcher yama;
    private final AtomicBoolean mesgul = new AtomicBoolean();
    private BroadcastReceiver kurulum;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        setRequestedOrientation(YON[yon()]);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        yama = new Patcher(new File(getFilesDir(), "www"), DEPO, p -> getAssets().open(p));
        yama.init();
        kok = new FrameLayout(this);
        kok.setBackgroundColor(0xFF07130F);
        setContentView(kok);
        if (Build.VERSION.SDK_INT >= 30) kok.setOnApplyWindowInsetsListener((v, i) -> { v.setPadding(0, 0, 0, i.getInsets(WindowInsets.Type.ime()).bottom); return i; });
        if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::geri);
        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG);
        ac();
        surumDenetle();
    }

    private int yon() { return Math.max(0, Math.min(2, getPreferences(MODE_PRIVATE).getInt("yon", 0))); }

    @SuppressLint({"SetJavaScriptEnabled"})
    private void ac() {
        web = new WebView(this) {
            // Yatay ekranda klavyenin oyunu tümüyle kaplamasını önler
            @Override public InputConnection onCreateInputConnection(EditorInfo e) {
                InputConnection c = super.onCreateInputConnection(e);
                e.imeOptions |= EditorInfo.IME_FLAG_NO_FULLSCREEN | EditorInfo.IME_FLAG_NO_EXTRACT_UI;
                if (e.inputType == InputType.TYPE_NULL) return null;
                return c;
            }
        };
        web.setBackgroundColor(0xFF07130F);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setLongClickable(false);
        web.setOnLongClickListener(v -> true);
        web.setHapticFeedbackEnabled(false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        s.setTextZoom(100);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        web.addJavascriptInterface(new Kopru(), "DBC");
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return HOST.equals(r.getUrl().getHost()) ? sun(r) : null; }

            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if (HOST.equals(u.getHost())) return false;
                if ("https".equals(u.getScheme())) disari(u);
                return true;
            }

            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                kok.removeView(v);
                v.destroy();
                if (v == web) ac();
                return true;
            }
        });
        kok.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        web.loadUrl(BASE + "index.html");
    }

    private void disari(Uri u) { try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (ActivityNotFoundException ignored) { } }

    /** Yerel dosyayı, istenirse yalnız bir bölümünü (müzik için) sunar. */
    private WebResourceResponse sun(WebResourceRequest r) {
        String p = r.getUrl().getPath();
        p = p == null || p.length() < 2 ? "index.html" : p.substring(1);
        Map<String, String> h = new HashMap<>();
        h.put("Cache-Control", "no-store");
        try {
            InputStream in = yama.open(p);
            long n = in.available();
            String ar = null;
            for (Map.Entry<String, String> e : r.getRequestHeaders().entrySet()) if ("range".equalsIgnoreCase(e.getKey())) ar = e.getValue();
            h.put("Accept-Ranges", "bytes");
            Matcher m = ar == null ? null : ARALIK.matcher(ar);
            if (m != null && m.matches()) {
                long a = Long.parseLong(m.group(1)), z = m.group(2).isEmpty() ? n - 1 : Math.min(n - 1, Long.parseLong(m.group(2)));
                if (a > z) { in.close(); h.put("Content-Range", "bytes */" + n); return new WebResourceResponse("text/plain", null, 416, "Range Not Satisfiable", h, new ByteArrayInputStream(new byte[0])); }
                for (long k = a; k > 0; ) { long q = in.skip(k); if (q <= 0) break; k -= q; }
                h.put("Content-Range", "bytes " + a + "-" + z + "/" + n);
                h.put("Content-Length", String.valueOf(z - a + 1));
                return new WebResourceResponse(tur(p), null, 206, "Partial Content", h, new Sinirli(in, z - a + 1));
            }
            h.put("Content-Length", String.valueOf(n));
            return new WebResourceResponse(tur(p), p.endsWith(".html") || p.endsWith(".js") || p.endsWith(".css") || p.endsWith(".json") ? "utf-8" : null, 200, "OK", h, in);
        } catch (IOException e) {
            return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", h, new ByteArrayInputStream(new byte[0]));
        }
    }

    private static String tur(String p) {
        switch (p.substring(p.lastIndexOf('.') + 1)) {
            case "html": return "text/html";
            case "js": return "text/javascript";
            case "css": return "text/css";
            case "json": return "application/json";
            case "webmanifest": return "application/manifest+json";
            case "webp": return "image/webp";
            case "png": return "image/png";
            case "jpg": return "image/jpeg";
            case "mp3": return "audio/mpeg";
            case "woff2": return "font/woff2";
            default: return "application/octet-stream";
        }
    }

    private static final class Sinirli extends FilterInputStream {
        private long k;
        Sinirli(InputStream in, long k) { super(in); this.k = k; }
        @Override public int read() throws IOException { if (k <= 0) return -1; int r = super.read(); if (r >= 0) k--; return r; }
        @Override public int read(byte[] b, int o, int l) throws IOException { if (k <= 0) return -1; int r = super.read(b, o, (int) Math.min(l, k)); if (r > 0) k -= r; return r; }
        @Override public int available() throws IOException { return (int) Math.min(k, super.available()); }
    }

    /** Sayfadaki __dbc(tür, veri) işlevini çağırır. */
    private void bildir(String t, Object v) {
        String j = v == null ? "null" : v instanceof String ? JSONObject.quote((String) v) : v.toString();
        runOnUiThread(() -> { if (web != null) web.evaluateJavascript("globalThis.__dbc&&__dbc(" + JSONObject.quote(t) + "," + j + ")", null); });
    }

    private Patcher.Ilerleme ilerleme() {
        AtomicLong son = new AtomicLong();
        return (g, t, s, f) -> {
            long n = SystemClock.elapsedRealtime(), o = son.get();
            if ((n - o < 90 && g < t) || !son.compareAndSet(o, n)) return;
            try { bildir("p", new JSONArray().put(g).put(t).put(s).put(f)); } catch (JSONException ignored) { }
        };
    }

    private final class Kopru {
        @JavascriptInterface public int shell() { return BuildConfig.VERSION_CODE; }

        @JavascriptInterface public void update(String m, String f) {
            if (!mesgul.compareAndSet(false, true)) return;
            new Thread(() -> {
                try { yama.update(m, f, ilerleme()); bildir("ok", null); } catch (Exception e) { bildir("er", e.getMessage() == null ? "İndirme hatası" : e.getMessage()); } finally { mesgul.set(false); }
            }, "yama").start();
        }

        @JavascriptInterface public void reload() { runOnUiThread(() -> { yama.init(); web.loadUrl(BASE + "index.html"); }); }

        @JavascriptInterface public int orient(int i) {
            if (i >= 0 && i < YON.length) { getPreferences(MODE_PRIVATE).edit().putInt("yon", i).apply(); runOnUiThread(() -> setRequestedOrientation(YON[i])); return i; }
            return yon();
        }

        @JavascriptInterface public void apk(String ignored) {
            if (Build.VERSION.SDK_INT >= 26 && !getPackageManager().canRequestPackageInstalls()) {
                runOnUiThread(() -> { try { startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + getPackageName()))); } catch (ActivityNotFoundException e) { disari(Uri.parse(APK)); } });
                bildir("er", "Kuruluma izin verip yeniden dokun");
                return;
            }
            if (!mesgul.compareAndSet(false, true)) return;
            new Thread(() -> { try { apkKur(); } catch (Exception e) { bildir("er", e.getMessage() == null ? "APK indirilemedi" : e.getMessage()); } finally { mesgul.set(false); } }, "apk").start();
        }
    }

    // --- Uygulamanın kendini güncellemesi: imza eşleşmesini Android denetler
    private void apkKur() throws IOException {
        File f = new File(getCacheDir(), "yeni.apk");
        HttpURLConnection c = (HttpURLConnection) new URL(APK).openConnection();
        c.setConnectTimeout(15000);
        c.setReadTimeout(25000);
        long n = 0, t0 = SystemClock.elapsedRealtime();
        Patcher.Ilerleme il = ilerleme();
        try {
            if (c.getResponseCode() != 200) throw new IOException("APK bulunamadı " + c.getResponseCode());
            long top = Math.max(1, c.getContentLengthLong());
            try (InputStream in = c.getInputStream(); OutputStream o = new FileOutputStream(f)) {
                byte[] b = new byte[65536];
                for (int r; (r = in.read(b)) > 0; ) { o.write(b, 0, r); n += r; il.on(n, top, n / Math.max(.2, (SystemClock.elapsedRealtime() - t0) / 1e3), "DraBornCraft.apk"); }
            }
        } finally { c.disconnect(); }
        PackageInfo pi = getPackageManager().getPackageArchiveInfo(f.getPath(), 0);
        if (pi == null || !getPackageName().equals(pi.packageName)) throw new IOException("İndirilen dosya bu oyuna ait değil");
        PackageInstaller in = getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams sp = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        sp.setAppPackageName(getPackageName());
        int id = in.createSession(sp);
        dinle();
        try (PackageInstaller.Session s = in.openSession(id)) {
            try (InputStream i = new FileInputStream(f); OutputStream o = s.openWrite("oyun", 0, f.length())) {
                byte[] b = new byte[65536];
                for (int r; (r = i.read(b)) > 0; ) o.write(b, 0, r);
                s.fsync(o);
            }
            s.commit(PendingIntent.getBroadcast(this, id, new Intent(KUR).setPackage(getPackageName()), PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0)).getIntentSender());
        }
        bildir("ok", null);
    }

    @SuppressLint("UnspecifiedRegisterReceiverFlag")
    private synchronized void dinle() {
        if (kurulum != null) return;
        kurulum = new BroadcastReceiver() {
            @Override public void onReceive(Context c, Intent i) {
                int d = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
                if (d == PackageInstaller.STATUS_PENDING_USER_ACTION) {
                    Intent onay = Build.VERSION.SDK_INT >= 33 ? i.getParcelableExtra(Intent.EXTRA_INTENT, Intent.class) : i.getParcelableExtra(Intent.EXTRA_INTENT);
                    if (onay != null) startActivity(onay);
                } else if (d != PackageInstaller.STATUS_SUCCESS) bildir("er", "Kurulum tamamlanmadı");
            }
        };
        IntentFilter f = new IntentFilter(KUR);
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(kurulum, f, Context.RECEIVER_NOT_EXPORTED); else registerReceiver(kurulum, f);
    }

    private void surumDenetle() {
        Matcher m = Pattern.compile("Chrome/(\\d+)").matcher(web.getSettings().getUserAgentString());
        if (m.find() && Integer.parseInt(m.group(1)) < 111) new AlertDialog.Builder(this).setTitle("Android System WebView eski").setMessage("Oyunun düzgün çalışması için Play Store'dan Android System WebView ve Chrome'u güncelle.").setPositiveButton("Güncelle", (d, w) -> disari(Uri.parse("https://play.google.com/store/apps/details?id=com.google.android.webview"))).setNegativeButton("Devam et", null).show();
    }

    // --- Yaşam döngüsü ve tam ekran
    private void geri() { web.evaluateJavascript("globalThis.__geri?!!__geri():false", v -> { if (!"true".equals(v)) moveTaskToBack(true); }); }

    @SuppressWarnings("deprecation")
    @SuppressLint("GestureBackNavigation")
    @Override public void onBackPressed() { geri(); }

    @SuppressWarnings("deprecation")
    private void tamEkran() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c = getWindow().getInsetsController();
            if (c != null) { c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); c.hide(WindowInsets.Type.systemBars()); }
        } else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) tamEkran(); }

    @Override protected void onResume() { super.onResume(); web.onResume(); web.resumeTimers(); }

    @Override protected void onPause() { web.onPause(); web.pauseTimers(); super.onPause(); }

    @Override protected void onDestroy() {
        if (kurulum != null) unregisterReceiver(kurulum);
        kok.removeAllViews();
        web.destroy();
        web = null;
        super.onDestroy();
    }
}
