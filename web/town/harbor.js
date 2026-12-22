// The quay meets the centre of the boardwalk at (0, 0, 0).
// The lighthouse door and the moored boat both face back towards town.
const sea=-1.05;
const {sin,cos,PI}=Math;
const navy='#2b435b', steel='#52687b', brass='#eba546', paint='#fff3db';
const red='#d9463c', rope='#e8c58a', timber='#985f41';

export function harbor(k){
  pier(k);
  lighthouse(k);
  boardwalk(k);
  trawler(k);
  sloop(k,11,-18,-.34,1,'#eb743c','#17898b');
  sloop(k,-30,-34,PI+.43,.72,'#4783bf','#b63d50');
  headlands(k);
  gulls(k);
}

function boardwalk(k){
  // Harbour sign and clam shack facing the land. Keep the centre clear.
  for(const x of [-6.62,-3.5]){
    k.cyl(x,.69,1.08,.098,.098,2.16,timber,10);
    k.ball(x,.69,2.17,.132,.132,.12,brass);
    k.block(x,.69,.22,.22,2.25);
  }
  k.box(-5.06,.69,1.54,3.51,.164,.98,paint);
  k.sign(-5.06,.79,1.54,3.41,.88,'QUAHOG BAY',navy,paint,PI);
  k.block(-5.06,.69,3.51,.16,2.04,1.02);
  const x=17;
  k.box(x,2.1,1.42,5.19,3.1,2.82,'#248481');
  k.block(x,2.12,5.34,3.29,3.4);
  k.box(x,3.69,1.8,4.24,.115,1.52,paint);
  k.box(x,3.78,1.8,4,.1,1.38,navy);
  for(let i=-2;i<=2;i++){
    k.box(x+i*.8,3.85,1.8,.056,.079,1.38,paint);
    k.box(x+i*.8,3.86,1.95,.78,.04,.048,paint);
  }
  k.box(x,3.89,1.09,4.83,.66,.14,timber);
  for(let i=-6;i<=6;i++){
    const col=i%2?red:paint;
    k.box(x+i*.437,2.4,2.87,.436,4.25,.18,col,0,-.07);
    k.box(x+i*.437,4.51,2.63,.436,.079,.26,col);
  }
  k.box(x,3.61,3.41,4.63,.21,1.04,paint);
  k.sign(x,3.733,3.41,4.5,.935,'CLAM CHOWDER',red,paint,PI);
  for(const [u,v] of [[-19,2.8],[-14,3.15],[23,2.81]]){
    k.cyl(u,v,.81,.79,.79,.11,paint,24);
    k.cyl(u,v,1.26,.055,.055,2.52,steel);
    k.block(u,v,1.55,1.55,2.51);
    for(let i=0;i<12;i++){
      const edge=n=>[u+1.57*cos(n*PI/6),v+1.57*sin(n*PI/6),2.27];
      k.face([edge(i),edge(i+1),[u,v,2.95]],i%2?paint:u<0?'#e2654b':'#edab39');
    }
    for(const s of [-1,1]){
      k.box(u+s*1.04,v,.25,.36,1.26,.5,'#ae6642');
      k.block(u+s*1.04,v,.36,1.26,.5);
    }
  }
}

