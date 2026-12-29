import * as THREE from 'three';
import { ModelPack } from '../src/core/dbm.js';
import { sculptMaterial } from '../src/core/sculptmat.js';
import { U } from '../src/core/shared.js';
import { eyeMaterial, eyeMesh } from '../src/core/eyes.js';
const q = new URLSearchParams(location.search), W = innerWidth, H = innerHeight;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.append(r.domElement);
r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMappingExposure = 1.05;
const sc = new THREE.Scene(); sc.background = new THREE.Color('#33413f');
const env = new THREE.Scene(); env.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.ShaderMaterial({ side: 1, vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;void main(){vec3 d=normalize(p);vec3 c=mix(vec3(.32,.28,.2),vec3(.45,.65,.8),smoothstep(-.2,.4,d.y));c+=vec3(6.,5.,3.6)*pow(max(dot(d,normalize(vec3(.5,.6,.6))),0.),60.);gl_FragColor=vec4(c,1.);}' })));
sc.environment = new THREE.PMREMGenerator(r).fromScene(env, .02).texture; sc.environmentIntensity = .7;
const sun = new THREE.DirectionalLight('#ffe9c8', 3); sun.position.set(3, 5, 4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = .02; sc.add(sun);
const rim = new THREE.DirectionalLight('#7fd8ff', 1.4); rim.position.set(-4, 3, -4); sc.add(rim);
U.uFogRange.value.set(1e5, 1e5, -1e4, 1);
const pack = await ModelPack.load('/assets/models.bin'); window.pack = pack;
// ?s=grup|grup ; grup = model+model@renk
const gridN = +(q.get('grid') || 0);
const groups = (q.get('s') || 'body0+head0+brow0+hair0').split('|').flatMap(x => x.endsWith('*') ? pack.names().filter(n => n.startsWith(x.slice(0, -1)) && !n.endsWith('_l')) : [x]), gap = +(q.get('gap') || 1.1); const box = new THREE.Box3();
const TINT = { 1: '#e0b48c', 2: q.get('c1') || '#3f7d6a', 3: q.get('c2') || '#5a4636', 4: q.get('hc') || '#6d3f22' };
groups.forEach((g, i) => {
  const grp = new THREE.Group(); grp.position.x = (i - (groups.length - 1) / 2) * gap; sc.add(grp);
  for (const n of g.split(/[+ ]/)) {
    let geo = pack.geometry(n).clone(); const col = geo.attributes.aCol, m = geo.attributes.aMat; const c2 = col.clone(); geo.setAttribute('aCol', c2);
    for (let v = 0; v < col.count; v++) { const z = Math.round(m.getW(v) * 8), t = TINT[z]; if (t) { const c = new THREE.Color(t).convertLinearToSRGB?.() || new THREE.Color(t), k = new THREE.Color().setStyle(t); const h = [parseInt(t.slice(1, 3), 16) / 255, parseInt(t.slice(3, 5), 16) / 255, parseInt(t.slice(5, 7), 16) / 255]; const l = (col.getX(v) + col.getY(v) + col.getZ(v)) / 3 / (z === 1 ? .78 : .83); c2.setXYZ(v, Math.min(1, h[0] * l), Math.min(1, h[1] * l), Math.min(1, h[2] * l)); } }
    if (n.startsWith('head')) for (const x of [-1, 1]) { const e = eyeMesh(eyeMaterial('#3fae8f', TINT[1])); e.scale.set(.0245, .0208, .02); e.position.set(x * .0402, 1.6925, .0865); e.rotation.y = x * .22; grp.add(e); }
    if (gridN && !/^(axe|pick|sword|bow|staff)/.test(n)) grp.rotation.set(.35, .6, 0); else if (gridN) grp.rotation.set(0, 1.2, .5, 'ZXY');
    const me = new THREE.Mesh(geo, sculptMaterial({ glowK: 2.5 })); me.castShadow = me.receiveShadow = true; grp.add(me); box.expandByObject(me);
  }
  if (gridN) { grp.position.set(0, 0, 0); grp.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(grp), z = b.getSize(new THREE.Vector3()), m = 1.55 / Math.max(z.x, z.y, z.z), k = b.getCenter(new THREE.Vector3()); grp.scale.setScalar(m); grp.position.set((i % gridN) * 1.9 - k.x * m, -Math.floor(i / gridN) * 1.9 - k.y * m, -k.z * m); if (i === 0) box.makeEmpty(); box.expandByPoint(new THREE.Vector3((i % gridN) * 1.9 - .8, -Math.floor(i / gridN) * 1.9 - .8, 0)); box.expandByPoint(new THREE.Vector3((i % gridN) * 1.9 + .8, -Math.floor(i / gridN) * 1.9 + .8, 0)); }
});
if (gridN) { box.makeEmpty(); groups.forEach((_, i) => { box.expandByPoint(new THREE.Vector3((i % gridN) * 1.9 - .8, -Math.floor(i / gridN) * 1.9 - .8, -.2)); box.expandByPoint(new THREE.Vector3((i % gridN) * 1.9 + .8, -Math.floor(i / gridN) * 1.9 + .8, .2)); }); }
const c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3());
const fl = new THREE.Mesh(new THREE.CircleGeometry(60, 48), new THREE.MeshStandardMaterial({ color: '#4a5a52', roughness: .95 })); fl.rotation.x = -Math.PI / 2; fl.position.y = Math.min(0, box.min.y); fl.receiveShadow = true; sc.add(fl);
const sh = sun.shadow.camera, R = Math.max(s.x, s.y, s.z); sh.left = sh.bottom = -R; sh.right = sh.top = R; sh.far = 40 + R * 4; sun.position.set(3, 5, 4).normalize().multiplyScalar(R * 2).add(c); sun.target.position.copy(c); sc.add(sun.target);
const cam = new THREE.PerspectiveCamera(28, W / H, .05, 500); const yaw = +(q.get('yaw') || (gridN ? .01 : 25)) * Math.PI / 180, pit = +(q.get('pitch') || (gridN ? .01 : 8)) * Math.PI / 180, z = +(q.get('z') || 1), cy = +(q.get('cy') || c.y);
const d = Math.max(s.y / 2 / Math.tan(.244), Math.hypot(s.x, s.z * .6) / 2 / Math.tan(.244) / (W / H)) * 1.12 / z; cam.position.set(c.x + Math.sin(yaw) * Math.cos(pit) * d, cy + Math.sin(pit) * d, c.z + Math.cos(yaw) * Math.cos(pit) * d); cam.lookAt(c.x + +(q.get('cx') || 0), cy, c.z);
if (z > 2 || gridN) { fl.visible = false; }
r.render(sc, cam); r.render(sc, cam); document.title = 'ready';
