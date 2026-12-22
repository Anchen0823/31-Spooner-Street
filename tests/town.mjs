import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Scene} from 'three'
import {buildTown} from '../web/town/build.js'
import {destinations, townActions, inTown, limits, SHORE, streets, avenues, streetLevel} from '../web/town/plan.js'
import {move} from '../web/walk.js'

const info = JSON.parse(readFileSync(new URL('../web/tour.json', import.meta.url)))
const houseBlocks = info.blocks.length, houseActions = info.actions.length
const scene = new Scene()
buildTown(scene, info)
scene.traverse(obj=>{
  if (!obj.isMesh) return
  const {position} = obj.geometry.attributes
  assert.ok(position.count && position.array.every(Number.isFinite),obj.parent.name+' vertices')
})
const {blocks, actions} = info
assert.ok(blocks.length > houseBlocks)
assert.deepEqual(actions.slice(houseActions), townActions)
assert.equal(new Set(actions.map(a=>a.id)).size, actions.length, 'duplicate interaction')
assert.equal(new Set(destinations.map(d=>d.id)).size, destinations.length, 'duplicate map stop')
assert.ok(destinations.length && townActions.length)
for (const b of blocks.slice(houseBlocks)) {
  assert.ok(b.every(Number.isFinite) && b[0]<b[2] && b[1]<b[3] && b[4]<b[5], 'invalid collider '+b)
}

const closed = new Set()
const point = (x,y) => ({x,y,z:streetLevel(x,y)})
const reached = (a,b) => Math.hypot(a.x-b.x,a.y-b.y) < 1e-6
function travel({x,y,z},to) {
  const p = {x,y,z}
  move(p,to.x-x,to.y-y,blocks,closed)
  return p
}

// Walk from the normal front path spawn with all doors shut. A grid edge
// counts only if the actual controller traverses the entire metre.
const start = {x:0,y:-5.9,z:-.19}
const front = new Set(['front'])
const checkDoor = {...start}
move(checkDoor,0,7,blocks,front)
assert.ok(checkDoor.y>1 && checkDoor.z===0,'street to hall through front door')
move(checkDoor,0,-7,blocks,front)
assert.ok(reached(checkDoor,start),'hall to street through front door')
const seed = travel(start,{x:0,y:-6})
assert.ok(reached(seed,{x:0,y:-6}))
const queue = [seed]
const seen = new Set(['0,-6'])
const cardinal = [[1,0],[-1,0],[0,1],[0,-1]]
for (let i=0; i<queue.length; i++) {
  const p = queue[i]
  for (const [dx,dy] of cardinal) {
    const x=p.x+dx, y=p.y+dy, key=x+','+y
    if (seen.has(key) || !inTown(x,y)) continue
    const q=travel(p,{x,y})
    if (!reached(q,{x,y})) continue
    seen.add(key)
    queue.push({x,y,z:q.z,prev:p})
  }
}
function roundTrip(node,goal,label) {
  const path = [goal]
  for (let p=node; p; p=p.prev) path.push(p)
  path.push(start)
  let p=start
  for (const step of path.slice().reverse().concat(path.slice(1))) {
    p=travel(p,step)
    assert.ok(reached(p,step),label+' blocked near '+step.x+','+step.y)
  }
}

for (const {label,room} of destinations) {
  const [,x,y,z] = room, stop={x,y,z}
  assert.ok(inTown(x,y) && room.slice(1).every(Number.isFinite),label+' spawn')
  // Test the exact fractional spawn, including leaving it after teleport.
  for (const [dx,dy] of cardinal) {
    const q={x:x+dx*.1,y:y+dy*.1}
    assert.ok(reached(travel(stop,q),q),label+' spawn obstructed')
  }
  const node=queue.find(p=>Math.hypot(x-p.x,y-p.y)<1 &&
    reached(travel(p,stop),stop) && reached(travel(stop,p),p))
  assert.ok(node,label+' unreachable from the house')
  roundTrip(node,stop,label)
}
for (const {id,pos:[x,y,z],radius,notes} of townActions) {
  const distance=p=>Math.hypot(x-p.x,y-p.y,z-p.z-1.22)
  const nearest=queue.reduce((best,p)=>distance(p)<distance(best)?p:best)
  assert.ok(distance(nearest)<radius,id+' out of reach')
  assert.ok(notes.length && notes.every(n=>n>0 && Number.isFinite(n)),id+' melody')
  roundTrip(nearest,nearest,id)
}

// Approach each closed facade head-on, then attempt to cross it in a single
// large frame. Check proximity as well as containment to expose phantom walls.
for (const [id,sign] of [
  ['joeBell',1],['qBell',1],['schoolBell',1],['jukebox',1],['scoops',1],
  ['movie',1],['chime',-1],['coin',1],['horn',-1]
]) {
  const {pos:[x,y]}=townActions.find(a=>a.id===id)
  const p=travel(point(x,y-4*sign),{x,y:y+6*sign})
  const advance=(p.y-y)*sign
  assert.ok(advance> -2.5 && advance<1,id+' facade collision at '+p.y)
}

// Streets should be open right up to the town limits. At the shore only the
// boardwalk extends into the bay, with working guardrails on both sides.
for (const edge of [limits.west,limits.east]) {
  const y=streets[0]
  const p=travel(point(0,y),{x:edge*2,y})
  assert.ok(inTown(p.x,p.y) && Math.abs(p.x-edge)<.11,'end of Spooner Street')
}
for (const x of avenues) {
  const p=travel(point(x,streets[0]),{x,y:limits.north+10})
  assert.ok(inTown(p.x,p.y) && Math.abs(p.y-limits.north)<.11,'avenue boundary')
}
for (const s of [-1,1]) {
  const x=s*8, y=SHORE-5
  assert.ok(!inTown(x,y) && inTown(0,y))
  const seawall=travel(point(x,SHORE+4),{x,y})
  assert.ok(seawall.y>SHORE && seawall.y<SHORE+1,'seawall')
  const rail=travel(point(0,y),{x,y})
  assert.ok(inTown(rail.x,rail.y) && rail.x*s>2 && rail.x*s<3,'pier railing')
}
console.log(queue.length,'outdoor cells,',destinations.length,'map stops,',
  townActions.length,'town actions, round trips and boundaries verified')
