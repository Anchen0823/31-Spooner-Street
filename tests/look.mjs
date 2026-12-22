import assert from 'node:assert/strict'
import {bindLook} from '../web/look.js'

const fire=(target,type,props={})=>target.dispatchEvent(Object.assign(new Event(type),props))
globalThis.window=new EventTarget()
globalThis.document=new EventTarget()
globalThis.matchMedia=()=>({matches:false})
const canvas=new EventTarget(),panel=new EventTarget()
const movement=[],scales=[]
const lock=element=>{
  document.pointerLockElement=element
  fire(document,'pointerlockchange')
}
document.exitPointerLock=()=>lock(null)
let requests=0,captures=0
canvas.requestPointerLock=()=>{requests++;lock(canvas)}
canvas.setPointerCapture=()=>{captures++}
const look=bindLook(canvas,panel,(...delta)=>movement.push(delta),k=>scales.push(k),()=>{})
const mouse=(x,y)=>fire(canvas,'pointermove',{pointerType:'mouse',clientX:x,clientY:y,buttons:0})
const move=(x,y)=>fire(document,'mousemove',{movementX:x,movementY:y,buttons:0})

function checkHome(label){
  const before=[movement.length,requests,captures]
  mouse(120,40)
  mouse(185,52)
  fire(canvas,'pointerdown',{pointerType:'mouse',button:0,pointerId:1})
  move(15,3)
  mouse(250,60)
  mouse(320,84)
  assert.deepEqual([movement.length,requests,captures],before,label)
  assert.ok(!document.pointerLockElement,label)
}
checkHome('hovering or clicking the home scene leaves the camera still and cursor free')
fire(panel,'beforetoggle',{newState:'open'})
panel.open=true
mouse(125,35)
mouse(230,88)
panel.open=false
fire(panel,'click')
fire(panel,'close')
checkHome('dismissing the roster keeps the home scene still')
fire(window,'blur')
checkHome('focus changes must not enable mouse look at home')
look.navigate(true)
assert.equal(document.pointerLockElement,canvas)
mouse(190,52)
move(3,-6)
assert.deepEqual(movement,[[3,-6,false]],'use only relative motion while locked')
fire(panel,'beforetoggle',{newState:'open'})
panel.open=true
assert.equal(document.pointerLockElement,null)
move(15,3)
mouse(190,75)
assert.equal(movement.length,1,'do not turn behind a dialog')
panel.open=false
fire(panel,'click')
fire(panel,'close')
assert.equal(document.pointerLockElement,canvas)
assert.ok(look.escape())
assert.equal(document.pointerLockElement,null)
mouse(220,78)
mouse(200,50)
assert.equal(movement.length,1,'Esc leaves a usable cursor')
fire(canvas,'pointerdown',{pointerType:'mouse',button:0})
assert.equal(document.pointerLockElement,canvas)
look.navigate(false)
checkHome('returning home releases the mouse and stops rotation')
look.navigate(true)
fire(window,'blur')
assert.equal(document.pointerLockElement,null)
canvas.requestPointerLock=()=>Promise.reject(new Error('denied'))
look.navigate(true)
await Promise.resolve()
mouse(200,40)
mouse(206,37)
assert.deepEqual(movement.pop(),[6,-3,false],'fallback without dragging')
const touch=(type,id,x)=>fire(canvas,type,{pointerType:'touch',pointerId:id,clientX:x,clientY:30})
fire(document,'pointerdown',{pointerType:'touch'})
look.navigate(false)
touch('pointerdown',1,40)
touch('pointerdown',2,80)
touch('pointermove',2,120)
assert.equal(scales.pop(),.5)
touch('lostpointercapture',2,120)
touch('pointermove',1,57)
assert.deepEqual(movement.pop(),[17,0,true])
let requested=false
canvas.requestPointerLock=()=>{requested=true}
look.navigate(true)
assert.equal(requested,false,'touch entry must not request a mouse lock')
console.log('Fixed home camera, mouse look, pointer lock, menus, fallback, focus loss and touch gestures verified')
