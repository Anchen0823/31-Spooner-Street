import { bench, tree, streetlight } from './streets.js'

const {sin,cos,PI} = Math
const cream='#ffe3aa', bronze='#387f72', dark='#244951', white='#fafff6'

function fountain(k) {
  const blue='#52c9e1', foam='#b3f5f7'
  const rim='#dbb489', shade='#b98f71'
  k.cyl(0,0,.12,2.55,2.52,.24,shade,32)
  k.cyl(0,0,.36,2.31,2.39,.43,rim,32)
  k.cyl(0,0,.59,2.46,2.46,.16,cream,32)
  k.cyl(0,0,.68,2.19,2.19,.05,blue,32)
  k.block(0,0,4.1,4.1,.71)
  k.cyl(0,0,1.19,.38,.23,1.2,bronze)
  for (const [z,r] of [[1.6,1.28],[2.52,.8]]) {
    k.cyl(0,0,z,.25,r,.4,bronze,24)
    k.cyl(0,0,z+.21,r+.045,r+.045,.083,cream,24)
    k.cyl(0,0,z+.264,r-.07,r-.05,.04,blue,24)
    k.cyl(0,0,z+.625,.195,.112,.72,bronze)
    for (let i=0;i<10;i++) {
      const a=i*PI*.2
      const pos=t=>[(r-.12+t*.59)*cos(a),(r-.12+t*.59)*sin(a),z+.265+.61*t-1.74*t*t]
      for(let j=0;j<5;j++)k.beam(pos(j/5),pos((j+1)/5),.041,foam,5)
      k.ball(...pos(1),.21,.16,.097,foam)
    }
  }
  // A gold scallop surmounts the two basins.
  for(let i=-4;i<=4;i++){
    const a=i*.265
    k.beam([0,0,3.39],[.77*sin(a),0,3.39+.77*cos(a)],.098,i%2?'#f5ac44':'#ffd167')
  }
  k.ball(0,-.05,3.39,.23,.17,.19,white)
}

function gazebo(k,x,y) {
  k.cyl(x,y,.025,3.2,3.18,.06,'#c68b5f',8)
  const ring=(i,z,r=2.87)=>[x+r*cos((i+.5)*PI/4),y+r*sin((i+.5)*PI/4),z]
  for (let i=0;i<8;i++){
    const [a,b]=ring(i,0)
    k.cyl(a,b,1.65,.137,.11,3.25,white,8)
    k.cyl(a,b,.275,.211,.182,.56,cream,8)
    k.block(a,b,.29,.29,3.2)
    k.beam(ring(i,3),ring(i+1,3),.153,white)
    k.beam(ring(i,2.25),ring(i+.25,3),.065,white)
    k.beam(ring(i,2.25),ring(i-.25,3),.065,white)
  }
  k.cyl(x,y,3.24,3.53,3.53,.23,cream,8)
  k.cyl(x,y,4.13,3.65,.53,1.64,bronze,8)
  k.cyl(x,y,5.26,.49,.44,.69,white,8)
  k.cyl(x,y,5.91,.81,.05,.72,dark,8)
  k.ball(x,y,6.27,.115,.115,.15,'#ffbb38')
}

export function park(k) {
  k.cyl(0,0,.007,5.6,5.6,.036,'#d5b790',36)
  k.cyl(0,0,.014,5.31,5.31,.036,'#efdab3',36)
  fountain(k)
  gazebo(k,-11,5)
  for(const s of [-1,1]){
    for(const j of [-1,1]){
      bench(k,s*4.3,j*4.34,j)
      streetlight(k,s*6.8,j*2.2)
      tree(k,s*11,j*9,1.24)
      tree(k,s*16,j*5.8,1.08)
      for(let i=0;i<17;i++){
        const x=s*(3.2+i*.37),y=j*(6.55+.31*cos(i*1.7))
        k.ball(x,y,.16,.43,.36,.26,i%3?'#387944':'#5d9945')
        k.ball(x,y,.394,.134,.123,.11,['#fff0c2','#ff9471','#ffc343'][i%3])
      }
    }
  }
  // A small children's swing set.
  const x=8.76,y=4.76
  for(const s of [-1,1])for(const j of [-1,1])
    k.beam([x+s*2.58,y+j*1.28,0],[x+s*2.26,y,3.1],.1,'#c94737')
  k.beam([x-2.6,y,3.1],[x+2.6,y,3.1],.114,'#f6ad38')
  for(const s of [-1,1]){
    for(const j of [-1,1])
      k.beam([x+s+j*.41,y,3.1],[x+s+j*.41,y-.12,.62],.026,dark)
    k.box(x+s,y-.12,.58,.94,.38,.087,dark)
  }
  k.block(x,y,5.1,1.77,3.2)
}
