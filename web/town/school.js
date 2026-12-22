// Brick classroom wings flank the projecting entrance. In local coordinates
// the pavement is z=0 and the axis of the front doors is x=y=0.
const cream='#ffe5b4', stone='#e7b985', brick='#c25b43', rust='#9b4239';
const navy='#21374d', slate='#304861', copper='#318382', gold='#ffbc43';
const sky='#88c7d9', white='#fff6d7', pi=Math.PI;

// The same double-hung classroom windows wrap around all four elevations.
function classrooms(k,x,y,angle,bays,pitch){
 const c=Math.cos(angle),s=Math.sin(angle);
 const xy=(u,v)=>[x+u*c-v*s,y+u*s+v*c];
 const trim=(u,v,z,w,d,h,col)=>k.box(...xy(u,v),z,w,d,h,col,angle);
 for(let i=0;i<bays;i++){
   const center=(i-(bays-1)/2)*pitch;
   for(const z of [2.13,5.65]){
     const w=pitch*.704;
     trim(center,-.054,z,w+.154,.14,2.43,cream);
     trim(center,-.13,z,w,.086,2.278,navy);
     for(const side of [-1,1]){
       const u=center+side*w*.243;
       trim(u,-.183,z,w*.448,.047,2.117,k.glow(sky));
       trim(u,-.215,z+.706,w*.449,.025,.654,'#5e98b6');
       const b=u-.14*w;
       k.face([[...xy(b,-.239),z-.75],[...xy(b+.104,-.239),z-.75],
         [...xy(b+.53,-.239),z+.293],[...xy(b+.426,-.239),z+.293]],'#d3edec');
     }
     trim(center,-.252,z+.403,w,.083,.077,navy);
     trim(center,-.138,z-1.21,w+.39,.358,.146,stone);
     trim(center,-.12,z+1.2,w+.291,.296,.167,cream);
     for(const side of [-1,1]){
       const u=center+side*(pitch/2-.143);
       for(const dz of [-.85,.15,.78])
         trim(u,-.025,z+dz,.219,.071,.128,rust);
     }
   }
 }
}

function wing(k,side){
 const x=side*9.25;
 k.box(x,7.75,3.74,9.5,12.5,7.48,brick);
 k.block(x,7.75,9.86,12.91,8.01);
 for(const [z,h,out,color] of [[.28,.56,.095,stone],[.615,.116,.186,cream],
   [3.9,.132,.116,stone],[7.13,.177,.115,rust],[7.32,.152,.221,stone],
   [7.533,.29,.368,cream],[7.749,.155,.414,slate]]){
   k.box(x,7.75,z,9.5+out,12.5+out,h,color);
 }
 for(const y of [1.534,13.974]){
   k.box(side*13.888,y,3.884,.389,.385,6.379,rust);
   for(const z of [.821,3.917,6.977])k.box(side*13.888,y,z,.475,.486,.225,cream);
 }
 classrooms(k,x,1.5,0,3,3.017);
 classrooms(k,side*14,7.75,side*pi/2,4,2.94);
 classrooms(k,x,14,pi,3,3.017);
 // Roof access and ventilation plant visible from above and from the side.
 const u=side*9.87;
 k.box(u,11.48,8.174,2.336,2.436,.846,'#809397');
 k.box(u,11.48,8.63,2.528,2.636,.128,'#aec1b6');
 for(let i=0;i<4;i++)k.box(u,10.229,7.991+i*.153,2.056,.071,.072,slate);
 for(const y of [6.86,8.345]){
   k.cyl(side*7.91,y,8.108,.278,.278,.75,'#99aeb0',10);
   k.cyl(side*7.91,y,8.546,.421,.215,.22,slate,10);
 }
}

function doorway(k){
 const h=2.606;
 const arch=(r,a,y)=>[r*Math.cos(a),y,h+r*Math.sin(a)];
 k.box(0,-.088,h*.5,4.3,.21,h,navy);
 // A semicircular fanlight in a ring of wedge-shaped limestone blocks.
 for(let i=0;i<17;i++){
   const a=pi*i/17,b=pi*(i+1)/17;
   k.face([[0,-.206,h],arch(1.844,a,-.206),arch(1.844,b,-.206)],k.glow('#51839a'));
   k.face([arch(1.844,a,-.206),arch(2.19,a,-.206),arch(2.19,b,-.206),
     arch(1.844,b,-.206)],navy);
   const r=i===8?2.318:2.163,inner=i===8?1.726:1.865;
   const y=i===8?-.409:-.34;
   const front=[arch(inner,a+.009,y),arch(r,a+.005,y),arch(r,b-.005,y),arch(inner,b-.009,y)];
   k.face(front,i%2?stone:cream);
   for(const [p,q] of [[0,3],[1,2]])k.face([front[p],front[q],
     [front[q][0],0,front[q][2]],[front[p][0],0,front[p][2]]],stone);
 }
 for(let i=1;i<8;i++)k.beam([0,-.253,h],arch(1.852,i*pi/8,-.253),.042,navy);
 k.beam([0,-.254,h],[0,-.353,h],.31,navy,20);
 k.beam([0,-.359,h],[0,-.401,h],.223,gold,20);
 for(const s of [-1,1]){
   k.box(s*1.995,-.172,1.295,.351,.343,2.59,cream);
   k.box(s*1.983,-.191,.243,.447,.418,.484,stone);
   k.box(s*1.987,-.204,h,.524,.428,.203,stone);
   k.box(s*1.542,-.219,1.417,.383,.067,1.987,k.glow(sky));
   for(const z of [.861,1.412,1.964])k.box(s*1.542,-.266,z,.429,.051,.062,navy);
   const x=s*.643;
   k.box(x,-.217,1.243,1.233,.122,2.484,'#ab4932');
   k.box(x,-.289,1.763,.985,.085,1.195,navy);
   k.box(x,-.341,1.763,.841,.054,1.069,k.glow(sky));
   k.box(x,-.382,1.763,.061,.084,1.089,navy);
   k.box(x,-.291,.56,.975,.08,.664,rust);
   k.box(x,-.352,.56,.823,.072,.536,'#c05e3d');
   k.box(x,-.366,1.027,1.077,.127,.138,gold);
   k.box(x,-.301,.108,1.163,.095,.126,stone);
   // Brass sconces connect the entry arch to the fluted corner piers.
   const u=s*2.912;
   k.box(u,-.128,2.215,.164,.269,.609,navy);
   k.cyl(u,-.305,2.173,.179,.224,.518,k.glow('#ffdf79'),6);
   k.cyl(u,-.305,2.512,.293,.068,.191,navy,6);
   k.cyl(u,-.305,1.865,.074,.18,.142,gold,6);
 }
 k.box(2.501,-.08,1.315,.245,.162,.411,navy);
 k.beam([2.501,-.159,1.315],[2.501,-.223,1.315],.083,gold,12);
}

