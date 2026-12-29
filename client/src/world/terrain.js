// Arazi: CDLOD dörtlü ağacı + biyom katman karışımı; 2D görünümde toprak kesiti şeridi.
import * as THREE from 'three';
import { patch, U } from '../core/shared.js';
import { A } from '../core/assets.js';
import { SIZE, HALF } from './worldmap.js';

export const GLSL_HEIGHT = `
uniform highp sampler2D uHgt;
float hTex(ivec2 p){return texelFetch(uHgt,clamp(p,ivec2(0),ivec2(${SIZE - 1})),0).r;}
float hAt(vec2 xz){vec2 u=clamp(xz+${HALF}.,vec2(0.),vec2(${SIZE - 1}.));vec2 i=floor(u),f=u-i;ivec2 p=ivec2(i);
 return mix(mix(hTex(p),hTex(p+ivec2(1,0)),f.x),mix(hTex(p+ivec2(0,1)),hTex(p+ivec2(1,1)),f.x),f.y);}
`;
export const GLSL_BIOME = `uniform sampler2D uB1,uB2,uAux;vec2 bUv(vec2 xz){return (xz+${HALF}.)/${SIZE}.;}`;
//                 filiz      kanyon     buzul     kor        batak      prizma     hiçlik    (düz, ikincil, dik)
const L = [[0, 1, 3], [4, 7, 3], [9, 6, 3], [8, 7, 8], [10, 5, 3], [5, 15, 15], [8, 10, 3]];
const T = [['#ffffff', '#c9cf9a', '#c8c8b4'], ['#ffd2a0', '#ffb98a', '#ff9a5c'], ['#f2f8ff', '#d8eeff', '#a9bccd'], ['#c9b3aa', '#6b4a40', '#a08c86'], ['#cfd8b0', '#8fae7c', '#8f9a86'], ['#9fe8c4', '#d8fff0', '#bff5e4'], ['#a6b4cc', '#8294a8', '#8794b0']];
const arr = `const int BL[21]=int[21](${L.flat().join(',')});const vec3 BT[21]=vec3[21](${T.flat().map(c => { const k = new THREE.Color(c); return `vec3(${k.r.toFixed(3)},${k.g.toFixed(3)},${k.b.toFixed(3)})`; }).join(',')});`;

