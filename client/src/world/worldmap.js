// Dünya verisi: yükseklik, biyom, yol, nem. three.js'e bağlı değildir; testler ve arayüz de kullanır.
export const BIOMES = ['filiz', 'kanyon', 'buzul', 'kor', 'batak', 'prizma', 'hiclik'];
export const HALF = 1024, SIZE = 2048;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

export function hash(x, y, s = 0) {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(s | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; return (h >>> 0) / 4294967296;
}
export function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6d2b79f5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

export async function gunzip(ab) {
  const u = new Uint8Array(ab, 0, 2);
  return u[0] === 0x1f && u[1] === 0x8b ? new Response(new Blob([ab]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : ab;
}

export class WorldMap {
  constructor(buf) {
    const dv = new DataView(buf), hl = dv.getUint32(4, true);
    Object.assign(this, JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, hl))));
    const n = this.n, u8 = new Uint8Array(buf, 8 + hl), lo = u8.subarray(0, n * n), hi = u8.subarray(n * n, 2 * n * n), C = new Float32Array(n * n), k = (this.hi - this.lo) / 65535;
    for (let z = 0; z < n; z++) { let a = 0; for (let x = 0; x < n; x++) { const i = z * n + x; a = (a + lo[i] + (hi[i] << 8)) & 65535; C[i] = this.lo + a * k; } }
    let o = 2 * n * n; const m = this.bn = 512, b = m * m * 4;
    this.b1 = u8.slice(o, o + b); this.b2 = u8.slice(o + b, o + 2 * b); this.aux = u8.slice(o + 2 * b, o + 3 * b);
    this.upsample(C, n);
  }
  // 2 m ızgarayı Catmull-Rom ile 1 m'ye çıkarır, sonra küçük pürüz ekler. GPU ve fizik aynı diziyi kullanır.
  upsample(C, n) {
    const N = SIZE, T = new Float32Array(n * N), H = this.h = new Float32Array(N * N), cr = (a, b, c, d) => (-a + 9 * b + 9 * c - d) / 16;
    for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) { const r = z * n, i = r + x; T[z * N + x * 2] = C[i]; T[z * N + x * 2 + 1] = cr(C[r + Math.max(0, x - 1)], C[i], C[r + Math.min(n - 1, x + 1)], C[r + Math.min(n - 1, x + 2)]); }
    for (let z = 0; z < n; z++) { const a = Math.max(0, z - 1) * N, b = z * N, c = Math.min(n - 1, z + 1) * N, d = Math.min(n - 1, z + 2) * N, o = 2 * z * N, p = o + N; for (let x = 0; x < N; x++) { H[o + x] = T[b + x]; H[p + x] = cr(T[a + x], T[b + x], T[c + x], T[d + x]); } }
    const S = 256, t = new Float32Array(S * S), r = rng(77), g = new Float32Array(33 * 33);
    for (let o = 0, w = 8, a = .5; o < 3; o++, w *= 2, a *= .55) { const q = new Float32Array(w * w).map(() => r() - .5); for (let z = 0; z < S; z++) for (let x = 0; x < S; x++) { const fx = x / S * w, fz = z / S * w, ix = fx | 0, iz = fz | 0; let u = fx - ix, v = fz - iz; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const A = q[iz * w + ix], B = q[iz * w + (ix + 1) % w], D = q[(iz + 1) % w * w + ix], E = q[(iz + 1) % w * w + (ix + 1) % w]; t[z * S + x] += a * 2 * (A + (B - A) * u + (D - A) * v + (A - B - D + E) * u * v); } }
    const m = this.bn, k = m / N;
    for (let z = 0; z < N; z++) { const bz = Math.min(m - 1, z * k | 0) * m; for (let x = 0; x < N; x++) { const j = (bz + Math.min(m - 1, x * k | 0)) * 4, calm = 1 - Math.max(this.aux[j], this.b2[j + 3]) / 255, i = z * N + x; if (calm > .1 && H[i] > .6) H[i] += t[(z & 255) * S + (x & 255)] * calm * (.9 + this.b1[j + 3] / 255 * .9 + this.b2[j + 2] / 255 * .6); } }
  }
  height(x, z) {
    const u = clamp(x + HALF, 0, SIZE - 1.001), v = clamp(z + HALF, 0, SIZE - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, H = this.h, p = j * SIZE + i;
    const A = H[p], B = H[p + 1], C = H[p + SIZE], D = H[p + SIZE + 1]; return A + (B - A) * a + (C - A) * b + (A - B - C + D) * a * b;
  }
  slope(x, z) { const a = this.height(x + 1, z) - this.height(x - 1, z), b = this.height(x, z + 1) - this.height(x, z - 1); return Math.hypot(a, b) / 2; }
  normal(x, z, o) { o.x = this.height(x - 1, z) - this.height(x + 1, z); o.y = 2; o.z = this.height(x, z - 1) - this.height(x, z + 1); const l = Math.hypot(o.x, 2, o.z); o.x /= l; o.y /= l; o.z /= l; return o; }
  _i(x, z) { const m = this.bn, k = m / SIZE; return (clamp((z + HALF) * k | 0, 0, m - 1) * m + clamp((x + HALF) * k | 0, 0, m - 1)) * 4; }
  weight(b, x, z) { const i = this._i(x, z); return (b < 4 ? this.b1[i + b] : this.b2[i + b - 4]) / 255; }
  biome(x, z) { const i = this._i(x, z); let m = -1, k = 0; for (let b = 0; b < 7; b++) { const w = b < 4 ? this.b1[i + b] : this.b2[i + b - 4]; if (w > m) { m = w; k = b; } } return k; }
  road(x, z) { return this.aux[this._i(x, z)] / 255; }
  arena(x, z) { return this.b2[this._i(x, z) + 3] / 255; }
}
