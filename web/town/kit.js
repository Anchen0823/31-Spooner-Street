import * as T from 'three'
import { GROUND } from './plan.js'

// Build in Blender metres (+Z up). A district uses a pair of vertex-colour
// buffers, so individual bricks, mullions and leaves cost no draw calls.
const up = new T.Vector3(0,0,1)
const cube = new T.BoxGeometry()
const sphere = new T.SphereGeometry(1,10,6)
const tubes = new Map()
function tube(sides, ratio=1) {
  const key = sides+':'+ratio
  if (!tubes.has(key)) tubes.set(key,new T.CylinderGeometry(ratio,1,1,sides).rotateX(Math.PI/2))
  return tubes.get(key)
}
function batch() {
  return {position:[], normal:[], color:[], index:[]}
}

export function townMaterials() {
  const base = new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
  const glow = base.clone()
  const night = {value:0}
  glow.onBeforeCompile = shader=>{
    shader.uniforms.night = night
    shader.fragmentShader = 'uniform float night;\n'+shader.fragmentShader.replace(
      '#include <emissivemap_fragment>',
      '#include <emissivemap_fragment>\ntotalEmissiveRadiance += night * diffuseColor.rgb * vec3(1.3,1.12,.84);')
  }
  return {base,glow,night}
}

function lettering(w,h,text,bg,fg) {
  const c = document.createElement('canvas')
  c.width = Math.min(1024,Math.max(128,Math.round(w*155)))
  c.height = Math.min(512,Math.max(64,Math.round(h*155)))
  const ctx = c.getContext('2d')
  if (bg) {
    ctx.fillStyle=bg
    ctx.fillRect(0,0,c.width,c.height)
  }
  ctx.font = '1000 100px "Arial Black", Impact, Arial, sans-serif'
  ctx.textAlign='center'
  const m=ctx.measureText(text)
  const top=m.actualBoundingBoxAscent, bottom=m.actualBoundingBoxDescent
  ctx.translate(c.width*.5,c.height*.5)
  ctx.scale(c.width*.92/m.width,c.height*.72/(top+bottom))
  ctx.fillStyle=fg
  ctx.fillText(text,0,(top-bottom)/2)
  const tex=new T.CanvasTexture(c)
  tex.colorSpace=T.SRGBColorSpace
  tex.anisotropy=4
  return tex
}

export function district(scene,materials,blocks,name,ox=0,oy=0) {
  const group = new T.Group()
  group.name='Town_'+name
  group.rotation.x=-Math.PI/2
  group.position.set(ox,GROUND,-oy)
  const solid=batch(), lit=batch()
  const p=new T.Vector3(), q=new T.Quaternion(), size=new T.Vector3()
  const v=new T.Vector3(), mat=new T.Matrix4(), normal=new T.Matrix3()
  const tint=new T.Color(), angles=new T.Euler()
  const target=color=>{
    const on=typeof color==='object'
    tint.set(on?color.glow:color)
    return on?lit:solid
  }
  function add(geo,color) {
    const b=target(color)
    const {position,normal:n}=geo.attributes
    const start=b.position.length/3
    mat.compose(p,q,size)
    normal.getNormalMatrix(mat)
    for (let i=0;i<position.count;i++) {
      v.fromBufferAttribute(position,i).applyMatrix4(mat)
      b.position.push(v.x,v.y,v.z)
      v.fromBufferAttribute(n,i).applyNormalMatrix(normal)
      b.normal.push(v.x,v.y,v.z)
      b.color.push(tint.r,tint.g,tint.b)
    }
    for(const i of geo.index.array)b.index.push(start+i)
  }
  function box(x,y,z,w,d,h,color,rz=0,rx=0,ry=0) {
    p.set(x,y,z)
    size.set(w,d,h)
    q.setFromEuler(angles.set(rx,ry,rz,'ZYX'))
    add(cube,color)
  }
  function ball(x,y,z,a,b,c,color) {
    p.set(x,y,z)
    size.set(a,b,c)
    q.identity()
    add(sphere,color)
  }
  function cyl(x,y,z,r,t,h,color,sides=16) {
    p.set(x,y,z)
    size.set(r||t,r||t,h)
    q.identity()
    if (!r) q.setFromAxisAngle(new T.Vector3(1,0,0),Math.PI)
    add(tube(sides,r?t/r:0),color)
  }
  function beam(a,b,r,color,sides=8) {
    p.fromArray(a)
    v.fromArray(b).sub(p)
    size.set(r,r,v.length())
    p.addScaledVector(v,.5)
    q.setFromUnitVectors(up,v.normalize())
    add(tube(sides),color)
  }
  function face(points,color) {
    const b=target(color), start=b.position.length/3
    p.fromArray(points[0])
    size.fromArray(points[1]).sub(p)
    v.fromArray(points[2]).sub(p)
    size.cross(v).normalize()
    for (let i=0;i<points.length;i++) {
      b.position.push(...points[i])
      b.normal.push(size.x,size.y,size.z)
      b.color.push(tint.r,tint.g,tint.b)
      if (i>1) b.index.push(start,start+i-1,start+i)
    }
  }
  function sign(x,y,z,w,h,text,bg,fg,rz=0) {
    if (typeof document==='undefined') return
    const map=lettering(w,h,text,bg,fg)
    const panel=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,alphaTest:.32}))
    panel.position.set(x,y,z)
    panel.rotation.set(Math.PI/2,0,rz,'ZYX')
    group.add(panel)
  }
  function block(x,y,w,d,h=3,base=-.12) {
    blocks.push([ox+x-w/2,oy+y-d/2,ox+x+w/2,oy+y+d/2,GROUND+base,GROUND+h])
  }
  function finish(shadows=true) {
    for (const b of [solid,lit]) {
      if (!b.index.length) continue
      const g=new T.BufferGeometry()
      for(const key of ['position','color','normal'])
        g.setAttribute(key,new T.Float32BufferAttribute(b[key],3))
      g.setIndex(b.index)
      const mesh=new T.Mesh(g,b===solid?materials.base:materials.glow)
      mesh.castShadow=shadows && b===solid
      mesh.receiveShadow=b===solid
      group.add(mesh)
    }
    scene.add(group)
    return group
  }
  return {box,ball,cyl,beam,face,sign,block,glow:color=>({glow:color}),finish}
}