export function worldTextures(W) {
  if (W.tex) return W.tex;
  const f = new THREE.DataTexture(W.h, SIZE, SIZE, THREE.RedFormat, THREE.FloatType); f.minFilter = f.magFilter = THREE.NearestFilter; f.needsUpdate = true;
  const n = new Uint8Array(SIZE * SIZE * 2), H = W.h;
  for (let z = 0; z < SIZE; z++) { const a = Math.max(0, z - 1) * SIZE, b = Math.min(SIZE - 1, z + 1) * SIZE, r = z * SIZE; for (let x = 0; x < SIZE; x++) { const nx = H[r + (x ? x - 1 : 0)] - H[r + (x < SIZE - 1 ? x + 1 : x)], nz = H[a + x] - H[b + x], l = 127 / Math.sqrt(nx * nx + nz * nz + 4), i = (r + x) * 2; n[i] = 128 + nx * l; n[i + 1] = 128 + nz * l; } }
  const nt = new THREE.DataTexture(n, SIZE, SIZE, THREE.RGFormat); nt.minFilter = THREE.LinearMipmapLinearFilter; nt.magFilter = THREE.LinearFilter; nt.generateMipmaps = true; nt.unpackAlignment = 1; nt.needsUpdate = true;
  const b = d => { const t = new THREE.DataTexture(d, W.bn, W.bn); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
  return W.tex = { uHgt: { value: f }, uNrm: { value: nt }, uB1: { value: b(W.b1) }, uB2: { value: b(W.b2) }, uAux: { value: b(W.aux) } };
}

// Zemin rengi: hem arazi hem kesit hem 3D harita kullanır.
export const GROUND_FN = `
uniform highp sampler2DArray uDetail,uDetailN;uniform float uDetailOn,uTq;uniform vec3 uSunDir2;${arr}
vec4 gC,gN;vec2 gdx,gdy;
void gS(int l,vec2 uv,float s,out vec4 c,out vec4 n){c=textureGrad(uDetail,vec3(uv*s,float(l)),gdx*s,gdy*s);n=uTq>.5?textureGrad(uDetailN,vec3(uv*s,float(l)),gdx*s,gdy*s):vec4(.5,.5,dot(c.rgb,vec3(.4)),1.);}
void hb(inout vec4 c,inout vec4 n,vec4 c2,vec4 n2,float m){float k=clamp((m-.5)*1.+ (n2.b-n.b)*.55+ (m*2.-1.)*.75+.5,0.,1.);k=m<=0.?0.:m>=1.?1.:smoothstep(.2,.8,k);c=mix(c,c2,k);n=mix(n,n2,k);}
void ground(vec3 wp,vec3 N,float far,out vec3 alb,out vec3 nT,out float rou){
 vec4 b1=texture2D(uB1,bUv(wp.xz)),b2=texture2D(uB2,bUv(wp.xz)),ax=texture2D(uAux,bUv(wp.xz));
 float w[7];w[0]=b1.x;w[1]=b1.y;w[2]=b1.z;w[3]=b1.w;w[4]=b2.x;w[5]=b2.y;w[6]=b2.z;
 float ns=vn2(wp.xz*.09)*.65+vn2(wp.xz*.55)*.35;int a=0,b=0;float wa=-1.,wb=-1.;
 for(int i=0;i<7;i++){float v=w[i];if(v>.004)v+=(fract(ns*3.7+float(i)*.37)-.5)*.34*(1.-abs(v*2.-1.));if(v>wa){wb=wa;b=a;wa=v;a=i;}else if(v>wb){wb=v;b=i;}}
 float mb=smoothstep(.36,.5,wb/max(wa+wb,.001));gdx=dFdx(wp.xz);gdy=dFdy(wp.xz);
 float slope=1.-N.y;float big=vn2(wp.xz*.018+7.)*.6+vn2(wp.xz*.061)*.4;float S=.26;
 vec4 rc=vec4(0.),rn=vec4(.5,.5,.5,1.);float steepA=0.;
 for(int k=0;k<2;k++){
  int bi=k==0?a:b;if(k==1&&mb<.01)break;int o=bi*3;
  float alt=smoothstep(.5,.6,vn2(wp.xz*.038+float(bi)*17.)*.62+vn2(wp.xz*.19)*.38+(ax.a-.5)*.7);
  if(bi==0)alt*=.75;if(bi==1)alt*=smoothstep(.45,.6,big);if(bi==2)alt=smoothstep(.62,.7,big)*(1.-smoothstep(.02,.07,slope));if(bi==2)alt=max(alt,b2.a);
  float st=smoothstep(.17,.3,slope+(ns-.5)*.12);if(bi==1)st=smoothstep(.1,.2,slope);if(bi==2)st=smoothstep(.24,.42,slope+(ns-.5)*.14);
  vec4 c,n,c2,n2;
  if(st<.99){gS(BL[o],wp.xz,S,c,n);c.rgb*=BT[o];if(alt>.01){gS(BL[o+1],wp.xz,S*.9,c2,n2);c2.rgb*=BT[o+1];hb(c,n,c2,n2,alt);}}else{c=vec4(0.);n=vec4(.5,.5,0.,1.);}
  if(st>.01){vec2 wu=abs(N.x)>abs(N.z)?wp.zy:wp.xy;vec2 sx=gdx,sy=gdy;gdx=dFdx(wu);gdy=dFdy(wu);vec2 ql=vec2(1.);
   if(max(length(gdx),length(gdy))>6.*max(length(sx),length(sy))+.4){gdx=sx;gdy=sy;}
   gS(BL[o+2],wu,.17,c2,n2);gdx=sx;gdy=sy;c2.rgb*=BT[o+2];
   if(bi==1){float bd=vn2(vec2(wp.y*.55+ns*.8,3.));c2.rgb*=mix(vec3(.72,.5,.42),vec3(1.32,1.1,.92),bd);}
   n2.rg=mix(vec2(.5),n2.rg,.9);hb(c,n,c2,n2,st);steepA=st;}
  if(k==0){rc=c;rn=n;}else hb(rc,rn,c,n,mb);
 }
 // Kıyı kumu, yol, ıslaklık
 float sh=smoothstep(2.6,1.1,wp.y+ns*1.4)*(1.-steepA*.7)*(1.-w[2])*(1.-w[3]*.6)*(1.-w[4]*.75);if(sh>.01){vec4 c,n;gS(4,wp.xz,S,c,n);c.rgb*=vec3(.96,.93,.88);hb(rc,rn,c,n,sh);}
 float rd=smoothstep(.25,.75,ax.r+(ns-.5)*.5);if(rd>.01&&wp.y>.5){vec4 c,n;gS(2,wp.xz,S*1.2,c,n);c.rgb*=mix(vec3(1.15),vec3(.75,.8,.9),w[6]+w[3])*mix(1.,1.5,w[2]);hb(rc,rn,c,n,rd*.96);}
 float mac=.74+.52*vn2(wp.xz*.011+31.)*.6+.31*vn2(wp.xz*.045+5.)*.55;alb=rc.rgb*mac*mix(.72,1.1,clamp(ax.a+.12,0.,1.));
 float under=smoothstep(.35,-2.5,wp.y);alb*=mix(vec3(1.),vec3(.45,.62,.66),under);
 rou=clamp(.96-rn.b*.25,0.,1.);if(uTq>.5){rou=mix(rou,.32,w[2]*b2.a);}rou=mix(rou,.35,smoothstep(1.,.1,wp.y+ns*.6));
 nT=vec3(rn.r-.5,0.,rn.g-.5);
}`;

const G = 32;
function gridGeo(n) {
  const p = [], ix = []; for (let z = 0; z <= n; z++) for (let x = 0; x <= n; x++) p.push(x / n, 0, z / n);
  for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) { const a = z * (n + 1) + x; (x + z) & 1 ? ix.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2) : ix.push(a, a + n + 1, a + n + 2, a, a + n + 2, a + 1); }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(p.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(ix); return g;
}

