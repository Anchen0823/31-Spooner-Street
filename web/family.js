import * as T from 'three';
import {scene,parts,headshots,vec,camera} from './world.js';
import {move} from './walk.js';
import {$,tone,toast,modal,playQuote,stopQuote} from './ui.js';

const roster=[
 ['stewie','斯图伊',.86,.89,'#9fdaeb','婴儿房',[-4.21,3.61,3.35],[-4.42,2.33,3.35],
  ['布莱恩，你见过我的时间机器吗？我想回到午睡之前，重新谈谈条件。','我在测试吊铃的旋转速度。请别在记录上写“玩得很开心”。','走吧。今天的任务是从楼上到楼下，避开所有想捏我脸的人。']],
 ['brian','布莱恩',1.1,.76,'#f5bd80','前院',[-1.29,-4.37,-.28],[-1.68,-2.76,-.28],
  ['我在写一部关于拖延的小说。明天就开始。','你要去纱窗廊？那台打字机是我的。写完第一句，记得叫我。','我本来打算散步时想一个结尾。现在连开头都想不起来了。']],
 ['peter','皮特',1.91,1.25,'#a5dca8','客厅',[3.97,3.05,0],[4.01,3.92,0],
  ['遥控器就在沙发上，可电视离我更近。你说我该怎么办？','如果你看到冰箱里的最后一块蛋糕，那说明你找到了我的第二个藏身处。','我试过在车库排练。结果卷门比我先得到了掌声。']],
 ['lois','露易丝',1.76,1,'#ffcf8d','厨房',[-4.81,1.51,0],[-4.83,3.99,0],
  ['早餐已经摆好了。吃之前先告诉我，谁把打字机搬到廊上去了？','钢琴房在客厅后面。你可以弹几下，别又把门铃当伴奏。','你能帮我看看二楼吗？吊铃转得比洗衣机还快。']],
 ['chris','克里斯',1.69,1.1,'#9abcf1','钢琴房',[3.76,6.43,0],[2.38,7.21,0],
  ['我给录像带按颜色排了序。现在我终于知道我们有多少黑色的电影了。','我在听钢琴的回声。它比我弹得准。','有人想去车库吗？我好像把画笔混进工具箱了。']],
 ['meg','梅格',1.51,1.01,'#e4b9e3','梅格的房间',[3.95,5.78,3.35],[4.68,6.09,3.35],
  ['你居然敲门了？等等，我要记住今天。','有人把我桌上的镜子转过去了。现在连镜子都不看我。','想散步？行啊，出门前记得绕开那辆红车。']]
];

export const family=[];
export let player,firstPerson=false;
let companion=null,history=[],cycle=0,refresh,worldBlocks,doors;
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
const point=([x,y,z])=>({x,y,z});
const armAngle=(a,b)=>Math.atan2(b.x-a.x,a.y-b.y);
const clamp=T.MathUtils.clamp;
const wrap=t=>Math.atan2(Math.sin(t),Math.cos(t));
const popup=()=>!!$('panel').open;

export function createFamily(meta,blocks,opened,redraw){
 refresh=redraw;worldBlocks=blocks;doors=opened;
 for(const [id,name,height,frame,bg,room,from,to,lines] of roster){
   if(!meta[id])continue;
   const {mark,joints}=meta[id],root=new T.Group(),bones={};
   root.name='Family_'+id;
   scene.add(root);
   for(const [part,pivot] of Object.entries(joints)){
     const mesh=parts['Rig_'+id+'_'+part];
     if(!mesh)throw Error('Missing '+id+' '+part);
     const bone=new T.Group();
     bone.position.copy(vec(...pivot));
     mesh.position.copy(bone.position).negate();
     bone.add(mesh);root.add(bone);
     bones[part]=bone;
   }
   const shadow=new T.Mesh(new T.CircleGeometry(1,26),new T.MeshBasicMaterial({color:0x221529,transparent:true,opacity:.21,depthWrite:false}));
   shadow.rotation.x=-Math.PI/2;shadow.scale.set(height*.238,height*.144,1);
   scene.add(shadow);
   family.push({id,name,height,frame,bg,room,lines,mark,root,bones,shadow,route:[point(from),point(to)],count:0,step:0,gait:0,wave:0,turn:0,walkTo:1,p:point(from)});
 }
 headshots(family);
 choose(family[0]);
 $('perspective').onclick=changePerspective;
 $('quote').onclick=()=>playQuote(player,true);
}
function choose(a){
 stopQuote();
 if(player&&player!==a)reset(player);
 player=a;player.spawned=null;companion=null;history=[];
 for(const id of ['switcher','cast']){
   $(id).querySelector('img').src=a.portrait;
   $(id).querySelector('span').textContent=a.name;
 }
 refresh();
}
function reset(a){
 a.p={...a.route[0]};a.turn=0;a.walkTo=1;a.pause=1.5;a.gait=0;a.wave=0;
}
export function resetCast(){
 for(const a of family)reset(a);
 companion=null;history=[];
}
export function showRoster(onSelect){
 if(!family.length||popup())return;
 const grid=document.createElement('div');
 grid.className='roster';
 for(const actor of family){
   const b=document.createElement('button');
   b.className=actor===player?'selected':'';
   b.setAttribute('aria-pressed',actor===player);
   b.innerHTML='<img alt="" src="'+actor.portrait+'"><b>'+actor.name+'</b><small>'+(actor===player?'当前角色':actor.room)+'</small>';
   b.onclick=()=>{
     choose(actor);$('panel').close();onSelect();tone(660);
     toast('当前角色 · '+actor.name);
   };
   grid.append(b);
 }
 modal('选择角色',grid);
}
export function changePerspective(){
 firstPerson=!firstPerson;
 $('perspective').textContent=firstPerson?'第三人称':'第一人称';
 toast(firstPerson?'第一人称视角':'第三人称视角');refresh();
}

