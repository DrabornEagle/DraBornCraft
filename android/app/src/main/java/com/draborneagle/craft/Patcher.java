package com.draborneagle.craft;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Oyun dosyalarını sunar ve GitHub'daki yeni derlemeyi kurar.
 * Paketteki dosyalar temel sürümdür. İndirilenler ayrı bir klasöre yazılır, SHA-256 ile doğrulanır
 * ve ancak hepsi tamamsa "aktif" dosyası yeni klasörü gösterir. Yarım kalan indirme oyunu bozmaz.
 */
final class Patcher {
    interface Kaynak { InputStream open(String p) throws IOException; }
    interface Ilerleme { void on(long got, long total, double speed, String file); }

    private final File root;
    private final String base;
    private final Kaynak paket;
    private volatile File dir;

    Patcher(File root, String base, Kaynak paket) { this.root = root; this.base = base; this.paket = paket; }

    static boolean temiz(String p) { return p != null && !p.isEmpty() && p.length() < 200 && p.matches("[A-Za-z0-9_][A-Za-z0-9_./-]*") && !p.contains("..") && !p.contains("//"); }

    static boolean yeni(JSONObject a, JSONObject b) {
        String[] x = a.optString("version", "0").split("\\."), y = b.optString("version", "0").split("\\.");
        for (int i = 0; i < 3; i++) {
            int p = i < x.length ? sayi(x[i]) : 0, q = i < y.length ? sayi(y[i]) : 0;
            if (p != q) return p > q;
        }
        return a.optString("build").compareTo(b.optString("build")) > 0;
    }

    private static int sayi(String s) { try { return Integer.parseInt(s); } catch (NumberFormatException e) { return 0; } }

    /** Açılışta çağrılır: geçerli indirilen sürümü seçer, eskileri siler. */
    synchronized void init() {
        dir = null;
        File ptr = new File(root, "aktif");
        try {
            if (ptr.exists()) {
                String ad = new String(oku(new FileInputStream(ptr)), StandardCharsets.UTF_8).trim();
                File d = new File(root, ad);
                if (temiz(ad) && !ad.contains("/") && gecerli(d)) dir = d;
            }
        } catch (IOException | JSONException e) { dir = null; }
        File[] all = root.listFiles();
        if (all != null) for (File f : all) if (!f.equals(dir) && !(dir != null && f.equals(ptr))) sil(f);
    }

    private boolean gecerli(File d) throws IOException, JSONException {
        File mf = new File(d, "manifest.json");
        if (!mf.exists()) return false;
        JSONObject m = new JSONObject(new String(oku(new FileInputStream(mf)), StandardCharsets.UTF_8));
        JSONObject a = new JSONObject(new String(oku(paket.open("manifest.json")), StandardCharsets.UTF_8));
        if (!yeni(m, a)) return false;
        // Klasörde olmayan her dosya paketteki ile aynı olmalı (uygulama güncellenmiş olabilir)
        Map<String, String> ph = new HashMap<>();
        JSONArray L = a.getJSONArray("files");
        for (int i = 0; i < L.length(); i++) ph.put(L.getJSONObject(i).getString("p"), L.getJSONObject(i).getString("h"));
        L = m.getJSONArray("files");
        for (int i = 0; i < L.length(); i++) {
            JSONObject f = L.getJSONObject(i);
            File q = new File(d, f.getString("p"));
            if (q.exists() ? q.length() != f.getLong("s") : !f.getString("h").equals(ph.get(f.getString("p")))) return false;
        }
        return true;
    }

    InputStream open(String p) throws IOException {
        if (!temiz(p)) throw new IOException("yol");
        File d = dir;
        if (d != null) { File f = new File(d, p); if (f.isFile()) return new FileInputStream(f); }
        return paket.open(p);
    }

