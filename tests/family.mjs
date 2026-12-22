import assert from 'node:assert/strict'
import {gunzipSync} from 'node:zlib'
import {readFileSync} from 'node:fs'
import {voices} from '../web/voices.js'
const read=path=>readFileSync(new URL('../web/'+path,import.meta.url))
const {cast,actions}=JSON.parse(read('tour.json'))
const glb=gunzipSync(read('house.glb.gz'))
assert.equal(glb.toString('ascii',0,4),'glTF')
assert.equal(glb.length,glb.readUInt32LE(8))
const doc=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)))
const meshes=new Map(doc.nodes.map(n=>[n.name,doc.meshes[n.mesh]]))
assert.deepEqual(Object.keys(cast).sort(),['brian','chris','lois','meg','peter','stewie'])
let count=0
for(const [id,{mark,joints}] of Object.entries(cast)){
  assert.ok(mark.length===4&&mark.every(Number.isFinite))
  const names=['body','head','armL','armR','legL','legR']
  if(id==='brian')names.push('tail')
  for(const part of names){
    const mesh=meshes.get('Rig_'+id+'_'+part)
    assert.ok(mesh,id+' '+part)
    const position=doc.accessors[mesh.primitives[0].attributes.POSITION]
    assert.ok(position.count>24)
    const [x,y,z]=joints[part]
    assert.ok([x,y,z].every(Number.isFinite))
    assert.ok(position.min[0]>-1&&position.max[0]<1&&position.min[1]>-.05&&position.max[1]<2.1,id+' local coordinates')
    count++
  }
  assert.ok(joints.armL[0]>0&&joints.armR[0]<0)
  assert.ok(joints.legL[2]<joints.head[2])
}
assert.equal(new Set(actions.map(a=>a.id)).size,17)
assert.deepEqual(Object.keys(voices).sort(),Object.keys(cast).sort(),'voice coverage')
let clips=0
for(const [actor,lines] of Object.entries(voices)){
  assert.ok(lines.length && new Set(lines).size===lines.length,actor+' voice lines')
  lines.forEach((caption,i)=>{
    const mp3=read('voices/'+actor+'-'+i+'.mp3')
    assert.ok(caption.trim() && mp3.length>1024 &&
      (mp3.toString('ascii',0,3)==='ID3' || mp3.readUInt16BE(0)>>5===0x7ff),caption)
    clips++
  })
}
console.log(clips,'character clips')
console.log('6 playable characters,',count,'animated parts and 17 distinct scene actions')