function pier(k){
  const boards=['#c98d5a','#d79a62','#da9e6d','#d49763','#cb8953'];
  k.box(0,-9,-.155,5.98,17.99,.16,'#724731');
  for(let i=0;i<48;i++){
    const y=-(i+.5)*.375;
    k.box(0,y,-.05,6,.364,.10,boards[(i*7+(i>>2))%5]);
    // Small nail heads and the occasional split along the grain.
    for(const x of [-2.42,2.42]){
      k.face([[x-.026,y,.002],[x,y-.025,.002],[x+.026,y,.002],[x,y+.025,.002]],steel);
      if(i%3===0)k.face([[x,y+.08,.003],[x,y+.105,.003],
        [x*(.65+.22*sin(i)),y+.1,.003]],'#ab6c45');
    }
  }
  const post=(x,y)=>{
    k.cyl(x,y,-.27,.16,.14,2.4,timber,10);
    k.cyl(x,y,.92,.157,.157,.065,'#724732',10);
    k.cyl(x,y,.963,.142,.137,.04,'#e2ae73',10);
    k.cyl(x,y,.665,.162,.162,.132,rope,10);
    k.cyl(x,y,-.55,.164,.164,.19,'#644339',10);
  };
  const line=(x,y,dx,dy)=>{
    let last=[x,y,.66];
    for(let i=1;i<=6;i++){
      const t=i/6;
      const point=[x+t*dx,y+t*dy,.66-1.04*t*(1-t)];
      k.beam(last,point,.033,rope,5);
      last=point;
    }
  };
  for(const s of [-1,1]){
    const x=s*2.83;
    k.box(s*2.68,-9,-.28,.24,18,.25,'#844e39');
    for(let j=0;j<=6;j++){
      const y=-.45-2.85*j;
      post(x,y);
      k.box(0,y,-.39,6.07,.24,.2,'#774632');
      if(j<6)line(x,y,0,-2.85);
      if(j===0||j===4){
        k.cyl(x,y,1,.124,.082,.12,navy,8);
        k.cyl(x,y,1.17,.084,.12,.245,k.glow('#ffdc89'),8);
        k.cyl(x,y,1.335,.166,.03,.108,navy,8);
      }
    }
    line(0,-17.55,x,0);
    const y=s<0?-11.85:-3.3;
    // Orange lifebuoys with four contrasting bands.
    const at=i=>[s*2.66,y+.32*cos(i*PI/12),.543+.32*sin(i*PI/12)];
    for(let i=0;i<24;i++)k.beam(at(i),at(i+1),.077,(i+1)%6<2?paint:'#f35530',7);
    k.beam([x,y,.91],[s*2.63,y,.865],.026,steel);
  }
  post(0,-17.55);
  // Rod, reel, hanging line and cork float on the outer side of the railing.
  k.beam([2.91,-6.11,.09],[3.56,-6.25,1.01],.048,'#833e24');
  k.beam([3.53,-6.25,.98],[4.84,-6.5,2.59],.022,navy);
  k.beam([4.84,-6.5,2.59],[5.58,-6.6,2.94],.014,navy);
  k.beam([3.18,-6.07,.57],[3.18,-6.32,.57],.116,steel,12);
  k.beam([5.58,-6.6,2.94],[5.58,-6.6,sea],.008,steel,4);
  k.cyl(5.58,-6.6,sea+.075,.087,.045,.17,'#f9582f',8);
  k.cyl(5.58,-6.6,sea+.19,.022,.022,.115,paint,8);
}

