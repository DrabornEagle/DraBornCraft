// Göz: iris, parıltı ve göz kapağı gölgelendiricide çizilir; renk ve kırpma canlı değişir.
import * as THREE from 'three';
import { patch } from './shared.js';
export function eyeMaterial(color = '#3fae8f', skin = '#e0b48c') {
  const m = new THREE.MeshStandardMaterial({ roughness: .12 });
  const u = { uIris: { value: new THREE.Color(color) }, uLid: { value: new THREE.Color(skin) }, uBlink: { value: 0 }, uLook: { value: new THREE.Vector2() } };
  m.userData.u = u;
  return patch(m, { key: 'eye', uniforms: u, vPars: 'varying vec3 vE;', vBegin: 'vE=position;', fPars: 'varying vec3 vE;uniform vec3 uIris,uLid;uniform float uBlink;uniform vec2 uLook;',
    fColor: `vec3 e=normalize(vE);vec2 q=e.xy-uLook*.22;float r=length(q*vec2(1.,.92));vec3 col=mix(vec3(.93,.92,.9),vec3(.75,.6,.55),smoothstep(.6,.95,abs(e.x)));
      float ang=atan(q.y,q.x);float fib=.75+.35*sin(ang*22.+sin(ang*7.)*2.);vec3 ir=uIris*fib*(.55+.9*smoothstep(.1,-.4,q.y));ir=mix(ir,uIris*.12,smoothstep(.4,.5,r));
      col=mix(col,ir,smoothstep(.52,.49,r));col=mix(col,vec3(.01),smoothstep(.24,.2,r));col=mix(col,vec3(1.),smoothstep(.12,.07,length(q-vec2(-.16,.2))));
      col*=mix(1.,.35,smoothstep(.25,.62,e.y));float lid=mix(.62,-.7,uBlink);float up=smoothstep(lid-.03,lid+.03,e.y+e.x*e.x*.25);col=mix(col,vec3(.06,.03,.02),smoothstep(lid-.12,lid-.05,e.y+e.x*e.x*.25));col=mix(col,uLid*.85,up);
      diffuseColor.rgb=col;` });
}
export function eyeMesh(mat) { const g = new THREE.SphereGeometry(1, 20, 14); return new THREE.Mesh(g, mat); }
