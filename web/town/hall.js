// The public steps face +Y. The colonnade, main block and two recessed wings
// have separate footprints so the player can walk into the corners of the plaza.
const brick='#c8644d', lintel='#9c493d', cream='#fff4d4', sandstone='#dfbd8d';
const gold='#f6b13d', slate='#344761', bronze='#2e6166', copper='#429691';
const {PI,sin,cos}=Math;

export function hall(k){
  const glass=k.glow('#86bfda');
  function arch(x,y,z,r,c){
    const edge=[];
    for(let i=0;i<=12;i++)edge.push([x+r*cos(i*PI/12),y,z+r*sin(i*PI/12)]);
    k.face(edge,c);
  }
  function window(x,y,z,angle){
    const frame=(u,v,h,w,d,t,c)=>k.box(x+u*cos(angle)-v*sin(angle),
      y+u*sin(angle)+v*cos(angle),z+h,w,d,t,c,angle);
    frame(0,.025,0,1.31,.119,1.986,lintel);
    frame(0,.084,0,1.147,.089,1.89,cream);
    frame(0,.136,0,.914,.029,1.667,glass);
    frame(0,.17,0,.052,.056,1.72,cream);
    for(const h of [-.403,.103,.529])frame(0,.157,h,.99,.058,.059,cream);
    frame(0,.114,-.98,1.398,.238,.15,sandstone);
    frame(0,.114,.98,1.398,.269,.155,cream);
    frame(0,.104,1.103,.263,.205,.156,sandstone);
  }
  function block(x,y,w,d,h){
    // Rusticated stone base and continuous floor and cornice courses.
    k.box(x,y,h/2,w,d,h,brick);
    for(const [z,p,t,color] of [[.33,.23,.66,sandstone],[.69,.34,.13,cream],
      [3.266,.136,.142,cream],[h-.41,.149,.329,lintel],[h-.234,.279,.187,sandstone],
      [h-.045,.47,.179,cream]])k.box(x,y,z,w+p,d+p,t,color);
    k.block(x,y,w+.23,d+.23,h);
  }
  block(0,-6.79,10.58,9.86,7.24);
  for(const s of [-1,1]){
    block(s*7.92,-7.305,5.58,8.85,6.28);
    for(const z of [1.975,4.638]){
      for(const u of [6.13,7.92,9.71])window(s*u,-2.88,z,0);
      for(const y of [-4,-6.2,-8.4,-10.6])window(s*10.71,y,z,-s*PI/2);
      for(const u of [1.38,3.91,6.13,7.92,9.71])window(s*u,-11.73,z,PI);
      for(const u of [2.09,4.011])window(s*u,-1.86,z,0);
    }
    // Low slate roofs run back into the main block.
    const a=s*5.075,b=s*10.985,p=s*8.03;
    const ridge=[p,-5.06,7.81],rear=[p,-9.7,7.81];
    for(const x of [a,b])k.face([[x,-2.602,6.314],[x,-11.987,6.314],rear,ridge],slate);
    for(const [y,apex] of [[-2.602,ridge],[-11.987,rear]])k.face([[a,y,6.314],[b,y,6.314],apex],slate);
    k.beam(ridge,rear,.088,bronze);
    k.box(s*6.89,-9.07,7.54,.875,1.157,2.07,brick);
    k.box(s*6.89,-9.07,8.473,1.119,1.46,.244,sandstone);
    // A few individual brick faces under the eaves and beside the openings.
    for(let i=0;i<26;i++){
      const u=5.51+.586*(i%8)+.19*(i%3);
      const z=i<10?5.977:i<18?3.478:.854;
      k.box(s*u,-2.889,z,.33,.023,.094,i%3?'#af5140':'#d47a59');
    }
    const x=5.546*s;
    k.face([[x,-.296,7.28],[x,-11.982,7.28],[0,-11.982,9.154],[0,-.296,9.154]],slate);
    for(let i=0;i<5;i++)k.box(s*5.157,-1.793,1.028+i*1.197,.248,.213,.488,sandstone);
  }
  k.face([[-5.454,-11.753,7.199],[5.454,-11.753,7.199],[0,-11.753,9.16]],brick);
  k.box(0,-6.15,9.13,.222,11.63,.168,slate);

  // Low steps and double oak doors with a half-round fanlight.
  for(let i=0;i<3;i++)k.box(0,-.981-.076*i,.065+.128*i,10.81-i*.15,
    1.962-.152*i,.13,i===2?cream:sandstone);
  k.block(0,-.946,10.81,1.892,.38);
  k.block(0,-1.093,10.328,1.829,9.19,.37);
  k.box(0,-1.177,1.649,2.938,1.54,2.627,cream);
  k.box(0,-1.189,3.04,3.242,1.784,.211,sandstone);
  k.box(0,-1.198,3.18,3.452,1.905,.124,cream);
  for(const s of [-1,1]){
    k.box(s*.604,-.387,1.674,1.186,.118,2.586,'#864536');
    for(const z of [.978,2.267]){
      k.box(s*.604,-.312,z,.955,.062,.963,'#542e30');
      k.box(s*.604,-.274,z,.794,.044,.77,z>2?glass:'#ae6143');
    }
    k.beam([s*.114,-.24,1.378],[s*.114,-.24,1.83],.039,gold);
    k.box(s*1.274,-.334,1.656,.153,.211,2.583,sandstone);
    k.box(s*1.27,-.18,2.212,.165,.176,.412,k.glow('#ffe086'));
    k.box(s*1.27,-.18,2.473,.269,.273,.126,slate);
    k.box(s*1.27,-.18,1.968,.201,.227,.087,slate);
  }
  k.box(0,-1.8,3.976,2.255,.209,1.54,cream);
  k.box(0,-1.684,3.989,2.076,.047,1.459,glass);
  arch(0,-1.674,4.679,1.133,cream);
  arch(0,-1.635,4.679,1,glass);
  for(let i=0;i<7;i++){
    const a=i*PI/6;
    k.beam([0,-1.593,4.679],[cos(a),-1.593,4.679+sin(a)],.031,cream,5);
  }
  k.box(0,-1.604,3.969,.081,.119,1.468,cream);
  for(let i=-6;i<=6;i++)k.box(.243*i,-.416,3.582,.087,.09,.742,bronze);
  k.box(0,-.416,3.968,3.154,.152,.114,bronze);
  for(const s of [-1,1])k.box(s*1.454,-1.058,3.968,.133,1.325,.114,bronze);
  // Six tapered columns with stepped plinths and capitals.
  for(const s of [-1,1])for(const u of [1.986,3.367,4.748]){
    const x=u*s,y=-.675;
    k.box(x,y,.659,.884,.865,.535,cream);
    k.cyl(x,y,1,.424,.347,.204,sandstone);
    k.cyl(x,y,3.437,.342,.284,4.714,cream);
    k.cyl(x,y,5.805,.319,.337,.113,sandstone);
    k.cyl(x,y,5.966,.334,.455,.219,cream);
    k.box(x,y,6.145,.921,.913,.154,sandstone);
  }
  k.box(0,-1.134,6.683,10.567,1.989,.949,cream);
  k.box(0,-.132,6.703,8.557,.107,.814,bronze);
  k.sign(0,-.065,6.717,8.131,.626,'QUAHOG TOWN HALL',bronze,cream,PI);
  for(const x of [-4.71,4.71])k.beam([x,-.207,6.697],[x,-.064,6.697],.191,gold,12);
  k.box(0,-1.069,7.222,10.917,2.057,.184,sandstone);
  k.box(0,-1.102,7.331,11,2.191,.138,cream);
  k.face([[-5.532,-.257,7.3],[5.532,-.257,7.3],[0,-.257,9.198]],cream);
  k.face([[-4.314,-.228,7.509],[4.314,-.228,7.509],[0,-.228,8.944]],brick);
  for(const s of [-1,1]){
    k.box(s*2.744,-.193,8.232,5.84,.303,.226,cream,0,0,s*.333);
    for(let j=0;j<6;j++)k.box(s*(1.265+.386*j),-.206,7.82,.14,.159,.119,sandstone);
  }
  // A gilt scallop relief in the pediment.
  for(let i=0;i<=10;i++){
    const a=(i-5)*.248;
    k.beam([0,-.12,7.617],[.953*sin(a),-.12,7.665+.938*cos(a)],.095,gold);
  }
  k.box(0,-.123,7.619,.671,.153,.137,cream);
  clockTower(k);
}

