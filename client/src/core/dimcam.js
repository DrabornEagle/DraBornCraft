// Boyut kamerası: tek perspektif kamera, 3D ↔ 2.5D ↔ 2D arasında "dolly zoom" ile biçim değiştirir.
import * as THREE from 'three';
import { U } from './shared.js';
const D = Math.PI / 180, wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; }, lerp = (a, b, t) => a + (b - a) * t, ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
export const MODES = {
  '3d': { fov: 60, H: 7.6, pitch: 14 * D, min: -28 * D, max: 72 * D, flat: 0 },
  '25d': { fov: 13, H: 17, pitch: 37 * D, min: 30 * D, max: 58 * D, flat: 0 },
  '2d': { fov: 10, H: 11, pitch: 2.5 * D, min: 2.5 * D, max: 2.5 * D, flat: 1 }
};
export class DimCam {
  constructor() {
    this.cam = new THREE.PerspectiveCamera(60, 1, .1, 4000); this.focus = new THREE.Vector3(); this.pref = '3d'; this.stack = []; this.yaw = Math.PI; this.pitch = 14 * D; this.zoom = 1; this.isoYaw = Math.PI * .25;
    this.mode = '3d'; this.t = 1; this.dur = 1.15; this.p = { fov: 60, H: 7.6, flat: 0 }; this.from = { ...this.p, yaw: this.yaw, pitch: this.pitch }; this.tgt = { yaw: this.yaw, pitch: this.pitch }; this.shake = 0; this.shakeV = new THREE.Vector3(); this.bias = new THREE.Vector3(); this.bossH = 0; this._bh = 0; this.blockFn = null; this.dist = 7; this.onShift = null; this.fwd = new THREE.Vector3(0, 0, -1); this.right = new THREE.Vector3(1, 0, 0); this.kick = 0; this.cine = null;
  }
  get want() { return this.stack.length ? this.stack[this.stack.length - 1].mode : this.pref; }
  setPref(m) { this.pref = m; this._go(); }
  push(id, mode, opt = {}) { this.stack = this.stack.filter(s => s.id !== id); this.stack.push({ id, mode, opt }); this.stack.sort((a, b) => (a.opt.pri || 0) - (b.opt.pri || 0)); this._go(); }
  pop(id) { const n = this.stack.length; this.stack = this.stack.filter(s => s.id !== id); if (this.stack.length !== n) this._go(); }
  top() { return this.stack[this.stack.length - 1]; }
  _go() {
    const m = this.want, o = this.top()?.opt || {}; if (m === this.mode && o.yaw === undefined) return; const M = MODES[m], ch = m !== this.mode;
    this.from = { fov: this.p.fov, H: this.p.H, flat: this.p.flat, yaw: this.yaw, pitch: this.pitch }; let y = this.yaw;
    if (m === '25d') y = o.yaw ?? Math.round((this.yaw - Math.PI / 4) / (Math.PI / 2)) * Math.PI / 2 + Math.PI / 4; if (m === '2d') y = o.yaw ?? Math.round(this.yaw / (Math.PI / 2)) * Math.PI / 2;
    this.tgt = { yaw: this.yaw + wrap(y - this.yaw), pitch: M.pitch }; this.mode = m; this.t = 0; this.dur = o.dur || (ch ? 1.15 : .6); if (ch) this.onShift?.(m);
  }
  rotate(dx, dy) {
    if (this.mode === '2d') return; if (this.mode === '3d') { this.yaw -= dx; this.pitch = Math.min(MODES['3d'].max, Math.max(MODES['3d'].min, this.pitch + dy)); if (this.t < 1) { this.tgt.yaw -= dx; } }
    else { this.pitch = Math.min(MODES['25d'].max, Math.max(MODES['25d'].min, this.pitch + dy * .5)); this.yaw -= dx * .7; if (this.t < 1) this.tgt.yaw -= dx * .7; }
  }
  step(n) { if (this.mode === '3d') return; this.tgt = { yaw: this.yaw + wrap(Math.round((this.yaw - Math.PI / 4) / (Math.PI / 2)) * Math.PI / 2 + Math.PI / 4 - this.yaw) + n * Math.PI / 2, pitch: this.pitch }; this.from = { ...this.p, yaw: this.yaw, pitch: this.pitch }; this.t = 0; this.dur = .45; }
  addShake(v) { this.shake = Math.min(1.6, this.shake + v); }
  update(dt, target, aspect) {
    const M = MODES[this.mode]; if (this.t < 1) { this.t = Math.min(1, this.t + dt / this.dur); const k = ease(this.t), f = this.from; this.p.fov = Math.exp(lerp(Math.log(f.fov), Math.log(M.fov), k)); this.p.H = lerp(f.H, M.H, k); this.p.flat = lerp(f.flat, M.flat, k); this.yaw = lerp(f.yaw, this.tgt.yaw, k); this.pitch = lerp(f.pitch, this.tgt.pitch, k); }
    this._bh += (this.bossH + (this.bossX || 0) - this._bh) * Math.min(1, dt * 1.6); const portrait = aspect < 1 ? 1 / Math.max(.55, aspect) : 1, H = (this.p.H + this._bh) * this.zoom * Math.min(1.45, portrait), fov = this.p.fov + this.kick * 6; this.kick = Math.max(0, this.kick - dt * 2.5);
    let dist = H / (2 * Math.tan(fov * D / 2)); const s = 1 - Math.exp(-dt * (this.mode === '3d' ? 16 : 9)); this.focus.lerp(target, this.snap ? 1 : s); this.snap = false;
    const cp = Math.cos(this.pitch), sp = Math.sin(this.pitch), sy = Math.sin(this.yaw), cy = Math.cos(this.yaw), dir = this._d ||= new THREE.Vector3(); dir.set(sy * cp, sp, cy * cp); this.fwd.set(-sy, 0, -cy); this.right.set(cy, 0, -sy);
    const near3 = 1 - Math.min(1, Math.max(0, (dist - 9) / 18)); if (near3 > .5 && this.blockFn) { const d = this.blockFn(this.focus, dir, dist); this._bd = this._bd === undefined ? d : d < this._bd ? d : lerp(this._bd, d, Math.min(1, dt * 4)); dist = Math.min(dist, Math.max(1.1, this._bd)); } else this._bd = undefined;
    this.shake = Math.max(0, this.shake - dt * 1.9); const q = this.shake * this.shake * .32 * (H / 9), t = performance.now() * .001; this.shakeV.set(Math.sin(t * 47) * q, Math.sin(t * 61 + 1) * q, Math.sin(t * 53 + 2) * q);
    const c = this.cam; c.fov = fov; c.aspect = aspect; this.dist = dist; const flat = this.p.flat; c.near = Math.max(.12, lerp(Math.min(dist * .5, Math.max(.12, dist - 34)), dist - 1.15, Math.pow(flat, 3))); c.far = dist + (this.farD || 1500); c.updateProjectionMatrix();
    c.position.copy(this.focus).addScaledVector(dir, dist).add(this.shakeV).add(this.bias); this._l ||= new THREE.Vector3(); this._l.copy(this.focus).add(this.shakeV).add(this.bias); if (near3 > .3) { c.position.addScaledVector(this.right, .42 * near3); this._l.addScaledVector(this.right, .42 * near3); } c.lookAt(this._l); c.updateMatrixWorld();
    U.uCamBack.value = Math.max(0, dist - 7.5); const wide = Math.min(1, Math.max(0, (dist - 9) / 20)) * (1 - flat); U.uToCam.value.set(dir.x, dir.y, dir.z, lerp(near3 > .5 ? .75 : 0, 4.6, wide)); U.uFlat.value = flat; U.uFocus.value.copy(this.focus);
  }
}
