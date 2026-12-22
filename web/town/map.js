import { avenues, destinations, streets, SHORE } from './plan.js'
import { modal } from '../ui.js'

const art={
  school:'<path fill="#e07752" d="M4 23h48v21H4z"/><path fill="#fff0bc" d="M17 43V21l11-9 11 9v22M24 43V31h8v12"/><path fill="#ea4744" d="M28 12V2l12 4-12 2"/><path d="M9 30h3m-3 6h3m32-6h3m-3 6h3"/><circle cx="28" cy="23" r="4" fill="white"/>',
  clam:'<path fill="#ff8270" d="M28 45 5 29Q-2 18 8 16Q6 6 18 9Q29-3 38 9Q50 6 48 16Q58 18 51 29Z"/><path d="m10 18 14 20-5-26m18 0-5 26 14-20M28 9v27" fill="none"/><circle cx="28" cy="38" r="7" fill="#fff6b1"/>',
  cinema:'<path fill="#e34d47" d="M9 14h38v30H9z"/><path fill="#ffe180" d="m28 1 4 7 9 1-6 6 1 9-8-5-8 5 1-9-6-6 9-1Z"/><path fill="#fff6cb" d="M4 21h48v12H4z"/><path d="M11 27h34M28 34v9"/>',
  hall:'<path fill="#489e91" d="M14 24Q13 6 28 6q15 0 14 18M28 6V2"/><path fill="#fff6d4" d="M7 25h42v18H7zM28 13l24 12H4Z"/><path d="M15 26v16m9-16v16m8-16v16m9-16v16M4 44h48"/>',
  park:'<path fill="#ffcc79" d="M23 22h9v20h-9z"/><path fill="#67b666" d="M18 34a11 11 0 0 1-6-21Q18 0 30 6q12-4 14 11c14 8 3 22-9 17q-11 5-17 0Z"/><path d="M28 43V27l-7-6m7 7 8-10" fill="none"/>',
  pier:'<path fill="#fff9de" d="M17 42l5-25h12l5 25Z"/><path fill="#ed4d42" d="m19 31 2-7h14l2 7Z"/><path fill="#ffdf59" d="M21 18V9h14v9Z"/><path fill="#ef5242" d="M28 1 16 10h24Z"/><path d="M4 42q6 6 12 0 6 6 12 0 6 6 12 0 6 6 12 0" fill="none"/>'
}
const house=color=>'<path fill="'+color+'" d="M8 22h40v21H8z"/><path fill="#315c67" d="M4 23 14 8h28l10 15Z"/><path fill="#e64839" d="M23 43V29h10v14"/><path fill="white" d="M13 28h5v8h-5zm25 0h5v8h-5z"/>'
const W=680,H=394
const X=x=>W/2+x*3.8, Y=y=>116-y*3.2
const names={school:'高中',cinema:'影院',park:'公园',pier:'灯塔码头'}
function drawTown(pos,navigate) {
  const map=document.createElement('div')
  map.className='atlas'
  const road=avenues.map(x=>'M'+X(x)+' 0V'+Y(streets[1])).join('')+
             streets.map(y=>'M0 '+Y(y)+'H'+W).join('')
  const trees=[[42,36],[64,45],[176,90],[161,116],[267,25],[298,19],[451,33],[549,17],
               [35,225],[61,203],[146,195],[233,233],[377,204],[443,193],[639,243],[533,231]]
  const shoreline=Y(SHORE)
  map.innerHTML=`<svg class="terrain" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true">
    <rect width="680" height="394" fill="#a6d886"/>
    <rect y="177" x="212" width="254" height="72" rx="9" fill="#d6e6a4"/>
    <rect y="${shoreline-28}" width="680" height="32" fill="#ffdd9d"/>
    <rect y="${shoreline}" width="680" height="100" fill="#68c7ed"/>
    <path d="M340 ${shoreline-18}v71" stroke="#ac7552" stroke-width="21"/>
    <path d="M340 ${shoreline-18}v71" stroke="#f5c685" stroke-width="17" stroke-dasharray="5 1"/>
    <path d="M32 345q11 9 22 0t22 0t22 0m51 26q11 9 22 0t22 0m287-21q11 9 22 0t22 0m66 17q11 9 22 0t22 0" stroke="#bfebff" stroke-width="4" fill="none"/>
    <path d="${road}" stroke="#8abe85" stroke-width="32" stroke-linecap="round"/>
    <path d="${road}" stroke="#fff9e4" stroke-width="27" stroke-linecap="round"/>
    <path d="${road}" stroke="#edd6ae" stroke-width="2" stroke-dasharray="7 7"/>
    <path d="M310 168v85" stroke="#fff9e4" stroke-width="10"/>
    ${trees.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="11" stroke="#64ac67" stroke-width="3" fill="#7ac369"/>`).join('')}
    ${[234,268,346,381,416].map((x,i)=>`<rect x="${x}" y="187" width="25" height="19" rx="3" fill="${['#ffaf93','#ffca92','#b4bbde'][i%3]}" stroke="#ecf3bc" stroke-width="3"/>`).join('')}
    <g fill="#506e72" font-size="15" font-weight="900" text-anchor="middle" letter-spacing="3">
       <text x="340" y="${Y(streets[0])+5}">斯普纳街</text><text x="340" y="${Y(streets[1])+5}">海湾大道</text>
    </g>
    <g fill="#23445b" transform="translate(647 24)"><path d="M0 -13 7 6 0 1-7 6Z"/><text text-anchor="middle" y="23" font-size="16">N</text></g>
  </svg>`
  const palette={home:'#ffd258',joe:'#f8d3b2',q:'#93d4ee'}
  for(const {id,label,x,y,room} of destinations){
    const b=document.createElement('button')
    b.className='landmark'
    b.setAttribute('aria-label',label)
    b.title=label
    b.style.left=((X(x)+(id==='clam'?-15:id==='cinema'?10:0))/W*100)+'%'
    b.style.top=((Y(y)+(y>=-6?-35:id==='hall'?15:id==='pier'?-15:0))/H*100)+'%'
    b.innerHTML='<svg viewBox="0 0 56 49" stroke="#182e49" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.6" aria-hidden="true">'+
      (art[id]||house(palette[id]||'#fff2cc'))+'</svg><b>'+(names[id]||label)+'</b>'
    b.onclick=()=>navigate(room)
    map.append(b)
  }
  if(pos){
    const dot=document.createElement('span')
    dot.className='here'
    dot.style.left=X(pos.x)/W*100+'%'
    dot.style.top=Y(pos.y)/H*100+'%'
    map.append(dot)
  }
  return map
}

export function openAtlas(pos,rooms,navigate) {
  const menu=document.createElement('div')
  menu.className='map-menu'
  menu.innerHTML='<div class="tabs"><button>圆蛤镇</button><button>房间地图</button></div><section></section>'
  const [town,house]=menu.querySelectorAll('button'), page=menu.querySelector('section')
  function select(outdoor) {
    town.setAttribute('aria-pressed',outdoor)
    house.setAttribute('aria-pressed',!outdoor)
    page.replaceChildren()
    if(outdoor){
      const note=document.createElement('div')
      note.className='map-note'
      note.innerHTML=(pos?'<span><i></i> 你在这里</span>':'')+'点地标直达 · 新建筑可在门口互动'
      page.append(drawTown(pos,navigate),note)
      return
    }
    for(const [title,i,n] of [['室外与附楼',0,3],['一层',3,9],['二层',9,15]]){
      const h=document.createElement('h3');h.textContent=title;page.append(h)
      const grid=document.createElement('div');grid.className='choices';page.append(grid)
      for(const room of rooms.slice(i,n)){
        const b=document.createElement('button');b.textContent=room[0]
        b.onclick=()=>navigate(room);grid.append(b)
      }
    }
  }
  town.onclick=()=>select(true)
  house.onclick=()=>select(false)
  select(!pos||pos.y<0||pos.y>10||pos.x< -11||pos.x>9.5)
  modal('漫游地图',menu)
}
