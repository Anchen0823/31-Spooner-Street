// Parked on the north curb. The folding doors face the school (+Y).
export function bus(k) {
  const cx=-72, cy=-11.49
  const yellow='#f8ad21', cap='#ffca47', ink='#202d38', steel='#9aaeba'
  const glass='#6098ad', red='#d33536', white='#fff3d6', pi=Math.PI
  const at=([x,y,z])=>[cx+x,cy+y,z]
  const box=(x,y,z,...args)=>k.box(cx+x,cy+y,z,...args)
  const face=(points,color)=>k.face(points.map(at),color)
  const rod=(p,q,...args)=>k.beam(at(p),at(q),...args)
  const sign=(x,y,z,...args)=>k.sign(cx+x,cy+y,z,...args)
  k.block(cx,cy,9.44,2.31,2.96)
  box(0,0,.415,9.12,1.82,.274,ink)
  box(.708,0,1.515,7.784,2.096,2.344,yellow)
  box(-3.84,0,.86,1.52,1.97,.97,yellow)
  box(-3.87,0,1.359,1.5,1.553,.105,cap)
  for (const s of [-1,1]) box(4.604*s,0,.415,.224,2.222,.264,ink)

  // Extrude a rounded roof across both ends, leaving space for the warning lamps.
  const profile=[[-1.048,2.679],[-1.01,2.823],[-.91,2.911],[-.71,2.956],
    [.71,2.956],[.91,2.911],[1.01,2.823],[1.048,2.679]]
  const section=x=>profile.map(([y,z])=>[x,y,z])
  const start=section(-3.184), end=section(4.6)
  face(start,cap)
  face(end,cap)
  for (let i=1;i<profile.length;i++) face([start[i-1],end[i-1],end[i],start[i]],cap)
  for (const x of [-1.17,2.31]) box(x,0,2.969,.866,.826,.062,'#e59522')

  for (const s of [-1,1]) {
    const rot=s<0?0:pi
    for (const z of [.556,.941,1.389,2.469]) box(.71,s*1.057,z,7.762,.04,.073,ink)
    // The driver gets a wide window, the passenger side a pair of glazed doors.
    for (let i=s<0?-1:0;i<7;i++) {
      const x=i<0?-2.533:-1.448+i*.912, w=i<0?1.056:.833
      box(x,s*1.068,1.926,w,.046,.89,ink)
      box(x,s*1.095,1.926,w-.105,.027,.772,glass)
      box(x,s*1.115,2.178,w-.11,.022,.24,'#84bcd0')
      box(x,s*1.133,2.042,w-.021,.022,.041,ink)
      const a=x-.223
      face([[a,1.13*s,1.621],[a+.079,1.13*s,1.621],
          [a+.388,1.13*s,2.255],[a+.309,1.13*s,2.255]],'#c4e3e7')
    }
    sign(1.185,s*1.088,1.164,4.84,.275,'JAMES WOODS REGIONAL HIGH SCHOOL',null,ink,rot)
    sign(4.002,s*1.088,1.164,.546,.274,'31',null,ink,rot)
    for (const x of [-2.99,.632,4.377])box(x,s*1.086,2.662,.129,.076,.074,k.glow('#ed7624'))
    for (const x of [-3.674,2.871]) {
      // Tire radius .46 puts the contact patch on the asphalt at z=-.12.
      const disc=(a,b,r,c,n)=>rod([x,s*a,.34],[x,s*b,.34],r,c,n)
      face(Array.from({length:13},(_,i)=>[x+.548*Math.cos(pi*i/12),
        s*1.087,.34+.548*Math.sin(pi*i/12)]),ink)
      disc(.794,1.114,.46,'#303642',20)
      disc(1.109,1.133,.292,steel,16)
      disc(1.128,1.146,.223,ink,16)
      disc(1.146,1.168,.128,'#d6d8d2',12)
      for (let j=0;j<6;j++){
        const a=pi*j/3
        box(x+.174*Math.cos(a),s*1.152,.34+.174*Math.sin(a),.044,.019,.044,steel)
      }
    }
    // Headlamps and side mirrors tucked inside the width of the tires.
    rod([-4.602,s*.8,.92],[-4.634,s*.8,.92],.154,ink,12)
    rod([-4.635,s*.8,.92],[-4.662,s*.8,.92],.112,k.glow(white),12)
    rod([-3.242,s*.745,1.574],[-3.518,s*1.092,1.952],.027,ink)
    box(-3.52,s*1.068,1.967,.083,.183,.373,ink)
    box(-3.468,s*1.068,1.967,.028,.146,.303,steel)
    // Front and rear destination panels and signal clusters.
    const x=s<0?-3.184:4.6
    sign(x+s*.026,0,2.628,1.101,.258,'SCHOOL BUS',null,ink,s*pi/2)
    for (const t of [-1,1]) {
      box(x+s*.041,t*.758,2.649,.096,.454,.244,ink)
      for (const y of [.655,.86])rod([x+s*.082,t*y,2.649],[x+s*.108,t*y,2.649],
        .083,k.glow(y>.8?red:'#f68a17'),12)
      box(x+s*.03,t*.474,1.952,.092,.932,.985,ink)
      box(x+s*.086,t*.474,1.952,.038,.829,.857,glass)
      rod([-3.312,t*.117,1.55],[-3.312,t*.674,1.756],.024,ink)
      for (const z of [.796,1.139]) rod([4.594,t*.785,z],[4.672,t*.785,z],.118,
        k.glow(z<1?red:'#eb7226'),12)
    }
  }
  box(-3.685,0,.311,.248,1.473,.117,ink)
  box(-4.618,0,.962,.069,1.196,.876,steel)
  for (let i=0;i<6;i++)box(-4.661,0,.657+i*.121,.036,1.042,.071,ink)
  box(4.619,0,.966,.076,1.093,.88,ink)
  box(4.673,0,.96,.048,.991,.782,yellow)
  box(4.706,0,1.056,.038,.677,.354,glass)

  box(-2.556,1.093,1.355,1.104,.074,2.165,ink)
  for (const x of [-2.796,-2.316]) {
    box(x,1.138,1.93,.394,.041,.853,glass)
    box(x,1.138,.859,.394,.041,.892,glass)
  }
  // A folded stop paddle on the traffic side.
  const octagon=(y,r,c)=>face(Array.from({length:8},(_,i)=>{
    const a=pi*(i+.5)/4
    return [-1.637+r*Math.cos(a),y,1.246+r*Math.sin(a)]
  }),c)
  octagon(-1.148,.359,white)
  octagon(-1.161,.324,red)
  sign(-1.637,-1.174,1.246,.45,.168,'STOP',null,white)
}