function lighthouse(k){
  const y=-15;
  const tier=(z0,z1,r0,r1,c,n=24)=>k.cyl(0,y,(z0+z1)/2,r0,r1,z1-z0,c,n);
  const lamp=k.glow('#ffda72');
  tier(0,.19,1.81,1.81,steel);
  tier(.19,.3,1.8,1.72,'#9d9b97');
  // Continuous tapered masonry, with the bands following the slope.
  const radius=z=>1.745-.086*z;
  for(const [a,b,c] of [[.3,2.87,paint],[2.87,4.19,red],[4.19,5.53,paint],
    [5.53,6.84,red],[6.84,7.37,paint]])tier(a,b,radius(a),radius(b),c);
  // Recessed plank door, brass hatch and a short lintel under the nameplate.
  k.box(0,y+1.625,1.1,1.31,.254,2.19,navy);
  k.box(0,y+1.752,1.075,1.113,.06,2.15,'#8d342b');
  for(let i=-2;i<=2;i++)k.box(i*.214,y+1.79,1.063,.199,.042,2.05,red);
  k.box(0,y+1.678,2.215,1.47,.34,.125,steel);
  k.beam([-.42,y+1.79,.92],[-.42,y+1.855,.92],.069,brass,12);
  k.box(0,y+1.49,2.523,1.9,.207,.417,navy);
  k.sign(0,y+1.61,2.525,1.8,.35,'QUAHOG LIGHT',navy,paint,PI);
  function port(z,a,d,r){
    const p=t=>[sin(a)*t,y+cos(a)*t,z];
    k.beam(p(d-.045),p(d+.105),r,navy,16);
    k.beam(p(d+.103),p(d+.135),r*.82,brass,16);
    k.beam(p(d+.134),p(d+.153),r*.63,k.glow('#94d5ec'),16);
  }
  port(1.55,0,1.714,.226);
  for(const a of [0,PI/2,-PI/2,PI]){
    for(const z of [3.53,6.18])port(z,a,radius(z),.295);
    if(a!==0)port(1.6,a,radius(1.6),.28);
  }
  for(const x of [-.94,.94]){
    k.box(x,y+1.4,1.89,.20,.208,.31,lamp);
    k.box(x,y+1.4,2.07,.27,.27,.08,navy);
    k.box(x,y+1.4,1.70,.225,.225,.064,brass);
  }
  // Watch gallery with brackets, guardrail and a glazed lantern room.
  tier(7.27,7.55,1.135,1.59,steel);
  tier(7.55,7.69,1.68,1.68,navy);
  tier(7.69,8.2,.989,.989,red,12);
  tier(8.2,8.315,1.06,1.06,navy,12);
  tier(8.315,9.59,.93,.93,lamp,12);
  tier(8.9,8.934,.945,.945,'#f0b352',12);
  for(let i=0;i<12;i++){
    const point=(r,z,t=i*PI/6)=>[r*sin(t),y+r*cos(t),z];
    k.beam(point(1.129,6.95),point(1.54,7.6),.055,navy,6);
    k.beam(point(.942,8.26),point(.942,9.62),.05,navy,6);
    k.beam(point(1.57,7.64),point(1.57,8.5),.039,navy,6);
    for(const z of [8.02,8.48])k.beam(point(1.57,z),point(1.57,z,(i+1)*PI/6),.04,navy,6);
  }
  tier(9.59,9.735,1.174,1.174,navy);
  tier(9.735,10.46,1.18,.185,red);
  tier(10.46,10.61,.178,.135,navy,12);
  tier(10.6,11.3,.043,.024,navy,8);
  k.ball(0,y,10.74,.144,.144,.144,brass);
}

// Boat coordinates run from stern to bow, with the origin at the waterline.
function boat(k,x,y,angle,size,color){
  const point=([u,v,h])=>[x+size*(u*cos(angle)-v*sin(angle)),
    y+size*(u*sin(angle)+v*cos(angle)),sea+size*h];
  const face=(points,c)=>k.face(points.map(point),c);
  const box=(a,b,z,w,d,h,c)=>k.box(...point([a,b,z]),w*size,d*size,h*size,c,angle);
  const spar=(a,b,r,c)=>k.beam(point(a),point(b),r*size,c,7);
  const stations=[[-3.84,1.11,.18],[-3.11,1.43,.06],[-.97,1.54,0],
    [1.18,1.44,.06],[2.79,1.03,.23],[4.13,0,.54]];
  const section=([u,w,r],s,h)=>[u*(.875+.125*h),w*s*(.67+.33*h),h*(1+r)];
  const planks=[[-.2,.18,navy],[.18,.32,paint],[.32,.86,color],[.86,.96,paint],[.96,1,navy]];
  for(let i=1;i<stations.length;i++){
    const a=stations[i-1],b=stations[i];
    const deck=[section(a,-1,1),section(b,-1,1),section(b,1,1),section(a,1,1)];
    if(!b[1])deck.splice(2,1);
    face(deck,'#c99362');
    for(const s of [-1,1]){
      for(const [lo,hi,c] of planks)face([section(a,s,lo),section(b,s,lo),section(b,s,hi),section(a,s,hi)],c);
    }
  }
  const aft=stations[0];
  for(const [lo,hi,c] of planks)face([section(aft,-1,lo),section(aft,1,lo),
    section(aft,1,hi),section(aft,-1,hi)],c);
  for(const s of [-1,1])for(let i=0;i<3;i++){
    const u=2.23*i-3.41,v=s*(1.22+.18*sin(i*3.96));
    face([[u,v,.02],[u+.93,v+s*.1,.02],[u+1.8,v,.02],[u+1.07,v-s*.08,.02]],'#abeee9');
  }
  return {point,box,spar,face};
}

