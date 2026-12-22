// Spooner Street's three storefronts. Each elevation is drawn in metres with
// the shop behind the y=0 plane. The pub also faces the western approach.
const brass='#e9a33b', cream='#ffe6af', ink='#203343', sea='#145258', glass='#5394b1';
const red='#c63e49', gold='#ffc455', wine='#7a2940', mint='#46b7b5';
const pi=Math.PI;

function elevation(k,x,y,a=0){
 const c=Math.cos(a), s=Math.sin(a);
 const at=([u,v,z])=>[x+c*u-s*v,y+s*u+c*v,z];
 return {
   box:(u,v,z,w,d,h,color,r=0,rx=0)=>k.box(...at([u,v,z]),w,d,h,color,r+a,rx),
   sign:(u,v,z,w,h,text,bg,fg)=>k.sign(...at([u,v,z]),w,h,text,bg,fg,a),
   face:(points,color)=>k.face(points.map(at),color),
   beam:(p,q,...args)=>k.beam(at(p),at(q),...args),
   glow:k.glow
 };
}

// A solid, chamfered enamel sign with a raised keyline around it.
function plaque(k,x,y,z,w,h,paint,rim){
 const ring=(inset,d)=>{
   const u=w/2-inset,v=h/2-inset,r=.31-inset*.65;
   return [[-u+r,v],[-u,v-r],[-u,-v+r],[-u+r,-v],[u-r,-v],[u,-v+r],[u,v-r],[u-r,v]]
     .map(([dx,dz])=>[x+dx,y+d,z+dz]);
 };
 const front=ring(0,0),back=ring(0,.19);
 k.face(back,ink);
 for(let i=0;i<8;i++){
   const j=(i+1)%8;
   k.face([front[i],front[j],back[j],back[i]],ink);
 }
 k.face(front,ink);
 k.face(ring(.055,-.023),rim);
 k.face(ring(.14,-.042),paint);
}

function panes(k,x,z,width,height,n,frame){
 const top=z+height/2, left=x-width/2;
 k.box(x,-.06,z,width+.23,.14,height+.23,frame);
 k.box(x,-.143,z,width,.056,height,ink);
 for(let i=0;i<n;i++){
   const step=width/n, u=left+i*step+step/2;
   k.box(u,-.185,z,step-.09,.045,height-.1,k.glow(glass));
   k.box(u,-.214,z+height*.27,step-.095,.018,height*.37,'#7bbbd0');
   // Parallel sky streaks sit behind the crossbar.
   for(const d of [-.19,-.055]){
     const a=u+d*step,b=a+step*(d<-.1?.083:.036),l=step*.32;
     k.face([[a,-.237,z-height*.19],[b,-.237,z-height*.19],
       [b+l,-.237,z+height*.32],[a+l,-.237,z+height*.32]],'#c2e8e9');
   }
 }
 k.box(x,-.25,top-height*.25,width+.02,.07,.067,frame);
 k.box(x,-.147,z-height/2-.095,width+.43,.35,.135,cream);
}

function doors(k,x,width,wood){
 k.box(x,-.042,1.34,width+.19,.12,2.7,ink);
 const half=width/2;
 for(const s of [-1,1]){
   const u=x+s*half/2;
   k.box(u,-.113,1.3,half-.026,.08,2.59,wood);
   k.box(u,-.167,1.72,half-.16,.057,1.36,ink);
   k.box(u,-.202,1.72,half-.248,.035,1.275,k.glow(glass));
   k.box(u,-.17,.53,half-.16,.055,.74,ink);
   k.box(u,-.209,.53,half-.24,.042,.64,wood);
   k.box(u,-.164,.082,half-.045,.038,.12,brass);
   const a=x+s*.112;
   for(const h of [.93,1.27])k.box(a,-.266,h,.065,.19,.068,brass);
   k.box(a,-.353,1.1,.064,.056,.4,gold);
 }
}

function awning(k,x,z,width,n,colors,drop){
 const tilt=Math.atan2(drop,.79), depth=Math.hypot(drop,.79);
 for(let i=0;i<n;i++){
   const u=x+width*((i+.5)/n-.5), color=colors[i%colors.length], w=width/n;
   k.box(u,-.516,z+drop/2,w,depth,.067,color,0,tilt);
   k.box(u,-.923,z-.089,w,.07,.204,color);
   k.face(Array.from({length:9},(_,j)=>[u+w*.5*Math.cos(j*pi/8),-.948,
     z-.185-.13*Math.sin(j*pi/8)]),color);
 }
 for(const s of [-1,1]){
   const u=x+s*(width/2-.143);
   k.beam([u,-.13,z-.33],[u,-.88,z],.033,ink);
 }
}

