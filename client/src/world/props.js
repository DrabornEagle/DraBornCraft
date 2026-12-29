// Doğa: ağaç, kaya, maden, bitki. Yerleşim kararlıdır (her oyuncuda aynı); çizim üç katmanlıdır: ayrıntılı, sade, resim levha.
import * as THREE from 'three';
import { A } from '../core/assets.js';
import { sculptMaterial } from '../core/sculptmat.js';
import { patch, U } from '../core/shared.js';
import { hash, HALF } from './worldmap.js';
export const CELL = 16, NC = 128;
// r: gövde yarıçapı, hp: dayanım, tool: alet, lv: gereken alet düzeyi, drop: [eşya, en az, en çok]
export const PT = {
  mese: { m: 't_mese', r: .42, s: [1.25, 1.9], hp: 60, tool: 'axe', drop: [['odun', 4, 7], ['recine', 0, 1], ['tohum', 0, 2]], leaf: 0, big: 1, ad: 'Meşe' }, hus: { m: 't_hus', r: .26, s: [1.15, 1.6], hp: 45, tool: 'axe', drop: [['odun', 3, 5], ['lif', 0, 2]], leaf: 1, big: 1, ad: 'Huş' },
  cam: { m: 't_cam', r: .34, s: [1.1, 2.0], hp: 60, tool: 'axe', drop: [['odun', 4, 7], ['recine', 1, 2]], big: 1, ad: 'Karlı Çam' }, akasya: { m: 't_akasya', r: .34, s: [1.2, 1.7], hp: 50, tool: 'axe', drop: [['odun', 3, 6], ['recine', 0, 2]], leaf: 1, big: 1, ad: 'Akasya' },
  yanik: { m: 't_yanik', r: .34, s: [1.1, 1.7], hp: 40, tool: 'axe', drop: [['odun', 2, 4], ['komur', 1, 3]], big: 1, ad: 'Yanık Ağaç' }, sogut: { m: 't_sogut', r: .5, s: [1.3, 2.0], hp: 70, tool: 'axe', drop: [['odun', 4, 7], ['lif', 1, 3]], leaf: 3, big: 1, ad: 'Bataklık Söğüdü' },
  kristal: { m: 't_kristal', r: .6, s: [1.0, 2.1], hp: 80, tool: 'pick', lv: 1, drop: [['kristalP', 1, 3], ['tas', 1, 3]], big: 1, ad: 'Kristal Ağaç' }, olu: { m: 't_olu', r: .3, s: [1.1, 1.7], hp: 35, tool: 'axe', drop: [['odun', 2, 4]], big: 1, ad: 'Ölü Ağaç' },
  mantar: { m: 't_mantar', r: .5, s: [.9, 2.0], hp: 45, tool: 'axe', drop: [['mantarY', 2, 5], ['lif', 1, 3]], big: 1, ad: 'Dev Mantar' }, kaktus: { m: 't_kaktus', r: .4, s: [.8, 1.4], hp: 35, tool: 'axe', drop: [['lif', 2, 4], ['su', 0, 1]], big: 1, ad: 'Kaktüs' }, mercan: { m: 't_mercan', r: .4, s: [.8, 1.6], hp: 30, tool: 'pick', drop: [['tas', 1, 2], ['kristalB', 0, 1]], ad: 'Mercan' },
  kaya0: { m: 'rock0', r: .95, s: [.8, 1.8], hp: 60, tool: 'pick', drop: [['tas', 4, 8]], ad: 'Kaya' }, kaya1: { m: 'rock1', r: .8, s: [.9, 2.2], hp: 70, tool: 'pick', drop: [['tas', 5, 9]], big: 1, ad: 'Dikili Kaya' }, kaya2: { m: 'rock2', r: .55, s: [.5, 1.2], hp: 25, tool: 'pick', drop: [['tas', 2, 4]], ad: 'Taş' }, kaya3: { m: 'rock3', r: 1.15, s: [1.0, 2.8], hp: 110, tool: 'pick', drop: [['tas', 7, 12]], big: 1, ad: 'Katmanlı Kaya' },
  komur: { m: 'ore0', r: .75, s: [.9, 1.3], hp: 60, tool: 'pick', drop: [['komur', 3, 6], ['tas', 1, 3]], ore: '#3a3a40', ad: 'Kömür Damarı' }, bakir: { m: 'ore1', r: .75, s: [.9, 1.3], hp: 70, tool: 'pick', drop: [['cevherB', 3, 5], ['tas', 1, 3]], ore: '#e07a3a', ad: 'Bakır Damarı' }, demir: { m: 'ore2', r: .75, s: [.9, 1.3], hp: 95, tool: 'pick', lv: 1, drop: [['cevherD', 3, 5], ['tas', 1, 3]], ore: '#c9b8a8', ad: 'Demir Damarı' },
  buz: { m: 'ore3', r: .75, s: [.9, 1.4], hp: 95, tool: 'pick', lv: 1, drop: [['kristalB', 2, 4]], ore: '#8fe0ff', ad: 'Buz Kristali' }, prizma: { m: 'ore4', r: .8, s: [.9, 1.4], hp: 130, tool: 'pick', lv: 2, drop: [['kristalP', 2, 4]], ore: '#4dffd0', ad: 'Prizma Damarı' }, kor: { m: 'ore5', r: .75, s: [.9, 1.3], hp: 120, tool: 'pick', lv: 2, drop: [['kristalK', 2, 4], ['komur', 1, 3]], ore: '#ff8a2a', ad: 'Kor Damarı' },
  cali: { m: 'bush0', r: 0, s: [.9, 1.4], hp: 1, pick: 1, drop: [['meyve', 2, 4], ['tohum', 0, 1]], leaf: 0, ad: 'Yemiş Çalısı' }, lif: { m: 'bush1', r: 0, s: [.9, 1.5], hp: 1, pick: 1, drop: [['lif', 2, 4]], ad: 'Lif Otu' },
  cicek0: { m: 'flower0', r: 0, s: [.9, 1.5], hp: 1, pick: 1, drop: [['cicek', 1, 1]], tiny: 1, ad: 'Çiçek' }, cicek1: { m: 'flower1', r: 0, s: [.9, 1.5], hp: 1, pick: 1, drop: [['cicek', 1, 1]], tiny: 1, ad: 'Çiçek' }, cicek2: { m: 'flower2', r: 0, s: [.9, 1.5], hp: 1, pick: 1, drop: [['cicek', 1, 1]], tiny: 1, ad: 'Çiçek' }, cicek3: { m: 'flower3', r: 0, s: [.9, 1.5], hp: 1, pick: 1, drop: [['cicek', 1, 1]], tiny: 1, ad: 'Çiçek' }
};
export const PK = Object.keys(PT); PK.forEach((k, i) => { PT[k].i = i; PT[k].k = k; });
const TREE = [[['mese', 5], ['hus', 3]], [['kaktus', 3], ['akasya', 4]], [['cam', 1]], [['yanik', 1]], [['sogut', 5], ['mantar', 3], ['olu', 2]], [['kristal', 4], ['hus', 1], ['mercan', 1]], [['olu', 3], ['kristal', 1]]];
const TD = [.5, .12, .42, .2, .4, .26, .13], ROCK = [.05, .17, .1, .2, .05, .1, .22];
const RK = [['kaya0', 'kaya2', 'kaya2'], ['kaya3', 'kaya1', 'kaya0'], ['kaya0', 'kaya1'], ['kaya3', 'kaya1', 'kaya0'], ['kaya0', 'kaya2'], ['kaya1', 'kaya3'], ['kaya3', 'kaya1']];
const ORE = [[['komur', 4], ['bakir', 5]], [['bakir', 4], ['demir', 4], ['komur', 1]], [['buz', 5], ['demir', 3]], [['kor', 4], ['komur', 3], ['demir', 3]], [['komur', 3], ['bakir', 2], ['demir', 2]], [['prizma', 5], ['buz', 1], ['demir', 1]], [['prizma', 2], ['kor', 2]]];
const SMALL = [['cali', 'lif', 'cicek0', 'cicek1', 'cicek2', 'cicek3', 'cicek1', 'cicek0'], ['lif'], [], [], ['lif', 'lif', 'cicek3', 'cali'], ['cicek3', 'cicek2', 'lif'], []];
const pickW = (l, h) => { let s = 0; for (const e of l) s += e[1]; h *= s; for (const e of l) { h -= e[1]; if (h <= 0) return e[0]; } return l[0][0]; };
const vn = (x, z, s) => { const i = Math.floor(x), j = Math.floor(z); let u = x - i, v = z - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const a = hash(i, j, s), b = hash(i + 1, j, s), c = hash(i, j + 1, s), d = hash(i + 1, j + 1, s); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };

