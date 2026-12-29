// DraBornCraft çevrimiçi sunucusu: hesap, arkadaş, varlık (Hub) ve ortak dünya odaları (World).
import { DurableObject } from 'cloudflare:workers';

const MAX = 5, DAY = 864e5, SES = 90 * DAY, ITER = 100000;
const H = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Authorization,Content-Type', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Max-Age': '86400', 'Cache-Control': 'no-store' };
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { ...H, 'Content-Type': 'application/json; charset=utf-8' } });
const fail = (hata, kod = 400) => ({ hata, kod });
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const rnd = n => hex(crypto.getRandomValues(new Uint8Array(n)));
const sha = async s => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
const num = (v, m = 1e5) => typeof v === 'number' && Number.isFinite(v) && Math.abs(v) <= m;
const parse = s => { try { return JSON.parse(s); } catch { return null; } };
// Türkçe büyük-küçük harf ve ı/i karışıklığına kapalı benzersiz anahtar
export const nameKey = s => s.normalize('NFC').replace(/[İIı]/g, 'i').toLowerCase();
const NAME = /^[A-Za-z0-9ÇçĞğİıÖöŞşÜü_]{3,16}$/;

async function pbk(pw, salt) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveBits']);
  return hex(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: new TextEncoder().encode(salt), iterations: ITER }, k, 256));
}
const same = (a, b) => { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };

export default {
  async fetch(req, env) {
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: H });
    const u = new URL(req.url), p = u.pathname, hub = env.HUB.getByName('ana');
    try {
      if (p === '/durum' || p === '/') return json({ ok: 1, ad: 'DraBornCraft', surum: 1 });
      if (p.startsWith('/oda/')) {
        if (req.headers.get('Upgrade') !== 'websocket') return json({ hata: 'WebSocket gerekli' }, 426);
        const w = decodeURIComponent(p.slice(5)), who = await hub.redeem(u.searchParams.get('b') || '', w);
        if (!who) { const [c, s] = Object.values(new WebSocketPair()); s.accept(); s.close(4003, 'izin yok'); return new Response(null, { status: 101, webSocket: c }); }
        const h = new Headers(req.headers); h.set('x-id', who.id); h.set('x-ad', encodeURIComponent(who.ad)); h.set('x-w', w);
        return env.WORLD.getByName(w).fetch(new Request('https://oda/', { headers: h }));
      }
      const tok = (req.headers.get('Authorization') || '').replace(/^Bearer /, ''), ip = req.headers.get('CF-Connecting-IP') || 'yerel';
      let b = {}; if (req.method === 'POST') { const t = await req.text(); if (t.length > 90000) return json({ hata: 'İstek çok büyük' }, 413); b = parse(t); if (!b || typeof b !== 'object') return json({ hata: 'Geçersiz istek' }, 400); }
      let r;
      if (req.method === 'POST' && p === '/kayit') r = await hub.register(b.ad, b.sifre, ip);
      else if (req.method === 'POST' && p === '/giris') r = await hub.login(b.ad, b.sifre, ip);
      else if (p === '/ben') r = await hub.me(tok);
      else if (req.method === 'POST' && p === '/cikis') r = await hub.logout(tok);
      else if (req.method === 'POST' && p === '/nabiz') r = await hub.beat(tok, b.w ?? null);
      else if (req.method === 'POST' && p === '/arkadas') r = await hub.friend(tok, b.op, b.ad);
      else if (req.method === 'POST' && p === '/kaydet') r = await hub.save(tok, b.k);
      else if (req.method === 'POST' && p === '/bilet') r = await hub.ticket(tok, b.w);
      else if (req.method === 'POST' && p === '/sil') { r = await hub.erase(tok, b.sifre, ip); if (r.id) { await env.WORLD.getByName(r.id).wipe(); r = { ok: 1 }; } }
      else return json({ hata: 'Bulunamadı' }, 404);
      return r.hata ? json({ hata: r.hata }, r.kod) : json(r);
    } catch (e) { console.error(e?.stack || e); return json({ hata: 'Sunucu hatası' }, 500); }
  }
};