function scallop(k){
 // Nine fluted lobes with a convex centre. Their curved rims, ribs and
 // rear shell keep the silhouette readable from either end of the street.
 const hinge=[0,-.52,5.04], edge=[0,-.13,5.06];
 const point=(lobe,t)=>{
   const a=(lobe+t-.5)*.286, f=.92+.08*Math.sin(t*pi);
   return [2.88*Math.sin(a)*f,-.32-.11*Math.sin(t*pi),5.03+3.09*Math.cos(a)*f];
 };
 for(let i=-4;i<=4;i++){
   const tip=point(i,0);
   k.beam(hinge,tip,.045,'#8c3649');
   for(let j=0;j<6;j++){
     const a=point(i,j/6),b=point(i,(j+1)/6);
     const rear=p=>[p[0],-.13,p[2]];
     k.face([edge,rear(a),rear(b)],'#b34b52');
     k.face([a,b,rear(b),rear(a)],wine);
     k.face([hinge,a,b],['#e75e55','#fa8564','#ffb88b','#ff997d','#f3746a','#df5755'][j]);
     k.beam(a,b,.065,cream);
   }
 }
 k.beam(hinge,point(4,1),.045,'#8c3649');
 k.ball(0,-.64,5.6,.48,.29,.47,'#ffc05b');
 k.ball(0,-.8,5.65,.354,.24,.36,k.glow('#fff7d4'));
}

function masonry(k,width,rows){
 // Occasional clusters of offset headers instead of a dense mortar grid.
 for(let j=0;j<rows;j++){
   for(let i=0;i<Math.floor(width/.56)-1;i++){
     const shade=(i*37+j*29+i*j*7)%23;
     if(shade>5)continue;
     const a=(i+.5*(j%2))*.56-width/2+.049, z=j*.229+.046;
     k.face([[a,-.016,z],[a+.52,-.016,z],[a+.52,-.016,z+.186],[a,-.016,z+.186]],
            shade<2?'#a8443c':shade===2?'#dd7755':'#bc5443');
   }
 }
}

function pub(k){
 k.box(0,5.5,2.52,14,11,5.04,'#c25c49');
 k.box(0,5.5,.2,14.07,11.09,.4,'#753d3c');
 k.box(0,5.5,.47,14.14,11.14,.15,'#e69368');
 for(const [h,d,t,color] of [[4.79,.09,.14,wine],[4.94,.2,.19,'#e67c53'],[5.09,.31,.14,ink],[5.2,.39,.105,sea]])
   k.box(0,5.5,h,14+d,11+d,t,color);
 for(const [wall,w] of [[k,14],[elevation(k,-7,5.5,-pi/2),11]]){
   masonry(wall,w,21);
   for(const s of [-1,1]){
     const u=s*(w/2-.32), center=s*(w/4+.47), width=w/2-2.8;
     wall.box(u,-.076,2.59,.53,.18,4.34,'#a8443c');
     for(const z of [.62,4.55])wall.box(u,-.118,z,.64,.26,.23,'#e69368');
     panes(wall,center,1.92,width,2.06,3,sea);
     awning(wall,center,2.914,width+.53,9,[sea,'#1a6966'],.57);
     wall.box(center,-.972,2.77,width+.54,.033,.034,gold);
   }
   wall.box(0,-.086,3.5,w-.87,.22,.12,'#813438');
 }
 doors(k,0,1.99,'#94492e');
 k.box(0,-.12,2.89,2.28,.28,.38,sea);
 k.sign(0,-.28,2.89,1.47,.28,'QUAHOG',null,cream);
 k.box(0,-.218,3.18,2.62,.53,.18,brass);
 for(const s of [-1,1]){
   const x=1.385*s;
   k.box(x,-.153,2.03,.17,.32,.16,ink);
   k.cyl(x,-.36,2.16,.134,.174,.405,k.glow('#ffdf7a'),6);
   k.cyl(x,-.36,2.427,.239,.04,.165,ink,6);
   k.cyl(x,-.36,1.922,.069,.16,.1,brass,6);
 }
 // A smaller version of the fascia on the return faces arriving walkers.
 const side=elevation(k,-7,5.5,-pi/2);
 side.box(0,-.136,4.13,7.65,.281,.83,ink);
 plaque(side,0,-.406,4.13,8.35,1.19,sea,brass);
 side.sign(0,-.48,4.13,7.48,.74,'THE DRUNKEN CLAM',null,cream);
 side.box(0,-.116,1.84,1.6,.255,2.47,sea);
 // Two crossed wooden oars on the west wall.
 for(const s of [-1,1]){
   side.beam([-.61*s,-.29,1.04],[.48*s,-.29,2.41],.038,cream);
   side.face([[.21*s,-.35,2.34],[.53*s,-.35,2.88],[.733*s,-.35,2.72],[.34*s,-.35,2.24]],brass);
 }
 scallop(k);
 k.box(0,-.204,4.42,10.76,.42,1.39,ink);
 plaque(k,0,-.578,4.431,11.6,1.78,sea,k.glow(gold));
 k.sign(0,-.666,4.427,10.42,1.146,'THE DRUNKEN CLAM',null,cream);
 for(const s of [-1,1])for(const x of [4.87,5.095,5.32])
   k.box(x*s,-.687,3.86,.123,.073,.061,k.glow(gold));
 k.box(-3.93,-.283,1.78,1.16,.1,.55,wine);
 k.sign(-3.93,-.35,1.78,1.04,.429,'OPEN',null,'#ffcd78');
 k.box(4.34,8.62,5.82,1.12,1.04,1.9,'#a7473a');
 k.box(4.34,8.62,6.77,1.34,1.26,.195,'#723444');
 for(const x of [-4.83,-3.81]){
   k.cyl(x,7.82,5.61,.26,.26,.76,ink);
   k.cyl(x,7.82,6.08,.46,.28,.27,'#688597');
 }
}