// Bir hücredeki öğeler (yalnız veri; test ve harita da kullanır)
export function genCell(W, cx, cz, avoid) {
  const out = [], x0 = cx * CELL - HALF, z0 = cz * CELL - HALF;
  for (let k = 0; k < 16; k++) {
    const h = q => hash(cx * 16 + (k & 3), cz * 16 + (k >> 2), q), x = x0 + ((k & 3) + .1 + h(1) * .8) * 4, z = z0 + ((k >> 2) + .1 + h(2) * .8) * 4, y = W.height(x, z); if (y < -9) continue;
    const b = W.biome(x, z), sl = W.slope(x, z), road = W.road(x, z), ar = W.arena(x, z); if (road > .3 || ar > .3) continue; if (avoid && avoid(x, z)) continue; let t = null; const r = h(3);
    if (y < .6) { if (y < -1.6 && r < .1) t = 'mercan'; else if (r > .97) t = 'kaya2'; }
    else {
      const f = vn(x * .016, z * .016, 5) * .65 + vn(x * .05, z * .05, 6) * .35, dens = TD[b] * Math.min(1.7, Math.max(0, (f - .3) * 3.4)), beach = y < 2.4 && b !== 4 ? .15 : 1;
      if (sl < .75 && r < dens * beach) t = pickW(TREE[b], h(4)); else if (r > 1 - ROCK[b] * (sl > .4 ? 1.6 : 1)) t = h(5) < (sl > .25 ? .42 : .22) ? pickW(ORE[b], h(6)) : RK[b][h(4) * RK[b].length | 0]; else if (sl < .5 && SMALL[b].length && r > .42 && r < .42 + .24 * (1.2 - f)) t = SMALL[b][h(4) * SMALL[b].length | 0];
    }
    if (!t) continue; const T = PT[t], s = T.s[0] + (T.s[1] - T.s[0]) * h(7) * h(7) * (T.big ? 1 : 1.2); out.push({ id: (cz * NC + cx) * 16 + k, t, x, y: y - .06 * s, z, s, r: h(8) * 6.283, hp: T.hp * s, b });
  } return out;
}

