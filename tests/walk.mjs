import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { move } from '../web/walk.js'

const { blocks, actions } = JSON.parse(readFileSync(new URL('../web/tour.json',import.meta.url)))
const closed = new Set()
const doors = new Set(['front','back','east','west','garage','shed','screen'])
const point = (x, y, z = 0) => ({x,y,z})
function march(p, dx, dy, distance, opened=doors) {
  const q = {...p}
  for (let i=0; i<distance; i++) move(q,dx,dy,blocks,opened)
  return q
}
// Force both directions across each gate, even when alternate routes exist.
for (const [id,x,y,dx,dy] of [
  ['front',0,0,0,.1], ['back',0,9,0,.1], ['west',-6,4.35,.1,0],
  ['east',6,4.35,.1,0], ['garage',-8.45,3.6,0,.1],
  ['shed',-10.9,4.97,.1,0], ['screen',7.74,1.1,0,.1],
]) {
  for (const side of [-1,1]) {
    const start = point(x-side*dx*4,y-side*dy*4)
    const axis = dx ? 'x':'y'
    const center = dx ? x : y
    const against = march(start,side*dx,side*dy,8,closed)
    const through = march(start,side*dx,side*dy,8,new Set([id]))
    assert.ok(side*(against[axis]-center)<-.2,id+' should block when closed')
    assert.ok(side*(through[axis]-center)>.3,id+' should allow passage')
    const retreat = march(point(x,y),side*dx,side*dy,4,closed)
    assert.ok(side*(retreat[axis]-center)>.3,id+' should allow retreat from sill')
  }
}
const rear = march(point(0,8),0,-.2,10)
assert.ok(rear.y>=7.09 && rear.z===0, 'rear hall must not climb into upper landing')
const bath = march(point(-.64,2.65,3.35),0,-.1,2)
assert.equal(bath.z,3.35,'bathroom above stairwell')
const stairStart=point(0,1.3)
const top = march(stairStart,0,.2,31)
assert.ok(top.y > 7.4 && top.z===3.35,'upstairs')
const entry = march(top,0,-.2,31)
assert.ok(entry.y < 1.4 && entry.z===0,'downstairs')
const rail=march(point(0,4.7,1.675),.1,0,15)
assert.ok(rail.x < .5 && rail.z>1.6, 'stair rail')
assert.ok(march(point(0,-1.4),0,.2,20,closed).y<0,'closed front')
assert.ok(march(point(0,1.3),2,0,2).x<2,'sofa collision')

// Flood-fill using the same module the browser imports. One ground-floor cell
// can share XY with a second-floor room, or with the lower end of the ramp.
const key=({x,y,z}) => Math.round(x*10)+','+Math.round(y*10)+','+(z===3.35?1:0)
const start=point(0,-7.2,-.2152)
const queue=[start]
const prev=new Map([[key(start),null]])
for (let i=0; i<queue.length; i++) {
  const p=queue[i]
  for (const [dx,dy] of [[0,.1],[0,-.1],[.1,0],[-.1,0]]) {
    const q={...p}
    move(q,dx,dy,blocks,doors)
    // This fine grid exercises the house. tests/town.mjs covers the full town.
    if (Math.abs(q.x)>14.55 || q.y < -20 || q.y > 14.55) continue
    // Round only XY to keep the flood-fill grid anchored.
    q.x=Math.round(q.x*10)/10
    q.y=Math.round(q.y*10)/10
    const k=key(q)
    if (prev.has(k)) continue
    prev.set(k,p)
    queue.push(q)
  }
}
const stops=[
  ['front porch',0,-.4],['entry',0,1.2],['living room',4.2,2.7],
  ['kitchen',-4.8,1.6],['dining room',-1.5,6.4],['piano',3.8,7.2],
  ['rear hall',0,8],['back garden',0,12],['garage',-8.4,7],
  ['drive',-8.4,2],['sunroom',7.7,4.4],['mailbox',-1.2,-7.4],
  ['staircase',0,4.7],['landing',0,7.5,3.35],['bath',-1.4,2.7,3.35],
  ['nursery',-4.1,3.2,3.35],['parents',3.1,3.9,3.35],
  ['Chris',-3.4,6.2,3.35],['Meg',3.5,6.1,3.35],
]
for (const [name,x,y,z=0] of stops) {
  const stop = point(x,y,z)
  assert.ok(prev.has(key(stop)), 'inaccessible: '+name)
  const path=[]
  for (let k=stop;k;k=prev.get(key(k))) path.push(k)
  let p={...start}
  for (let i=path.length-2; i>=0; i--) {
    move(p,path[i].x-p.x,path[i].y-p.y,blocks,doors)
  }
  assert.equal(key(p),key(stop),'forward path to '+name)
  for (let i=1; i<path.length; i++) {
    move(p,path[i].x-p.x,path[i].y-p.y,blocks,doors)
  }
  assert.equal(key(p),key(start),'return path from '+name)
  console.log(name, key(stop), path.length-1, 'steps each way')
}
for (const a of actions) {
  const [x,y,z]=a.pos
  const seen=queue.some(p=>Math.hypot(x-p.x,y-p.y,z-(p.z+1.55))<a.radius)
  assert.ok(seen,'out of reach: '+a.id)
}
console.log(queue.length,'cells,',stops.length,'round trips,',doors.size,
  'doors,',actions.length,'action radii verified')