export class Hub extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.sql = ctx.storage.sql; this.on = new Map(); this.tick = new Map(); this.rate = new Map();
    ctx.blockConcurrencyWhile(async () => { this.sql.exec('CREATE TABLE IF NOT EXISTS u(id TEXT PRIMARY KEY, k TEXT UNIQUE NOT NULL, ad TEXT NOT NULL, tuz TEXT NOT NULL, oz TEXT NOT NULL, lv INTEGER DEFAULT 1, c TEXT, s INTEGER DEFAULT 0, z INTEGER); CREATE TABLE IF NOT EXISTS o(h TEXT PRIMARY KEY, u TEXT NOT NULL, b INTEGER NOT NULL); CREATE INDEX IF NOT EXISTS ou ON o(u); CREATE TABLE IF NOT EXISTS f(a TEXT NOT NULL, b TEXT NOT NULL, d INTEGER NOT NULL, PRIMARY KEY(a, b)); CREATE INDEX IF NOT EXISTS fb ON f(b);'); });
  }
  one(q, ...a) { return this.sql.exec(q, ...a).toArray()[0]; }
  // Basit pencere sayacı: aynı anahtarla n denemeden sonra bekletir
  lim(k, n, ms) { const t = Date.now(); if (this.rate.size > 5000) for (const [q, v] of this.rate) if (v.t < t) this.rate.delete(q); let r = this.rate.get(k); if (!r || r.t < t) this.rate.set(k, r = { n: 0, t: t + ms }); return ++r.n > n; }
  over(k, n) { const r = this.rate.get(k); return !!r && r.t > Date.now() && r.n >= n; }
  async who(tok) { if (typeof tok !== 'string' || tok.length !== 64) return null; const r = this.one('SELECT u.id, u.ad, u.lv, u.s, o.b FROM o JOIN u ON u.id=o.u WHERE o.h=?', await sha(tok)); return r && r.b > Date.now() ? r : null; }
  async session(id) { const t = rnd(32), now = Date.now(); this.sql.exec('DELETE FROM o WHERE b<?', now); this.sql.exec('INSERT INTO o VALUES(?,?,?)', await sha(t), id, now + SES); this.sql.exec('DELETE FROM o WHERE u=? AND h NOT IN (SELECT h FROM o WHERE u=? ORDER BY b DESC LIMIT 8)', id, id); return t; }
  async register(ad, pw, ip) {
    if (typeof ad !== 'string' || !NAME.test(ad)) return fail('Kullanıcı adı 3-16 harf, rakam ya da _ olmalı'); if (typeof pw !== 'string' || pw.length < 6 || pw.length > 64) return fail('Şifre 6-64 karakter olmalı');
    if (this.lim('k' + ip, 8, 36e5)) return fail('Çok fazla deneme. Biraz sonra yeniden dene.', 429); const k = nameKey(ad); if (this.one('SELECT id FROM u WHERE k=?', k)) return fail('Bu kullanıcı adı alınmış', 409);
    const tuz = rnd(16), oz = await pbk(pw, tuz), id = 'u' + rnd(6); try { this.sql.exec('INSERT INTO u(id,k,ad,tuz,oz,s,z) VALUES(?,?,?,?,?,?,?)', id, k, ad, tuz, oz, Date.now(), Date.now()); } catch { return fail('Bu kullanıcı adı alınmış', 409); }
    return { t: await this.session(id), u: { id, ad }, k: null };
  }
  async login(ad, pw, ip) {
    if (typeof ad !== 'string' || typeof pw !== 'string' || ad.length > 40 || pw.length > 64) return fail('Kullanıcı adı ya da şifre yanlış', 403); const k = nameKey(ad);
    if (this.lim('g' + ip, 40, 6e5) || this.lim('g' + ip + k, 8, 6e5) || this.over('n' + k, 30)) return fail('Çok fazla deneme. 10 dakika sonra yeniden dene.', 429);
    const r = this.one('SELECT id,ad,tuz,oz,c FROM u WHERE k=?', k), h = await pbk(pw, r?.tuz || 'yok'); if (!r || !same(h, r.oz)) { this.lim('n' + k, 30, 6e5); return fail('Kullanıcı adı ya da şifre yanlış', 403); } this.rate.delete('g' + ip + k);
    return { t: await this.session(r.id), u: { id: r.id, ad: r.ad }, k: r.c ? parse(r.c) : null };
  }
  async logout(tok) { const m = await this.who(tok); if (m) { this.sql.exec('DELETE FROM o WHERE h=?', await sha(tok)); this.on.delete(m.id); } return { ok: 1 }; }
  async erase(tok, pw, ip) {
    const m = await this.who(tok); if (!m) return fail('Oturum kapandı', 401); if (typeof pw !== 'string' || pw.length > 64 || this.lim('s' + ip, 6, 6e5)) return fail('Şifre yanlış', 403); const r = this.one('SELECT tuz,oz FROM u WHERE id=?', m.id); if (!same(await pbk(pw, r.tuz), r.oz)) return fail('Şifre yanlış', 403);
    this.rate.delete('s' + ip); this.sql.exec('DELETE FROM o WHERE u=?', m.id); this.sql.exec('DELETE FROM f WHERE a=? OR b=?', m.id, m.id); this.sql.exec('DELETE FROM u WHERE id=?', m.id); this.on.delete(m.id); return { id: m.id };
  }
  list(id) {
    const now = Date.now(), f = this.sql.exec('SELECT u.id,u.ad,u.lv,u.s FROM f JOIN u ON u.id=CASE WHEN f.a=? THEN f.b ELSE f.a END WHERE f.d=1 AND (f.a=? OR f.b=?)', id, id, id).toArray().map(r => { const o = this.on.get(r.id), on = !!o && now - o.s < 7e4; return { ad: r.ad, on, w: on ? o.w : null, s: Math.max(o?.s || 0, r.s || 0), lv: r.lv }; });
    f.sort((a, b) => b.on - a.on || b.s - a.s); return { f, i: this.sql.exec('SELECT u.ad FROM f JOIN u ON u.id=f.a WHERE f.b=? AND f.d=0', id).toArray() };
  }
  seen(m, w) { const n = Date.now(), o = this.on.get(m.id); this.on.set(m.id, { s: n, w: w === undefined ? o?.w ?? null : w }); if (n - (m.s || 0) > 6e5) this.sql.exec('UPDATE u SET s=? WHERE id=?', n, m.id); }
  async me(tok) { const m = await this.who(tok); if (!m) return fail('Oturum kapandı', 401); this.seen(m); const r = this.one('SELECT c FROM u WHERE id=?', m.id); return { u: { id: m.id, ad: m.ad }, k: r.c ? parse(r.c) : null, ...this.list(m.id) }; }
  async beat(tok, w) { const m = await this.who(tok); if (!m) return fail('Oturum kapandı', 401); this.seen(m, typeof w === 'string' && /^u[0-9a-f]{12}$/.test(w) && this.may(m.id, w) ? w : null); return this.list(m.id); }
  may(id, w) { return w === id || !!this.one('SELECT 1 x FROM f WHERE d=1 AND ((a=? AND b=?) OR (a=? AND b=?))', id, w, w, id); }
  async friend(tok, op, ad) {
    const m = await this.who(tok); if (!m) return fail('Oturum kapandı', 401); if (typeof ad !== 'string' || ad.length > 40) return fail('Oyuncu bulunamadı', 404); if (this.lim('a' + m.id, 60, 6e5)) return fail('Çok fazla deneme. Biraz bekle.', 429);
    const t = this.one('SELECT id,ad FROM u WHERE k=?', nameKey(ad.trim())); if (!t) return fail('Oyuncu bulunamadı', 404); if (t.id === m.id) return fail('Kendini ekleyemezsin');
    const ben = this.one('SELECT d FROM f WHERE a=? AND b=?', m.id, t.id), o = this.one('SELECT d FROM f WHERE a=? AND b=?', t.id, m.id);
    if (op === 'sil') this.sql.exec('DELETE FROM f WHERE (a=? AND b=?) OR (a=? AND b=?)', m.id, t.id, t.id, m.id);
    else if (op === 'ekle' || op === 'kabul') {
      if (ben?.d || o?.d) return op === 'kabul' ? this.list(m.id) : fail(t.ad + ' zaten arkadaşın'); if (this.one('SELECT COUNT(*) n FROM f WHERE a=? OR b=?', m.id, m.id).n >= 100) return fail('Arkadaş listen dolu');
      if (o) this.sql.exec('UPDATE f SET d=1 WHERE a=? AND b=?', t.id, m.id); else if (op === 'kabul') return fail('İstek bulunamadı', 404); else if (!ben) this.sql.exec('INSERT INTO f VALUES(?,?,0)', m.id, t.id);
    } else return fail('Geçersiz istek'); return this.list(m.id);
  }
  async save(tok, k) { const m = await this.who(tok); if (!m) return fail('Oturum kapandı', 401); if (!k || typeof k !== 'object' || Array.isArray(k)) return fail('Geçersiz kayıt'); const s = JSON.stringify(k); if (s.length > 6e4) return fail('Kayıt çok büyük', 413); this.sql.exec('UPDATE u SET c=?, lv=? WHERE id=?', s, Math.max(1, Math.min(999, k.lv | 0)), m.id); return { ok: 1 }; }
  async ticket(tok, w) { const m = await this.who(tok); if (!m) return fail('Oturum kapandı', 401); if (typeof w !== 'string' || !this.may(m.id, w)) return fail('Bu dünyaya girme iznin yok', 403); const n = Date.now(); for (const [k, v] of this.tick) if (v.t < n) this.tick.delete(k); const b = rnd(24); this.tick.set(b, { id: m.id, ad: m.ad, w, t: n + 3e4 }); return { b }; }
  redeem(b, w) { const t = this.tick.get(b); if (!t) return null; this.tick.delete(b); return t.w === w && t.t > Date.now() ? { id: t.id, ad: t.ad } : null; }
}

