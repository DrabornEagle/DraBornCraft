// Çizim motoru: HDR hedef, bloom, SSAO, ışık huzmesi, boyut kırılması ve son renk geçişi.
import * as THREE from 'three';
import { U, GLSL_NOISE } from './shared.js';
export const TIERS = {
  dusuk: { dpr: 1, shadow: 1024, msaa: 0, bloom: 4, ssao: false, rays: false, normals: false, grass: 5200, propR: 190, midR: 60, nearR: 16, terrainRange: .7, terrainShadow: false, clouds: 0 },
  orta: { dpr: 1.25, shadow: 1536, msaa: 0, bloom: 5, ssao: false, rays: true, normals: true, grass: 15000, propR: 300, midR: 90, nearR: 24, terrainRange: .85, clouds: 1 },
  yuksek: { dpr: 1.6, shadow: 2048, msaa: 4, bloom: 5, ssao: true, rays: true, normals: true, grass: 34000, propR: 430, midR: 125, nearR: 34, terrainRange: 1.1, clouds: 1 },
  ultra: { dpr: 2, shadow: 4096, msaa: 4, bloom: 6, ssao: true, rays: true, normals: true, grass: 72000, propR: 620, midR: 170, nearR: 52, terrainRange: 1.5, clouds: 1 }
};
const VS = 'varying vec2 vUv;void main(){vUv=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';
export class Engine {
  constructor(canvas, tier = 'orta') {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false, preserveDrawingBuffer: false }); r.toneMapping = THREE.NoToneMapping; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false;
    this.r.debug.checkShaderErrors = !!import.meta.env?.DEV;
    this.canvas = canvas; this.scene = new THREE.Scene(); this.tier = tier; this.q = { ...TIERS[tier] }; this.scale = 1;
    this.sun = new THREE.DirectionalLight('#fff', 3); this.sun.castShadow = true; this.sun.shadow.bias = -.0004; this.sun.shadow.normalBias = .045; this.scene.add(this.sun, this.sun.target); this.hemi = new THREE.HemisphereLight('#bfe4ee', '#6b6a4a', 1.2); this.scene.add(this.hemi);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); this.tri = new THREE.Mesh(g); this.tri.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(this.tri); this.qc = new THREE.Camera();
    this.fxu = { uShift: { value: 0 }, uShiftDir: { value: 1 }, uInk: { value: 0 }, uTilt: { value: 0 }, uVig: { value: .32 }, uSat: { value: 1.1 }, uHurt: { value: 0 }, uExp: { value: 1 }, uTintC: { value: new THREE.Color(1, 1, 1) }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) }, uRay: { value: 0 }, uLow: { value: 0 } };
    this.build(); this.applyTier(tier); canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.onLost?.(); });
  }
  M(fs, u) { return new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false }); }
  build() {
    const u = this.fxu, px = { value: new THREE.Vector2() }, t = { value: null };
    this.mDown = this.M(`uniform sampler2D t;uniform vec2 px;uniform float th;varying vec2 vUv;vec3 s(vec2 o){return min(texture2D(t,vUv+o*px).rgb,vec3(24.));}void main(){vec3 c=s(vec2(0.))*.25+(s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)))*.125+(s(vec2(-2,0))+s(vec2(2,0))+s(vec2(0,-2))+s(vec2(0,2)))*.0625;if(th>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(th*.75,th*1.6,l);}gl_FragColor=vec4(c,1.);}`, { t: { value: null }, px, th: { value: 0 } });
    this.mUp = this.M(`uniform sampler2D t,b;uniform vec2 px;uniform float k;varying vec2 vUv;void main(){vec3 c=vec3(0.);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){float w=(x==0?2.:1.)*(y==0?2.:1.)/16.;c+=texture2D(t,vUv+vec2(x,y)*px).rgb*w;}gl_FragColor=vec4(texture2D(b,vUv).rgb+c*k,1.);}`, { t: { value: null }, b: { value: null }, px, k: { value: 1 } });
    this.mAO = this.M(`uniform highp sampler2D d;uniform mat4 ip;uniform vec2 px;uniform float R,H;varying vec2 vUv;${GLSL_NOISE}vec3 P(vec2 u){vec4 p=ip*vec4(vec3(u,texture2D(d,u).r)*2.-1.,1.);return p.xyz/p.w;}
      void main(){float z=texture2D(d,vUv).r;if(z>=1.){gl_FragColor=vec4(1.);return;}vec3 p=P(vUv);vec3 a=P(vUv+vec2(px.x,0.))-p,a2=p-P(vUv-vec2(px.x,0.)),b=P(vUv+vec2(0.,px.y))-p,b2=p-P(vUv-vec2(0.,px.y));a=abs(a.z)<abs(a2.z)?a:a2;b=abs(b.z)<abs(b2.z)?b:b2;vec3 n=normalize(cross(a,b));float r0=R*H;float an=h12(gl_FragCoord.xy)*6.28;float o=0.;
      for(int i=0;i<9;i++){float f=(float(i)+.6)/9.;float g=an+float(i)*2.4;vec2 q=vUv+vec2(cos(g),sin(g)*1.6)*r0*f;vec3 v=P(q)-p;float l=length(v);o+=max(0.,dot(n,v)/(l+.001)-.08)*smoothstep(R*1.6,R*.2,l);}
      gl_FragColor=vec4(vec3(clamp(1.-o/9.*2.3,0.,1.)),1.);}`, { d: { value: null }, ip: { value: new THREE.Matrix4() }, px: { value: new THREE.Vector2() }, R: { value: .9 }, H: { value: .1 } });
    this.mRay = this.M(`uniform sampler2D t;uniform vec2 sp;varying vec2 vUv;${GLSL_NOISE}void main(){vec2 d=(sp-vUv)/26.;vec2 u=vUv+d*h12(gl_FragCoord.xy);vec3 c=vec3(0.);float w=1.;for(int i=0;i<24;i++){u+=d;c+=texture2D(t,u).rgb*w;w*=.95;}gl_FragColor=vec4(c/14.,1.);}`, { t: { value: null }, sp: { value: new THREE.Vector2() } });
    this.mOut = this.M(`uniform sampler2D t,b,ao,ray;uniform highp sampler2D d;uniform vec2 px;uniform vec3 uTintC;uniform vec4 uFlash;uniform float uShift,uShiftDir,uInk,uTilt,uVig,uSat,uHurt,uExp,uRay,uLow,uAo,uTime,uNear,uFar,uBl;varying vec2 vUv;${GLSL_NOISE}
      float L(vec2 u){float z=texture2D(d,u).r*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
      vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
      vec2 cell(vec2 p,out float e){vec2 i=floor(p),f=fract(p),mg=vec2(0.);float m=9.,m2=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y);vec2 o=vec2(h12(i+g),h12(i+g+71.));float q=dot(g+o-f,g+o-f);if(q<m){m2=m;m=q;mg=i+g;}else if(q<m2)m2=q;}e=sqrt(m2)-sqrt(m);return mg;}
      void main(){vec2 u=vUv;vec3 add=vec3(0.);float ca=.0;
       if(uShift>.001){float ar=px.y/px.x;vec2 q=(u-.5)*vec2(ar,1.);float e;vec2 id=cell(q*5.5+3.,e);float h=h12(id+9.);float s=sin(uShift*3.14159);float wv=smoothstep(0.,.35,uShift*1.5-length(q)*.55);float k=s*wv;
        vec2 o=(vec2(h12(id),h12(id+5.))-.5)*.16*k;float a=(h-.5)*.7*k;vec2 c2=u-.5+o;c2*=vec2(ar,1.);c2=mat2(cos(a),-sin(a),sin(a),cos(a))*c2;c2/=vec2(ar,1.);u=c2*(1.-.12*k*h)+.5;ca=.0055*k;float ed=smoothstep(.055,.0,e)*k;add=mix(vec3(.25,1.,.82),vec3(1.,.6,.2),h)*ed*2.2+vec3(.5,1.,.9)*pow(h,8.)*k*.35;}
       ca+=uHurt*.004;vec3 c;if(ca>.0002){c=vec3(texture2D(t,u+vec2(ca,0.)).r,texture2D(t,u).g,texture2D(t,u-vec2(ca,0.)).b);}else c=texture2D(t,u).rgb;
       if(uAo>.5){float a=0.;vec2 q=px*1.5;a=(texture2D(ao,u+q*vec2(1,1)).r+texture2D(ao,u+q*vec2(-1,1)).r+texture2D(ao,u+q*vec2(1,-1)).r+texture2D(ao,u-q).r+texture2D(ao,u).r)/5.;c*=mix(vec3(1.),vec3(a)*vec3(1.,.98,1.04)+vec3(.06,.04,.05)*(1.-a),.85);}
       vec3 bl=texture2D(b,u).rgb;if(uTilt>.01){float k=smoothstep(.26,.6,abs(vUv.y-.46))*uTilt*.8;c=mix(c,(texture2D(t,u+px*vec2(2.2,1.)*k*2.).rgb+texture2D(t,u-px*vec2(1.,2.2)*k*2.).rgb+texture2D(t,u+px*vec2(-2.,1.7)*k*2.).rgb+texture2D(t,u+px*vec2(1.5,-2.)*k*2.).rgb)*.25,k);}
       if(uInk>.01){float z=L(u);float w=1.25;float g=abs(L(u+vec2(px.x*w,0.))+L(u-vec2(px.x*w,0.))-2.*z)+abs(L(u+vec2(0.,px.y*w))+L(u-vec2(0.,px.y*w))-2.*z);float ink=smoothstep(.4,1.5,g)*smoothstep(260.,60.,z-uNear);c*=1.-ink*uInk*.78;float l=dot(c,vec3(.3,.6,.1));float st=floor(pow(l,.6)*7.+.5)/7.;c*=mix(1.,pow(max(st,.02),1.667)/max(l,.004),uInk*.3);}
       c+=bl*uBl;if(uRay>.01)c+=texture2D(ray,u).rgb*uRay;c+=add;c*=uExp*uTintC;c=aces(c*.92);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,uSat);c=mix(c,c*c*(3.-2.*c),.16);
       float v=length((vUv-.5)*vec2(1.05,1.));c*=1.-uVig*smoothstep(.36,.85,v);c=mix(c,vec3(.75,.05,.02)*(.4+l),uHurt*smoothstep(.22,.75,v)*.85);c=mix(c,vec3(l)*vec3(.9,.5,.45),uLow*.5*smoothstep(.1,.7,v));c=mix(c,uFlash.rgb,uFlash.a);
       c=mix(c*12.92,1.055*pow(max(c,vec3(.0001)),vec3(1./2.4))-.055,step(.0031308,c));c+=(h12(gl_FragCoord.xy+fract(uTime)*61.)-.5)/255.*1.6;gl_FragColor=vec4(c,1.);}`,
      { t, b: { value: null }, ao: { value: null }, ray: { value: null }, d: { value: null }, px: { value: new THREE.Vector2() }, uAo: { value: 0 }, uTime: U.uTime, uNear: { value: .1 }, uFar: { value: 1000 }, uBl: { value: .055 }, ...u });
  }
  applyTier(name) { this.tier = name; this.q = { ...TIERS[name] }; const s = this.sun.shadow; s.mapSize.set(this.q.shadow, this.q.shadow); s.map?.dispose(); s.map = null; this.r.shadowMap.enabled = true; this.resize(true); this.onTier?.(this.q); }
  resize(force) {
    const w = this.canvas.clientWidth || innerWidth, h = this.canvas.clientHeight || innerHeight, d = Math.min(devicePixelRatio || 1, this.q.dpr) * this.scale; if (!force && w === this.w && h === this.h && d === this.d) return; this.w = w; this.h = h; this.d = d; this.r.setPixelRatio(d); this.r.setSize(w, h, false);
    const W = Math.max(2, Math.floor(w * d)), H = Math.max(2, Math.floor(h * d)); this.rt?.dispose(); this.chain?.forEach(c => { c[0].dispose(); c[1].dispose(); }); this.aoT?.dispose(); this.rayT?.dispose();
    const o = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }; const dt = new THREE.DepthTexture(W, H); dt.type = THREE.UnsignedIntType; this.rt = new THREE.WebGLRenderTarget(W, H, { ...o, depthBuffer: true, depthTexture: dt, samples: this.q.msaa });
    this.chain = []; let a = W, b = H; for (let i = 0; i < this.q.bloom; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.chain.push([new THREE.WebGLRenderTarget(a, b, o), new THREE.WebGLRenderTarget(a, b, o)]); }
    this.aoT = new THREE.WebGLRenderTarget(W >> 1, H >> 1, { depthBuffer: false }); this.rayT = new THREE.WebGLRenderTarget(W >> 2, H >> 2, o); this.W = W; this.H = H;
  }
  pass(m, target) { this.tri.material = m; this.r.setRenderTarget(target); this.r.render(this.qs, this.qc); }
  // Gölgelendiricileri ilk kareden önce sırayla hazırla: tek seferde derlenirse zayıf telefonda ekran saniyelerce donuyor
  async warm(scene, cam, onP) {
    const r = this.r, par = r.getContext().getExtension('KHR_parallel_shader_compile'), nefes = () => new Promise(k => setTimeout(k, 0)), T0 = performance.now(), seen = new Set(), list = [], all = [];
    scene.traverse(o => { if (o.material && !Array.isArray(o.material)) { const k = [o.material.uuid, o.isInstancedMesh, o.isSkinnedMesh, !!o.instanceColor, Object.keys(o.geometry.attributes)].join(); if (!seen.has(k)) { seen.add(k); list.push([o, scene, this.rt]); } } }); for (const m of [this.mDown, this.mUp, this.mAO, this.mRay, this.mOut]) if (m) list.push([new THREE.Mesh(this.tri.geometry, m), this.qs, m === this.mOut ? null : this.rt]);
    let t = performance.now(); const bitti = n => onP?.(n / list.length); for (const [i, [o, s, rt]] of list.entries()) { r.setRenderTarget(rt); r.compile(o, s === scene ? cam : this.qc, s); const p = r.properties.get(o.material).currentProgram; if (p) { all.push(p); if (!par) p.getUniforms(); } if (performance.now() - t > 24) { if (!par) bitti(i + 1); await nefes(); t = performance.now(); } }
    if (par) for (let n = 0; n < all.length && performance.now() - T0 < 45000;) { n = all.filter(p => p.isReady()).length; bitti(n); if (n < all.length) await new Promise(k => setTimeout(k, 30)); } r.setRenderTarget(null);
  }
  setShadow(focus, r) { const c = this.sun.shadow.camera, t = 2 * r / this.q.shadow; if (c.right !== r) { c.left = c.bottom = -r; c.right = c.top = r; c.near = 1; c.far = 420; c.updateProjectionMatrix(); } const d = U.uSunDir.value; this.sun.target.position.copy(focus); this.sun.position.copy(focus).addScaledVector(d, 210); this.sun.updateMatrixWorld(); this.sun.target.updateMatrixWorld();
    // Gölge titremesin: ışık uzayında piksel ızgarasına oturt.
    const m = this._sm ||= new THREE.Matrix4(), v = this._sv ||= new THREE.Vector3(), im = this._si ||= new THREE.Matrix4(); m.lookAt(this.sun.position, focus, THREE.Object3D.DEFAULT_UP); im.copy(m).invert(); v.copy(focus).applyMatrix4(im); const x = Math.round(v.x / t) * t - v.x, y = Math.round(v.y / t) * t - v.y; v.set(x, y, 0).applyMatrix4(m); this.sun.position.add(v); this.sun.target.position.add(v); }
  render(scene, cam) {
    const r = this.r, q = this.q; r.info.reset(); r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam); this.stat = { calls: r.info.render.calls, tris: r.info.render.triangles };
    const D = this.mDown.uniforms, C = this.chain; let s = this.rt; for (let i = 0; i < C.length; i++) { D.t.value = s.texture; D.px.value.set(1 / s.width, 1 / s.height); D.th.value = i ? 0 : 1.05; this.pass(this.mDown, C[i][0]); s = C[i][0]; }
    const V = this.mUp.uniforms; let up = C[C.length - 1][0]; for (let i = C.length - 2; i >= 0; i--) { V.t.value = up.texture; V.b.value = C[i][0].texture; V.px.value.set(1 / up.width, 1 / up.height); V.k.value = 1.05; this.pass(this.mUp, C[i][1]); up = C[i][1]; }
    const O = this.mOut.uniforms, f = this.fxu; O.uAo.value = 0; if (q.ssao && f.uShift.value < .01) { const A = this.mAO.uniforms; A.d.value = this.rt.depthTexture; A.ip.value.copy(cam.projectionMatrixInverse); A.px.value.set(1 / this.W, 1 / this.H); const back = U.uCamBack.value + 7; A.R.value = .85; A.H.value = 1 / (2 * Math.tan(cam.fov * Math.PI / 360) * back); this.pass(this.mAO, this.aoT); O.ao.value = this.aoT.texture; O.uAo.value = 1; }
    f.uRay.value = 0; if (q.rays && this.rayK > .01 && C.length > 1) { const p = this._p ||= new THREE.Vector3(); p.copy(cam.position).addScaledVector(U.uSunDir.value, 900).project(cam); if (p.z < 1 && Math.abs(p.x) < 1.5 && Math.abs(p.y) < 1.5) { this.mRay.uniforms.t.value = C[1][0].texture; this.mRay.uniforms.sp.value.set(p.x * .5 + .5, p.y * .5 + .5); this.pass(this.mRay, this.rayT); O.ray.value = this.rayT.texture; f.uRay.value = this.rayK * Math.max(0, 1 - Math.max(Math.abs(p.x), Math.abs(p.y)) / 1.5); } }
    O.t.value = this.rt.texture; O.b.value = up.texture; O.d.value = this.rt.depthTexture; O.px.value.set(1 / this.W, 1 / this.H); O.uNear.value = cam.near; O.uFar.value = cam.far; this.pass(this.mOut, null);
  }
}