const TINT = { kaya: [['#ffffff'], ['#ffb48a'], ['#cfe4f2'], ['#8d7f7c'], ['#a9b79c'], ['#b8f0dc'], ['#8a97ad']] };
const lcol = new THREE.Color(), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S3 = new THREE.Vector3(), E3 = new THREE.Euler();

function leafGeo(name, tile, quads, k = 1, seed = 1) {
  const x = A.models.geometry(name).userData.extra, L = x.leaves, P = [], N = [], UV = [], C = [], I = [], cols = x.leaf.map(c => new THREE.Color(c)); let h = 0; const rnd = () => hash(++h, seed, 9), cy = L.reduce((a, l) => a + l[1], 0) / L.length;
  const uo = (tile & 1) * .5, vo = (tile >> 1) * .5, ax = new THREE.Vector3(), ay = new THREE.Vector3(), n = new THREE.Vector3(), c = new THREE.Vector3();
  for (const l of L) for (let q = 0; q < quads; q++) {
    const r = l[3] * k * (tile === 3 ? 1.05 : 1.18), droop = tile === 3; E3.set(droop ? (rnd() - .5) * .5 : (rnd() - .5) * 2.4, rnd() * 6.283 + q * 6.283 / quads, droop ? 0 : (rnd() - .5) * 2.4, 'YXZ'); Q.setFromEuler(E3); ax.set(r, 0, 0).applyQuaternion(Q); ay.set(0, droop ? r * 1.3 : r, 0).applyQuaternion(Q); c.set(l[0], l[1] - (droop ? r * .5 : 0), l[2]); if (quads > 2) c.add(V.set(rnd() - .5, (rnd() - .5) * .7, rnd() - .5).multiplyScalar(r * .7));
    const b = P.length / 3; lcol.copy(cols[rnd() * cols.length | 0]).multiplyScalar(.8 + rnd() * .4);
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const px = c.x + ax.x * u + ay.x * v, py = c.y + ax.y * u + ay.y * v, pz = c.z + ax.z * u + ay.z * v; P.push(px, py, pz); n.set(px - l[0], py - l[1] + r * .5, pz - l[2]).normalize().add(V.set(px, (py - cy) * 1.2 + .8, pz).normalize().multiplyScalar(1.1)).normalize(); N.push(n.x, n.y, n.z); UV.push(uo + (u * .485 + .5) * .5, vo + (.5 - v * .485) * .5); const ao = Math.min(1, .5 + .55 * Math.max(0, (py - cy) / 2.4 + .55)); C.push(lcol.r * ao, lcol.g * ao, lcol.b * ao); }
    I.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); g.setAttribute('aLc', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
}
export function leafMaterial(wind = 1) {
  const m = new THREE.MeshStandardMaterial({ map: A.leaf, alphaTest: .42, side: THREE.DoubleSide, roughness: .72 });
  return patch(m, { key: 'leaf', cut: 1.9, uniforms: { uWk: { value: wind } }, vPars: 'attribute vec3 aLc;varying vec3 vLc;uniform float uWk;',
    vBegin: 'vLc=aLc;', vSkinned: `{vec3 ip=vec3(0.);
      #ifdef USE_INSTANCING
      ip=instanceMatrix[3].xyz;float hh=fract(sin(dot(ip.xz,vec2(12.98,78.23)))*4375.5);vLc*=.84+.34*hh;vLc=mix(vLc,vLc.grb*vec3(1.25,.95,.8),step(.88,hh)*.55);
      #endif
      float a=uTime*1.4+ip.x*.13+ip.z*.17;vec3 sw=uWind*(sin(a)*.5+.5*sin(a*2.3+transformed.y))*.045*(1.+uGust)*max(transformed.y,0.)*uWk*.55;sw+=vec3(sin(uTime*4.+transformed.x*7.),cos(uTime*3.4+transformed.z*6.),sin(uTime*3.7+transformed.y*6.))*.022*(.6+uGust);transformed+=sw;}`,
    fPars: 'varying vec3 vLc;', fStart: '{vec3 fn=normalize(cross(dFdx(vWPos),dFdy(vWPos)));float nv=abs(dot(fn,normalize(vWPos-cameraPosition)));if(nv<.32&&h12(floor(gl_FragCoord.xy)+3.)>smoothstep(.08,.32,nv))discard;}', fColor: 'diffuseColor.rgb=diffuseColor.r*vLc*1.5;',
    fNormal: 'if(!gl_FrontFacing)normal=-normal;normal=normalize(mix(normal,normalize(vNormal),.75));',
    fOut: 'float bk=pow(max(dot(normalize(vWPos-cameraPosition),uSunDir),0.),4.);outgoingLight+=diffuseColor.rgb*uSunCol*(bk*.75+.05)*(1.-uNight*.85);if(uSnow>0.)outgoingLight=mix(outgoingLight,vec3(.8),uSnow*.4);' });
}