function trawler(k){
  const {point,box,spar,face}=boat(k,-5.52,-8.9,1.42,1,'#1b797e');
  const glass=k.glow('#75beda');
  box(.59,0,1.69,2.51,2.19,1.347,paint);
  box(.59,0,2.679,2.45,2.127,.75,glass);
  box(.59,0,3.06,2.79,2.42,.17,navy);
  box(.59,0,3.18,2.85,2.5,.114,red);
  for(const side of [-1,1]){
    box(.59,side*1.1,2.29,2.56,.08,.102,navy);
    for(const i of [-1,0,1])box(.59+i*1.22,side*1.053,2.64,.091,.082,.76,paint);
    box(.59+side*1.22,0,2.64,.082,.089,.76,paint);
    box(.59+side*1.22,0,2.29,.19,2.22,.10,navy);
    box(-2.13,side*.985,1.39,1.01,.65,.655,'#a46838');
    for(let j=0;j<4;j++)box(-2.13,side*.985,1.127+j*.185,1.057,.72,.143,'#dfa466');
    // Rubber fenders tied to the gunwale, and the bow rail.
    for(const t of [-1.17,1.24]){
      spar([t,1.54*side,.51],[t,1.56*side,1.08],.135,navy);
      spar([t,1.56*side,1.06],[t,1.31*side,1.01],.027,rope);
    }
    spar([2,side*1.17,1.12],[2,side*1.17,1.73],.039,steel);
    spar([3,side*.84,1.24],[3,side*.84,1.85],.039,steel);
    spar([2,side*1.17,1.73],[3,side*.84,1.85],.039,steel);
    spar([3,side*.84,1.85],[4,0,2],.039,steel);
    spar([0,0,4.94],[-3.31,side*1.06,1.2],.016,steel);
  }
  spar([4,0,1.43],[4,0,2],.042,steel);
  spar([0,0,3.2],[0,0,5.7],.061,steel);
  spar([0,-1.31,4.58],[0,1.31,4.58],.05,paint);
  box(0,0,4.827,.43,1.16,.237,paint);
  spar([1.34,0,3.26],[1.34,0,3.61],.09,navy);
  spar([1.19,0,3.61],[1.59,0,3.61],.2,navy);
  spar([1.58,0,3.61],[1.61,0,3.61],.164,k.glow('#ffed89'));
  face([[0,0,5.68],[0,0,5.01],[-1.14,.39,5.19]],red);
  for(const [u,y] of [[-3.31,-11.85],[2.74,-6.15]]){
    const mid=point([u,-1.94,.9]);
    k.beam(point([u,-1.07,1.19]),mid,.026,rope);
    k.beam(mid,[-2.86,y,.66],.026,rope);
  }
}

function sloop(k,x,y,angle,size,color,hull){
  const {face,box,spar}=boat(k,x,y,angle,size,hull);
  box(.06,0,1.274,2.9,1.949,.53,paint);
  for(const s of [-1,1])box(.06,s*.977,1.329,2.32,.058,.231,navy);
  spar([.77,0,1.44],[.77,0,8.6],.065,navy);
  spar([.79,0,1.934],[-3.29,0,1.934],.065,timber);
  spar([.77,0,8.42],[4.01,0,1.52],.021,steel);
  spar([.77,0,8.42],[-3.63,0,1.19],.021,steel);
  face([[.77,0,8.55],[-.4,.15,8.409],[.77,0,8.06]],red);
  face([[.994,0,7.24],[.96,0,2.03],[3.46,0,1.85]],paint);
  // Horizontal sailcloth panels, with a slight belly under the wind.
  const panel=(u,t)=>[.677-3.89*u*(1-t),.5*sin(PI*t)*(1-.7*u),1.98+6.08*t];
  for(const [a,b,c] of [[0,.2,paint],[.2,.34,color],[.34,.43,'#ffd36b'],[.43,.69,paint],[.69,1,color]]){
    const fabric=[panel(0,a),panel(1,a),panel(1,b),panel(0,b)];
    if(b===1)fabric.pop();
    face(fabric,c);
  }
}

