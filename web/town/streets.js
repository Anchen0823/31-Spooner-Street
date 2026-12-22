import { streets, avenues, roadWidth, walkWidth, SHORE, limits } from './plan.js'
const {sin,cos,PI} = Math
const ink='#254151', cream='#fff3d6', metal='#31565b', pine='#51883e'
const curb='#adaeaa', slab='#dbd4c4'
function runs(centers,lo,hi) {
  const cuts=[lo]
  for(const c of [...centers].sort((a,b)=>a-b))cuts.push(c-roadWidth/2,c+roadWidth/2)
  cuts.push(hi)
  const spans=[]
  for(let i=0;i<cuts.length;i+=2)spans.push([cuts[i],cuts[i+1]])
  return spans
}

export function paving(k) {
  const {box,face}=k
  box(0,(SHORE+86)/2,-.4,280,86-SHORE,.56,'#758595')
  const xs=runs(avenues,-140,140), ys=runs(streets,SHORE,86)
  for(const [a,b] of xs)for(const [c,d] of ys) {
    const x=(a+b)*.5,y=(c+d)*.5,w=b-a,h=d-c
    // Road surface is 12cm below the lawns, with a 13cm raised sidewalk.
    box(x,y,-.135,w-.21,h-.21,.27,'#64b45b')
    for(const s of [-1,1]){
      const u=x+s*(w-walkWidth)/2,v=y+s*(h-walkWidth)/2
      box(u,y,-.061,walkWidth,h,.142,slab)
      box(x+s*(w-.095)/2,y,-.07,.14,h+.012,.166,curb)
      if(c<limits.north){
        for(let t=c+2;t<Math.min(40,d);t+=2.35)
          box(u,t,.012,walkWidth,.027,.006,'#9e998f')
      }
      if(c===SHORE && s<0)continue
      box(x,v,-.061,w-2*walkWidth,walkWidth,.142,slab)
      box(x,y+s*(h-.095)/2,-.07,w-.19,.14,.166,curb)
      if(v<limits.north){
        for(let t=a+walkWidth;t<b-walkWidth;t+=2.35)
          box(t,v,.012,.024,walkWidth,.006,'#9e998f')
      }
    }
  }
  // Flat promenade, cobbled shoulders and granite seawall.
  box(0,SHORE+4,-.69,280,8,1.41,'#d0b89b')
  box(0,SHORE+.25,-.72,280,.5,1.5,'#879199')
  for(let x=-90;x<90;x+=1.5)box(x,SHORE+4,.016,.024,7.9,.005,'#aa9484')
  for(let i=1;i<=7;i++)box(0,SHORE+i,.016,179,.025,.005,'#aa9484')
  for(const cx of avenues)for(const cy of streets){
    for(const s of [-1,1])for(let i=-3;i<=3;i++){
      box(cx+i*.88,cy+s*4.9,-.115,.47,2,.01,cream)
      box(cx+s*4.9,cy+i*.88,-.115,2,.47,.01,cream)
    }
  }
  for(let x=-86;x<=86;x+=4) if(avenues.every(a=>Math.abs(a-x)>7))
    box(x,streets[1],-.116,2.15,.115,.008,'#ffdb85')
  for(let i=-3;i<=3;i++)box(i*.88,-47.5,-.114,.47,6.35,.009,cream)
  // Garden paths end at the sidewalks, not at the asphalt.
  for(const [x,y,w,d] of [[-59,-5,4,6],[61,-6,34,4],[58,-22.5,5,7],
       [-58,-30.5,3,23],[-61.75,-31.5,36.5,3],[-8,-31.5,2.6,23],
       [-6,17.8,2,2.1],[10,17,45,1.45]]) {
    box(x,y,.008,w,d,.022,'#e2d3b9')
  }
  // Small storm drains on the original street.
  for(const x of [-18.2,6.2,23.8]){
    box(x,-10.24,-.115,.84,.43,.012,ink)
    for(let i=-5;i<=5;i++)box(x+.071*i,-10.24,-.105,.025,.39,.012,'#506275')
  }
  // Leave the actual step of the original driveway clear.
  face([[-10.65,-10,.018],[-6.25,-10,.018],[-6.25,-8,.018],[-10.65,-8,.018]],'#cecabe')
}