export class Terrain {
  constructor(W, q) {
    this.W = W; this.q = q; const tx = this.tx = worldTextures(W); this.group = new THREE.Group();
    this.nodes = new Float32Array(512 * 4); this.attr = new THREE.InstancedBufferAttribute(this.nodes, 4); this.attr.setUsage(THREE.DynamicDrawUsage);
    this.morph = { value: [] }; this.setRange(q.terrainRange || 1); this.uTq = { value: q.normals === false ? 0 : 1 };
    const g = gridGeo(G); g.setAttribute('aNode', this.attr); g.instanceCount = 0; this.geo = g;
    const uni = this.uni = { ...tx, uMorph: this.morph, uTq: this.uTq, uGlowK: { value: 1 }, uScar: { value: new THREE.Vector4(0, 0, 0, 0) } };
    const vp = `attribute vec4 aNode;uniform vec2 uMorph[8];uniform vec3 uFocus;${GLSL_HEIGHT}
      vec3 node(){vec2 xz=aNode.xy+position.xz*aNode.z;vec2 m=uMorph[int(aNode.w)];float k=clamp((distance(xz,uFocus.xz)-m.x)/(m.y-m.x),0.,1.);
      vec2 f=fract(position.xz*${G / 2}.)*2.;xz-=f*(aNode.z/${G}.)*k;return vec3(xz.x,hAt(xz),xz.y);}`;
    this.mat = patch(new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }), {
      key: 'terrain', uniforms: uni, vPars: vp.replace('uniform vec3 uFocus;', ''), vBegin: 'transformed=node();',
      fPars: `uniform sampler2D uNrm;uniform vec4 uScar;${GLSL_BIOME}${GROUND_FN}vec3 gAlb,gTn,gNw;float gRou;`,
      fStart: `vec2 nq=(texture2D(uNrm,(vWPos.xz+${HALF}.5)/${SIZE}.).rg*255.-128.)/127.;gNw=normalize(vec3(nq.x,sqrt(max(.02,1.-dot(nq,nq))),nq.y));ground(vWPos,gNw,0.,gAlb,gTn,gRou);
        vec3 gEm=vec3(0.);{float kw=texture2D(uB1,bUv(vWPos.xz)).w;if(kw>.35){float v=abs(vn2(vWPos.xz*.12)-.5)+abs(vn2(vWPos.xz*.37+9.)-.5)*.5;float lv=smoothstep(.055,.0,v)*smoothstep(.35,.75,kw)*(1.-smoothstep(.12,.3,1.-gNw.y));gEm+=vec3(2.2,.42,.05)*lv*(.75+.35*sin(uTime*1.3+vWPos.x*.2));gAlb*=1.-lv*.8;}
        float hw=texture2D(uB2,bUv(vWPos.xz)).z;if(hw>.4){float v=abs(vn2(vWPos.xz*.07+uTime*.01)-.5);float lv=smoothstep(.02,.0,v)*smoothstep(.4,.8,hw);gEm+=vec3(.12,.9,.75)*lv*(.6+.4*sin(uTime+vWPos.z*.1));}
        if(uScar.w>0.){float d=distance(vWPos.xz,uScar.xy);float r=smoothstep(uScar.z,uScar.z*.86,d);float ed=smoothstep(3.,0.,abs(d-uScar.z*.95));gAlb*=mix(1.,.35,r*uScar.w);gEm+=vec3(1.6,.25,.12)*ed*uScar.w;}}`,
      fColor: 'diffuseColor.rgb=gAlb;', fRough: 'roughnessFactor=clamp(gRou-uWet*.45,.08,1.);',
      fNormal: 'normal=normalize((viewMatrix*vec4(normalize(gNw+vec3(gTn.x,0.,gTn.z)*1.15*uTq),0.)).xyz);', fEmis: 'totalEmissiveRadiance+=gEm;',
      fAO: 'float gao=mix(.55,1.,clamp(texture2D(uAux,bUv(vWPos.xz)).a+.35,0.,1.));reflectedLight.indirectDiffuse*=gao;reflectedLight.indirectSpecular*=gao;'
    });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.receiveShadow = true; this.mesh.castShadow = q.terrainShadow !== false;
    const dm = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); dm.onBeforeCompile = s => { Object.assign(s.uniforms, uni, { uFocus: U.uFocus }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + vp).replace('#include <begin_vertex>', 'vec3 transformed=node();'); }; this.mesh.customDepthMaterial = dm;
    this.group.add(this.mesh); this.makeRibbon(tx); this.fr = new THREE.Frustum(); this.box = new THREE.Box3(); this.m4 = new THREE.Matrix4();
    this.bounds = this.makeBounds();
  }
  setRange(k) { const m = []; let r = 46 * k; for (let l = 0; l < 8; l++) { m.push(new THREE.Vector2(r * .68, r * .98)); r *= 2.1; } this.morph.value = m; }
  makeBounds() { // her düzey için en düşük/en yüksek değerler: düğüm kutuları sıkı olsun
    const H = this.W.h, out = []; let n = SIZE / 32, lo = new Float32Array(n * n).fill(1e9), hi = new Float32Array(n * n).fill(-1e9);
    for (let z = 0; z < SIZE; z++) for (let x = 0; x < SIZE; x++) { const i = (z >> 5) * n + (x >> 5), h = H[z * SIZE + x]; if (h < lo[i]) lo[i] = h; if (h > hi[i]) hi[i] = h; }
    out.push([n, lo, hi]); while (n > 1) { const m = n / 2, a = new Float32Array(m * m).fill(1e9), b = new Float32Array(m * m).fill(-1e9); for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) { const i = (z >> 1) * m + (x >> 1), j = z * n + x; a[i] = Math.min(a[i], lo[j]); b[i] = Math.max(b[i], hi[j]); } n = m; lo = a; hi = b; out.push([n, lo, hi]); } return out;
  }
  update(cam, focus, shadowR = 60) {
    this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.fr.setFromProjectionMatrix(this.m4); let c = 0; const N = this.nodes, F = focus, M = this.morph.value;
    const visit = (l, ix, iz) => {
      const s = 32 << l, x = ix * s - HALF, z = iz * s - HALF, [n, lo, hi] = this.bounds[l], i = iz * n + ix, b = this.box; b.min.set(x, lo[i] - 1, z); b.max.set(x + s, hi[i] + 1, z + s);
      const dx = Math.max(x - F.x, 0, F.x - x - s), dz = Math.max(z - F.z, 0, F.z - z - s), d = Math.hypot(dx, dz); if (!this.fr.intersectsBox(b) && d > shadowR) return; if (hi[i] < -26) return;
      if (l > 0 && d < M[l - 1].y) { for (let k = 0; k < 4; k++) visit(l - 1, ix * 2 + (k & 1), iz * 2 + (k >> 1)); return; }
      if (c < 512) { N[c * 4] = x; N[c * 4 + 1] = z; N[c * 4 + 2] = s; N[c * 4 + 3] = l; c++; }
    };
    visit(6, 0, 0); this.geo.instanceCount = c; this.attr.clearUpdateRanges(); this.attr.addUpdateRange(0, c * 4); this.attr.needsUpdate = true; this.count = c;
  }
  makeRibbon(tx) {
    const g = new THREE.PlaneGeometry(1, 1, 220, 14), u = this.rib = { ...tx, uR: { value: new THREE.Vector3(1, 0, 0) }, uO: { value: new THREE.Vector3() }, uSpan: { value: 40 }, uOp: { value: 0 }, uTq: { value: 0 } };
    const vh = `uniform vec3 uR,uO;uniform float uSpan;varying float vD;${GLSL_HEIGHT}`;
    const m = patch(new THREE.MeshStandardMaterial({ roughness: 1, transparent: true }), { key: 'ribbon', uniforms: u, vPars: vh,
      vBegin: 'vec3 rp=uO+uR*position.x*2.*uSpan;float rh=hAt(rp.xz);float dv=.5-position.y;vD=dv*dv*46.;transformed=vec3(rp.x,rh+.02-vD,rp.z);',
      fPars: `varying float vD;uniform float uOp;uniform vec3 uR;${GLSL_BIOME}${GROUND_FN}`,
      fStart: `vec2 q=vec2(dot(vWPos,uR),vWPos.y);gdx=dFdx(q);gdy=dFdy(q);vec4 b1=texture2D(uB1,bUv(vWPos.xz)),b2=texture2D(uB2,bUv(vWPos.xz));float bw[7];bw[0]=b1.x;bw[1]=b1.y;bw[2]=b1.z;bw[3]=b1.w;bw[4]=b2.x;bw[5]=b2.y;bw[6]=b2.z;int bi=0;float bm=0.;for(int i=0;i<7;i++)if(bw[i]>bm){bm=bw[i];bi=i;}
        vec4 c,n;float e=vn2(q*1.3)*.5+vn2(q*vec2(.35,.7))*.9;gS(BL[bi*3],q,.4,c,n);vec3 top=c.rgb*BT[bi*3]*1.05;gS(2,q,.33,c,n);vec3 dirt=c.rgb*mix(vec3(1.),BT[bi*3+1],.55);gS(BL[bi*3+2],q,.2,c,n);vec3 rock=c.rgb*BT[bi*3+2]*.9;
        vec3 col=mix(top,dirt,smoothstep(.12,.26,vD-e*.28));col=mix(col,rock,smoothstep(1.7,2.1,vD-e*1.4));col=mix(col,rock*vec3(.55,.6,.68),smoothstep(7.,9.,vD-e*3.));
        float line=smoothstep(.12,.0,abs(vD-e*.28-.2))*.35+smoothstep(.1,.0,abs(vD-e*1.4-1.9))*.3;col*=1.-line;
        vec2 gi=floor(q*.7),gf=fract(q*.7)-.5;float gh=h12(gi+3.);vec3 gemc=mix(vec3(.1,1.,.75),vec3(1.,.5,.12),step(.5,fract(gh*7.)));float gem=gh>.86?smoothstep(.2,.12,abs(gf.x)*1.3+abs(gf.y)):0.;gem*=smoothstep(2.4,3.2,vD);`,
      fColor: 'diffuseColor=vec4(col*(1.-smoothstep(5.,30.,vD)*.75),uOp);', fEmis: 'totalEmissiveRadiance+=gemc*gem*(1.1+.5*sin(uTime*2.+gh*40.));', fNormal: 'normal=normalize(vec3(0.,.25,1.)+vec3(n.r-.5,n.g-.5,0.)*.8);' });
    this.ribbon = new THREE.Mesh(g, m); this.ribbon.frustumCulled = false; this.ribbon.visible = false; this.ribbon.renderOrder = 2; this.group.add(this.ribbon);
    const wm = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }); patch(wm, { key: 'wribbon', uniforms: u, vPars: vh, vBegin: 'vec3 rp=uO+uR*position.x*2.*uSpan;float rh=min(hAt(rp.xz),0.);float sy=sin(rp.x*.7+uTime*1.3)*.06+sin(rp.z*.9+uTime)*.06;float k=position.y+.5;vD=1.-k;transformed=vec3(rp.x,mix(rh,sy,k),rp.z);',
      fPars: 'varying float vD;uniform float uOp;', fColor: 'float foam=smoothstep(.05,.0,vD);diffuseColor=vec4(mix(vec3(.05,.42,.48),vec3(.0,.1,.2),vD)+foam*.6,uOp*(.62+foam*.3));' });
    this.wrib = new THREE.Mesh(g, wm); this.wrib.frustumCulled = false; this.wrib.visible = false; this.wrib.renderOrder = 3; this.group.add(this.wrib);
  }
  setRibbon(op, focus, right, toCam, off) { const v = op > .01; this.ribbon.visible = this.wrib.visible = v; if (!v) return; const u = this.rib; u.uOp.value = op; u.uR.value.copy(right); u.uO.value.copy(focus).addScaledVector(toCam, off); }
}
