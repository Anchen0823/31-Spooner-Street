import * as T from 'three';
import {inkPass} from './ink.js';
import {buildTown} from './town/build.js';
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
scene.add(hemi,sun,sun.target);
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
 if(town)town.night.value=+night;
 if(parts.Reflections)parts.Reflections.visible=!night;
 cloudMat.color.set(night?0x555a83:0xfffef3);
 shadowMat.color.set(night?0x343b6b:0xc1ebfa);
 scene.fog.color.set(night?0x333b62:0xb4e6fc);
}
export const parts={};
const ink=new T.LineBasicMaterial({color:0x14213a,transparent:true,opacity:.57,depthWrite:false});
const paint=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1});
const nightGlow={value:0};
// Soft, camera-facing fill brings out rounded forms in rooms shaded by the roof.
function softFill(shader){
 shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
   float key=dot(normal,vec3(-.38,.66,.65));
   float light=smoothstep(-.26,.84,key);
   float contour=1.-smoothstep(.04,.50,abs(dot(normal,normalize(vViewPosition))));
   outgoingLight*=.807+.334*light-.132*contour;
   #include <opaque_fragment>
 `);
}
paint.onBeforeCompile=softFill;
const windows=paint.clone();
windows.onBeforeCompile=s=>{
 s.uniforms.nightGlow=nightGlow;
 s.fragmentShader='uniform float nightGlow;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`
   #include <emissivemap_fragment>
   float pane=distance(diffuseColor.rgb,vec3(.47932,.76052,.87962));
   if (pane<.009) totalEmissiveRadiance+=nightGlow*vec3(.68,.316,.041);
 `);
};
// One outward-facing pane per opening. Reflections are opaque from the
// street, while the room-facing side keeps its view of the neighbourhood.
function makePane(screen){
 return new T.ShaderMaterial({
  side:T.DoubleSide,transparent:true,depthWrite:true,
  uniforms:{night:nightGlow},
  defines:screen?{WIRE:1}:{},
  vertexShader:`
    varying vec2 uvWall;
    void main(){
      uvWall=vec2(position.x+position.z,position.y);
      gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
    }`,
  fragmentShader:`
    varying vec2 uvWall;
    uniform float night;
    void main(){
      #ifdef WIRE
        // Diamond pattern with a finer weave that fades at street distance.
        vec2 d=vec2(uvWall.x+uvWall.y,uvWall.x-uvWall.y)*14.;
        vec2 px=max(fwidth(d),vec2(.001));
        vec2 wire=1.-smoothstep(vec2(.019),vec2(.019)+.68*px,abs(fract(d)-.5));
        wire*=1.-smoothstep(vec2(.22),vec2(.88),px);
        float k=max(wire.x,wire.y);
        float fleck=.5+.5*sin(uvWall.x*11.3)*sin(uvWall.y*8.6);
        vec3 tint=mix(vec3(.39,.45,.41),vec3(.065,.096,.123),night);
        gl_FragColor=vec4(mix(tint,tint*.42,k), (gl_FrontFacing?.66:.19)+k*(.15+.163*fleck));
      #else
        float up=smoothstep(.8,2.68,mod(uvWall.y,3.35));
        vec3 sky=mix(vec3(.71,.894,.956),vec3(.38,.68,.84),up);
        vec3 glow=mix(vec3(1.,.61,.21),vec3(1.,.88,.46),up);
        gl_FragColor=gl_FrontFacing?vec4(mix(sky,glow,night),.95):vec4(mix(sky,vec3(.043,.085,.17),night),.13);
      #endif
      #include <colorspace_fragment>
    }`
 });
}
const panes=makePane(false),screenMesh=makePane(true),lots=[];
export async function loadWorld(){
 const response=await fetch('./web/house.glb.gz?v=4');
 if(!response.ok)throw Error('Model '+response.status);
 let data=await response.arrayBuffer();
 if(new Uint8Array(data)[0]===31)
   data=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const model=(await new GLTFLoader().parseAsync(data,'')).scene;
 for(const obj of model.children) {
   const name=obj.name;
   parts[name]=obj;
   if(name.startsWith('Y_Lot_')||name==='Y_Backyard_oak'){
     const bounds=new T.Box3().setFromObject(obj);
     lots.push({obj,center:bounds.getCenter(new T.Vector3()),radius:bounds.getSize(new T.Vector3()).length()*.41});
   }
   obj.traverse(m=>{
     if(m.isLine) m.material=ink;
     if(!m.isMesh)return;
     m.material=name.startsWith('Y_Lot_')?windows:paint;
     m.castShadow=!name.startsWith('Rig_')&&(!name.startsWith('Y_')||/oak|Cedar|Border/.test(name));
     m.receiveShadow=true;
     if(name.startsWith('Rig_'))m.material=costume;
     if(name==='Reflections')m.castShadow=false;
     if(name==='Glazing'||name.startsWith('Screen_')){
       m.material=name==='Glazing'?panes:screenMesh;
       m.castShadow=m.receiveShadow=false;
       m.renderOrder=name==='Glazing'?1:2;
     }
     if(name==='Act_bedlamp'||name==='Act_tv')m.material=paint.clone();
   });
 }
 // The mesh and wooden frame share the interactive door pivot.
 parts.Act_screen.add(parts.Screen_door);
 scene.add(model);
 if(parts.Act_tv)parts.Act_tv.visible=false;
 renderer.shadowMap.needsUpdate=true;
}
const costume=paint.clone();
costume.emissive.setRGB(.003,.002,.003);
costume.onBeforeCompile=shader=>{
 softFill(shader);
 shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
   // A narrow rim in the local ink colour preserves noses and cheek profiles.
   float rim=1.-smoothstep(.0,.22,abs(dot(normal,normalize(vViewPosition))));
   outgoingLight=mix(outgoingLight,vec3(.021,.012,.028),.54*rim);
   #include <opaque_fragment>
 `);
};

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
const lotOffset=new T.Vector3();
export const orbitCenter=vec(-.56,2.24,3.28);
let town;
export function loadTown(info){
 town=buildTown(scene,info);
 town.night.value=nightGlow.value;
 // Neighbours now cast shadows on their paths. The cover view retains
 // the original landscaping and fixed shadow camera.
 for(const {obj} of lots)obj.traverse(m=>{if(m.isMesh)m.castShadow=true});
}
function updateTown(walk){
 if(town.group.visible!==walk){
   town.group.visible=walk;
   parts.Y_Spooner_Street.visible=parts.Y_Woodland.visible=!walk;
   renderer.shadowMap.needsUpdate=true;
 }
 town.update(performance.now()*.001);
 // Keep the high resolution shadow map on the player's block. Only move it
 // after travelling several metres so a stationary light stays inexpensive.
 const t=sun.target.position;
 const x=walk?camera.position.x:0,z=walk?camera.position.z:0;
 if(Math.abs(x-t.x)>8||Math.abs(z-t.z)>8||(!walk&&(t.x||t.z))){
   t.set(Math.round(x/10)*10,0,Math.round(z/10)*10);
   sun.position.set(t.x+10,23,t.z+15);
   renderer.shadowMap.needsUpdate=true;
 }
}
export function draw(walk){
 updateTown(walk);
 // Hide foreground lots only when the orbit camera would see through them.
 const orbit=lotOffset.subVectors(camera.position,orbitCenter);
 const length=orbit.length();
 orbit.normalize();
 for(const {obj,center,radius} of lots){
   const along=center.dot(orbit)-orbitCenter.dot(orbit);
   const side=Math.sqrt(Math.max(0,center.distanceToSquared(orbitCenter)-along*along));
   obj.visible=walk||along<0||along>length+radius||side>radius+Math.max(2,11*(1-along/length));
 }
 sky.position.copy(camera.position);
 clouds.position.copy(camera.position);
 composite(scene);
}