function scoops(k){
 const rose='#db5373', pink='#f9a0a5', butter='#ffd67c';
 k.box(10.5,5,3.69,7,10,7.38,butter);
 k.box(10.5,4.916,1.61,6.985,9.98,3.23,mint);
 for(const s of [-1,1]){
   const x=10.5+s*1.51;
   panes(k,x,5.86,1.32,1.78,2,'#fff0cb');
   for(const t of [-1,1]){
     const u=x+t*1.04;
     k.box(u,-.112,5.85,.435,.178,1.99,mint);
     for(let j=0;j<8;j++)k.box(u,-.22,5.12+.207*j,.33,.06,.062,'#218885');
   }
   k.box(x,-.324,4.89,1.74,.407,.235,rose);
   for(let j=-2;j<=2;j++)k.ball(x+j*.31,-.363,5.075,.23,.14,.164+.055*(j%2),'#449c56');
 }
 k.box(10.5,5,7.047,7.05,10.125,.146,'#eda063');
 k.box(10.5,5,7.296,7.12,10.29,.27,'#fff4d9');
 k.box(10.5,5,7.48,7.21,10.39,.146,mint);
 k.box(10.5,-.179,7.67,3.2,.38,.553,mint);
 k.box(10.5,-.233,7.89,3.42,.41,.157,'#fff4d9');
 k.box(10.5,-.164,3.803,6.94,.346,1.33,'#fff1d5');
 k.box(10.5,-.171,4.468,7.01,.413,.109,mint);
 k.sign(10.9,-.369,3.831,4.41,1.055,'SCOOPS',null,rose);
 // A projecting double scoop and cherry.
 k.cyl(8.216,-.595,3.603,.03,.346,.842,'#dc8542',9);
 k.cyl(8.216,-.595,3.905,.334,.395,.137,brass,9);
 k.ball(8.216,-.599,4.105,.427,.345,.399,pink);
 k.ball(8.216,-.579,4.54,.348,.296,.33,'#fff1d5');
 k.ball(8.216,-.634,4.86,.131,.115,.143,red);
 k.beam([8.216,-.632,4.89],[8.354,-.593,5.12],.023,'#368955');
 for(const x of [8.427,12.573]){
   panes(k,x,1.783,2.015,1.77,2,'#f9ebcc');
   k.box(x,-.19,.46,2.36,.211,.59,'#269c9c');
   k.box(x,-.316,.46,2.19,.084,.431,mint);
 }
 doors(k,10.5,1.639,rose);
 awning(k,10.5,2.839,6.836,15,[rose,'#fff4dc'],.381);
}

function star(k,x,y,z,r,color){
 const p=i=>[x+r*Math.sin(i*pi/5)*(i%2?.41:1),y,z+r*Math.cos(i*pi/5)*(i%2?.41:1)];
 for(let i=0;i<10;i++)k.face([[x,y,z],p(i),p(i+1)],color);
}

