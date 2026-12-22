// World coordinates match the Blender yard. Each lot owns its origin,
// local map stops [id, label, x, y, lookX, lookY, lookHeight] and prompts
// [id, verb, x, y, toast, melody]. The geometry uses the same local axes.
export const GROUND = -.28
export const SHORE = -61
export const limits = {west:-80, east:80, north:32}
export const avenues = [-38,38]
export const streets = [-13.5,-47.5]
export const roadWidth = 7
export const walkWidth = 2
export const lots = [
  {id:'homes', origin:[0,0], stops:[
    ['home','格里芬家',0,-6,0,0,1.84],
    ['joe','乔家',-24,-9,-25,0,3.7],
    ['q','Q 哥家',21,-9,22,1,4.1]
  ], actions:[
    ['joeBell','按乔家的门铃',-25.4,.1,'乔家门口传来两声铃响。',[660,523]],
    ['qBell','按 Q 哥家的门铃',21.89,-.12,'门铃响了，屋里没人应门。',[659,830,988]]
  ]},
  {id:'school',origin:[-59,-2],stops:[
    ['school','詹姆斯伍兹高中',2,-15.8,0,0,7.35]
  ],actions:[
    ['schoolBell','敲响放学铃',0,-.5,'放学了！下一站，海边。',[988,784,880,659,659,880,988,784]]
  ]},
  {id:'shops',origin:[52,-4],stops:[
    ['clam','蛤蜊酒吧',-2.5,-10,0,.3,4.8],
    ['cinema','里亚托影院',17.7,-11.35,19.5,0,5.84]
  ],actions:[
    ['jukebox','听点唱机',0,-.35,'♪　酒吧里的爵士乐传到了街上。',[294,370,440,523,494,440,370,392,415,440,294]],
    ['scoops','买个甜筒',10.5,-.35,'今日口味 · 海盐焦糖',[523,784,988,1047]],
    ['movie','查看今日排片',19.5,-.35,'《巨蛤来袭》　14:00  /  17:00  /  20:00',[392,523,659,784]]
  ]},
  {id:'park',origin:[-58,-31.5],stops:[
    ['park','圆蛤公园',-2,-9,0,0,3.6]
  ],actions:[
    ['coin','向喷泉许愿',0,-1.9,'硬币落进了水里。愿望保密！',[1175,1760,1319,2349]]
  ]},
  {id:'hall',origin:[58,-26],stops:[
    ['hall','市政厅',3,14.5,0,0,7.15]
  ],actions:[
    ['chime','敲响钟楼',0,.75,'钟声穿过了整个街区。',[392,330,349,262]]
  ]},
  {id:'harbor',origin:[0,SHORE],stops:[
    ['pier','灯塔码头',1.4,6.4,0,-15,6.8]
  ],actions:[
    ['horn','拉响雾笛',0,-13.1,'远处的渔船也回了一声。',[147,110]]
  ]}
]
export function inTown(x,y) {
  return x>=limits.west && x<=limits.east && y<=limits.north &&
    (y>=SHORE+.24 || (Math.abs(x)<=2.51 && y>=SHORE-17.24))
}
export function streetLevel(x,y) {
  const d = Math.min(...avenues.map(a=>Math.abs(x-a)), ...streets.map(b=>Math.abs(y-b)))
  if (d<roadWidth/2) return -.4
  if (d<=roadWidth/2+walkWidth || y<-51) return -.27
  return GROUND
}
export const destinations = lots.flatMap(({origin:[x,y],stops})=>
  stops.map(([id,label,px,py,u,v,h])=>({
    id,label,x:x+u,y:y+v,room:[label,x+px,y+py,id==='home'?-.196:streetLevel(x+px,y+py),x+u,y+v,GROUND+h]
  })))
export const townActions = lots.flatMap(({origin:[x,y],actions})=>
  actions.map(([id,verb,u,v,message,notes])=>({
    id,verb,pos:[x+u,y+v,GROUND+1.22],radius:3.4,message,notes
  })))

export function neighborhood(x,y,yaw) {
  if (y<-52) return Math.abs(x)<4?'灯塔码头':'海滨步道'
  if (y<=-43) return '海湾大道'
  // Across Spooner Street, name the landmark being viewed from the curb.
  const north=y>=-8 || (y>=-19 && Math.cos(yaw)>.72)
  const south=y<=-19 || (y<=-8 && Math.cos(yaw)<-.72)
  if (x<-43) return north?'詹姆斯伍兹高中':south?'圆蛤公园':'斯普纳街'
  if (x>43) {
    if (north) return x<60?'蛤蜊酒吧':x<66?'冰激凌店':'里亚托影院'
    return south?'市政厅':'斯普纳街'
  }
  if (Math.abs(x)>=33) return x<0?'学院路':'市政路'
  if (y<-19) return '海湾住宅区'
  if (y<-8 && (!north||Math.abs(x)<=15)) return '斯普纳街'
  if (y>15) return '北山巷'
  if (x<-15) return '乔家'
  if (x>15) return 'Q 哥家'
  return y>=9?'后院':'前院'
}
