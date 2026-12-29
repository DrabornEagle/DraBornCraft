// Güncelleyici: GitHub'daki en yeni derlemeyi denetler, yalnız değişen dosyaları indirir, SHA-256 ile doğrular ve tek adımda geçer.
// Web'de dosyalar Cache Storage'da tutulur ve sw.js tarafından sunulur; Android'de aynı işi yerel kabuk yapar.
export const REPO = 'DrabornEagle/DraBornCraft', RAW = `https://raw.githubusercontent.com/${REPO}/HEAD/dist/`, HDURL = `https://raw.githubusercontent.com/${REPO}/HEAD/dist-packs/fullhd/`;
const META = 'dbc-meta', N = globalThis.DBC, hex = b => [...new Uint8Array(b)].map(v => v.toString(16).padStart(2, '0')).join('');
export const isApp = !!N; export const newer = (a, b) => { if (!b) return true; const p = v => (v || '0').split('.').map(Number), x = p(a.version), y = p(b.version); for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0); return (a.build || '') > (b.build || ''); };
const get = async (u, ms = 9000) => { const c = new AbortController(), t = setTimeout(() => c.abort(), ms); try { const r = await fetch(u, { cache: 'no-store', signal: c.signal }); if (!r.ok) throw new Error(r.status); return await r.json(); } finally { clearTimeout(t); } };
export const diff = (rem, loc) => { const L = new Map((loc?.files || []).map(f => [f.p, f.h])); return rem.files.filter(f => L.get(f.p) !== f.h); };
export async function fetchFiles(list, urlOf, put, onP) { // 4 koşut indirme, doğrulama, bayt sayacı
  const tot = list.reduce((a, f) => a + f.s, 0); let got = 0, i = 0, t0 = performance.now(); const work = async () => { while (i < list.length) { const f = list[i++]; let ok = 0, er; for (let k = 0; k < 3 && !ok; k++) { let n = 0; try { const r = await fetch(urlOf(f.p, k), { cache: 'no-store' }); if (!r.ok) throw new Error(f.p + ' ' + r.status); const rd = r.body.getReader(), ch = []; for (;;) { const { done, value } = await rd.read(); if (done) break; ch.push(value); n += value.length; got += value.length; onP(Math.min(got, tot), tot, got / Math.max(.2, (performance.now() - t0) / 1000), f.p); } const b = new Uint8Array(await new Blob(ch).arrayBuffer()); if (globalThis.crypto?.subtle && hex(await crypto.subtle.digest('SHA-256', b)) !== f.h) throw new Error('Doğrulama tutmadı: ' + f.p); await put(f.p, b); ok = 1; } catch (e) { got -= n; er = e; await new Promise(r => setTimeout(r, 500 * (k + 1))); } } if (!ok) throw er; } }; await Promise.all([0, 1, 2, 3].map(work));
}
export const mime = p => ({ html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', mp3: 'audio/mpeg', woff2: 'font/woff2', bin: 'application/octet-stream', webmanifest: 'application/manifest+json' })[p.split('.').pop()] || 'application/octet-stream';
export class Updater {
  constructor() { this.local = null; this.remote = null; this.dev = location.port === '5199'; if (N) globalThis.__dbc = (t, d) => this.onNat?.(t, d); }
  async init() { if (this.dev) return; try { this.local = await get('./manifest.json', 4000); } catch { } if (!N && 'serviceWorker' in navigator && isSecureContext) { try { await navigator.serviceWorker.register('./sw.js'); } catch { }
    // Site kopyası önbellekteki sürümden yeniyse eski önbelleği bırak
    if (await this.active()) try { const s = await get('./manifest.json?site=1', 5000); if (newer(s, this.local)) { await (await caches.open(META)).delete('/aktif'); location.reload(); await new Promise(() => { }); } } catch { } } }
  // Sonuç: {state:'guncel'|'yeni'|'cevrimdisi', bytes, files}
  async check() { if (this.dev) return { state: 'guncel' }; try { this.remote = await get(RAW + 'manifest.json?t=' + Math.floor(Date.now() / 6e4)); } catch { return { state: 'cevrimdisi' }; } if (!newer(this.remote, this.local)) return { state: 'guncel' }; const L = diff(this.remote, this.local); if (N && this.remote.minShell > N.shell()) return { state: 'kabuk', apk: this.remote.apk }; return { state: 'yeni', files: L, bytes: L.reduce((a, f) => a + f.s, 0) }; }
  async update(files, onP) {
    if (N) return new Promise((res, rej) => { this.onNat = (t, d) => { if (t === 'p') onP(d[0], d[1], d[2], d[3]); if (t === 'ok') res(true); if (t === 'er') rej(new Error(d)); }; N.update(JSON.stringify(this.remote), JSON.stringify(files)); });
    const m = this.remote, name = 'dbc-' + m.version + '-' + m.build, c = await caches.open(name), b = new URL('./', location.href).href, old = await this.active(); await fetchFiles(files, (p, k) => RAW + p + '?v=' + m.build + (k || ''), (p, d) => c.put(b + p, new Response(d, { headers: { 'Content-Type': mime(p) } })), onP); if (old && old !== name) { const o = await caches.open(old), ch = new Set(files.map(f => f.p)); for (const f of m.files) if (!ch.has(f.p)) { const r = await o.match(b + f.p); if (r) await c.put(b + f.p, r); } } await c.put(b + 'manifest.json', new Response(JSON.stringify(m), { headers: { 'Content-Type': 'application/json' } })); const mt = await caches.open(META); await mt.put('/aktif', new Response(name)); for (const k of await caches.keys()) if (k.startsWith('dbc-') && ![name, META, 'dbc-fullhd'].includes(k)) await caches.delete(k); return true;
  }
  async active() { try { return await (await (await caches.open(META)).match('/aktif'))?.text(); } catch { return null; } }
  restart() { if (N) N.reload(); else location.reload(); }
  apk() { return `https://github.com/${REPO}/releases/latest/download/DraBornCraft.apk`; }
  // --- Full HD doku paketi
  async hdState() { try { const c = await caches.open('dbc-fullhd'), r = await c.match('/pack.json'); return r ? await r.json() : null; } catch { return null; } }
  async hdInfo() { try { return await get(this.dev ? '/dist-packs/fullhd/pack.json' : HDURL + 'pack.json'); } catch { return null; } }
  async hdGet(onP) { const m = await this.hdInfo(); if (!m) throw new Error('Paket bilgisine ulaşılamadı'); const c = await caches.open('dbc-fullhd'); await fetchFiles(m.files, p => (this.dev ? '/dist-packs/fullhd/' : HDURL) + p, (p, d) => c.put('/' + p, new Response(d, { headers: { 'Content-Type': mime(p) } })), onP); await c.put('/pack.json', new Response(JSON.stringify(m))); return m; }
  async hdDel() { await caches.delete('dbc-fullhd'); }
  hdFile() { let c; return async n => { c ||= await caches.open('dbc-fullhd'); const r = await c.match('/' + n); if (!r) throw new Error('paket eksik ' + n); return r.blob(); }; }
}