export class Props {
  constructor(W, eng, scene) { this.W = W; this.eng = eng; this.group = new THREE.Group(); scene.add(this.group); this.cells = new Map(); this.gone = new Map(); this.dmg = new Map(); this.avoid = null; this.sets = {}; this.fr = new THREE.Frustum(); this.sp = new THREE.Sphere(); this.visible = true; this.shadowR = 46; this.build(); }
  build() {
    const G = this.group, cap = { n: 420, m: 2600 }; this.mats = [];
    this.leafM = leafMaterial(1); this.leafMid = leafMaterial(1);
    for (const k of PK) { const T = PT[k], s = this.sets[k] = {}, far = A.models.has(T.m + '_l') ? T.m + '_l' : T.m, g0 = A.models.geometry(T.m), mat = this.propMat(k, g0.userData.detail);
      const mk = (g, m, c, sh) => { const i = new THREE.InstancedMesh(g, m, c); i.instanceMatrix.setUsage(THREE.DynamicDrawUsage); i.count = 0; i.frustumCulled = false; i.castShadow = sh; i.receiveShadow = true; G.add(i); return i; };
      const cn = T.tiny ? 900 : cap.n; s.near = mk(g0, mat, cn, !T.tiny); s.mid = T.tiny ? null : mk(A.models.geometry(far), mat, T.big ? cap.m : 1400, !T.tiny);
      if (T.leaf !== undefined) { s.ln = mk(leafGeo(T.m, T.leaf, k === 'cali' ? 4 : 5, 1), this.leafM, cn, true); s.ln.instanceMatrix = s.near.instanceMatrix; if (s.mid) { s.lm = mk(leafGeo(T.m, T.leaf, 2, 1.22), this.leafMid, T.big ? cap.m : 1400, true); s.lm.instanceMatrix = s.mid.instanceMatrix; } } }
    A.onLeaf = t => { for (const m of [this.leafM, this.leafMid]) { m.map = t; m.needsUpdate = true; } };
  }
  propMat(k, detail) {
    const rock = PT[k].m.startsWith('rock') || PT[k].m.startsWith('ore'), plant = PT[k].m.startsWith('bush') || PT[k].m.startsWith('flower') || PT[k].big && !rock, m = sculptMaterial({ detail, cut: PT[k].big, glowK: 1.15, rimK: rock ? .18 : .14, key: rock ? 'rock' : k === 'cam' ? 'cam' : plant ? 'pl' : '', vPars: rock || k === 'cam' ? 'varying vec3 vTi;varying vec3 vWn;' : '',
      vEnd: rock || k === 'cam' ? `vec3 ip=instanceMatrix[3].xyz;vWn=normalize(mat3(instanceMatrix)*vRestN);vTi=vec3(1.);` : '', fPars: rock || k === 'cam' ? 'varying vec3 vTi,vWn;uniform sampler2D uB1,uB2;' : '',
      fColor: rock ? `{vec4 a=texture2D(uB1,(vWPos.xz+1024.)/2048.),b=texture2D(uB2,(vWPos.xz+1024.)/2048.);vec3 t=vec3(1.)*a.x+vec3(1.4,.56,.3)*a.y+vec3(.78,.92,1.08)*a.z+vec3(.42,.36,.36)*a.w+vec3(.62,.72,.55)*b.x+vec3(.62,1.,.88)*b.y+vec3(.42,.5,.66)*b.z;float key=smoothstep(.12,.3,abs(vC.r-vC.g)+abs(vC.g-vC.b)+vM.z+vM.y*.6);diffuseColor.rgb*=mix(t*1.05,vec3(1.),key);float sn=smoothstep(.45,.75,vWn.y+(lum-.4)*.4)*a.z;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.92,.98),sn);float ms=smoothstep(.5,.8,vWn.y+(lum-.4)*.5)*(a.x*.75+b.x);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.14,.24,.06)*(.5+lum),ms*.7*(1.-key));}` : k === 'cam' ? '{float sn=smoothstep(.28,.62,vWn.y+(lum-.4)*.35+(vn3(vRest*2.)-.5)*.3);diffuseColor.rgb=mix(diffuseColor.rgb*1.5,vec3(.86,.93,.99),sn);}' : '' });
    if (rock) Object.assign(m.userData.u, { uB1: this.W.tex.uB1, uB2: this.W.tex.uB2 });
    if (plant) { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.vertexShader = s.vertexShader.replace('#include <project_vertex>', '#ifdef USE_INSTANCING\n{vec3 ip=instanceMatrix[3].xyz;float a=uTime*1.4+ip.x*.13+ip.z*.17;transformed+=uWind*(sin(a)*.5+.5*sin(a*2.3+transformed.y))*.045*(1.+uGust)*max(transformed.y,0.)*.55;}\n#endif\n#include <project_vertex>'); }; }
    this.mats.push(m); return m;
  }
  cell(cx, cz) {
    if (cx < 0 || cz < 0 || cx >= NC || cz >= NC) return null; const k = cz * NC + cx; let c = this.cells.get(k); if (c) return c;
    const L = genCell(this.W, cx, cz, this.avoid); c = { cx, cz, x: cx * CELL - HALF + 8, z: cz * CELL - HALF + 8, y: this.W.height(cx * CELL - HALF + 8, cz * CELL - HALF + 8) + 4, L, by: null }; this.cells.set(k, c); this.pack(c); return c;
  }
  pack(c) { const by = new Map(), far = []; for (const p of c.L) { if (this.gone.has(p.id)) continue; let a = by.get(p.t); if (!a) by.set(p.t, a = []); E3.set((hash(p.id, 1) - .5) * .12, p.r, (hash(p.id, 2) - .5) * .12); M4.compose(V.set(p.x, p.y, p.z), Q.setFromEuler(E3), S3.setScalar(p.s)); a.push(...M4.elements); if (PT[p.t].big) far.push(p.x, p.y, p.z, p.s, PT[p.t].i, p.id % 97 / 97); } c.by = [...by].map(([k, a]) => [k, new Float32Array(a)]); c.far = new Float32Array(far); }
  repack(id) { const k = id >> 4, c = this.cells.get(k); if (c) this.pack(c); }
  setGone(id, until) { if (until) this.gone.set(id, until); else this.gone.delete(id); this.repack(id); }
  each(x, z, r, f) { const a = Math.floor((x - r + HALF) / CELL), b = Math.floor((x + r + HALF) / CELL), c = Math.floor((z - r + HALF) / CELL), d = Math.floor((z + r + HALF) / CELL); for (let j = c; j <= d; j++) for (let i = a; i <= b; i++) { const q = this.cell(i, j); if (q) for (const p of q.L) if (!this.gone.has(p.id)) { const D = Math.hypot(p.x - x, p.z - z); if (D < r + PT[p.t].r * p.s) f(p, D); } } }
  find(id) { const k = id >> 4, c = this.cell(k % NC, k / NC | 0); return c?.L.find(p => p.id === id); }
  bakeImpostors(r) { // her büyük türü bir kez çizip atlasa koy
    const ks = PK.filter(k => PT[k].big), S = 256, cols = 4, rows = Math.ceil(ks.length / cols), rt = new THREE.WebGLRenderTarget(S * cols, S * rows, { samples: 4, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 60); this.imp = {}; const old = U.uFogRange.value.x; U.uFogRange.value.x = 1e6; sc.add(new THREE.HemisphereLight('#ffffff', '#8a8a80', 3.0)); const dl = new THREE.DirectionalLight('#fff', .7); dl.position.set(.4, 1, .8); sc.add(dl);
    const fo = U.uCamBack.value; U.uCamBack.value = 1e6; const env = r.getClearAlpha(); r.setClearColor('#000', 0); r.setRenderTarget(rt); r.clear(); const sm = r.shadowMap.enabled; r.shadowMap.enabled = false;
    const uv = new Float32Array(PK.length * 4); ks.forEach((k, i) => { const T = PT[k], g = A.models.geometry(T.m), gr = new THREE.Group(), im = new THREE.InstancedMesh(g, this.sets[k].near.material, 1); im.setMatrixAt(0, M4.identity()); im.frustumCulled = false; gr.add(im); if (T.leaf !== undefined) { const l = new THREE.InstancedMesh(this.sets[k].ln.geometry, this.leafM, 1); l.setMatrixAt(0, M4); l.frustumCulled = false; gr.add(l); } sc.add(gr); const b = g.boundingBox, hw = Math.max(-b.min.x, b.max.x, -b.min.z, b.max.z) + (T.leaf !== undefined ? 1.15 : .1), top = b.max.y + (T.leaf !== undefined ? 1.4 : .1), h = Math.max(top / 2, hw); cam.left = -h; cam.right = h; cam.top = h; cam.bottom = -h; cam.position.set(0, h - .0, 30); cam.lookAt(0, h, 0); cam.updateProjectionMatrix(); const cx = i % cols, cy = i / cols | 0; rt.viewport.set(cx * S, cy * S, S, S); rt.scissor.set(cx * S, cy * S, S, S); rt.scissorTest = true; r.setRenderTarget(rt); r.render(sc, cam); sc.remove(gr); im.dispose(); uv.set([cx / cols, cy / rows, h, 0], T.i * 4); });
    r.setRenderTarget(null); r.shadowMap.enabled = sm; r.setClearColor('#000', env); U.uFogRange.value.x = old; U.uCamBack.value = fo; rt.scissorTest = false; this.impRT = rt;
    const n = 9000, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 2, 0, -1, 2, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.ia = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.ib = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); this.ia.setUsage(THREE.DynamicDrawUsage); this.ib.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aP', this.ia); g.setAttribute('aT', this.ib); g.instanceCount = 0;
    const m = new THREE.ShaderMaterial({ uniforms: { ...U, t: { value: rt.texture }, uUV: { value: ks.length ? PK.map((_, i) => new THREE.Vector4(uv[i * 4], uv[i * 4 + 1], uv[i * 4 + 2], 0)) : [] }, uHs: { value: new THREE.Color() }, uHg: { value: new THREE.Color() }, uSI: { value: 1 }, uHI: { value: 1 } },
      vertexShader: `attribute vec4 aP;attribute vec2 aT;uniform vec4 uUV[${PK.length}];varying vec2 vU,vQ;varying vec3 vW;varying float vR;void main(){vec4 q=uUV[int(aT.x+.5)];vec3 c=aP.xyz;vec3 f=cameraPosition-c;f.y*=.35;f=normalize(f);vec3 r=normalize(cross(vec3(0.,1.,0.),f));vec3 u=cross(f,r);float s=aP.w*q.z;vec3 p=c+r*position.x*s+u*position.y*s;vW=p;vQ=position.xy-vec2(0.,1.);vU=q.xy+vec2(position.x*.49+.5,position.y*.49+.01)*vec2(${(1 / cols).toFixed(5)},${(1 / rows).toFixed(5)});vR=aT.y;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: `uniform sampler2D t;uniform vec3 uHs,uHg,uSunCol,uFogCol,uFogSun,uSunDir;uniform vec4 uFogRange;uniform float uCamBack,uSI,uHI;varying vec2 vU,vQ;varying vec3 vW;varying float vR;void main(){vec4 c=texture2D(t,vU);if(c.a<.4)discard;vec3 a=c.rgb/max(c.a,.01)*.36*(.82+.36*vR);vec3 f=normalize(vec3(cameraPosition.x-vW.x,0.,cameraPosition.z-vW.z));vec3 r=vec3(f.z,0.,-f.x);vec3 n=normalize(r*vQ.x+vec3(0.,1.,0.)*(vQ.y*.8+.35)+f*.7);float d=max(dot(n,uSunDir),0.);vec3 l=a*(uSunCol*uSI*d*.75+mix(uHg,uHs,n.y*.5+.5)*uHI);
       vec3 v=vW-cameraPosition;float L=length(v);v/=L;float q=max(0.,L-uCamBack-uFogRange.x);float k=1.-exp(-pow(q/uFogRange.y,1.35));float hf=exp(-max(vW.y-uFogRange.z,0.)/uFogRange.w);k=clamp(k+(1.-k)*hf*.5*(1.-exp(-q/uFogRange.y*1.6)),0.,1.);gl_FragColor=vec4(mix(l,mix(uFogCol,uFogSun,pow(max(dot(v,uSunDir),0.),6.)*.75),k),1.);}` });
    this.im = new THREE.Mesh(g, m); this.im.frustumCulled = false; this.impN = n; this.group.add(this.im);
  }
  update(cam, F, dt) {
    if (!this.visible) return; const q = this.eng.q, fr = this.fr.setFromProjectionMatrix(M4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)), sp = this.sp, s = this.sets, R = q.propR, cx = Math.floor((F.x + HALF) / CELL), cz = Math.floor((F.z + HALF) / CELL), n = Math.ceil(R / CELL), N = {}, Mm = {}; let imp = 0, budget = this.warm ? 60 : 1e9; this.warm = true; for (const k of PK) { N[k] = 0; Mm[k] = 0; } const ia = this.ia.array, ib = this.ib.array;
    if (!this.order || this.orderN !== n) { this.orderN = n; this.order = []; for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const d = Math.hypot(i, j); if (d <= n) this.order.push([i, j, d]); } this.order.sort((a, b) => a[2] - b[2]); }
    for (const [i, j] of this.order) {
      const X = cx + i, Z = cz + j; if (X < 0 || Z < 0 || X >= NC || Z >= NC) continue; let c = this.cells.get(Z * NC + X); if (!c) { if (budget-- <= 0) break; c = this.cell(X, Z); } if (!c.L.length) continue;
      const d = Math.hypot(c.x - F.x, c.z - F.z); if (d > R) continue; sp.center.set(c.x, c.y, c.z); sp.radius = 19; const vis = fr.intersectsSphere(sp); if (!vis && d > this.shadowR) continue;
      if (d < q.midR) { const near = d < q.nearR; for (const [k, a] of c.by) { const T = s[k]; if (near || (!T.mid && d < q.nearR * 1.7)) { const m = T.near, o = N[k]; if (o + a.length <= m.instanceMatrix.array.length) { m.instanceMatrix.array.set(a, o); N[k] = o + a.length; } } else if (T.mid) { const m = T.mid, o = Mm[k]; if (o + a.length <= m.instanceMatrix.array.length) { m.instanceMatrix.array.set(a, o); Mm[k] = o + a.length; } } } }
      else { const f = c.far; for (let e = 0; e < f.length && imp < this.impN; e += 6) { ia[imp * 4] = f[e]; ia[imp * 4 + 1] = f[e + 1]; ia[imp * 4 + 2] = f[e + 2]; ia[imp * 4 + 3] = f[e + 3]; ib[imp * 2] = f[e + 4]; ib[imp * 2 + 1] = f[e + 5]; imp++; } }
    }
    const fin = (m, l, c) => { if (!m) return; m.count = c / 16; m.visible = c > 0; if (l) { l.count = m.count; l.visible = m.visible; } if (c) { m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, c); m.instanceMatrix.needsUpdate = true; } };
    for (const k of PK) { fin(s[k].near, s[k].ln, N[k]); fin(s[k].mid, s[k].lm, Mm[k]); }
    this.im.geometry.instanceCount = imp; this.im.visible = imp > 0; for (const a of [this.ia, this.ib]) { a.clearUpdateRanges(); a.addUpdateRange(0, imp * a.itemSize); a.needsUpdate = true; } const u = this.im.material.uniforms; u.uHs.value.copy(this.eng.hemi.color); u.uHg.value.copy(this.eng.hemi.groundColor); u.uSI.value = this.eng.sun.intensity; u.uHI.value = this.eng.hemi.intensity; this.impCount = imp;
    if (this.cells.size > 9000) for (const [k, c] of this.cells) if (Math.hypot(c.x - F.x, c.z - F.z) > R * 2) this.cells.delete(k);
  }
}
