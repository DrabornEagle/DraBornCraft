package com.draborneagle.craft;

import static org.junit.Assert.*;

import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.*;
import org.junit.rules.TemporaryFolder;

import java.io.*;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

public class PatcherTest {
    @Rule public TemporaryFolder tmp = new TemporaryFolder();
    private ServerSocket srv;
    private final Map<String, String> uzak = new HashMap<>(), paket = new HashMap<>();
    private final List<String> istek = Collections.synchronizedList(new ArrayList<>());
    private String url;

    @Before public void ac() throws IOException {
        srv = new ServerSocket(0, 50, InetAddress.getByName("127.0.0.1"));
        new Thread(() -> { while (!srv.isClosed()) try { Socket x = srv.accept(); new Thread(() -> cevap(x)).start(); } catch (IOException e) { return; } }).start();
        url = "http://127.0.0.1:" + srv.getLocalPort() + "/";
        paket.put("index.html", "eski sayfa"); paket.put("js/a.js", "a1"); paket.put("js/b.js", "b1");
        paket.put("manifest.json", man("0.1.0", "1", "index.html", "eski sayfa", "js/a.js", "a1", "js/b.js", "b1").toString());
    }
    @After public void kapat() throws IOException { srv.close(); }
    private void cevap(Socket x) {
        try (Socket k = x) {
            BufferedReader r = new BufferedReader(new InputStreamReader(k.getInputStream(), StandardCharsets.UTF_8)); String p = r.readLine().split(" ")[1].substring(1).replaceAll("\\?.*", ""); while (!r.readLine().isEmpty()) { }
            istek.add(p); String s = uzak.get(p); byte[] b = (s == null ? "" : s).getBytes(StandardCharsets.UTF_8); OutputStream o = k.getOutputStream();
            o.write(("HTTP/1.1 " + (s == null ? "404 Yok" : "200 OK") + "\r\nContent-Length: " + b.length + "\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.UTF_8)); o.write(b); o.flush();
        } catch (IOException ignored) { }
    }

    private static String sha(String s) throws Exception { StringBuilder o = new StringBuilder(); for (byte b : MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8))) o.append(String.format("%02x", b)); return o.toString(); }
    private static JSONObject man(String v, String b, String... f) { try { JSONArray l = new JSONArray(); for (int i = 0; i < f.length; i += 2) l.put(new JSONObject().put("p", f[i]).put("h", sha(f[i + 1])).put("s", f[i + 1].getBytes(StandardCharsets.UTF_8).length)); return new JSONObject().put("version", v).put("build", b).put("files", l); } catch (Exception e) { throw new RuntimeException(e); } }
    private Patcher yama() { Patcher p = new Patcher(tmp.getRoot(), url, q -> { String s = paket.get(q); if (s == null) throw new FileNotFoundException(q); return new ByteArrayInputStream(s.getBytes(StandardCharsets.UTF_8)); }); p.init(); return p; }
    private static String al(Patcher p, String f) throws IOException { return new String(Patcher.oku(p.open(f)), StandardCharsets.UTF_8); }
    private static String sec(JSONObject m, String... ad) throws Exception { JSONArray o = new JSONArray(), l = m.getJSONArray("files"); for (int i = 0; i < l.length(); i++) if (Arrays.asList(ad).contains(l.getJSONObject(i).getString("p"))) o.put(l.get(i)); return o.toString(); }

    @Test public void degisenDosyaKurulurVeYenidenAcilistaSunulur() throws Exception {
        JSONObject m = man("0.1.1", "2", "index.html", "eski sayfa", "js/a.js", "a2", "js/b.js", "b1"); uzak.put("js/a.js", "a2");
        Patcher p = yama(); long[] son = new long[2]; p.update(m.toString(), sec(m, "js/a.js"), (g, t, s, f) -> { son[0] = g; son[1] = t; });
        assertEquals("a1", al(p, "js/a.js")); assertEquals(Collections.singletonList("js/a.js"), istek); assertEquals(2, son[0]); assertEquals(2, son[1]);
        p = yama(); assertEquals("a2", al(p, "js/a.js")); assertEquals("b1", al(p, "js/b.js")); assertTrue(al(p, "manifest.json").contains("0.1.1"));
        // İkinci güncelleme önceki indirilen dosyayı taşır
        JSONObject n = man("0.1.2", "3", "index.html", "eski sayfa", "js/a.js", "a2", "js/b.js", "b3"); uzak.put("js/b.js", "b3"); istek.clear(); p.update(n.toString(), sec(n, "js/b.js"), (g, t, s, f) -> { });
        assertEquals(Collections.singletonList("js/b.js"), istek); p = yama(); assertEquals("a2", al(p, "js/a.js")); assertEquals("b3", al(p, "js/b.js"));
    }
    @Test public void bozukIndirmeSurumuDegistirmez() throws Exception {
        JSONObject m = man("0.1.1", "2", "index.html", "eski sayfa", "js/a.js", "a2", "js/b.js", "b1"); uzak.put("js/a.js", "bozuk"); Patcher p = yama();
        try { p.update(m.toString(), sec(m, "js/a.js"), (g, t, s, f) -> { }); fail(); } catch (IOException e) { assertTrue(e.getMessage(), e.getMessage().contains("Doğrulama")); }
        p = yama(); assertEquals("a1", al(p, "js/a.js"));
    }
    @Test public void eksikListeKabulEdilmez() throws Exception {
        JSONObject m = man("0.1.1", "2", "index.html", "yeni sayfa", "js/a.js", "a2", "js/b.js", "b1"); uzak.put("js/a.js", "a2"); Patcher p = yama();
        try { p.update(m.toString(), sec(m, "js/a.js"), (g, t, s, f) -> { }); fail(); } catch (IOException e) { assertTrue(e.getMessage().contains("doğrulanamadı")); }
        assertEquals("a1", al(yama(), "js/a.js"));
    }
    @Test public void yeniApkEskiIndirmeyiBirakir() throws Exception {
        JSONObject m = man("0.1.1", "2", "index.html", "eski sayfa", "js/a.js", "a2", "js/b.js", "b1"); uzak.put("js/a.js", "a2"); yama().update(m.toString(), sec(m, "js/a.js"), (g, t, s, f) -> { });
        paket.put("js/a.js", "a9"); paket.put("manifest.json", man("0.2.0", "9", "index.html", "eski sayfa", "js/a.js", "a9", "js/b.js", "b1").toString()); assertEquals("a9", al(yama(), "js/a.js"));
    }
    @Test public void yolDisinaCikilamaz() throws Exception {
        for (String s : new String[]{"../x", "/etc/passwd", "a/../../b", "", "a//b", "a b", ".gizli"}) assertFalse(s, Patcher.temiz(s)); assertTrue(Patcher.temiz("assets/tex/c00.webp"));
        JSONObject m = man("0.1.1", "2", "../kacak", "x"); try { yama().update(m.toString(), m.getJSONArray("files").toString(), (g, t, s, f) -> { }); fail(); } catch (IOException e) { assertTrue(istek.isEmpty()); }
    }
    @Test public void surumKarsilastirma() { assertTrue(Patcher.yeni(man("0.10.0", "1"), man("0.9.9", "5"))); assertFalse(Patcher.yeni(man("0.1.0", "1"), man("0.1.0", "1"))); assertTrue(Patcher.yeni(man("0.1.0", "2026-02"), man("0.1.0", "2026-01"))); }
}