    void update(String manifest, String files, Ilerleme cb) throws IOException, JSONException {
        JSONObject m = new JSONObject(manifest);
        JSONArray L = new JSONArray(files);
        String build = m.optString("build"), ad = ("v" + m.getString("version") + "-" + build).replaceAll("[^A-Za-z0-9.-]", "").replace("..", ".");
        File eski = dir, d = new File(root, ad);
        if (d.equals(eski)) throw new IOException("Bu sürüm zaten kurulu");
        sil(d);
        if (!d.mkdirs()) throw new IOException("Depolama alanı açılamadı");
        long top = 0;
        List<JSONObject> isler = new ArrayList<>();
        for (int i = 0; i < L.length(); i++) {
            JSONObject f = L.getJSONObject(i);
            if (!temiz(f.getString("p"))) throw new IOException("Geçersiz dosya adı");
            top += f.getLong("s");
            isler.add(f);
        }
        final long total = top, t0 = System.nanoTime();
        AtomicLong got = new AtomicLong();
        ExecutorService ex = Executors.newFixedThreadPool(4);
        try {
            List<Future<?>> fs = new ArrayList<>();
            for (JSONObject f : isler) fs.add(ex.submit(() -> { indir(d, f, build, got, total, t0, cb); return null; }));
            for (Future<?> f : fs) f.get();
        } catch (ExecutionException e) {
            sil(d);
            throw new IOException(e.getCause() != null ? e.getCause().getMessage() : "İndirme hatası");
        } catch (InterruptedException e) {
            sil(d);
            throw new IOException("İndirme durdu");
        } finally { ex.shutdownNow(); }
        // Daha önce indirilmiş ve değişmemiş dosyaları taşı
        L = m.getJSONArray("files");
        for (int i = 0; i < L.length(); i++) {
            String p = L.getJSONObject(i).getString("p");
            if (!temiz(p)) throw new IOException("Geçersiz dosya adı");
            File y = new File(d, p), e = eski == null ? null : new File(eski, p);
            if (!y.exists() && e != null && e.isFile()) { klasor(y); Files.copy(e.toPath(), y.toPath()); }
        }
        yaz(new File(d, "manifest.json"), manifest);
        if (!gecerli(d)) { sil(d); throw new IOException("Kurulum doğrulanamadı"); }
        File tmp = new File(root, "aktif.yeni");
        yaz(tmp, ad);
        Files.move(tmp.toPath(), new File(root, "aktif").toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
    }

    private void indir(File d, JSONObject f, String build, AtomicLong got, long total, long t0, Ilerleme cb) throws Exception {
        String p = f.getString("p"), h = f.getString("h");
        File hedef = new File(d, p), tmp = new File(d, p + ".parca");
        klasor(hedef);
        IOException er = null;
        for (int k = 0; k < 3; k++) {
            long n = 0;
            HttpURLConnection c = (HttpURLConnection) new URL(base + p + "?v=" + URLEncoder.encode(build, "UTF-8") + (k > 0 ? "-" + k : "")).openConnection();
            c.setConnectTimeout(15000);
            c.setReadTimeout(20000);
            c.setUseCaches(false);
            try {
                if (c.getResponseCode() != 200) throw new IOException(p + " " + c.getResponseCode());
                MessageDigest md = MessageDigest.getInstance("SHA-256");
                try (InputStream in = c.getInputStream(); OutputStream out = new FileOutputStream(tmp)) {
                    byte[] b = new byte[65536];
                    for (int r; (r = in.read(b)) > 0; ) {
                        out.write(b, 0, r);
                        md.update(b, 0, r);
                        n += r;
                        long g = got.addAndGet(r);
                        cb.on(Math.min(g, total), total, g / Math.max(.2, (System.nanoTime() - t0) / 1e9), p);
                    }
                }
                StringBuilder s = new StringBuilder();
                for (byte x : md.digest()) s.append(String.format("%02x", x));
                if (!s.toString().equals(h)) throw new IOException("Doğrulama tutmadı: " + p);
                if (!tmp.renameTo(hedef)) throw new IOException("Yazılamadı: " + p);
                return;
            } catch (IOException e) {
                er = e;
                got.addAndGet(-n);
                Thread.sleep(500L * (k + 1));
            } finally { c.disconnect(); }
        }
        throw er;
    }

    private static void klasor(File f) throws IOException { File k = f.getParentFile(); if (k != null && !k.isDirectory() && !k.mkdirs() && !k.isDirectory()) throw new IOException("Klasör açılamadı"); }

    private static void yaz(File f, String s) throws IOException { try (FileOutputStream o = new FileOutputStream(f)) { o.write(s.getBytes(StandardCharsets.UTF_8)); o.getFD().sync(); } }

    static byte[] oku(InputStream in) throws IOException {
        try (InputStream i = in) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; for (int r; (r = i.read(b)) > 0; ) o.write(b, 0, r); return o.toByteArray(); }
    }

    private static void sil(File f) {
        File[] l = f.listFiles();
        if (l != null) for (File x : l) sil(x);
        f.delete();
    }
}
