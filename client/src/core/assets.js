// Varlık yükleyici: modeller, dünya, doku dizileri. İlerlemeyi bayt cinsinden bildirir.
import * as THREE from 'three';
import { ModelPack } from './dbm.js';
import { WorldMap, gunzip } from '../world/worldmap.js';
import { U } from './shared.js';

export const A = { models: null, world: null, leaf: null, base: './assets/' };
const LAYERS = 16;

export async function loadCore(onProg = () => {}) {
  const P = { models: 0, world: 0 }, T = { models: 6.8e6, world: 1.75e6 }, up = () => onProg((P.models + P.world) / (T.models + T.world));
  const get = async (k, u) => { const r = await fetch(A.base + u); if (!r.ok) throw new Error(u + ' ' + r.status); if (!r.body) return r.arrayBuffer(); const rd = r.body.getReader(), ch = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; ch.push(value); n += value.length; P[k] = Math.min(n, T[k]); up(); } const o = new Uint8Array(n); let i = 0; for (const c of ch) { o.set(c, i); i += c.length; } return o.buffer; };
  const [m, w] = await Promise.all([get('models', 'models.bin'), get('world', 'world.bin')]);
  A.models = new ModelPack(await gunzip(m)); await new Promise(r => setTimeout(r)); A.world = new WorldMap(await gunzip(w)); onProg(1);
}

const bmp = async (src, size) => { const b = src instanceof Blob ? src : await (await fetch(src)).blob(); return createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none', ...(size ? { resizeWidth: size, resizeHeight: size, resizeQuality: 'high' } : {}) }); };

// Doku dizisi: katmanlar tek tek GPU'ya yazılır, bellekte tam kopya tutulmaz.
export async function loadTextureSet(renderer, { base = A.base + 'tex/', color = 512, normal = 512, get = null, onProg = () => {} } = {}) {
  const gl = renderer.getContext(), src = n => get ? get(n) : base + n, mk = (s, srgb) => {
    const t = new THREE.DataArrayTexture(null, s, s, LAYERS); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy()); t.source.dataReady = false; t.needsUpdate = true; renderer.initTexture(t); return t;
  };
  const C = mk(color, true), N = mk(normal, false); let done = 0;
  const put = (t, l, b) => { renderer.state.bindTexture(gl.TEXTURE_2D_ARRAY, renderer.properties.get(t).__webglTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, l, b.width, b.height, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); };
  const job = async l => { const k = String(l).padStart(2, '0'); const [c, n] = await Promise.all([bmp(await src(`c${k}.webp`), color), bmp(await src(`n${k}.webp`), normal)]); put(C, l, c); put(N, l, n); onProg(++done / (LAYERS + 1)); };
  for (let i = 0; i < LAYERS; i += 4) await Promise.all([0, 1, 2, 3].map(k => job(i + k)));
  for (const t of [C, N]) { renderer.state.bindTexture(gl.TEXTURE_2D_ARRAY, renderer.properties.get(t).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); }
  renderer.state.unbindTexture?.();
  const lb = await bmp(await src('leaf.webp')), leaf = new THREE.Texture(lb); leaf.colorSpace = THREE.NoColorSpace; leaf.flipY = false; leaf.generateMipmaps = true; leaf.anisotropy = 4; leaf.needsUpdate = true; onProg(1);
  const old = [U.uDetail.value, U.uDetailN.value, A.leaf]; U.uDetail.value = C; U.uDetailN.value = N; U.uDetailOn.value = 1; A.leaf = leaf; A.onLeaf?.(leaf); for (const o of old) o?.dispose();
}
