// Ağ istemcisi: hesap, arkadaş, varlık ve dünya odası. Sunucu: Cloudflare Worker (server/).
export const API = globalThis.DBC_API || (location.port === '5199' ? 'http://127.0.0.1:8787' : 'https://draborncraft-online.draborneagle.workers.dev');
export class Account {
  constructor() { try { const s = JSON.parse(localStorage.dbc_oturum || 'null'); this.tok = s?.t; this.user = s?.u; } catch { } this.friends = []; this.reqs = []; this.online = false; this.char = null; }
  async api(p, body, ms = 9000) { const c = new AbortController(), t = setTimeout(() => c.abort(), ms); try { const r = await fetch(API + p, { method: body === undefined ? 'GET' : 'POST', headers: { ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}), ...(this.tok ? { Authorization: 'Bearer ' + this.tok } : {}) }, body: body === undefined ? undefined : JSON.stringify(body), signal: c.signal }); const j = await r.json().catch(() => ({})); if (r.status === 401 && this.tok && p !== '/giris') this.logout(true); if (!r.ok) throw new Error(j.hata || 'Sunucu yanıt vermedi'); this.online = true; return j; } catch (e) { if (e.name === 'AbortError' || e instanceof TypeError) { this.online = false; throw new Error('Sunucuya ulaşılamadı. Bağlantını denetle.'); } throw e; } finally { clearTimeout(t); } }
  _in(j) { this.tok = j.t; this.user = j.u; this.char = j.k || null; localStorage.dbc_oturum = JSON.stringify({ t: j.t, u: j.u }); return j; }
  async register(ad, sifre) { return this._in(await this.api('/kayit', { ad, sifre })); }
  async login(ad, sifre) { return this._in(await this.api('/giris', { ad, sifre })); }
  async me() { const j = await this.api('/ben'); this.user = j.u; this.char = j.k || null; this.setF(j); return j; }
  setF(j) { this.friends = j.f || []; this.reqs = j.i || []; }
  logout(q) { if (!q) this.api('/cikis', {}).catch(() => { }); this.tok = this.user = this.char = null; this.friends = []; this.reqs = []; delete localStorage.dbc_oturum; this.onOut?.(); }
  async poll(w) { const j = await this.api('/nabiz', { w: w || null }); this.setF(j); return j; }
  async friend(op, ad) { const j = await this.api('/arkadas', { op, ad }); this.setF(j); return j; }
  async erase(sifre) { await this.api('/sil', { sifre }); const id = this.user?.id; delete localStorage['dbc_k_' + id]; delete localStorage['dbc_d_' + id]; this.logout(true); }
  saveChar(k) { return this.api('/kaydet', { k }); }
}
export class Room {
  constructor(app, world) { this.app = app; this.w = world; this.me = null; this.st = 0; this.sT = 0; this.mT = 0; this.q = []; this.dead = false; this.tries = 0; }
  get g() { return this.app.game; }
  open() { return new Promise((res, rej) => { this.res = res; this.rej = rej; this._c(); setTimeout(() => { if (!this.ok) { this.close(); rej(new Error('Dünyaya bağlanılamadı')); } }, 12000); }); }
  async _c() {
    try { const { b } = await this.app.acc.api('/bilet', { w: this.w }); const s = this.ws = new WebSocket(API.replace(/^http/, 'ws') + '/oda/' + encodeURIComponent(this.w) + '?b=' + encodeURIComponent(b)); s.onmessage = e => this.on(JSON.parse(e.data)); s.onclose = e => { if (this.dead || s !== this.ws) return; if (e.code === 4001) { this.dead = true; if (!this.ok) this.rej?.(new Error('Hesabın başka cihazda açıldı')); else this.app.kicked('Hesabın başka cihazda açıldı'); return; } if (!this.ok || e.code === 4003 || e.code === 4004) { this.rej?.(new Error(e.code === 4004 ? 'Dünya dolu (5 oyuncu)' : 'Bu dünyaya girme iznin yok')); return; } this.re(); }; s.onerror = () => { }; } catch (e) { if (!this.ok) this.rej?.(e); else this.re(); }
  }
  re() { if (this.dead || this.rt) return; if (++this.tries > 8) { this.app.ui.toast('Bağlantı koptu. Çevrimdışı devam ediyorsun.', 'uyari'); this.dead = true; this.g.setHost(true); this.g.net = null; for (const r of this.g.rem.values()) r.dispose(), r.tag?.remove(); this.g.rem.clear(); return; } this.app.ui.toast('Yeniden bağlanıyor…', 'uyari'); this.rt = setTimeout(() => { this.rt = 0; this._c(); }, Math.min(9000, 700 * 1.7 ** this.tries)); }
  send(m) { if (this.ws?.readyState === 1) this.ws.send(JSON.stringify(m)); }
  hello() { const C = this.app.game?.C || this.app.char, P = this.g?.player, E = P ? P.eqLv() : {}; return { ad: C.name, look: C.look, lv: C.lv, eq: { a: E.armor ?? -1, h: E.helm ?? -1 }, pet: C.eq.pet }; }
  on(m) {
    const g = this.g; if (m.t === 'merhaba') { this.me = m.id; this.first = !this.ok; this.tries = 0; if (this.first) { this.ok = true; this.world = m.w; this.host = m.host === m.id; this.peers = m.p; this.boss0 = m.b; this.res(this); } else { g.setHost(m.host === m.id); for (const p of m.p) this.peer(p); } this.send({ t: 'ben', d: this.hello() }); return; }
    if (!g?.active || g.net !== this) { this.q.push(m); return; } switch (m.t) {
      case 'gel': this.peer(m.p); this.app.ui.toast(m.p.name + ' dünyaya geldi', 'iyi'); g.audio.sfx('bildir'); this._ds = 0; break; case 'git': { const r = g.rem.get(m.id); if (r) { this.app.ui.toast(r.name + ' ayrıldı'); r.dispose(); r.tag?.remove(); g.rem.delete(m.id); } break; } case 'bilgi': g.rem.get(m.id)?.info(m.d); break; case 'host': g.setHost(m.id === this.me); break;
      case 'd': g.rem.get(m.id)?.set(m.a); break; case 'm': g.onMobs(m.l); if (m.s !== undefined && !g.isHost) { let d = m.s - g.sky.time; if (Math.abs(d) > .01) g.sky.time = m.s; } break; case 'v': if (m.i === 'boss') { const b = g.boss; if (b) { b.damage(m.d); } } else { const q = g.mobs.get(m.i), r = g.rem.get(m.id); if (q) q.hit(m.d, r?.x ?? q.x, r?.z ?? q.z); } break;
      case 'gone': g.onGone(m.p, m.ms, m.by); break; case 'ev': g.onEvent(m.e); break; case 'boss': g.bossMsg(m.b); break; case 'fx': this.fxIn(m); break; case 'c': this.app.ui.chat(m.n, m.s); { const r = g.rem.get(m.id); if (r) this.app.ui.float(r.x, r.y + 2.6, r.z, m.s.slice(0, 40), ''); } break; }
  }
  peer(p) { const g = this.g; if (g.rem.has(p.id)) g.rem.get(p.id).info(p); else g.rem.set(p.id, new this.app.Remote(g, p)); }
  start() { const g = this.g; g.net = this; g.isHost = this.host; for (const p of this.peers) this.peer(p); for (const m of this.q) this.on(m); this.q = []; if (this.boss0) g.bossMsg({ ...this.boss0, late: 1 }); }
  fxIn(m) { const g = this.g, r = g.rem.get(m.id), d = m.d; if (!r || r.away) return; if (m.k === 'ok') { r.av.play('shoot', .3); g.arrow({ x: d[0][0], y: d[0][1], z: d[0][2] }, d[1]); g.audio.sfx('ok', .6, 1, r); } if (m.k === 'isin') { r.av.play('thrust', .36); g.bolt({ x: d[0][0], y: d[0][1], z: d[0][2] }, d[1]); g.audio.sfx('isin', .5, 1, r); } if (m.k === 'vur') { r.av.play(d[0], d[1]); g.audio.sfx('savur', .4, 1, r); } if (m.k === 'ifade') r.av.play(d, d === 'dance' ? 4 : 1.8); }
  // --- Gönderim
  tick(dt) { const g = this.g, P = g.player, r = v => Math.round(v * 100) / 100; this.sT -= dt; if (this.sT <= 0) { this.sT = g.rem.size ? .1 : .6; const f = (P.ground ? 1 : 0) | (P.swim ? 2 : 0) | (P.glide ? 4 : 0) | (P.aim ? 8 : 0) | (P.dead ? 16 : 0) | (g.ctx ? 32 : 0), a = [r(P.x), r(P.y), r(P.z), r(P.ry), f, r(P.hp / P.maxHp), P.av.hold || 0], s = a.join(); if (s !== this._ds || (this.kT = (this.kT || 0) + 1) > 20) { this._ds = s; this.kT = 0; this.send({ t: 'd', a }); } } const ac = P.av.act; if (ac && ac !== this._ac && /swing|roll|gather|cast|eat/.test(ac)) this.fx('vur', [ac, P.av.ad]); this._ac = ac; const h = JSON.stringify(this.hello()); if (h !== this._h) { this._h = h; this.send({ t: 'ben', d: JSON.parse(h) }); } if (g.isHost) { this.mT -= dt; if (g.rem.size && this.mT > .16) this.mT = 0; if (this.mT <= 0) { this.mT = g.rem.size ? .16 : 5; if (g.rem.size) this.send({ t: 'm', l: [...g.mobs.values()].map(m => m.snap()), s: Math.round(g.sky.time * 1e4) / 1e4 }); else this.send({ t: 'saat', s: g.sky.time }); } } }
  dirty() { this._ds = ''; this.sT = 0; } hit(i, d) { this.send({ t: 'v', i, d: Math.round(d * 10) / 10 }); } gone(p, ms, b) { this.send({ t: 'gone', p, ms, by: b ? 'boss' : undefined }); } ev(e) { this.send({ t: 'ev', e }); } fx(k, d) { if (k === 'ok' || k === 'isin') d = [[d[0].x, d[0].y, d[0].z].map(v => Math.round(v * 100) / 100), d[1].map(v => Math.round(v * 100) / 100)]; this.send({ t: 'fx', k, d }); } mobAct() { }
  boss(b, all) { this.send({ t: 'boss', b, all: all ? 1 : undefined }); } chat(s) { this.send({ t: 'c', s }); }
  close() { this.dead = true; clearTimeout(this.rt); try { this.ws?.close(); } catch { } }
}