function clock(k){
 const h=9.764;
 for(const [r,y,col] of [[1.014,-.262,navy],[.942,-.313,gold],[.867,-.355,white]])
   k.beam([0,y+.067,h],[0,y,h],r,col,40);
 for(let i=0;i<12;i++){
   const a=i*pi/6;
   k.box(.731*Math.sin(a),-.381,h+.731*Math.cos(a),.063,.067,i%3?.112:.191,navy,0,0,a);
 }
 k.beam([0,-.443,h],[-.371,-.443,h+.225],.058,navy);
 k.beam([0,-.443,h],[.505,-.443,h+.327],.041,navy);
 k.beam([0,-.451,h],[0,-.531,h],.085,rust,12);
}

function belfry(k){
 const y=1.786;
 k.box(0,y,10.976,3.352,3.226,1.648,cream);
 k.box(0,y,11.704,3.634,3.517,.211,copper);
 for(const x of [-1.414,1.414])for(const dy of [-1.335,1.335]){
   k.box(x,y+dy,12.956,.289,.289,2.408,cream);
   for(const z of [11.95,14.072])k.box(x,y+dy,z,.421,.421,.249,stone);
 }
 k.box(0,y,13.827,2.906,.294,.207,navy);
 k.cyl(0,y,13.576,.133,.133,.451,rust);
 // Multiple tapered courses give the bell its waist, flare, lip and clapper.
 for(const [z,b,t,h,col] of [[13.289,.517,.367,.226,gold],[12.855,.641,.517,.644,'#ea9226'],
   [12.413,.865,.641,.255,gold],[12.267,.903,.903,.112,'#cc6f24']])
   k.cyl(0,y,z,b,t,h,col,24);
 k.ball(0,y,12.167,.173,.181,.194,navy);
 k.box(0,y,14.266,3.66,3.553,.27,cream);
 k.box(0,y,14.45,3.922,3.827,.148,navy);
 const corners=[[-1.965,y-1.92],[1.965,y-1.92],[1.965,y+1.92],[-1.965,y+1.92]];
 for(let i=0;i<4;i++){
   const p=[...corners[i],14.514],q=[...corners[(i+1)%4],14.514],apex=[0,y,15.826];
   k.face([p,q,apex],copper);
   k.beam(p,apex,.052,navy);
 }
 k.cyl(0,y,15.956,.08,.058,.468,navy);
 k.ball(0,y,16.196,.143,.143,.16,gold);
}

export function school(k){
 wing(k,-1);
 wing(k,1);
 k.box(0,7,4.311,9,14,8.622,brick);
 k.block(0,6.943,9.15,14.583,11.38);
 for(const s of [-1,1]){
   const x=s*4.057;
   k.box(x,-.087,4.124,.702,.218,8.248,cream);
   for(const dx of [-.18,0,.18])k.box(x+dx,-.206,4.129,.057,.064,7.092,stone);
   for(const z of [.268,8.007])k.box(x,-.139,z,.858,.319,.536,stone);
 }
 doorway(k);
 // A navy name tablet over the arch keeps both lines legible from the street.
 k.box(0,-.164,5.649,8.224,.325,1.398,navy);
 k.box(0,-.323,5.649,8.098,.064,1.287,gold);
 k.box(0,-.381,5.649,7.956,.079,1.178,navy);
 k.sign(0,-.45,5.862,6.473,.714,'JAMES WOODS',null,white);
 k.sign(0,-.45,5.318,6.277,.378,'REGIONAL HIGH SCHOOL',null,gold);
 for(const x of [-2.21,0,2.21]){
   k.box(x,-.089,7.289,1.821,.225,1.536,cream);
   k.box(x,-.223,7.289,1.658,.085,1.39,navy);
   for(const dx of [-.393,.393])k.box(x+dx,-.273,7.289,.723,.071,1.25,k.glow(sky));
   k.box(x,-.323,7.507,1.603,.063,.07,navy);
 }
 k.box(0,7,8.291,9.511,14.493,.285,stone);
 k.box(0,7,8.577,9.786,14.694,.294,cream);
 for(const y of [-.15,14.15])k.face([[-4.652,y,8.7],[4.652,y,8.7],[0,y,11.401]],brick);
 for(const s of [-1,1]){
   const a=s*Math.atan2(2.9,5.059), length=Math.hypot(2.9,5.059);
   k.box(s*2.526,7,10.05,length+.055,14.875,.239,slate,0,0,a);
   k.box(s*2.526,-.385,9.923,length,.167,.206,cream,0,0,a);
 }
 clock(k);
 belfry(k);
 classrooms(k,0,14,pi,3,2.886);
}