function clockTower(k){
  const y=-3.253;
  const slab=(z,w,h,c)=>k.box(0,y,z,w,w,h,c);
  slab(10.432,4.115,4.743,cream);
  slab(9.204,4.493,.248,sandstone);
  slab(9.448,4.338,.264,cream);
  slab(11.056,4.13,2.962,brick);
  slab(12.629,4.359,.257,sandstone);
  slab(12.874,4.6,.237,cream);
  slab(13.03,4.756,.127,bronze);
  for(const x of [-1.868,1.868])for(const v of [-1.868,1.868]){
    k.box(x,y+v,11.029,.532,.532,3.038,cream);
    k.box(x,y+v,12.444,.64,.64,.208,cream);
  }
  for(let i=0;i<4;i++){
    const a=i*PI/2;
    const at=(h,u=0,v=0)=>[h*sin(a)+u*cos(a),y+h*cos(a)-u*sin(a),11.045+v];
    const dial=(h,r,c)=>k.beam(at(h-.071),at(h),r,c,32);
    dial(2.12,1.448,bronze);
    dial(2.181,1.349,gold);
    dial(2.231,1.239,k.glow('#fff3c4'));
    for(let j=0;j<12;j++){
      const t=j*PI/6;
      const p=r=>at(2.244,r*sin(t),r*cos(t));
      k.beam(p(j%3?.954:.851),p(1.127),j%3?.038:.066,slate,6);
    }
    k.beam(at(2.266),at(2.266,-.571,.377),.078,slate);
    k.beam(at(2.278),at(2.278,.694,.557),.055,slate);
    k.beam(at(2.283),at(2.369),.132,bronze,12);
  }
  // A patinated copper dome and ribs on an octagonal drum.
  k.cyl(0,y,13.208,2.102,2.102,.237,bronze,16);
  const levels=[[13.302,2.034],[13.862,1.989],[14.363,1.794],[14.77,1.449],
    [15.043,.975],[15.227,.502],[15.326,.286]];
  for(let j=1;j<levels.length;j++){
    const [z,r]=levels[j-1],[t,s]=levels[j];
    k.cyl(0,y,(z+t)/2,r,s,t-z,copper,24);
    for(let i=0;i<8;i++){
      const a=i*PI/4;
      k.beam([r*cos(a),y+r*sin(a),z],[s*cos(a),y+s*sin(a),t],.053,bronze,6);
    }
  }
  k.cyl(0,y,15.437,.328,.252,.257,bronze,12);
  k.ball(0,y,15.678,.225,.225,.225,gold);
  k.cyl(0,y,16.148,.104,.011,.881,gold,8);
}