const ID = /^[\w-]{1,48}$/, HOLD = /^\w{0,16}$/;
const look = l => { const o = {}; if (l && typeof l === 'object') for (const k of Object.keys(l).slice(0, 14)) if (/^\w{1,10}$/.test(k) && (num(l[k]) || typeof l[k] === 'string' && /^[#\w-]{0,20}$/.test(l[k]))) o[k] = l[k]; return o; };
const build = o => { if (!o || !ID.test(o.id) || !/^[bs]_[a-z]{2,12}\d?$/.test(o.t) || ![o.x, o.y, o.z, o.r].every(v => num(v, 2000))) return null; const r = { id: o.id, t: o.t, x: o.x, y: o.y, z: o.z, r: o.r }; for (const k of ['gx', 'gz', 'gy', 'hp']) if (num(o[k], 1e5)) r[k] = o[k]; if (num(o.at, 1e14)) r.at = o.at; return r; };

export class World extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.sql = ctx.storage.sql; this.pos = new Map(); this.bk = new Map(); this.boss = null; this.time = null; this.tS = 0; this.host = null;
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
    ctx.blockConcurrencyWhile(async () => { this.init(); this.time = this.sql.exec("SELECT v FROM kv WHERE k='t'").toArray()[0]?.v ?? null; const L = this.live(); this.host = L[0]?.a.id ?? null; });
  }
  init() { this.sql.exec('CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v REAL); CREATE TABLE IF NOT EXISTS g(p INTEGER PRIMARY KEY, t INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS b(id TEXT PRIMARY KEY, j TEXT NOT NULL); CREATE TABLE IF NOT EXISTS s(id TEXT PRIMARY KEY, j TEXT NOT NULL); CREATE TABLE IF NOT EXISTS a(i TEXT PRIMARY KEY, t INTEGER NOT NULL);'); }
  live(not) { return this.ctx.getWebSockets().filter(w => w !== not && w.readyState === 1).map(w => ({ w, a: w.deserializeAttachment() })).filter(q => q.a).sort((x, y) => x.a.j - y.a.j); }
  state() { const n = Date.now(); this.sql.exec('DELETE FROM g WHERE t<?', n); const o = (q, f) => Object.fromEntries(this.sql.exec(q).toArray().map(f)); return { gone: o('SELECT p,t FROM g', r => [r.p, r.t]), open: o('SELECT i,t FROM a', r => [r.i, r.t]), time: this.time ?? undefined, builds: this.sql.exec('SELECT j FROM b').toArray().map(r => JSON.parse(r.j)), chests: o('SELECT id,j FROM s', r => [r.id, JSON.parse(r.j)]) }; }
  async fetch(req) {
    const id = req.headers.get('x-id'), ad = decodeURIComponent(req.headers.get('x-ad') || ''), [c, s] = Object.values(new WebSocketPair()); const res = new Response(null, { status: 101, webSocket: c });
    for (const q of this.live()) if (q.a.id === id) { try { q.w.serializeAttachment(null); q.w.close(4001, 'baska cihaz'); } catch { } this.cast({ t: 'git', id }, q.w); }
    const L = this.live(); if (L.length >= MAX) { s.accept(); s.close(4004, 'dolu'); return res; }
    this.ctx.acceptWebSocket(s); const a = { id, j: Math.max(Date.now(), (L.at(-1)?.a.j || 0) + 1), d: { name: ad, look: {}, lv: 1, eq: { a: -1, h: -1 }, pet: null } }; s.serializeAttachment(a); if (!L.some(q => q.a.id === this.host)) this.host = L[0]?.a.id ?? id; if (!L.length) this.boss = null;
    s.send(JSON.stringify({ t: 'merhaba', id, host: this.host, w: this.state(), p: L.map(q => this.peer(q.a)), b: this.boss })); if (L.length && this.host !== id) this.cast({ t: 'host', id: this.host }, s); return res;
  }
  peer(a) { const p = this.pos.get(a.id); return { id: a.id, ...a.d, ...(p ? { x: p[0], y: p[1], z: p[2] } : {}) }; }
  cast(m, not) { const s = JSON.stringify(m); for (const w of this.ctx.getWebSockets()) if (w !== not && w.readyState === 1) try { w.send(s); } catch { } }
  to(id, m) { const q = this.live().find(q => q.a.id === id); if (q) q.w.send(JSON.stringify(m)); }
  saveTime(force) { const n = Date.now(); if (this.time !== null && (force || n - this.tS > 6e4)) { this.tS = n; this.sql.exec("INSERT INTO kv VALUES('t',?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", this.time); } }
  cnt(t) { return this.sql.exec('SELECT COUNT(*) n FROM ' + t).one().n; }
  webSocketMessage(ws, raw) {
    if (typeof raw !== 'string' || raw.length > 65536) return; const a = ws.deserializeAttachment(); if (!a) return; const id = a.id, n = Date.now(); let r = this.bk.get(id); if (!r) this.bk.set(id, r = { k: 160, t: n }); r.k = Math.min(160, r.k + (n - r.t) * .08); r.t = n; if (r.k < 1) return; r.k--;
    const m = parse(raw); if (!m || typeof m !== 'object') return; const host = id === this.host;
    switch (m.t) {
      case 'd': { const v = m.a; if (!Array.isArray(v) || v.length !== 7 || !v.slice(0, 6).every(x => num(x, 1e5)) || !(v[6] === 0 || typeof v[6] === 'string' && HOLD.test(v[6]))) return; this.pos.set(id, v); this.cast({ t: 'd', id, a: v }, ws); return; }
      case 'ben': { const d = m.d || {}, yeni = !a.r; a.r = 1; a.d = { name: a.d.name, look: look(d.look), lv: Math.max(1, Math.min(999, d.lv | 0)), eq: { a: num(d.eq?.a, 9) ? d.eq.a : -1, h: num(d.eq?.h, 9) ? d.eq.h : -1 }, pet: typeof d.pet === 'string' && HOLD.test(d.pet) ? d.pet : null }; ws.serializeAttachment(a); this.cast(yeni ? { t: 'gel', p: this.peer(a) } : { t: 'bilgi', id, d: a.d }, ws); return; }
      case 'm': if (!host || !Array.isArray(m.l) || m.l.length > 80) return; if (num(m.s, 1e6)) { this.time = m.s; this.saveTime(); } this.cast({ t: 'm', l: m.l, s: num(m.s, 1e6) ? m.s : undefined }, ws); return;
      case 'saat': if (host && num(m.s, 1e6)) { this.time = m.s; this.saveTime(); } return;
      case 'v': if (!num(m.d, 1e5) || m.d < 0 || !(typeof m.i === 'string' && ID.test(m.i) || num(m.i, 1e12)) || host) return; this.to(this.host, { t: 'v', id, i: m.i, d: m.d }); return;
      case 'gone': { if (!Number.isInteger(m.p) || m.p < 0 || m.p > 3e5 || !num(m.ms, 7 * DAY) || m.ms <= 0) return; if (this.cnt('g') < 2e4) this.sql.exec('INSERT INTO g VALUES(?,?) ON CONFLICT(p) DO UPDATE SET t=excluded.t', m.p, Math.round(n + m.ms)); this.cast({ t: 'gone', p: m.p, ms: m.ms, by: m.by === 'boss' ? 'boss' : undefined }, ws); return; }
      case 'ev': this.event(ws, m.e || {}, n); return;
      case 'boss': { const b = m.b; if (!b || typeof b.e !== 'string' || !host && b.e !== 'bas') return; if (b.e === 'bas') { if (this.boss || !Number.isInteger(b.i) || b.i < 0 || b.i > 6) return; b.n = Math.max(1, Math.min(MAX, b.n | 0)); this.boss = { e: 'bas', i: b.i, n: b.n }; } else if (b.e === 'olum' || b.e === 'sifir') this.boss = null; else if (this.boss) { if (num(b.hp, 1e9)) this.boss.hp = b.hp; if (num(b.p, 9)) this.boss.p = b.p; } this.cast({ t: 'boss', b }, m.all ? null : ws); return; }
      case 'fx': if (!/^(ok|isin|vur|ifade)$/.test(m.k) || JSON.stringify(m.d ?? 0).length > 300) return; this.cast({ t: 'fx', id, k: m.k, d: m.d }, ws); return;
      case 'c': { if (typeof m.s !== 'string') return; const s = m.s.replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g, ' ').trim().slice(0, 160); if (s) this.cast({ t: 'c', id, n: a.d.name, s }); return; }
    }
  }
  event(ws, e, n) {
    let o = null; const get = i => { const r = this.sql.exec('SELECT j FROM b WHERE id=?', i).toArray()[0]; return r ? JSON.parse(r.j) : null; }, put = b => this.sql.exec('INSERT INTO b VALUES(?,?) ON CONFLICT(id) DO UPDATE SET j=excluded.j', b.id, JSON.stringify(b));
    if (e.k === 'b+') { const b = build(e.o); if (!b || this.cnt('b') >= 4000) return; put(b); o = { k: 'b+', o: b }; }
    else if (e.k === 'ac') { const i = String(e.i); if (!ID.test(i)) return; this.sql.exec('INSERT INTO a VALUES(?,?) ON CONFLICT(i) DO UPDATE SET t=excluded.t', i, n + 6 * 36e5); o = { k: 'ac', i: e.i }; }
    else { if (typeof e.id !== 'string' || !ID.test(e.id)) return; if (e.k === 'b-') { this.sql.exec('DELETE FROM b WHERE id=?', e.id); this.sql.exec('DELETE FROM s WHERE id=?', e.id); o = { k: 'b-', id: e.id }; } else { const b = get(e.id); if (!b) return; if (e.k === 'kapi') { b.open = !!e.o; put(b); o = { k: 'kapi', id: e.id, o: b.open }; } else if (e.k === 'ek') { b.at = n; put(b); o = { k: 'ek', id: e.id }; } else if (e.k === 'sn') { const j = JSON.stringify(e.c ?? []); if (!Array.isArray(e.c) || e.c.length > 40 || j.length > 6000) return; this.sql.exec('INSERT INTO s VALUES(?,?) ON CONFLICT(id) DO UPDATE SET j=excluded.j', e.id, j); o = { k: 'sn', id: e.id, c: e.c }; } } }
    if (o) this.cast({ t: 'ev', e: o }, ws);
  }
  left(ws) { const a = ws.deserializeAttachment(); if (!a) return; ws.serializeAttachment(null); this.bk.delete(a.id); this.pos.delete(a.id); const L = this.live(ws); this.cast({ t: 'git', id: a.id }, ws); if (a.id === this.host) { this.host = L[0]?.a.id ?? null; if (this.host) this.cast({ t: 'host', id: this.host }, ws); } if (!L.length) { this.boss = null; this.saveTime(true); } }
  webSocketClose(ws, code) { this.left(ws); try { ws.close(code >= 3000 && code < 5000 ? code : 1000); } catch { } }
  webSocketError(ws) { this.left(ws); }
  async wipe() { for (const w of this.ctx.getWebSockets()) try { w.serializeAttachment(null); w.close(4003, 'silindi'); } catch { } await this.ctx.storage.deleteAll(); this.time = null; this.init(); }
}
