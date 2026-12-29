// DBM1: heykel motorunun (tools/sculpt) ürettiği sıkıştırılmış model paketini okur.
import * as THREE from 'three';

export class ModelPack {
  constructor(buffer) {
    const dv = new DataView(buffer), hl = dv.getUint32(4, true);
    this.head = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, hl)));
    this.buf = buffer; this.base = 8 + hl; this.cache = new Map();
  }
  static async load(url, onBytes) {
    const r = await fetch(url); if (!r.ok) throw new Error('model paketi ' + r.status);
    let ab = await r.arrayBuffer(); onBytes?.(ab.byteLength);
    const u = new Uint8Array(ab, 0, 2);
    if (u[0] === 0x1f && u[1] === 0x8b) ab = await new Response(new Blob([ab]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
    return new ModelPack(ab);
  }
  has(n) { return n in this.head; }
  names() { return Object.keys(this.head); }
  geometry(name) {
    let g = this.cache.get(name); if (g) return g;
    const h = this.head[name]; if (!h) throw new Error('model yok: ' + name);
    const B = this.base, b = this.buf, nv = h.nv; g = new THREE.BufferGeometry();
    const q = new Uint16Array(b, B + h.p, nv * 4), P = new Float32Array(nv * 3);
    for (let i = 0; i < nv; i++) for (let k = 0; k < 3; k++) P[i * 3 + k] = h.lo[k] + q[i * 4 + k] / 65535 * h.sc[k];
    g.setAttribute('position', new THREE.BufferAttribute(P, 3));
    const N = new Int8Array(nv * 3), n4 = new Int8Array(b, B + h.n, nv * 4);
    for (let i = 0; i < nv; i++) { N[i * 3] = n4[i * 4]; N[i * 3 + 1] = n4[i * 4 + 1]; N[i * 3 + 2] = n4[i * 4 + 2]; }
    g.setAttribute('normal', new THREE.BufferAttribute(N, 3, true));
    g.setAttribute('aCol', new THREE.BufferAttribute(new Uint8Array(b, B + h.c, nv * 4), 4, true));
    g.setAttribute('aMat', new THREE.BufferAttribute(new Uint8Array(b, B + h.m, nv * 4), 4, true));
    if (h.j !== undefined) {
      g.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint8Array(b, B + h.j, nv * 4), 4));
      g.setAttribute('skinWeight', new THREE.BufferAttribute(new Uint8Array(b, B + h.w, nv * 4), 4, true));
    }
    g.setIndex(new THREE.BufferAttribute(nv < 65536 ? new Uint16Array(b, B + h.i, h.ni) : new Uint32Array(b, B + h.i, h.ni), 1));
    g.userData = { detail: h.d, bones: h.b, extra: h.x || {} };
    g.computeBoundingSphere(); g.computeBoundingBox();
    this.cache.set(name, g); return g;
  }
  // Kemikler dönüşsüz duruşla gelir; kod her kemiği model eksenlerinde döndürür.
  skeleton(name) {
    const list = this.geometry(name).userData.bones; if (!list) return null;
    const bones = list.map(d => { const b = new THREE.Bone(); b.name = d[0]; return b; }), map = {};
    list.forEach((d, i) => {
      const p = d[1]; bones[i].position.set(d[2], d[3], d[4]);
      if (p >= 0) { const q = list[p]; bones[i].position.sub(new THREE.Vector3(q[2], q[3], q[4])); bones[p].add(bones[i]); }
      bones[i].userData.rest = bones[i].position.clone(); map[d[0]] = bones[i];
    });
    const roots = bones.filter((_, i) => list[i][1] < 0);
    const inv = list.map(d => new THREE.Matrix4().makeTranslation(-d[2], -d[3], -d[4]));
    return { bones, map, roots, skeleton: new THREE.Skeleton(bones, inv) };
  }
}
