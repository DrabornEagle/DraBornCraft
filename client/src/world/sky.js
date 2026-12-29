// Gökyüzü, gün döngüsü, hava ve su. Göğün ortasında dünyayı parçalayan "Boyut Kırığı" asılıdır.
import * as THREE from 'three';
import { U, patch, GLSL_NOISE } from '../core/shared.js';
import { GLSL_HEIGHT, GLSL_BIOME, worldTextures } from './terrain.js';
const C = h => new THREE.Color(h), lerp = (a, b, t) => a + (b - a) * t;
// saat: [üst, ufuk, güneş sisi, güneş rengi, güneş gücü, üst ışık, alt ışık, ortam gücü]
const K = [
  [0, '#050d1c', '#0f2c3a', '#1d4a55', '#9fc8e8', .55, '#31566b', '#17232a', .85], [.2, '#0b1a33', '#24505c', '#5b7a78', '#b8cfe0', .5, '#3f6677', '#1e2a2c', .85], [.255, '#2d5f86', '#f0a06a', '#ff8a45', '#ff9d5c', 2.0, '#9db8c4', '#5c4638', 1.05],
  [.34, '#3f8fc4', '#bfe0dc', '#ffe0a8', '#ffe2b4', 3.4, '#bfe2ee', '#75704c', 1.35], [.5, '#2f86c6', '#b4dfe6', '#fff0cc', '#fff4dc', 3.9, '#c4e8f2', '#7c7a50', 1.45], [.66, '#3a83b8', '#d7dfc4', '#ffdc9a', '#ffe0a4', 3.5, '#bfdfe8', '#7a6f48', 1.35],
  [.745, '#33567e', '#f59a5a', '#ff7436', '#ff8a48', 2.1, '#a9a6ac', '#60442f', 1.05], [.8, '#101f38', '#355a62', '#b5603c', '#a8c4e0', .5, '#476a7a', '#25292a', .85], [1, '#050d1c', '#0f2c3a', '#1d4a55', '#9fc8e8', .55, '#31566b', '#17232a', .85]
].map(k => k.map(v => typeof v === 'string' ? C(v) : v));
const BT = [null, ['#f3c48a', .3, 1], ['#dcecf5', .34, .55], ['#6e3a26', .62, .42], ['#5d8468', .6, .32], ['#9fe0d0', .32, .8], ['#22424a', .72, .4]].map(v => v && [C(v[0]), v[1], v[2]]);
export const SKYU = { uTop: { value: C('#2f86c6') }, uHor: { value: C('#b4dfe6') }, uCloud: { value: .45 }, uStars: { value: 0 }, uVF: { value: .7 }, uAsp: { value: 1 }, uCR: { value: new THREE.Matrix3() }, uRift: { value: 1 }, uAur: { value: 0 }, uCl: { value: 1 }, uRiftDir: { value: new THREE.Vector3(0, .6, -.8) }, uDisc: { value: 1 } };
const SKYFN = `uniform vec3 uTop,uHor,uRiftDir;uniform float uCloud,uStars,uRift,uAur,uCl,uDisc;
vec3 skyBase(vec3 d){float h=max(d.y,0.);vec3 c=mix(uHor,uTop,1.-exp(-h*3.2));float s=max(dot(d,uSunDir),0.);c+=uFogSun*(pow(s,6.)*.28+pow(s,48.)*.45)*(1.-uStars*.8);return mix(c,uFogCol,exp(-h*14.)*.75);}`;
export class Sky {
  constructor(scene, W) {
    const m = this.mat = new THREE.ShaderMaterial({ depthWrite: false, depthTest: true, uniforms: { ...U, ...SKYU }, vertexShader: 'uniform mat3 uCR;uniform float uVF,uAsp;varying vec3 vD;void main(){vD=uCR*vec3(position.x*uVF*uAsp,position.y*uVF,-1.);gl_Position=vec4(position.xy,1.,1.);}',
      fragmentShader: `varying vec3 vD;uniform vec3 uFogCol,uFogSun,uSunDir,uSunCol;uniform float uTime;${GLSL_NOISE}${SKYFN}
      float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.;a*=.5;}return s;}
      void main(){vec3 d=normalize(vD);vec3 c=skyBase(d);float up=smoothstep(-.02,.12,d.y);
       if(uStars>.01){vec3 q=d*160.;vec3 i=floor(q);float h=h13(i);float st=step(.9935,h)*smoothstep(.5,.1,length(fract(q)-.5));c+=st*(.6+.5*sin(uTime*2.+h*900.))*uStars*up*mix(vec3(.7,.95,1.),vec3(1.,.8,.55),fract(h*77.))*1.6;}
       float sd=dot(d,uSunDir);c+=mix(uSunCol*vec3(1.,.93,.8)*14.,vec3(.8,.95,1.)*2.2,uStars)*smoothstep(mix(.9994,.9990,uStars),mix(.9997,.9993,uStars),sd)*uDisc;
       if(uAur>.01){float y=d.y;vec2 a=d.xz/max(y+.12,.05);float w=fb(a*.55+vec2(uTime*.02,0.));float b=pow(smoothstep(.36,.5,w)*smoothstep(.66,.5,w),1.5)*smoothstep(.05,.3,y)*smoothstep(.95,.4,y);float r=fb(vec2(a.x*7.+w*9.,uTime*.1));c+=mix(vec3(.05,1.,.62),vec3(.1,.7,1.),smoothstep(.2,.7,y))*b*(.35+r)*uAur*1.1;}
       if(uRift>.01){vec3 R=normalize(uRiftDir);vec3 X=normalize(cross(R,vec3(0.,1.,0.))),Y=cross(X,R);float z=dot(d,R);if(z>.2){vec2 p=vec2(dot(d,X),dot(d,Y))/z;float jag=(vn2(vec2(p.y*7.,1.))-.5)*.16+(vn2(vec2(p.y*23.,5.))-.5)*.05;float w=.055*smoothstep(.62,.1,abs(p.y))*(1.+.1*sin(uTime*.7));float x=abs(p.x+jag);float core=smoothstep(w,w*.55,x)*step(abs(p.y),.62);float glow=exp(-max(x-w,0.)*13.)*smoothstep(.75,.2,abs(p.y));
         vec3 inn=mix(vec3(.02,.1,.14),vec3(.1,.9,.75),pow(vn2(p*9.+uTime*.15),3.))+vec3(1.,.55,.2)*pow(vn2(p*31.-uTime*.1),9.)*4.;c=mix(c,inn,core*uRift);c+=mix(vec3(.2,1.,.82),vec3(1.,.55,.2),smoothstep(-.4,.4,p.y))*glow*uRift*(.55+uStars*.35);
         for(int k=0;k<9;k++){float f=float(k);float a=f*2.399+uTime*.012*(1.+f*.1);vec2 o=vec2(cos(a),sin(a)*1.25)*(.2+.045*f);vec2 q=p-o;float t=a*2.+uTime*.05;q=mat2(cos(t),sin(t),-sin(t),cos(t))*q;float s=max(abs(q.x)*1.1+q.y*.55,-q.y)-.013-.013*h12(vec2(f,2.));float sh=smoothstep(.003,.0,s);c=mix(c,mix(uHor*.35,uTop*.8+.1,step(q.x,0.))+vec3(.1,.5,.42)*step(-.004,s),sh*uRift*.92);}}}
       if(uCl>.5&&d.y>.0){vec2 p=d.xz/(d.y+.11)*1.15+uTime*vec2(.006,.003);float n=fb(p);float k=smoothstep(1.-uCloud,1.35-uCloud*.75,n+.12)*smoothstep(.0,.2,d.y);if(k>.001){float n2=fb(p+uSunDir.xz*.16);float lit=clamp((n-n2)*3.2+.55,0.,1.);vec3 cc=mix(mix(uTop,uHor,.45)*.75,uHor*.7+uSunCol*(.35-.24*uStars),lit);cc+=uFogSun*pow(max(sd,0.),8.)*.7*(1.-k*.6);c=mix(c,cc,k*.88);}}
       c=mix(uFogCol,c,smoothstep(-.06,.05,d.y));gl_FragColor=vec4(c,1.);}` });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = -5; scene.add(this.mesh);
    this.time = .36; this.tint = C('#ffffff'); this.tintK = 0; this.fogM = 1; this.weather = 0; this.rain = 0; this.preset = null; this.cloudT = .45; this.mix = new Float32Array(7); if (W) { this.makeWater(W); scene.add(this.water); } this.W = W; this._a = C(0);
  }
  makeWater(W) {
    const g = new THREE.PlaneGeometry(1, 1, 96, 96); g.rotateX(-Math.PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) * 2, z = p.getZ(i) * 2, f = v => Math.sign(v) * (Math.abs(v) * 60 + Math.pow(Math.abs(v), 4) * 1500); p.setXYZ(i, f(x), 0, f(z)); }
    const tx = worldTextures(W); const m = this.wmat = new THREE.ShaderMaterial({ transparent: true, depthWrite: true, uniforms: { ...U, ...SKYU, ...tx, uO: { value: new THREE.Vector2() } },
      vertexShader: `uniform float uTime;uniform vec2 uO;varying vec3 vW;varying float vH;${GLSL_HEIGHT}void main(){vec3 p=position+vec3(uO.x,0.,uO.y);float h=hAt(p.xz);float d=clamp(-h*.25,0.,1.);p.y=(sin(p.x*.32+uTime*1.1)*.12+sin(p.z*.27+uTime*.9+p.x*.1)*.12+sin((p.x+p.z)*.9+uTime*1.7)*.03)*d;vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: `varying vec3 vW;uniform vec3 uFogCol,uFogSun,uSunDir,uSunCol;uniform vec4 uFogRange;uniform float uTime,uCamBack,uWet,uFlat;uniform sampler2D uB1,uB2;${GLSL_NOISE}${SKYFN}${GLSL_HEIGHT}
      float wv(vec2 p){return vn2(p+uTime*vec2(.5,.2))*.6+vn2(p*2.3-uTime*vec2(.3,.6))*.3+vn2(p*5.1+uTime*vec2(-.6,.4))*.14;}
      void main(){vec3 v=vW-cameraPosition;float L=length(v);v/=L;float h=hAt(vW.xz);float dp=vW.y-h;if(dp<0.)discard;float ds=max(0.,L-uCamBack);float e=.12;vec2 q=vW.xz*.55;float a=wv(q);float nk=.5/(1.+ds*.012);vec3 n=normalize(vec3((a-wv(q+vec2(e,0.)))/e*nk*.55,1.,(a-wv(q+vec2(0.,e)))/e*nk*.55));
       float cz=max(dot(-v,n),0.);float fr=.03+.97*pow(1.-cz,5.);vec3 r=reflect(v,n);r.y=abs(r.y);vec3 rf=skyBase(r);float sp=pow(max(dot(r,uSunDir),0.),320.)*7.+pow(max(dot(r,uSunDir),0.),36.)*.3;rf+=uSunCol*sp;
       vec2 bu=(vW.xz+1024.)/2048.;vec4 b1=texture2D(uB1,bu),b2=texture2D(uB2,bu);vec3 sh=vec3(.10,.62,.58),de=vec3(.015,.13,.2);sh=mix(sh,vec3(.22,.36,.16),b2.x);de=mix(de,vec3(.05,.1,.05),b2.x);sh=mix(sh,vec3(.35,.7,.85),b1.z);
       float k=1.-exp(-dp*.42);float day=clamp(dot(uTop,vec3(1.2)),.06,1.);vec3 c=mix(sh,de,k)*day;float ca=pow(1.-abs(vn2(vW.xz*1.1+uTime*.6)-vn2(vW.xz*1.3-uTime*.5))*1.7,6.);c+=vec3(.3,.5,.4)*max(ca,0.)*(1.-k)*day*.55;c=mix(c,rf,fr*.9);
       float fo=smoothstep(.55,.0,dp+sin(uTime*1.2+vW.x*.5+vW.z*.4)*.12)*smoothstep(.35,.62,vn2(vW.xz*2.4+uTime*.35)+smoothstep(.2,.0,dp)*.5);c=mix(c,vec3(.95)*day+uFogSun*.05,fo*.85);
       float al=clamp(mix(.35,.97,k)+fr*.6+fo,0.,1.)*smoothstep(0.,.12,dp);float d=max(0.,ds-uFogRange.x);float f=1.-exp(-pow(d/uFogRange.y,1.35));float s=pow(max(dot(v,uSunDir),0.),6.);c=mix(c,mix(uFogCol,uFogSun,s*.75),clamp(f*1.05,0.,1.));gl_FragColor=vec4(c,max(al,f));}` });
    this.water = new THREE.Mesh(g, m); this.water.frustumCulled = false; this.water.renderOrder = 1;
  }
  biomeMix(W, x, z, dt) { for (let b = 0; b < 7; b++) { const w = W.weight(b, x, z); this.mix[b] += (w - this.mix[b]) * Math.min(1, dt * .8); } }
  update(dt, eng, dc, day = 1440) {
    if (!this.freeze) this.time = (this.time + dt / day) % 1; const t = this.time; let i = 0; while (i < K.length - 2 && K[i + 1][0] <= t) i++; const a = K[i], b = K[i + 1], k = (t - a[0]) / (b[0] - a[0]), S = SKYU, mixC = (o, j) => o.copy(a[j]).lerp(b[j], k);
    mixC(S.uTop.value, 1); mixC(S.uHor.value, 2); mixC(U.uFogSun.value, 3); mixC(U.uSunCol.value, 4); let sp = lerp(a[5], b[5], k), am = lerp(a[8], b[8], k); mixC(eng.hemi.color, 6); mixC(eng.hemi.groundColor, 7); U.uFogCol.value.copy(S.uHor.value).lerp(S.uTop.value, .22);
    const night = 1 - Math.min(1, Math.max(0, Math.min((t - .21) / .06, (.79 - t) / .05))); this.night = night; U.uNight.value = night; S.uStars.value = night; const an = (t - .25) * Math.PI * 2, el = Math.sin(an), day_ = el > -.02, ang = day_ ? an : an + Math.PI; U.uSunDir.value.set(Math.cos(ang) * .8, Math.max(.16, Math.sin(ang)), .42 + .1 * Math.cos(ang)).normalize();
    let fog = 1, near = 1, dim = 1; for (let q = 1; q < 7; q++) { const w = this.mix[q], B = BT[q]; if (!B || w < .01) continue; const l = this._a.copy(B[0]).multiplyScalar(lerp(1, .22, night)); U.uFogCol.value.lerp(l, w * B[1] * 1.15); S.uHor.value.lerp(l, w * B[1]); S.uTop.value.lerp(l, w * B[1] * .42); fog *= lerp(1, B[2], w); if (q === 3 || q === 6) dim *= lerp(1, .74, w); }
    const R = this.rain; if (R > .01) { const l = this._a.set('#6d7f86').multiplyScalar(lerp(1, .2, night)); U.uFogCol.value.lerp(l, R * .7); S.uHor.value.lerp(l, R * .7); S.uTop.value.lerp(l, R * .75); fog *= lerp(1, .42, R); sp *= lerp(1, .35, R); }
    if (this.preset) { const P = this.preset; const w = P.k ?? 1; S.uTop.value.lerp(P.top, w); S.uHor.value.lerp(P.hor, w); U.uFogCol.value.lerp(P.fog, w); if (P.sun) U.uSunCol.value.lerp(P.sun, w); if (P.sunK) sp = lerp(sp, P.sunK, w); if (P.amb) am = lerp(am, P.amb, w); if (P.ground) eng.hemi.groundColor.lerp(P.ground, w); if (P.sky) eng.hemi.color.lerp(P.sky, w); fog = lerp(fog, P.fogM || fog, w); }
    S.uCloud.value += ((R > .2 ? .82 : this.cloudT) - S.uCloud.value) * Math.min(1, dt * .3); S.uCl.value = eng.q.clouds; S.uAur.value = night * Math.min(1, this.mix[2] * 1.4 + this.mix[5] * .8 + .12); U.uWet.value += ((R > .3 ? 1 : 0) - U.uWet.value) * Math.min(1, dt * .12);
    const fl = dc.p.flat; U.uFogRange.value.set(lerp(26, 60, fl) * this.fogM, 430 * fog * this.fogM * lerp(1, .8, fl), this.preset ? -999 : 2, 24); eng.sun.color.copy(U.uSunCol.value); eng.sun.intensity = sp * dim; eng.hemi.intensity = am * (1 - R * .25) * 1.75; eng.rayK = (1 - night) * (1 - R) * .5;
    const c = dc.cam, vf = lerp(Math.tan(c.fov * Math.PI / 360), Math.tan(28 * Math.PI / 180), Math.min(1, Math.max(0, (24 - c.fov) / 12))); S.uVF.value = vf; S.uAsp.value = c.aspect; S.uCR.value.setFromMatrix4(c.matrixWorld); const f = dc.focus; S.uRiftDir.value.set(-f.x, 620 + Math.hypot(f.x, f.z) * .32, -f.z).normalize(); if (this.rift) S.uRiftDir.value.copy(this.rift);
    if (this.water) { this.wmat.uniforms.uO.value.set(Math.round(f.x / 4) * 4, Math.round(f.z / 4) * 4); }
  }
}
export function makeEnv(r) { // yansımalar için küçük gökyüzü küresi
  const s = new THREE.Scene(), m = new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 d;${GLSL_NOISE}void main(){vec3 n=normalize(d);float h=n.y;vec3 c=mix(vec3(.62,.78,.8),vec3(.16,.42,.66),clamp(h*1.4,0.,1.));c=mix(c,vec3(.16,.15,.1),smoothstep(.02,-.2,h));float s=max(dot(n,normalize(vec3(.5,.62,.4))),0.);c+=vec3(1.,.86,.6)*(pow(s,24.)*3.+pow(s,3.)*.35);c+=vec3(.5)*smoothstep(.55,.7,vn2(n.xz/(abs(h)+.3)*2.))*step(0.,h);gl_FragColor=vec4(c,1.);}` });
  s.add(new THREE.Mesh(new THREE.SphereGeometry(10, 24, 16), m)); const p = new THREE.PMREMGenerator(r), t = p.fromScene(s, .02).texture; p.dispose(); return t;
}