function cinema(k){
 const x=19.5, sand='#f3c589', stucco='#ffe6b6', coral='#e7684f', cyan='#187483';
 k.box(x,6,3.86,11,12,7.72,sand);
 k.box(x,6,.56,11.09,12.1,1.12,cyan);
 k.box(x,6,1.168,11.13,12.16,.132,gold);
 k.box(x,6,7.592,11.14,12.24,.274,coral);
 k.box(x,6,7.85,11.226,12.301,.242,stucco);
 for(const s of [-1,1]){
   // Streamline corner pilasters with narrow vertical ribs.
   k.box(x+s*5.055,-.177,3.99,.804,.423,7.98,stucco);
   for(const dx of [-.19,0,.19])k.box(x+s*5.055+dx,-.413,4.268,.089,.083,6.828,coral);
   k.box(x+s*5.055,-.238,7.978,1.024,.55,.328,gold);
   const p=x+s*3.831;
   k.box(p,-.129,1.668,1.469,.27,2.067,wine);
   k.box(p,-.286,1.668,1.342,.085,1.944,brass);
   k.box(p,-.351,1.668,1.201,.063,1.801,s<0?cyan:coral);
   star(k,p,-.409,1.837,.488,cream);
   k.sign(p,-.412,1.184,1.082,.32,s<0?'MATINEE':'TONIGHT',null,cream);
   for(const z of [5.094,5.465,5.836]){
     k.box(x+s*3.55,-.21,z,1.88,.39,.21,coral);
     k.box(x+s*3.55,-.416,z,1.88,.068,.086,k.glow(gold));
   }
 }
 for(let i=-1;i<=1;i++)doors(k,x+i*1.832,1.655,cyan);
 // Stepped Deco crown with a starburst above the nameplate.
 for(let i=0;i<3;i++){
   const h=8.72+i*.73;
   k.box(x,1.854-i*.22,(h+4.5)/2,5.25-i*1.07,4.27,h-4.5,stucco);
   k.box(x,1.854-i*.22,h,5.465-i*1.07,4.49,.175,coral);
 }
 for(const s of [-1,1]){
   k.box(x+s*1.838,-.54,7.37,.145,.116,3.87,coral);
   k.box(x+s*2.289,-.325,7.37,.138,.084,2.46,coral);
 }
 k.box(x,-.747,8.296,2.744,.221,4.89,cyan);
 for(let i=-2;i<=2;i++){
   const h=i===0?3.52:3.25-Math.abs(i)*.34;
   k.box(x+i*.502,-.924,7.5+h/2,.322,.214,h,k.glow(gold));
 }
 star(k,x,-1.097,8.376,1.608,wine);
 star(k,x,-1.123,8.376,1.441,k.glow(gold));
 star(k,x,-1.149,8.376,.911,coral);
 k.box(x,-.627,5.964,5.342,.953,1.72,wine);
 plaque(k,x,-1.182,6.057,7.328,1.871,red,k.glow(gold));
 k.sign(x,-1.264,6.079,6.45,1.241,'R I A L T O',null,'#fff6dc');
 // Deep marquee with inset illuminated strips and a double row of bulbs.
 k.box(x,-.628,3.955,9.078,1.39,1.459,wine);
 for(const z of [3.138,4.775]){
   k.box(x,-.684,z,9.377,1.526,.313,red);
   k.box(x,-.684,z,9.48,1.586,.091,k.glow(gold));
   for(let n=-17;n<=17;n++)
     k.beam([x+n*.26,-1.457,z],[x+n*.26,-1.514,z],.058,k.glow('#fff4ba'),8);
 }
 k.box(x,-.707,3.963,8.898,1.442,1.158,k.glow('#fff0c3'));
 k.sign(x,-1.455,4.182,7.219,.577,'ATTACK OF THE CLAMS',null,ink);
 k.sign(x,-1.455,3.627,3.39,.326,'2 PM   •   5 PM   •   8 PM',null,wine);
 const east=elevation(k,25,6,pi/2);
 east.box(0,-.086,4.355,6.421,.214,4.64,stucco);
 star(east,0,-.22,4.355,2.011,red);
 star(east,0,-.249,4.355,1.507,gold);
 for(const s of [-1,1])east.box(s*4.322,-.066,4.355,.43,.152,5.734,stucco);
}

export function shops(k){
 pub(k);
 scoops(k);
 cinema(k);
 for(const [x,y,w] of [[0,11,14],[10.5,10,7],[19.5,12,11]]){
   const back=elevation(k,x,y,pi);
   back.box(0,-.05,1.187,1.34,.17,2.374,ink);
   back.box(0,-.146,1.142,1.126,.097,2.283,sea);
   back.box(0,-.22,1.003,1.024,.076,.106,brass);
   back.box(0,-.238,2.541,1.673,.535,.156,ink);
   for(const s of [-1,1]){
     back.beam([s*(w/2-.183),-.12,.117],[s*(w/2-.183),-.12,x===0?4.81:7.08],.082,ink);
     panes(back,s*w*.268,2.283,w*.176,.89,2,sea);
   }
 }
}
