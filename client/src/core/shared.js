// Tüm gölgelendiricilerin paylaştığı küresel değerler ve malzeme yaması.
import * as THREE from 'three';

export const U = {
  uTime: { value: 0 }, uWind: { value: new THREE.Vector3(1, 0, .4) }, uGust: { value: .5 },
  uFlat: { value: 0 }, uFocus: { value: new THREE.Vector3() }, uCamBack: { value: 0 },
  uFogCol: { value: new THREE.Color('#9fc4c8') }, uFogSun: { value: new THREE.Color('#ffd9a0') }, uFogRange: { value: new THREE.Vector4(30, 520, 0, 40) },
  uSunDir: { value: new THREE.Vector3(.4, .7, .3).normalize() }, uSunCol: { value: new THREE.Color(1, 1, 1) },
  uWet: { value: 0 }, uSnow: { value: 0 }, uDetail: { value: null }, uDetailN: { value: null }, uDetailOn: { value: 0 },
  uNight: { value: 0 }, uToCam: { value: new THREE.Vector4(0, 1, 0, 0) }
};

const NOISE = `
float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
`;
export const GLSL_NOISE = NOISE;

export const FOG_PARS = `
uniform vec3 uFogCol,uFogSun,uSunDir;uniform vec4 uFogRange;uniform float uCamBack;
vec3 dbcFog(vec3 col,vec3 wp){
 vec3 v=wp-cameraPosition;float L=length(v);vec3 dir=v/max(L,.001);
 float d=max(0.,L-uCamBack-uFogRange.x);
 float f=1.-exp(-pow(d/uFogRange.y,1.35));
 float hf=exp(-max(wp.y-uFogRange.z,0.)/uFogRange.w);
 f=clamp(f+(1.-f)*hf*.5*(1.-exp(-d/uFogRange.y*1.6)),0.,1.);
 float s=pow(max(dot(dir,uSunDir),0.),6.);
 return mix(col,mix(uFogCol,uFogSun,s*.75),f);
}`;

// Kamera ile oyuncu arasına giren doğayı eriterek açar.
const CUT = w => `if(uToCam.w>.01){vec3 cv=vWPos-uFocus;float al=dot(cv,uToCam.xyz);float pr=length(cv-uToCam.xyz*al);float cw=uToCam.w*(1.+max(al,0.)*.5*step(uToCam.w,1.)+${(w - 1).toFixed(2)}*step(1.,uToCam.w));float k=smoothstep(cw,cw*.5,pr)*smoothstep(.5,1.6,al);if(uToCam.w<1.)k=max(k,smoothstep(4.4,2.6,distance(vWPos,cameraPosition)));if(k>.0&&h12(floor(gl_FragCoord.xy)+.5)<k*1.05)discard;}`;
// Standart bir three malzemesine DraBornCraft sisini ve ek kodu bağlar.
export function patch(mat, o = {}) {
  const uni = o.uniforms || {};
  mat.fog = false;
  mat.onBeforeCompile = sh => {
    for (const k in U) sh.uniforms[k] = U[k];
    Object.assign(sh.uniforms, uni); mat.userData.shader = sh;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vWPos;uniform float uTime,uGust,uFlat;uniform vec3 uWind,uFocus;${o.vPars || ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n${o.vNormal || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${o.vBegin || ''}`)
      .replace('#include <project_vertex>', `${o.vSkinned || ''}\n#include <project_vertex>\n
        vec4 dbcW=vec4(transformed,1.);
        #ifdef USE_INSTANCING
        dbcW=instanceMatrix*dbcW;
        #endif
        vWPos=(modelMatrix*dbcW).xyz;${o.vEnd || ''}`);
    let f = sh.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vWPos;uniform float uTime,uFlat,uWet,uSnow,uNight;uniform vec3 uFocus,uSunCol;uniform vec4 uToCam;${NOISE}${FOG_PARS}${o.fPars || ''}`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\n${o.cut ? CUT(o.cut) : ''}${o.fStart || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${o.fColor || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${o.fNormal || ''}`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>\n${o.fAO || ''}`)
      .replace('#include <opaque_fragment>', `${o.fOut || ''}\n#include <opaque_fragment>\ngl_FragColor.rgb=dbcFog(gl_FragColor.rgb,vWPos);`);
    if (o.fRough) f = f.replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${o.fRough}`);
    if (o.fMetal) f = f.replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${o.fMetal}`);
    if (o.fEmis) f = f.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${o.fEmis}`);
    sh.fragmentShader = f; o.after?.(sh);
  };
  mat.customProgramCacheKey = () => 'dbc' + (o.key || '') + (o.cut ? 'c' : '') + (mat.userData.key || '');
  return mat;
}
