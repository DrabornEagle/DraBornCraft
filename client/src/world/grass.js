// Çim: tek çizim çağrısı; bıçaklar odağın çevresinde sarılır, yükseklik ve biyom GPU'da okunur.
import * as THREE from 'three';
import { U, GLSL_NOISE, FOG_PARS } from '../core/shared.js';
import { GLSL_HEIGHT, GLSL_BIOME, worldTextures } from './terrain.js';
export class Grass {
  constructor(W, eng, scene) { this.W = W; this.eng = eng; this.scene = scene; this.build(eng.q.grass); }
  build(n) {
    this.mesh && (this.scene.remove(this.mesh), this.mesh.geometry.dispose()); const g = new THREE.InstancedBufferGeometry(), P = [], I = [], K = 3, seg = 3; // 3 bıçaklık öbek
    for (let b = 0; b < K; b++) { const o = P.length / 3; for (let i = 0; i <= seg; i++) { const t = i / seg; if (i < seg) P.push(-1, t, b, 1, t, b); else P.push(0, 1, b); } for (let i = 0; i < seg - 1; i++) { const a = o + i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } const e = o + (seg - 1) * 2; I.push(e, e + 1, e + 2); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); const R = this.R = Math.min(46, 9 + Math.sqrt(n) * .155), a = new Float32Array(n * 4), s = Math.ceil(Math.sqrt(n)); let h = 7; const r = () => { h = Math.imul(h ^ h >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0; return ((h ^ h >>> 13) >>> 0) / 4294967296; };
    for (let i = 0; i < n; i++) { a[i * 4] = ((i % s) + r()) / s; a[i * 4 + 1] = ((i / s | 0) + r()) / s; a[i * 4 + 2] = r(); a[i * 4 + 3] = r(); } g.setAttribute('aI', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n;
    const cols = [['#2f5a17', '#9ccf45'], ['#6b5524', '#d8b45c'], ['#8fb2c4', '#eef8ff'], ['#2a1a16', '#a34a22'], ['#1f3a22', '#8fae48'], ['#1c6a5a', '#9af0d0'], ['#1f2b33', '#5fb8b0']].flat().map(c => new THREE.Color(c)), dens = [1, .16, .06, .1, .8, .62, .1];
    this.u = { ...U, ...worldTextures(this.W), uR: { value: R }, uC: { value: cols }, uDn: { value: dens }, uHs: { value: this.eng.hemi.color }, uHg: { value: this.eng.hemi.groundColor }, uSI: { value: 1 }, uHI: { value: 1 }, uPush: { value: [0, 1, 2, 3].map(() => new THREE.Vector4(0, -999, 0, 0)) }, uK: { value: 1 } };
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: this.u, vertexShader: `attribute vec4 aI;uniform vec3 uFocus,uWind;uniform vec4 uPush[4];uniform float uTime,uGust,uR,uK,uFlat;uniform vec3 uC[14];uniform float uDn[7];uniform sampler2D uNrm;varying vec3 vC,vW,vN;varying float vT;${GLSL_NOISE}${GLSL_HEIGHT}${GLSL_BIOME}
      void main(){vec2 S=vec2(2.*uR);vec2 w=(aI.xy)*S;vec2 b=w+floor((uFocus.xz-w)/S+.5)*S;float d=distance(b,uFocus.xz)/uR;float bl=position.z;float h1=h12(b+bl*3.1),h2=h12(b*1.7+bl*5.+9.);b+=(vec2(h1,h2)-.5)*.5;
       vec4 b1=texture2D(uB1,bUv(b)),b2=texture2D(uB2,bUv(b)),ax=texture2D(uAux,bUv(b));float W[7];W[0]=b1.x;W[1]=b1.y;W[2]=b1.z;W[3]=b1.w;W[4]=b2.x;W[5]=b2.y;W[6]=b2.z;float dn=0.;vec3 lo=vec3(0.),hi=vec3(0.);for(int i=0;i<7;i++){dn+=W[i]*uDn[i];lo+=W[i]*uC[i*2];hi+=W[i]*uC[i*2+1];}
       float y=hAt(b);vec2 nq=(texture2D(uNrm,(b+1024.5)/2048.).rg*255.-128.)/127.;float ny=sqrt(max(0.,1.-dot(nq,nq)));float pt=vn2(b*.11)*.6+vn2(b*.45)*.4;dn*=smoothstep(.12,.45,pt+.12*W[0]);
       float k=step(aI.z,dn)*smoothstep(1.,.72,d)*smoothstep(.55,.2,ax.r)*(1.-b2.a*.9)*smoothstep(.72,.84,ny)*smoothstep(1.3,2.2,y+b2.x*1.6)*uK;float H=(.2+.34*aI.w*aI.w+.2*pt)*mix(smoothstep(.4,3.6,distance(cameraPosition,vec3(b.x,y,b.y))),1.,uFlat)*k*(1.+W[4]*.4)*(.7+.6*h1);
       if(H<.03){gl_Position=vec4(0.,0.,-9.,1.);return;}
       float t=position.y;float an=h2*6.283;vec2 dir=vec2(cos(an),sin(an));vec3 p=vec3(b.x,y-.04,b.y);vec3 vd=normalize(cameraPosition-p);vec2 side=normalize(mix(vec2(-dir.y,dir.x),vec2(vd.z,-vd.x)*sign(dot(vec2(vd.z,-vd.x),vec2(-dir.y,dir.x))+.0001),.55));
       float g=vn2(b*.09-uWind.xz*uTime*.75);float bend=(.22+.35*h1)+g*(.35+uGust*.8);vec2 bd=dir*(.2+.3*h1)+uWind.xz*(g*(.5+uGust)+.05*sin(uTime*3.+h1*20.));
       for(int i=0;i<4;i++){vec2 q=b-uPush[i].xz;float l=length(q);float s=smoothstep(uPush[i].w,0.,l)*step(abs(y-uPush[i].y),1.6);bd+=q/max(l,.05)*s*1.5;H*=1.-s*.45;}
       float wd=.024*(1.-t*.75)*(1.+d*.9)*(1.+uFlat*.4);p.xz+=side*position.x*wd+bd*t*t*H*.75;p.y+=H*t*(1.-.22*length(bd)*t);vN=normalize(vec3(nq.x+side.y*position.x*.25,ny+.5,nq.y-side.x*position.x*.25));vT=t;vC=mix(lo,hi,t*.85+.12*h2)*(.72+.45*vn2(b*.05+3.))*mix(1.,1.18,step(.9,h1));vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: `varying vec3 vC,vW,vN;varying float vT;uniform vec3 uHs,uHg,uSunCol;uniform float uSI,uHI,uNight;${FOG_PARS}void main(){vec3 n=normalize(vN);float d=max(dot(n,uSunDir),0.)*.85+.15;vec3 v=normalize(vW-cameraPosition);float tr=pow(max(dot(v,uSunDir),0.),5.)*vT*(1.-uNight);float ao=mix(.38,1.,vT);vec3 c=vC*(uSunCol*uSI*d*.3+mix(uHg,uHs,n.y*.5+.5)*uHI*.36)*ao;c+=vC*uSunCol*tr*1.5;gl_FragColor=vec4(dbcFog(c,vW),1.);}` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.scene.add(this.mesh); this.n = n;
  }
  setPush(g) { const L = this.u.uPush.value, P = g.player; let i = 0; const put = (x, y, z, r) => { if (i < 4) L[i++].set(x, y, z, r); }; if (g.active && P && !g.ctx) { put(P.x, P.y, P.z, 1.05); if (g.boss) put(g.boss.x, g.boss.root.position.y, g.boss.z, g.boss.r * 1.5); for (const r of g.rem.values()) put(r.x, r.y, r.z, 1); for (const m of g.mobs.values()) if (Math.abs(m.x - P.x) + Math.abs(m.z - P.z) < 26) put(m.x, m.y || 0, m.z, m.r * 1.5); } while (i < 4) L[i++].set(0, -999, 0, .01); }
  update(flatK, sizeK) { const e = this.eng; if (e.q.grass !== this.n) this.build(e.q.grass); this.u.uSI.value = e.sun.intensity; this.u.uHI.value = e.hemi.intensity; }
}
