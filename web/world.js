import * as T from 'three';
import {inkPass} from './ink.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

export const vec=(x,y,z)=>new T.Vector3(x,z,-y);
export const camera=new T.PerspectiveCamera(32,1,.035,270);
const canvas=document.querySelector('#view');
export const scene=new T.Scene();
const renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
const composite=inkPass(renderer,camera);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate=false;
const hemi=new T.HemisphereLight(0xfffbf6,0xe5e6fa,2.47);
const sun=new T.DirectionalLight(0xffefcf,1.68);
sun.position.copy(vec(10,-15,23));
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-19,right:19,top:19,bottom:-19,near:1,far:70});
sun.shadow.normalBias=.025;
sun.shadow.bias=-.00019;
scene.add(hemi,sun);
const lamp=new T.PointLight(0xffbb65,0,3.4,1.6);
lamp.position.copy(vec(5.14,4.41,4.6));
scene.add(lamp);
const sky=new T.Mesh(new T.SphereGeometry(190,48,24),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,uniforms:{night:{value:0}},
 vertexShader:'varying vec3 dir; void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 dir;uniform float night;
 void main(){
 float h=smoothstep(-.05,.35,normalize(dir).y);
 vec3 c=mix(mix(vec3(.66,.887,1.),vec3(.17,.672,.954),h),mix(vec3(.33,.33,.57),vec3(.062,.105,.24),h),night);
 vec3 n=normalize(dir)*93.;
 float star=step(.985,fract(sin(dot(floor(n.xy),vec2(43.76,78.91)))*9783.37));
 star*=1.-smoothstep(.013,.112,length(fract(n.xy)-.5));
 gl_FragColor=sRGBTransferEOTF(vec4(c+star*night*.7,1.));
 }`
}));
sky.renderOrder=-20;
scene.add(sky);
const clouds=new T.Group();
const cloudShape=new T.Shape();
cloudShape.moveTo(-5,0);
cloudShape.bezierCurveTo(-5.4,.5,-4.4,1,-3.77,.96);
cloudShape.bezierCurveTo(-3.22,2,-2.38,2.02,-1.92,1.77);
cloudShape.bezierCurveTo(-.46,4.04,1.6,3.12,1.87,1.73);
cloudShape.bezierCurveTo(2.67,1.82,3.09,1.25,3.14,.91);
cloudShape.bezierCurveTo(4.36,1.33,4.63,.42,5.02,.33);
cloudShape.bezierCurveTo(5.17,-.01,2.48,.07,.8,.05);
cloudShape.bezierCurveTo(-1.47,-.17,-2.65,.12,-5,0);
const cloudGeo=new T.ShapeGeometry(cloudShape);
const cloudMat=new T.MeshBasicMaterial({color:0xfffef3,side:T.DoubleSide,fog:false});
const shadowMat=new T.MeshBasicMaterial({color:0xc1ebfa,side:T.DoubleSide,fog:false});
for(let i=0;i<20;i++){
 const phi=i*2.39996;
 const cloud=new T.Group(), scale=1.19+.64*Math.sin(43*i+1.2);
 const shadow=new T.Mesh(cloudGeo,shadowMat);
 shadow.scale.set(1,.78,1);shadow.position.set(.16,-.16,-.05);
 cloud.add(shadow,new T.Mesh(cloudGeo,cloudMat));
 cloud.position.copy(vec(104*Math.sin(phi),104*Math.cos(phi),10+(i*37%15)));
 cloud.rotation.y=-phi;
 cloud.scale.set(scale*1.34,scale*(i%2?.84:1.04),1);
 clouds.add(cloud);
}
for(const [phi,h,s] of [[-.63,10.6,1.12],[-.287,12.3,.83],[-.398,25.3,1.1],[-.51,37,.86]]){
 const c=clouds.children[0].clone();
 c.position.copy(vec(104*Math.sin(phi),104*Math.cos(phi),h));
 c.rotation.y=-phi;c.scale.set(1.28*s,s,1);
 clouds.add(c);
}
scene.add(clouds);
scene.fog=new T.FogExp2(0xb4e6fc,.0042);
export function resize(){
 const w=innerWidth,h=innerHeight;
 renderer.setPixelRatio(Math.min(devicePixelRatio, w>1800?1.35:1.8));
 renderer.setSize(w,h,false);
 camera.aspect=w/h;
 camera.updateProjectionMatrix();
}
export function daylight(night){
 hemi.color.set(night?0xb2b9ff:0xfffbf6);
 hemi.groundColor.set(night?0x968fbb:0xe5e6fa);
 hemi.intensity=night?1.42:2.47;
 sun.color.set(night?0xa0baff:0xffefcf);
 sun.intensity=night?.86:1.68;
 sky.material.uniforms.night.value=+night;
 nightGlow.value=+night;
 cloudMat.color.set(night?0x555a83:0xfffef3);
 shadowMat.color.set(night?0x343b6b:0xc1ebfa);
 scene.fog.color.set(night?0x333b62:0xb4e6fc);
}
export const parts={};
const ink=new T.LineBasicMaterial({color:0x14213a,transparent:true,opacity:.57,depthWrite:false});
const paint=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1});
const nightGlow={value:0};
const windows=paint.clone();
windows.onBeforeCompile=s=>{
 s.uniforms.nightGlow=nightGlow;
 s.fragmentShader='uniform float nightGlow;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`
   #include <emissivemap_fragment>
   float pane=min(distance(diffuseColor.rgb,vec3(.47932,.76052,.87962)),distance(diffuseColor.rgb,vec3(.28315,.60383,.80695)));
   if (pane<.009) totalEmissiveRadiance+=nightGlow*vec3(1.,.496,.049);
 `);
};
export async function loadWorld(){
 const response=await fetch('./web/house.glb.gz?v=3');
 if(!response.ok)throw Error('Model '+response.status);
 let data=await response.arrayBuffer();
 if(new Uint8Array(data)[0]===31)
   data=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const model=(await new GLTFLoader().parseAsync(data,'')).scene;
 for(const obj of model.children) {
   const name=obj.name;
   parts[name]=obj;
   obj.traverse(m=>{
     if(m.isLine) m.material=ink;
     if(!m.isMesh)return;
     m.material=/^House_|^Roof$|^Sunroom$/.test(name)?windows:paint;
     m.castShadow=!name.startsWith('Rig_')&&(!name.startsWith('Y_')||/oak|Cedar|Border/.test(name));
     m.receiveShadow=true;
     if(name.startsWith('Rig_'))m.material=costume;
     if(name==='Act_bedlamp'||name==='Act_tv')m.material=paint.clone();
   });
 }
 scene.add(model);
 if(parts.Act_tv)parts.Act_tv.visible=false;
 renderer.shadowMap.needsUpdate=true;
}
const costume=paint.clone();
costume.emissive.setRGB(.003,.002,.003);

// Render selector portraits from the actual 3D heads at startup.
export function headshots(actors){
 const stage=new T.Scene(), c=new T.PerspectiveCamera(25,1,.02,9);
 const key=new T.DirectionalLight(0xfff5e1,1.47);
 key.position.set(3,4,4);
 stage.add(new T.HemisphereLight(0xfffaff,0xf4e7ed,2.49),key);
 renderer.setPixelRatio(1);
 renderer.setSize(192,192,false);
 for(const a of actors){
   stage.background=new T.Color(a.bg);
   const clone=a.root.clone();
   clone.rotation.y=.32;
   clone.position.set(0,0,0);
   stage.add(clone);
   const center=a.height-a.frame*.406;
   c.position.set(0,center+.06,a.frame*2.34);
   c.lookAt(0,center,0);
   renderer.render(stage,c);
   a.portrait=renderer.domElement.toDataURL('image/png');
   stage.remove(clone);
 }
 resize();
}
const pivots={
 front:[-.723,0,-1.56],back:[.615,9,-1.56],east:[6,3.75,-1.56],west:[-6,4.95,-1.56],
 screen:[7.215,1.1,-1.56],shed:[-10.9,5.52,-1.56],mobile:[-2.75,2.6,1]
};
export function animate(id,t) {
 const part=parts['Act_'+id];
 if(!part)return;
 if(pivots[id]){
   const [x,y,angle]=pivots[id];
   const p=vec(x,y,0);
   part.rotation.y=angle*t;
   part.position.copy(p).sub(p.clone().applyQuaternion(part.quaternion));
 } else if(id==='garage'){
   part.position.y=t*2.5;
   part.scale.y=1-.95*t;
 } else if(id==='mail'){
   const p=vec(-1.64,-7.43,1.02);
   part.rotation.x=t*-1.47;
   part.position.copy(p).sub(p.clone().applyQuaternion(part.quaternion));
 } else if(id==='closet')part.position.x=t*.878;
 else if(id==='tv')part.visible=t>.5;
 else if(id==='bedlamp'){
   lamp.intensity=t*3.5;
   part.traverse(m=>{if(m.isMesh)m.material.emissive.setRGB(t,.54*t,.09*t)});
 }
 if(id!=='mobile')renderer.shadowMap.needsUpdate=true;
}
export function draw(){
 sky.position.copy(camera.position);
 clouds.position.copy(camera.position);
 composite(scene);
}
