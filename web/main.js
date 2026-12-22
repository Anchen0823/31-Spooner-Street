import {camera,resize,daylight,loadWorld,draw,vec,animate} from './world.js';
import {move} from './walk.js';
import {$,icon,toast,modal,tone,sound} from './ui.js';
import {createFamily,showRoster,actorTarget,talk,tickFamily,changePerspective,spawnAt,chase,resetCast} from './family.js';

const rooms=[
 ['门前小路',0,-5.9,-.19,0,0,1.5],['车库',-8.48,4.78,0,-9.04,8.86,.74],['纱窗廊',7.6,1.8,0,7.7,6.38,1],
 ['客厅',5.22,1.23,0,2.29,2.94,1.2],['厨房',-3.37,4.95,0,-3.37,1.2,1.14],['餐厅',-1.43,6.09,0,-4.16,7.4,1],
 ['钢琴房',1.47,5.98,0,4.71,7.17,1.07],['电视前',3.63,2.74,0,5.32,2.72,1.15],['楼梯',0,1.27,0,0,5,2.68],
 ['婴儿房',-4.42,3.71,3.35,-2.84,2.54,4.25],['主卧',2.65,4.2,3.35,4.89,3.13,4.17],['浴室',-1.45,2.74,3.35,.83,1.87,4.33],
 ['克里斯的房间',-2.6,5.97,3.35,-4.87,6.6,4.39],['梅格的房间',2.51,5.61,3.35,4.9,7,4.3],['二楼走廊',0,7.56,3.35,0,4.1,3.92]
];
const keys=new Set(), opened=new Set(), motion={}, p={x:0,y:0,z:0};
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
let pitch=0,yaw=0,walk=false,angle=.449,elevation=.129,zoom=1,night=false,ready=false;
let actions=[],blocks=[],dirty=true,target,phase=0,eye=0;
function location(){
 const {x,y,z}=p;
 if(Math.abs(x)<.78&&y>2.53&&y<6.86&&z<3.34)return '楼梯';
 if(z>3.3){
   if(x<-2.07)return y<4.98?'婴儿房':'克里斯的房间';
   if(x>2.07)return y<4.98?'主卧':'梅格的房间';
   return y<3.1?'浴室':'二楼走廊';
 }
 if(x<-6&&x>-10.9&&y>3.6&&y<10)return '车库';
 if(x>6&&x<9.48&&y>1.1&&y<7.6)return '纱窗廊';
 if(x<-6||x>6||y<0||y>9)return y>=9?'后院':y<-8?'斯普纳街':'前院';
 if(Math.abs(x)<.86)return y<5?'门厅':'后门厅';
 return x<0?(y<5.36?'厨房':'餐厅'):(y<5.36?'客厅':'钢琴房');
}
function navigate(room){
 if(!ready)return;
 if($('panel').open)$('panel').close();
 keys.clear();walk=!!room;
 document.body.classList.toggle('walk',walk);
 if(walk){
   const [,x,y,z,u,v,h]=room;
   Object.assign(p,{x,y,z});eye=z;
   yaw=Math.atan2(u-x,v-y);
   pitch=Math.atan2(h-z-1.53,Math.hypot(u-x,v-y));
   spawnAt(p,yaw);
 }else {angle=.449;elevation=.129;zoom=1;resetCast()}
 dirty=true;
}
$('enter').onclick=()=>{navigate(rooms[0]);tone(523,.22);tone(784,.3,.08)};
$('return').onclick=$('home').onclick=()=>navigate(null);
$('day').onclick=()=>{
 night=!night;
 $('day').innerHTML=icon(night?'moon':'sun');
 daylight(night);dirty=true;
};
function showMap(){
 if(!ready)return;
 const menu=document.createElement('div');
 for(const [title,i,n] of [['室外与附楼',0,3],['一层',3,9],['二层',9,15]]){
   const h=document.createElement('h3');h.textContent=title;menu.append(h);
   const grid=document.createElement('div');grid.className='choices';menu.append(grid);
   for(const room of rooms.slice(i,n)){
     const b=document.createElement('button');b.textContent=room[0];
     b.onclick=()=>navigate(room);grid.append(b);
   }
 }
 modal('房间地图',menu);
}
$('map').onclick=$('jump').onclick=showMap;
const doorIds=new Set(['front','west','east','screen','back','garage','shed']);
function interaction(){
 let best=Infinity;
 target=null;
 for(const a of actions){
   const [x,y,z]=a.pos;
   const dx=x-p.x,dy=y-p.y,dz=z-(p.z+1.22),d=Math.hypot(dx,dy,dz);
   if(d>a.radius||Math.abs(dz)>1.7)continue;
   const dot=(dx*Math.sin(yaw)+dy*Math.cos(yaw))/(Math.hypot(dx,dy)||1);
   if(dot<.49&&d>.78)continue;
   const cost=d*.49+(1-dot)*1.15+(a.id==='bell'?.2:0);
   if(cost<best){target=a;best=cost}
 }
 const person=actorTarget(p,yaw);
 if(person.candidate&&person.best<best)target={person:person.candidate};
 $('use').hidden=!target;
 if(!target)return;
 const key=matchMedia('(pointer:coarse)').matches?'':'E　';
 if(target.person){$('use').textContent=key+'和'+target.person.name+'聊天';return}
 const {id,label}=target,on=opened.has(id);
 const verb=({piano:'弹奏',car:'按响',coffee:'冲一杯咖啡',mail:on?'竖起':'放下',mobile:on?'停止':'转动'})[id]||(on?'关闭':'打开');
 $('use').textContent=key+(({bell:'按门铃',typewriter:'敲打字机'})[id]||verb+(id==='coffee'?'':label));
}
function use(){
 if(!walk||!target)return;
 if(target.person){talk(target.person,p);return}
 const {id}=target;
 const on=!opened.has(id);
 if(!doorIds.has(id)&&['coffee','piano','car','bell','typewriter'].includes(id)){
   toast(({coffee:'咖啡煮好了！',piano:'♪　♬　♫　♪',car:'嘀嘀！',bell:'叮咚！',typewriter:'第一章　圆蛤镇的早晨'})[id]);
 }else{
   if(on)opened.add(id);else opened.delete(id);
   if(id!=='mobile')motion[id]={from:motion[id]?.value??(on?0:1),end:+on,value:+!on,time:0};
 }
 sound(id,on);dirty=true;
}
$('use').onclick=use;
const stick={x:0,y:0};
const pointers=new Map();
const canvas=$('view');
function gap(){
 const [a,b]=pointers.values();return Math.hypot(a.x-b.x,a.y-b.y);
}
function magnify(k){zoom=clamp(zoom*k,.53,1.93);dirty=true}
canvas.onpointerdown=e=>{
 canvas.setPointerCapture(e.pointerId);
 pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
};
canvas.onpointermove=e=>{
 const old=pointers.get(e.pointerId);
 if(!old)return;
 const dx=e.clientX-old.x,dy=e.clientY-old.y;
 const prev=pointers.size===2?gap():0;
 pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(prev&&!walk){magnify(prev/Math.max(1,gap()));return}
 if(walk){
   yaw+=dx*.0055;
   pitch=clamp(pitch+dy*.0055,-1.31,1.31);
 }else{
   angle+=dx*.0054;
   elevation=clamp(elevation+dy*.004,.025,1.42);
 }
 dirty=true;
};
canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
canvas.onwheel=e=>{if(!walk)magnify(Math.exp(e.deltaY*.00083))};
canvas.oncontextmenu=e=>e.preventDefault();
const joy=$('joystick');
function drag(e){
 const b=joy.getBoundingClientRect();
 const x=e.clientX-b.x-b.width/2,y=e.clientY-b.y-b.height/2;
 const scale=Math.max(32,Math.hypot(x,y));
 stick.x=x/scale;stick.y=-y/scale;
 joy.firstElementChild.style.transform='translate('+32*stick.x+'px,'+(-32*stick.y)+'px)';
}
joy.onpointerdown=e=>{joy.setPointerCapture(e.pointerId);drag(e)};
joy.onpointermove=e=>{if(joy.hasPointerCapture(e.pointerId))drag(e)};
joy.onlostpointercapture=()=>{stick.x=stick.y=0;joy.firstElementChild.style.transform=''};
window.addEventListener('keydown',e=>{
 if($('panel').open||e.altKey||e.ctrlKey||e.metaKey)return;
 keys.add(e.code);
 if(e.repeat)return;
 if(e.code==='KeyE')use();
 if(e.code==='KeyM')showMap();
 if(e.code==='KeyC')showRoster();
 if(e.code==='KeyV'&&walk)changePerspective();
 if(e.code==='Escape')navigate(null);
});
window.addEventListener('keyup',e=>keys.delete(e.code));
window.addEventListener('blur',()=>{keys.clear();stick.x=stick.y=0});
$('panel').addEventListener('beforetoggle',e=>{if(e.newState==='open')keys.clear()});
function update(dt){
 if($('panel').open){keys.clear();return}
 if(!walk)return;
 const k=(a,b)=>+(keys.has(a)||keys.has(b));
 const s=k('KeyD','ArrowRight')-k('KeyA','ArrowLeft')+stick.x;
 const f=k('KeyW','ArrowUp')-k('KeyS','ArrowDown')+stick.y;
 const turn=k('KeyR')-k('KeyQ');
 if(f||s||turn){
   yaw+=turn*1.7*dt;
   const step=(k('ShiftLeft','ShiftRight')?4.7:2.53)*dt/Math.max(1,Math.hypot(s,f));
   move(p,(Math.sin(yaw)*f+Math.cos(yaw)*s)*step,(Math.cos(yaw)*f-Math.sin(yaw)*s)*step,blocks,opened);
   dirty=true;
 }
 if(Math.abs(p.z-eye)>.001){eye+=(p.z-eye)*(1-Math.exp(-dt*19));dirty=true}
}
function render(){
 if(walk){
   camera.fov=camera.aspect<.8?84:72;
   chase(p,yaw,pitch,eye);
   const place=location();
   if($('place').textContent!==place)$('place').textContent=place;
   interaction();
 }else{
   camera.fov=Math.max(32,2*Math.atan(.406/camera.aspect)*180/Math.PI);
   const dist=34*zoom;
   const focus=vec(-.74,2.47,3.16);
   const r=dist*Math.cos(elevation);
   camera.position.copy(focus).add(vec(r*Math.sin(angle),-r*Math.cos(angle),dist*Math.sin(elevation)));
   camera.lookAt(focus);
 }
 camera.updateProjectionMatrix();
 draw();
}
let last=performance.now(),actorsAt=0;
function frame(now){
 const dt=Math.min(.092,(now-last)*.001);last=now;
 const before={...p};
 update(dt);
 for(const [id,m] of Object.entries(motion)){
   m.time=Math.min(1,m.time+dt*2.3);
   m.value=m.from+(m.end-m.from)*m.time*m.time*(3-2*m.time);
   animate(id,m.value);dirty=true;
   if(m.time>=1)delete motion[id];
 }
 if(opened.has('mobile')&&walk&&p.z>2.8){phase+=dt*1.64;animate('mobile',phase);dirty=true}
 if(dirty||(walk&&now-actorsAt>=41)){
   tickFamily(Math.min(.12,(now-actorsAt)/1000),p,walk,yaw,p.x-before.x,p.y-before.y);
   actorsAt=now;
   render();dirty=false;
 }
 requestAnimationFrame(frame);
}
window.addEventListener('resize',()=>{resize();dirty=true});
async function init(){
 resize();
 const [,info]=await Promise.all([loadWorld(),fetch('./web/tour.json?v=3').then(r=>r.json())]);
 ({blocks,actions}=info);
 createFamily(info.cast,blocks,opened,()=>{dirty=true});
 ready=true;
 frame(performance.now());
 document.body.classList.remove('loading');
}
init().catch(e=>{console.error(e);$('loader').textContent='加载失败，请刷新页面或换用新版浏览器'});