export function tree(k,x,y,s=1) {
  k.cyl(x,y,1.91*s,.28*s,.14*s,3.86*s,'#835439',9)
  k.block(x,y,s*.53,s*.53,3.8*s)
  const hue=Math.sin(x*.4+y*.91)
  for(let j=0;j<5;j++){
    const a=2*PI*j/5+hue
    const u=x+1.14*s*cos(a), v=y+1.14*s*sin(a)
    k.beam([x,y,(1.93+.31*(j%3))*s],[u,v,(3.62+.32*(j%2))*s],.122*s,'#8c5736')
    k.ball(u,v,(4.13+.44*cos(j))*s,1.5*s,1.53*s,1.52*s,j%2?'#43823f':pine)
  }
  k.ball(x,y,5.23*s,2*s,2*s,1.86*s,hue<0?'#669d3e':'#72a13d')
}
export function bench(k,x,y,dir=1) {
  const slat='#bf7242'
  for(const s of [-1,1]){
    k.box(x+s*.91,y,.235,.087,.57,.47,ink)
    k.box(x+s*.91,y+.29*dir,.71,.07,.07,.78,ink,0,-.13*dir)
  }
  for(let i=-1;i<=1;i++){
    k.box(x,y+.186*i,.47,2.29,.17,.1,slat)
    k.box(x,y+(.32+.023*i)*dir,.867+i*.16,2.29,.08,.14,slat,0,-.13*dir)
  }
  k.block(x,y,2.25,.64,1.08)
}
export function streetlight(k,x,y) {
  k.block(x,y,.29,.29,4.4)
  k.cyl(x,y,1.94,.085,.069,3.88,metal,10)
  k.cyl(x,y,.32,.2,.155,.62,metal,10)
  k.cyl(x,y,.66,.188,.114,.11,ink,10)
  k.cyl(x,y,3.73,.135,.245,.19,ink,8)
  k.cyl(x,y,4.135,.21,.33,.64,k.glow('#ffda82'),6)
  for(let i=0;i<6;i++){
    const a=i*PI/3+PI/2
    k.beam([x+cos(a)*.21,y+sin(a)*.21,3.82],[x+cos(a)*.33,y+sin(a)*.33,4.46],.022,metal,5)
  }
  k.cyl(x,y,4.58,.442,.06,.31,metal,6)
  k.ball(x,y,4.795,.096,.096,.11,'#f3b641')
}
function crossing(k,x,y,street,avenue) {
  const green='#15715e'
  k.block(x,y,.145,.145,3.55)
  k.cyl(x,y,1.8,.064,.058,3.6,'#69767b',8)
  for(const [title,a,z] of [[street,0,3.39],[avenue,PI/2,2.91]]){
    k.box(x,y,z,2.68,.094,.48,cream,a)
    for(const rot of [a,a+PI])
      k.sign(x+.055*sin(rot),y-.055*cos(rot),z,2.61,.419,title,green,'#ffffff',rot)
  }
}
export function furniture(k) {
  for(const x of avenues)for(const y of streets){
    crossing(k,x-4.13,y+4.14,y===streets[0]?'SPOONER ST':'BAY AVE',x<0?'SCHOOL RD':'TOWN HALL RD')
    streetlight(k,x+4.24,y-4.24)
  }
  for(const x of [-73,-49,-17,13,46,66,78]){
    streetlight(k,x,-9.57)
    streetlight(k,x-2,-51.51)
  }
  for(const x of [-31,30,-71,49,68])streetlight(k,x,-17.54)
  for(const x of [-76,-56,-27,-11,11,27,56,76]) {
    streetlight(k,x,-60.47)
    bench(k,x+(x<0?2.3:-2.3),-54.09)
  }
  for(const s of [-1,1]){
    for(let i=0;i<33;i++) {
      const u=s*(3+i*2.5)
      k.cyl(u,-60.82,.49,.063,.062,.99,metal,8)
      for(const z of [.37,.95]) k.box(u+s*1.25,-60.82,z,2.5,.06,.07,metal)
    }
    k.block(s*43,-60.82,80,.12,1.04)
  }
}

export function outskirts(k) {
  for (const s of [-1,1]){
    for(let j=0;j<=19;j++) {
      const y=-54+4.9*j
      k.ball(91*s,y,1.55,6.6,5.4,4.3+1.8*sin(j*2.62),j%2?'#417f50':'#548c4d')
      if(j%3===0)k.ball(109*s,y,0,17,16,10+4*sin(j*1.5),'#82b79b')
    }
  }
  for(let i=-19;i<=19;i++){
    k.ball(i*5,40,1.9,6,5.6,3.93+sin(i*2.56),i%2?'#468746':'#518a46')
    if(i%3===0) k.ball(i*5,72,0,24,18,9+3*cos(i),'#79b4a0')
  }
  // Beyond the last street, vary the roofline with distant apartment blocks.
  for(const s of [-1,1])for(let i=0;i<9;i++){
    const h=11+6*sin(i*1.69+s),x=s*(97+3*cos(i)),y=-40+i*10
    k.box(x,y,h*.5,8,8,h,['#9eb6ca','#c2abb6','#dcc9aa'][i%3])
    k.box(x,y,h,8.4,8.4,.47,'#718fa4')
    for(let j=0;j<4;j++)for(let z=4;z<h-1;z+=1.8)
      k.box(x-s*4.045,y-2.8+j*1.85,z,.1,.92,1,'#67859c')
  }
}
