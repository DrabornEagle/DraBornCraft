// Heykel malzemesi: köşe boyası + üç eksenli doku ayrıntısı + kenar ışığı + damar parıltısı.
import * as THREE from 'three';
import { patch, U } from './shared.js';

export function sculptMaterial(o = {}) {
  const M = new THREE.MeshStandardMaterial({ side: o.double ? THREE.DoubleSide : THREE.FrontSide, transparent: !!o.transparent, opacity: o.opacity ?? 1 });
  const uni = {
    uDet: { value: new THREE.Vector3(...(o.detail || [3, 3, 1])) }, uTint: { value: new THREE.Color(o.tint || '#ffffff') },
    uGlow: { value: new THREE.Color(o.glow || '#ffffff') }, uGlowK: { value: o.glowK ?? 2.2 }, uRim: { value: new THREE.Color(o.rim || '#a8d8e0') }, uRimK: { value: o.rimK ?? .35 },
    uHit: { value: 0 }, uDissolve: { value: 0 }, uPulse: { value: o.pulse ?? .25 }, uGhost: { value: new THREE.Vector4(0, 0, 0, 0) }
  };
  M.userData.u = uni;
  return patch(M, {
    key: 'sculpt' + (o.key || ''), uniforms: uni, cut: o.cut,
    vPars: 'attribute vec4 aCol,aMat;varying vec4 vC,vM;varying vec3 vRest,vRestN;' + (o.vPars || ''),
    vBegin: 'vC=aCol;vM=aMat;vRest=position;vRestN=normal;' + (o.vBegin || ''),
    vEnd: o.vEnd || '',
    fPars: `varying vec4 vC,vM;varying vec3 vRest,vRestN;uniform vec3 uDet,uTint,uGlow,uRim;uniform vec4 uGhost;uniform float uGlowK,uRimK,uHit,uDissolve,uPulse,uDetailOn;
      uniform highp sampler2DArray uDetail,uDetailN;vec4 dA,dN;vec3 triN;${o.fPars || ''}`,
    fStart: `
      if(uDissolve>0.){float n=vn3(vRest*9.)*.6+vn3(vRest*23.)*.4;if(n<uDissolve)discard;}
      vec3 tw=pow(abs(normalize(vRestN)),vec3(4.));tw/=tw.x+tw.y+tw.z;vec3 tp=vRest*uDet.z;
      dA=vec4(.5);dN=vec4(.5,.5,.8,1.);
      if(uDetailOn>.5){
        dA=texture(uDetail,vec3(tp.zy,uDet.x))*tw.x+texture(uDetail,vec3(tp.xz,uDet.x))*tw.y+texture(uDetail,vec3(tp.xy,uDet.x))*tw.z;
        vec4 nx=texture(uDetailN,vec3(tp.zy,uDet.x)),ny=texture(uDetailN,vec3(tp.xz,uDet.x)),nz=texture(uDetailN,vec3(tp.xy,uDet.x));
        dN=nx*tw.x+ny*tw.y+nz*tw.z;
        triN=vec3(0.,nx.g-.5,nx.r-.5)*tw.x+vec3(ny.r-.5,0.,ny.g-.5)*tw.y+vec3(nz.r-.5,nz.g-.5,0.)*tw.z;
      }${o.fStart || ''}`,
    fColor: `vec3 base=vC.rgb*vC.rgb;float lum=dot(dA.rgb,vec3(.33));
      diffuseColor.rgb=base*uTint*mix(1.,.55+lum*.95,uDetailOn*(1.-vM.z));${o.fColor || ''}`,
    fRough: 'roughnessFactor=clamp(vM.x*mix(1.,.7+dN.b*.45,uDetailOn)-uWet*.25,.08,1.);',
    fMetal: 'metalnessFactor=vM.y;',
    fNormal: o.noDetailNormal ? '' : 'if(uDetailOn>.5){normal=normalize(normal+(viewMatrix*vec4(triN*1.1*(1.-vM.z),0.)).xyz);}',
    fEmis: `float pul=1.+uPulse*sin(uTime*2.3+vRest.y*3.+vRest.x*2.);
      totalEmissiveRadiance+=base*uGlow*vM.z*uGlowK*pul+vec3(1.,.55,.4)*uHit*.9;${o.fEmis || ''}`,
    fAO: 'float aoV=vC.a;reflectedLight.indirectDiffuse*=aoV;reflectedLight.indirectSpecular*=aoV;reflectedLight.directDiffuse*=mix(1.,aoV,.45);',
    fOut: `float fr=pow(1.-clamp(dot(normalize(normal),normalize(vViewPosition)),0.,1.),3.);
      outgoingLight+=uRim*fr*uRimK*(.35+.65*aoV)*(.4+.6*clamp(normal.y*.5+.5,0.,1.));
      if(uDissolve>0.){float n=vn3(vRest*9.)*.6+vn3(vRest*23.)*.4;outgoingLight+=uGlow*smoothstep(.09,0.,n-uDissolve)*4.;}${o.fOut || ''}`
  });
}
export { U };
