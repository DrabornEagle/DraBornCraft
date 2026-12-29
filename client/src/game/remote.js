// Uzaktaki oyuncu: gelen durumu yumuşatır, kendi karakterini canlandırır.
import { Avatar } from './avatar.js';
import { Pet } from './pet.js';
import { ITEMS } from './data.js';
import * as THREE from 'three';
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
export class Remote {
  constructor(g, d) { this.g = g; this.id = d.id; this.name = d.name; this.lv = d.lv || 1; this.look = d.look; this.eq = d.eq || {}; this.av = new Avatar(d.look || {}, { armor: this.eq.a ?? -1, helm: this.eq.h ?? -1 }); g.scene.add(this.av.root); this.x = this.nx = d.x || 70; this.y = this.ny = d.y || 20; this.z = this.nz = d.z || 728; this.ry = this.nr = 0; this.fl = 0; this.hp = 1; this.sp = 0; this.first = true; this.mt = new THREE.Vector3(); this.setPet(d.pet); }
  setPet(p) { if (this.petId === p) return; this.pet?.dispose(); this.pet = null; this.petId = p; if (p && ITEMS[p]?.pet) this.pet = new Pet(this.g, ITEMS[p].pet, this); }
  set(a) { [this.nx, this.ny, this.nz, this.nr, this.fl, this.hp, this.hold] = a; if (this.first || Math.hypot(this.nx - this.x, this.nz - this.z) > 26) { this.x = this.nx; this.y = this.ny; this.z = this.nz; this.first = false; } this.age = 0; this.away = !!(this.fl & 32); this.dead = !!(this.fl & 16); }
  info(d) { if (d.lv) this.lv = d.lv; if (d.eq) { this.eq = d.eq; this.av.set(d.look || this.look, { armor: d.eq.a ?? -1, helm: d.eq.h ?? -1 }); this.look = d.look || this.look; } this.setPet(d.pet); }
  update(dt) { const k = Math.min(1, dt * 10), ox = this.x, oz = this.z; this.x += (this.nx - this.x) * k; this.y += (this.ny - this.y) * k; this.z += (this.nz - this.z) * k; this.ry += wrap(this.nr - this.ry) * k; this.sp += (Math.hypot(this.x - ox, this.z - oz) / Math.max(dt, .001) - this.sp) * Math.min(1, dt * 8); const f = this.fl, vis = !this.away && !this.g.ctx; this.av.root.visible = vis; if (this.pet) this.pet.root.visible = vis; if (!vis) return; this.av.wield(this.hold || null); this.av.root.position.set(this.x, this.y, this.z); this.av.root.rotation.y = this.ry; this.av.update(dt, { speed: this.sp, ground: !!(f & 1), swim: !!(f & 2), glide: !!(f & 4), aim: !!(f & 8), dead: this.dead }); this.g.player.wing(this.av, !!(f & 4), dt); this.pet?.update(dt); }
  dispose() { this.g.scene.remove(this.av.root); this.pet?.dispose(); }
}