function headlands(k){
  // Scattered granite ledges leave the horizon directly beyond the pier open.
  function rock(x,y,rx,ry,h,green){
    const at=(i,r,z)=>{
      const a=i*PI/6;
      const w=r*(1+.123*sin(a*5+x));
      return [x+rx*(w*cos(a)+.12*z),y+ry*w*sin(a),sea+h*z];
    };
    for(let i=0;i<12;i++){
      const shore=green?['#749298','#637f8d']:['#838993','#667181'];
      k.face([at(i,1,-.16),at(i+1,1,-.16),at(i+1,.68,.68),at(i,.68,.68)],shore[i%2]);
      k.face([at(i,.68,.68),at(i+1,.68,.68),[x,y,sea+h]],green?'#5d9a69':'#9ba0a7');
    }
  }
  for(const s of [-1,1]){
    const x=s*43,y=s===1?-47:-52;
    rock(x,y,23,11,3.46,true);
    for(let i=0;i<22;i++){
      const a=x+14.56*cos(i*5.61),b=y+5.29*sin(i*3.51),h=3.13+1.57*cos(i*1.61);
      k.cyl(a,b,1.39+h*.42,1.16,.02,h,'#3f7861',7);
      k.cyl(a,b,1.62+h*.78,.945,.005,h*.847,'#458c70',7);
    }
    for(let i=0;i<8;i++)rock(x+16*cos(i*2.1),y+10+2*sin(i*3.93),1.8+i%3,2,1+.65*cos(i),false);
    rock(24*s,-11,5.2,3,1.86,false);
    rock(19*s,-9,1.86,1.1,.875,false);
    const u=19*s,v=-25-.15*s;
    k.cyl(u,v,sea+.18,.7,.504,.595,s===1?red:'#159c74',10);
    k.cyl(u,v,sea+.89,.26,.123,1.14,paint,8);
    k.cyl(u,v,sea+1.54,.162,.153,.259,k.glow('#ffcd59'),8);
  }
}

function gulls(k){
  for(const [x,y,z,size] of [[-7,-17,6,.94],[-9.3,-18,6.61,.76],[6,-12,5.63,.77],
    [8,-28,6.2,1],[11,-30,7.17,.94],[13,-28,6.33,1.02],[17,-32,7.14,.85]]){
    for(const s of [-1,1]){
      const p=(u,v,h)=>[x+s*u*size,y+v*size,z+(h+s*.087)*size];
      k.face([[x,y,z-.061],p(.52,0,.28),p(.48,.15,.145)],paint);
      k.face([p(.52,0,.28),p(.49,.15,.15),p(.87,0,.13)],steel);
    }
  }
  // A gull standing on a cap gives a close view of the waterfront wildlife.
  const x=2.83,y=-8.99;
  for(const t of [-.055,.055])k.beam([x+t,y,.973],[x+t,y,1.153],.014,brass,6);
  k.ball(x,y-.046,1.217,.153,.293,.142,paint);
  k.ball(x,y+.128,1.38,.122,.129,.119,paint);
  k.beam([x,y+.23,1.368],[x,y+.378,1.36],.035,brass);
  for(const s of [-1,1]){
    k.ball(x+s*.11,y-.108,1.241,.068,.233,.103,'#97aec2');
    k.ball(x+s*.084,y+.212,1.411,.019,.019,.019,navy);
  }
}