function occluded(x,y,z,margin=.065){
 if(worldBlocks.some(b=>x>b[0]-margin&&x<b[2]+margin&&y>b[1]-margin&&y<b[3]+margin&&z>b[4]-margin&&z<b[5]+margin))return true;
 if(z>3.15&&z<3.41&&Math.abs(x)<6&&y>0&&y<9&&!(Math.abs(x)<.73&&y>3.13&&y<6.83))return true;
 if(z>5.87&&Math.abs(x)<6&&y>0&&y<9)return true;
 if(z>3.84+y&&y>=0&&Math.abs(x)<6)return true;
 if(z>2.78&&((x<-6&&x>-11&&y>3.6&&y<10)||(x>6&&x<9.5&&y>1.1&&y<7.6)))return true;
 if(z<2.7){
   for(const [id,cx,cy,w,d] of [['front',0,0,.73,.11],['back',0,9,.62,.11],['west',-6,4.35,.11,.6],['east',6,4.35,.11,.6],['garage',-8.45,3.6,2,.1],['shed',-10.9,4.97,.12,.6],['screen',7.74,1.1,.53,.1]]){
     if(!doors.has(id)&&Math.abs(x-cx)<w&&Math.abs(y-cy)<d)return true;
   }
 }
 return z<-.19;
}
export function actorTarget(p,yaw){
 let best=Infinity,candidate;
 for(const a of family){
   if(a===player||Math.abs(a.p.z-p.z)>.81)continue;
   const dx=a.p.x-p.x,dy=a.p.y-p.y,d=Math.hypot(dx,dy);
   const dot=(dx*Math.sin(yaw)+dy*Math.cos(yaw))/(d||1);
   if(d>2.68||(dot<.53&&d>.7))continue;
   let blocked=false;
   for(let f=.04;f<.98;f+=.033){
     if(occluded(p.x+f*dx,p.y+f*dy,p.z+1.32)){blocked=true;break}
   }
   const cost=d*.46+1.3*(1-dot);
   if(!blocked&&cost<best){candidate=a;best=cost}
 }
 return {candidate,best};
}
export function talk(a,p){
 a.turn=armAngle(a.p,p);a.wave=1.4;
 const box=document.createElement('div');
 box.className='dialogue';
 const me=a===companion;
 const nextLine=()=>a.lines[a.count++%a.lines.length].replace(/^布莱恩，/,player.name+'，');
 const line=nextLine();
 const speech='<div><img src="'+a.portrait+'" alt=""><p>'+line+'</p></div>';
 box.innerHTML=speech+'<footer><button>再聊一句</button><button>'+(me?'各自逛逛':'一起走')+'</button></footer>';
 const [chat,follow]=box.querySelectorAll('button');
 chat.onclick=()=>{box.querySelector('p').textContent=nextLine();a.wave=1.2;playQuote(a);refresh()};
 follow.onclick=()=>{
   if(companion)reset(companion);
   companion=me?null:a;
   history=[{...p}];
   $('panel').close();toast(me?'稍后见！':a.name+' 加入了散步');refresh();
 };
 modal(a.name+'  ·  '+player.name,box);
 playQuote(a);refresh();
}
function pose(a,amount,time,walking){
 const {bones:b,root,shadow}=a;
 const phase=a.step, swing=Math.sin(phase)*amount;
 b.legL.rotation.x=swing*.49;
 b.legR.rotation.x=-swing*.49;
 b.armL.rotation.x=-swing*.47;
 b.armR.rotation.x=swing*.47;
 b.armL.rotation.z=a.wave>0?Math.sin(Math.PI*Math.min(1,a.wave/1.45))*(1.76+.21*Math.cos(time*15)):0;
 b.head.rotation.x=walking?Math.sin(time*2.1+a.frame)*.016+swing*.025:0;
 b.head.rotation.y=walking?Math.sin(time*.97+a.frame)*.045:0;
 if(b.tail)b.tail.rotation.y=Math.sin(time*6)*.48;
 const [x,y,z,rot]=walking?[a.p.x,a.p.y,a.p.z,a.turn]:a.mark;
 const hop=amount*.026*Math.abs(Math.sin(phase));
 root.position.copy(vec(x,y,z+hop));
 root.rotation.y=rot;
 shadow.position.copy(vec(x,y,z+.028));
 shadow.visible=!(Math.abs(x)<1&&y>2.43&&y<6.91);
 root.visible=true;
}
export function tickFamily(dt,p,walk,yaw,dx,dy){
 cycle+=dt;
 if(companion&&(!history.length||dist(history.at(-1),p)>.13))history.push({...p});
 for(const a of family){
   let speed=0;
   if(walk&&dt>0&&!popup()){
     if(a===player){
       a.p={...p};
       speed=Math.hypot(dx,dy);
       if(speed>.0001)a.turn+=wrap(Math.atan2(dx,-dy)-a.turn)*Math.min(1,dt*15);
     }else{
       const old={...a.p},following=a===companion;
       let goal=a.route[a.walkTo],distance=dist(a.p,p);
       if(following){
         while(history.length>1&&dist(a.p,history[0])<.25)history.shift();
         goal=history[0]||p;
         // Walk alongside the player in open spaces. Use their trail at doors and stairs.
         const outside=p.y<-1.32||p.y>10.2||p.x<-11.4||p.x>10;
         const near=outside&&distance<3.2&&history.length<16;
         if(near){
           const side={x:p.x-Math.cos(yaw)*1.18-Math.sin(yaw)*.55,
                       y:p.y+Math.sin(yaw)*1.18-Math.cos(yaw)*.55,z:p.z};
           if(!occluded(side.x,side.y,side.z+.38)){
             goal=side;history=[{...p}];
           }
         }
       }
       a.pause=Math.max(0,(a.pause||0)-dt);
       const paused=following?(goal!==history[0]?dist(a.p,goal)<.15:distance<1.29&&history.length<11):(distance<2.7||a.pause>0);
       if(!paused){
         const d=dist(a.p,goal);
         const t=Math.min(1,(following?3.4:.46)*dt/Math.max(.01,d));
         move(a.p,(goal.x-a.p.x)*t,(goal.y-a.p.y)*t,worldBlocks,doors);
         speed=dist(old,a.p);
         if(!following&&d<.09){a.walkTo=1-a.walkTo;a.pause=2.6}
         if(following&&history.length>64){a.p={...history[history.length-12]};history=history.slice(-11)}
       }
       const turn=paused&&distance<3.5?armAngle(a.p,p):armAngle(a.p,goal);
       a.turn+=wrap(turn-a.turn)*Math.min(1,dt*6);
     }
     a.step+=speed*(6.65/Math.max(.94,a.height));
     a.gait+=((speed>.00015?1:0)-a.gait)*Math.min(1,dt*10);
   }
   if(walk&&a===player&&(!a.spawned||a.spawned!==p)){
     a.p={...p};a.turn=Math.PI-yaw;a.spawned=p;
   }
   pose(a,walk?a.gait:0,cycle,walk);
   a.wave=Math.max(0,a.wave-dt);
 }
}
export function spawnAt(p,yaw){
 player.p={...p};player.turn=Math.PI-yaw;player.spawned=p;player.gait=0;
 if(companion){reset(companion);companion=null;history=[]}
}
export function chase(p,yaw,pitch,eye){
 const h=player.height;
 const pivotZ=eye+h*1.03+.14;
 let length=0,angle=clamp(pitch-.26,-1.14,.67);
 const sx=Math.sin(yaw),sy=Math.cos(yaw);
 const max=1.54+1.05*h;
 if(!firstPerson){
   for(let t=.08;t<=max;t+=.08){
     const x=p.x-sx*t,y=p.y-sy*t;
     // Keep the boom on the bedroom side of an open door.
     if(p.z>3.3&&Math.abs(p.x)>2.07&&Math.abs(x)<2.07)break;
     if(occluded(x,y,pivotZ-Math.tan(angle)*t,.18))break;
     length=t;
   }
 }
 if(length<h*.86+.59){
   // Keep the automatic close-up high enough to see over tables and chairs.
   camera.position.copy(vec(p.x,p.y,eye+(firstPerson?Math.max(.89,h*.86):Math.max(1.46,h*.86))));
   camera.rotation.set(pitch,-yaw,0,'YXZ');
   player.root.visible=false;
 }else{
   camera.position.copy(vec(p.x-sx*length,p.y-sy*length,pivotZ-Math.tan(angle)*length));
   camera.rotation.set(angle,-yaw,0,'YXZ');
 }
 for(const a of family){
   if(a===player)continue;
   const q=vec(a.p.x,a.p.y,a.p.z+a.height*.6);
   const dx=a.p.x-p.x,dy=a.p.y-p.y,behind=-dx*sx-dy*sy;
   if(camera.position.distanceTo(q)<a.height*.49||
      (player.root.visible&&behind>.15&&behind<length+.1&&Math.abs(dx*sy-dy*sx)<.54&&Math.abs(p.z-a.p.z)<1.4))
     a.root.visible=false;
 }
}
