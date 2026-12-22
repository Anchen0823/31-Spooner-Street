import {voices} from './voices.js';

export const $=id=>document.getElementById(id);
const paths={
 sun:'<circle cx="12" cy="12" r="5"/><path d="M12 2v1m0 18v1M2 12h1m18 0h1M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1"/>',
 moon:'<path d="M20 15A9 9 0 0 1 9 3a9 9 0 1 0 11 12Z"/>',
 sound:'<path d="M3 9v6h4l5 4V5L7 9ZM16 8a6 6 0 0 1 0 8m3-11a10 10 0 0 1 0 14"/>',
 mute:'<path d="M3 9v6h4l5 4V5L7 9ZM16 9l6 6m0-6-6 6"/>',
 voice:'<path d="M3 10v4m4-9v14m5-17v20m5-15v10m4-7v4" stroke-width="2.6"/>',
 full:'<path d="M4 9V4h5m6 0h5v5m0 6v5h-5M4 15v5h5"/>',
 close:'<path d="m6 6 12 12M6 18 18 6"/>',
 help:'<path d="M8 8a4.1 4.1 0 1 1 6 3.6c-1.1.5-2 1.2-2 2.9M12 19h.01" stroke-width="3"/>',
 walk:'<circle cx="14" cy="4" r="2" fill="currentColor"/><path d="m5 13 2-4 5-1 4 4h3m-7-4-2 6 5 3 1 5M10 14l-2 5-4 2"/>',
 mouse:'<rect x="5" y="2" width="14" height="20" rx="7"/><path d="M12 6v4"/>',
 map:'<path d="m2 6 7-3 6 3 7-3v15l-7 3-6-3-7 3Zm7-3v15m6-12v15"/>',
 home:'<path d="m2 11 10-8 10 8m-17-1v11h5v-7h4v7h5V10"/>'
};
export function icon(name){
 return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+paths[name]+'</svg>';
}
document.querySelectorAll('[data-i]').forEach(el=>el.insertAdjacentHTML('afterbegin',icon(el.dataset.i)));
const coarse=matchMedia('(pointer:coarse)').matches;
if(coarse)$('hint').textContent='单指旋转视角　·　双指缩放';
if(!document.fullscreenEnabled)$('full').hidden=true;
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
let notification;
export function toast(text){
 $('toast').textContent=text;
 clearTimeout(notification);
 notification=setTimeout(()=>$('toast').textContent='',2100);
}
export function modal(title,content){
 $('panel').querySelector('h2').textContent=title;
 $('body').replaceChildren();
 if(typeof content==='string')$('body').innerHTML=content;
 else $('body').append(content);
 $('panel').showModal();
}
$('close').onclick=()=>$('panel').close();
$('panel').onclick=e=>{if(e.target===$('panel')&&!e.target.matches(':hover'))$('panel').close()};
$('help').onclick=()=>modal('漫游指南',
 '<p><b>圆蛤镇 · 斯普纳街 31 号</b>　点头像选好角色即可进入前院。点「开始漫游」可直接使用当前角色。选角时镜头保持固定。</p>'+
 '<p><b>自由走动</b>　'+(coarse?'用左下摇杆移动，拖动右侧画面转头。':'用 WASD 或方向键走动，移动鼠标环视，按住 Shift 快走。Q 和 R 也能转头。按 Esc 释放鼠标，点击画面继续环视。')+'进门后沿楼梯直走就能上楼。</p>'+
 '<p><b>逛圆蛤镇</b>　在门口背对红门，左转去蛤蜊酒吧和影院，右转去高中和公园。沿任一条横穿斯普纳街的路往南走，都能到海边。地图可直达地标和各房间。</p>'+
 '<p><b>近距离互动</b>　朝向门、电视或钢琴等物件，点击黄色按钮或按 E。街区新建筑开放外景，试试门口的点唱机和钟楼。</p>'+
 '<p><b>角色原声</b>　按 F 或点「原声」听当前角色的英文台词。和家人聊天、点「再聊一句」时也会播放。中文对话独立编写，右上角喇叭可静音。</p>'+
 '<p><b>和家人散步</b>　面向家人互动，选择「一起走」邀请对方跟随。切换角色或用地图传送时结束同行。按 C 选角色，V 切换视角，M 打开地图。狭窄位置会自动切到第一人称。</p>'+
 '<p>《恶搞之家》非官方 3D 漫游 · <a href="https://github.com/Anchen0823/31-Spooner-Street" target="_blank" rel="noreferrer">Blender 工程与参考资料</a></p>');
let audio,enabled=true;
const speaker=new Audio(),played=new Map(),oscillators=new Set();
const embedded=JSON.parse($('voiceData')?.textContent||'{}');
export function stopQuote(){
 speaker.pause();
}
export function playQuote(a,manual=false){
 const lines=voices[a.id];
 if(!enabled||!lines?.length){
   if(manual)toast(enabled?'暂无这位角色的原声':'已静音，可点右上角喇叭开启声音');
   return;
 }
 const i=played.get(a.id)||0, file=a.id+'-'+i+'.mp3';
 played.set(a.id,(i+1)%lines.length);
 // One channel for dialogue. Replacing src aborts any pending earlier play.
 speaker.src=embedded[file]||'./web/voices/'+file;
 if(manual)toast(a.name+' · '+lines[i]);
 speaker.play().catch(e=>{
   if(e.name!=='AbortError'&&enabled)toast('原声未能播放，请点击「原声」重试');
 });
}
export function tone(freq,duration=.21,delay=0,wave='sine',gain=.08){
 if(!enabled||!window.AudioContext)return;
 audio??=new AudioContext();
 if(audio.state==='suspended')audio.resume();
 const o=audio.createOscillator(),g=audio.createGain();
 oscillators.add(o);
 o.onended=()=>oscillators.delete(o);
 const start=audio.currentTime+delay;
 o.type=wave;o.frequency.value=freq;
 g.gain.setValueAtTime(0,start);
 g.gain.linearRampToValueAtTime(gain,start+.009);
 g.gain.exponentialRampToValueAtTime(.0001,start+duration);
 o.connect(g);g.connect(audio.destination);o.start(start);o.stop(start+duration+.01);
}
$('sound').onclick=()=>{
 enabled=!enabled;
 if(!enabled){
   stopQuote();
   for(const o of oscillators)o.stop();
 }
 $('sound').setAttribute('aria-pressed',enabled);
 $('sound').innerHTML=icon(enabled?'sound':'mute');
 tone(520);toast(enabled?'声音已开启':'已静音');
};
export function sound(id,on){
 if(id==='bell'){tone(783.99,.96);tone(622.25,1.29,.36);return}
 if(id==='typewriter'){for(let i=0;i<8;i++)tone(160+i%3*55,.055,i*.091,'square',.03);tone(1200,.46,.8);return}
 const notes=({piano:[261.63,329.63,392,493.88,523.25,392,440,349.23,392,261.63],coffee:[142,178,187,158,215,740],
   tv:[790,1046],mobile:[1096,1319,1568,2093]})[id];
 if(id==='car'){tone(311,.55,0,'triangle',.16);tone(392,.55,0,'square',.043)}
 else if(notes)notes.forEach((f,i)=>tone(f,.56,i*.128,id==='coffee'?'triangle':'sine'));
 else {tone(on?243:187,.13,0,'triangle');tone(on?428:131,.19,.09,'triangle')}
}
