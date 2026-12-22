import * as T from 'three'
import { district, townMaterials } from './kit.js'
import { lots, townActions, GROUND, SHORE } from './plan.js'
import { tree, bench, paving, furniture, outskirts } from './streets.js'
import { shops } from './shops.js'
import { school } from './school.js'
import { bus } from './bus.js'
import { hall } from './hall.js'
import { park } from './park.js'
import { harbor } from './harbor.js'

// Existing Blender neighbours were painted scenery with no physical walls.
function homes(k) {
  for(const rect of [
    [-26.8,3.8,8.46,9.42,5.05],[-19.51,1.7,6.45,6.23,4],
    [-15.84,1.48,1.06,5.92,1.08],[-22.54,-7.58,.37,.61,1.42],
    [18.14,4.33,4.46,6.58,3.72],[24.59,5.95,8.67,8.25,4.26],
    [21.89,1.21,3.45,2.04,3.62],[26.29,1.54,4.36,1.59,3.33],
    [29.13,5.22,1.04,7.22,1],[20.24,-7.58,.37,.61,1.42],
    [-14.1,-19.91,11.72,1.45,1.19],[14.91,-20,13.11,1.41,1.15]
  ])k.block(...rect)
  for(const [x,y,s] of [[-16.12,-24.85,-1],[1.7,-24.8,-1],[-6,20.43,1],[18.4,22,1]]) {
    k.block(x,y+s*3.72,9.7,7.91,5.25)
    k.block(x,y-s*.67,8.64,1.12,1.22)
  }
  for(const [x,y,s] of [[-29,-34,.9],[-14,-38,1.14],[27,-36,1.07],[-29,19,1.34],
    [-19,23,1.07],[5,26,1.19],[29,21,.97],[13,-29,1.18]]) tree(k,x,y,s)
}

const builders={
  homes,
  school(k) {
    school(k)
    for(const s of [-1,1]) {
      tree(k,14.93*s,-3,.94)
      bench(k,s*6,-3)
      tree(k,12*s,22,1.43)
    }
    k.cyl(-10,-3,4.29,.064,.035,8.61,'#d1d0c1')
    k.ball(-10,-3,8.67,.099,.099,.099,'#e0a834')
    k.block(-10,-3,.23,.23,8.67)
    for(let i=0;i<13;i++) k.box(-8.63,-3,8.4-i*.109,2.74,.023,.11,i%2?'#fffde3':'#c63b48')
    k.box(-9.43,-3,8.067,1.13,.036,.764,'#264578')
    for(let i=0;i<5;i++)for(let j=0;j<4;j++)
      k.box(-9.86+i*.21,-3,8.322-j*.17,.075,.046,.069,'#fffde3')
  },
  shops(k) {
    shops(k)
    for(const [x,w,d] of [[0,14,11],[10.5,7,10],[19.5,11,12]])
      k.block(x,d/2,w+.36,d+.6,8)
    bench(k,6.23,-2.67)
    for(const x of [-3,7,19])tree(k,x,21,1.33)
  },
  hall(k) {
    hall(k)
    for(const s of [-1,1]) {
      tree(k,s*11.46,3,1.21)
      tree(k,s*13.83,-10,1.12)
      bench(k,s*6.2,2.6,-1)
    }
  },
  park,
  harbor(k) {
    harbor(k)
    // Two overlapping rectangles follow the circular lighthouse base.
    k.block(0,-15,3.69,2.1,10)
    k.block(0,-15,2.1,3.69,10)
    k.block(0,-17.55,5.91,.21,1)
    for(const s of [-1,1])k.block(s*2.83,-9,.21,17.45,1.28)
  }
}

function bay(materials) {
  const water=new T.Mesh(new T.PlaneGeometry(500,260),new T.ShaderMaterial({
    uniforms:{night:materials.night,time:{value:0}},
    vertexShader:`
      varying vec3 p;
      void main(){
        p=(modelMatrix * vec4(position,1.)).xyz;
        gl_Position=projectionMatrix * viewMatrix * vec4(p,1.);
      }`,
    fragmentShader:`
      varying vec3 p; uniform float time,night;
      void main(){
        float d=distance(p,cameraPosition);
        float x=p.x*.76+sin(p.z*.52+time)*.38;
        float y=p.z*4.4+sin(p.x*1.65+time*.91)*.5;
        float waves=sin(x*1.3+y*.73+time)*.37+cos(y*1.43-time*.67)*.51;
        float sparkle=smoothstep(.73,.84,waves)*(1.-smoothstep(12.,60.,d));
        vec3 day=mix(vec3(.043,.52,.61),vec3(.02,.29,.53),smoothstep(0.,46.,d));
        vec3 sea=mix(day,vec3(.012,.058,.158),night);
        sea+=sparkle*mix(vec3(.49,.36,.28),vec3(.1,.16,.2),night);
        vec3 mist=mix(vec3(.46,.78,.96),vec3(.052,.066,.156),night);
        gl_FragColor=vec4(mix(sea,mist,smoothstep(44.,185.,d)),1.);
        #include <colorspace_fragment>
      }`
  }))
  water.rotation.x=-Math.PI/2
  water.position.set(0,GROUND-1.05,130-SHORE)
  return water
}

export function buildTown(scene,info) {
  const group=new T.Group(),materials=townMaterials()
  scene.add(group)
  for(const [name,build] of Object.entries({paving,furniture,bus,outskirts})){
    const k=district(group,materials,info.blocks,name)
    build(k)
    k.finish(build===furniture || build===bus)
  }
  for(const {id,origin} of lots) {
    const k=district(group,materials,info.blocks,id,...origin)
    builders[id](k)
    k.finish()
  }
  info.actions.push(...townActions)
  const water=bay(materials)
  group.add(water)
  const beacon=new T.Group()
  beacon.position.set(0,GROUND+8.95,15-SHORE)
  const cone=new T.Mesh(new T.CylinderGeometry(.33,3.6,42,24,1,true),
    new T.ShaderMaterial({
      transparent:true,depthWrite:false,blending:T.AdditiveBlending,
      vertexShader:`varying float power;
        void main(){
          power=uv.y*uv.y;
          gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
        }`,
      fragmentShader:`varying float power;
        void main(){gl_FragColor=vec4(1.,.78,.33,.29*power);}`
    }))
  cone.rotation.z=Math.PI/2
  cone.position.x=21
  beacon.add(cone)
  group.add(beacon)
  return {group,night:materials.night,update(t){
    water.material.uniforms.time.value=t
    beacon.visible=!!materials.night.value
    beacon.rotation.y=t*.65
  }}
}
