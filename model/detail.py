"""Small architectural fittings, street furniture and room props for 31 Spooner Street."""
from kit import *
import random
rng=random.Random(3131)
D='#344551'; brass='#d79331'; trim='#fff2bb'; teal='#306577'; ivory='#fff9e4'
def strip(name,xyz,size,color,rot=(0,0,0)):
    b=box(name,xyz,size,color,rot=rot)
    b['ink']=False
    return b

def ring(name,center,r,tube,col,rot=(0,0,0),n=28):
    rot=Euler(rot).to_matrix()
    verts=[]; faces=[]
    for i in range(n):
        u=i*2*pi/n
        for j in range(6):
            v=j*pi/3
            verts.append(Vector(center)+rot@Vector(((r+tube*cos(v))*cos(u),(r+tube*cos(v))*sin(u),tube*sin(v))))
            a=i*6+j;b=i*6+(j+1)%6
            faces.append((a,b,(b+6)%(n*6),(a+6)%(n*6)))
    return mesh(name,verts,faces,col)

def digits(x,y,z,h,col):
    for side,points in [(-1,[(-.23,.48),(.2,.48),(.2,0),(-.15,0),(.2,0),(.2,-.48),(-.23,-.48)]),
                        (1,[(-.22,.28),(.01,.48),(.01,-.48),(-.18,-.48),(.18,-.48)])]:
        pts=[(x+h*(side*.32+a),y,z+h*b) for a,b in points]
        for a,b in zip(pts,pts[1:]):rod('No 31',a,b,h*.059,col)

group('Facade_finish')
# Shallow, continuous shadow lines and painted end joints.
for j in range(1,13):
    z=.285*j
    spans=[(-5.96,5.96)]
    openings=[(-.805,.805)] if z<2.57 else [(-1.155,1.155)] if z<3.36 else []
    if .83<z<2.63:openings +=[(x-.885,x+.885) for x in [-3.75,3.75]]
    for l,r in openings:
        spans=[s for a,b in spans for s in ((a,min(l,b)),(max(a,r),b)) if s[1]-s[0]>.03]
    for l,r in spans:
        strip('Clapboard reveal',((l+r)/2,-.106,z),(r-l,.015,.017),'#d3ac61')
        strip('Painted lap',((l+r)/2,-.106,z-.021),(r-l,.014,.018),'#fff4b8')
for s in (-1,1):
    x=3.75*s
    for u in (-1,1):
        for z in (1.2,2.34):
            strip('Hinge',(x+u*1.12,-.21,z),(.309,.024,.044),'#815129')
            cyl('Hinge button',(x+u*1.24,-.226,z),.023,.018,'#ffce5b',12,(pi/2,0,0))
        group('Reflections')
        for z in (1.38,2.158):
            for m in range(2):
                strip('Cloud glint',(x+u*.39+(m-.5)*.117,-.048,z),(.022+m*.031,.009,.494),'#e0f4f9',(0,.51,0))
        group('Facade_finish')
    for z in (.851,2.645):
        box('Drip cap',(x,-.161,z),(2.01,.268,.077),trim,.018)
    for y in (-.22,9.22):
        a=s*5.93
        cyl('Rain pipe',(a,y,1.795),.071,3.566,'#f4e5a4',12)
        for z in (.48,2.93,3.4):
            cyl('Downspout strap',(a,y,z),.084,.071,teal,12)
        rod('Elbow',(a,y,.06),(a+s*.24,y,-.138),.078,'#dfc886')
        box('Spout outlet',(a,y,3.55),(.24,.206,.19),teal,.025)
    # Lanterns flank the red door.
    a=1.155*s
    box('Sconce back',(a,-.132,1.946),(.132,.058,.348),D,.032)
    rod('Sconce arm',(a,-.127,2.046),(a,-.314,2.17),.026,D)
    box('Amber glass',(a,-.308,1.957),(.185,.162,.286),'#ffe985',.016)
    for side in (-1,1):
        box('Lantern post',(a+.089*side,-.393,1.957),(.022,.024,.308),D)
        box('Lantern base',(a,-.308,1.957+.16*side),(.249,.21,.043),D,.01)
    cyl('Pagoda cap',(a,-.308,2.132),.124,.062,D,8)
    ball('Finial',(a,-.308,1.735),(.054,.054,.078),brass)
for x in (-4.1,4.1):
    strip('Window shelf',(x,-.18,.812),(.12,.142,.118),'#cc974c')
box('Number plaque',(0,-.362,2.78),(.6,.05,.271),D,.036)
digits(0,-.394,2.783,.178,trim)
box('Doorbell plate',(.917,-.154,1.21),(.117,.07,.233),brass,.022)
cyl('Push button',(.917,-.204,1.21),.042,.042,ivory,16,(pi/2,0,0))
box('Boot scraper',(0,-.396,.001),(1.23,.47,.018),'#834436',.008)
for i in range(17):strip('Coir',(i*.067-.536,-.396,.012),(.049,.412,.012),'#bd8052')
action('bell','门铃',(.915,-.204,1.21),1.8)

group('Roof_tiles')
# Staggered tabs across both pitches and the two lower roofs.
def shingles(x,w,y,z,slope,rows,skip=False):
    for j in range(rows):
        dy=.17+j*.365
        for k in range(int(w/.72)+1):
            a=x-w/2+.22+k*.72+(j%2)*.36
            if a<x-w/2+.35 or a>x+w/2-.35 or (skip and abs(abs(a)-3.1)<1.36 and dy<2.19):continue
            clr=rng.choice(['#335960','#123337','#21444d','#163941'])
            strip('Slate edge',(a,y+dy,z+dy*slope),(.701,.016,.014),clr,(atan2(slope,1),0,0))
            if rng.random()<.52 and j+1<rows:
                strip('Slate joint',(a-.35,y+dy+.135,z+(dy+.135)*slope),(.014,.271*sqrt(1+slope*slope),.012),clr,(atan2(slope,1),0,0))
shingles(0,12.59,-.26,3.86,1,13,True)
shingles(-8.575,5.15,3.42,3.112,.48,9)
shingles(7.865,3.73,.92,2.962,.405,9)
for sign in [-1,1]:
    for i in range(4):
        strip('Masonry joint',(2.57+sign*.508,5.12,8.48+.195*i),(.015,.88,.019),'#763d3a')
    for h in (7.24,7.46,7.68):
        strip('Attic vent',(6.115*sign,4.5,h),(.049,.68,.077),teal)

group('Garden_finish')
# Ivy, nasturtiums and daisies along the hedge. Stems are single thin triangles.
for side in [-1,1]:
    for i in range(34):
        x=(1.23+i*.139)*side
        y=-1.24+rng.uniform(-.12,.08)
        h=rng.uniform(-.04,.26)
        rod('Stem',(x,y,-.27),(x,y,h),.011,'#286043')
        for s in (-1,1):
            a=ball('Leaf',(x+.051*s,y-.015,h-.13),(.094,.045,.035),'#669c46')
            a.rotation_euler.y=-s*.64
        if rng.random()<.73:
            col=rng.choice(('#fff1da','#ea694b','#fff4bd','#f2a636'))
            for j in range(5):
                a=j*2*pi/5
                cyl('Petal',(x+.049*cos(a),y-.025,h+.047*sin(a)),.041,.023,col,7,(1.13,0,0))
            cyl('Pollen',(x,y-.054,h),.037,.043,'#e99d22',10,(1.13,0,0))
digits(-1.88,-7.77,.989,.164,ivory)
box('Post brace',(-1.88,-7.34,.551),(.073,.086,.551),'#714a39',rot=(.67,0,0))
# Close-up detailing on the wagon, including roof bars, tyres and wipers.
digits(-8.45,-4.638,.657,.137,D)
for s in [-1,1]:
    x=-8.45+1.276*s
    for y in (-3.72,-.102):
        ring('Whitewall',(x,y,.273),.318,.018,'#e2d3bb',(0,pi/2,0))
        for j in range(5):
            a=2*pi*j/5
            cyl('Lug',(x+s*.012,y+.204*cos(a),.273+.204*sin(a)),.024,.018,D,8,(0,pi/2,0))
    box('Roof rail',(-8.45+s*.942,-2.5,2.048),(.048,2.69,.069),D,.018)
    for y in (-2.963,-1.73):
        strip('Car door reveal',(-8.45+s*1.189,y,.589),(.01,.022,.739),'#7c222c')
    rod('Wiper',(-8.45+s*.18,-.085,1.063),(-8.45+s*.827,-.156,1.176),.014,D)
strip('Rear wiper',(-8.45,-4.224,1.189),(.805,.045,.033),D,(0,.16,0))
for z in (1.34,1.46,1.58,1.7):
    strip('Heater filament',(-8.45,-4.193,z),(1.966,.014,.011),'#5e818e')
# Fire hydrant sits beside the pavement.
x,y=8.41,-7.45
for z,r,h,c in [(-.215,.245,.113,D),(.081,.17,.557,'#c53830'),(.39,.215,.07,'#862f27'),(.51,.185,.17,'#dc4a34'),(.614,.057,.067,brass)]:
    cyl('Hydrant',(x,y,z),r,h,c,14)
for s in (-1,1):
    cyl('Outlet',(x+s*.208,y,.207),.106,.161,'#d84737',12,(0,pi/2,0))
    cyl('Cap',(x+s*.276,y,.207),.117,.09,'#912e2d',12,(0,pi/2,0))
block(x-.28,y-.2,x+.28,y+.2,-.28,.65)


group('L_small_props')
# Wall clock and a calendar in the breakfast room.
cyl('Clock case',(-2.3,5.223,2.449),.286,.103,'#9c5136',32,(pi/2,0,0))
cyl('Porcelain face',(-2.3,5.165,2.449),.247,.033,ivory,32,(pi/2,0,0))
for j in range(12):
    a=j*pi/6
    strip('Clock tick',(-2.3+.208*sin(a),5.143,2.449+.208*cos(a)),(.017,.014,.042),D,(0,a,0))
for a,l in [(1,.192),(-1.05,.132)]:
    rod('Hand',(-2.3,5.122,2.449),(-2.3+l*sin(a),5.122,2.449+l*cos(a)),.014,D)
for i,col in enumerate(['#aa4339','#f6c456','#519579']):
    x=-1.996+i*.209
    cyl('Enamel canister',(x,.418,1.111),.093,.287,col)
    cyl('Jar lid',(x,.418,1.26),.101,.024,ivory)
    ball('Pull knob',(x,.418,1.294),(.037,.037,.029),brass)
    box('Paper label',(x,.508,1.119),(.103,.019,.068),ivory)
# A fruit bowl, dish soap, sponge, chopping board, striped dish towel.
for r,z in [(.135,.971),(.212,1.034),(.257,1.098)]:
    cyl('Bowl',(-4.371,.438,z),r,.068,teal)
for i in range(7):
    a=2*pi*i/6
    x,y=(-4.371+.148*cos(a),.438+.148*sin(a)) if i<6 else (-4.37,.428)
    z=1.148 if i<6 else 1.231
    ball('Orchard fruit',(x,y,z),(.092,.092,.092),['#c94032','#91ba55','#ef9b33'][i%3])
    rod('Stalk',(x,y,z+.076),(x+.021,y,z+.126),.008,D)
box('Dish towel',(-3.95,.771,.69),(.344,.024,.471),'#fffdea',.01)
for z in [.513,.563,.862]:
    strip('Woven stripe',(-3.95,.786,z),(.341,.012,.022),'#4d99ad')
box('Sponge',(-5.53,3.061,1.011),(.111,.172,.043),'#e6bd45',.012)
cyl('Dish soap',(-5.75,3.143,1.107),.066,.237,'#69b29e')
cyl('Pump',(-5.75,3.143,1.245),.026,.086,ivory)
rod('Pump spout',(-5.75,3.143,1.28),(-5.665,3.143,1.28),.014,ivory)
# A handheld remote, snacks, speakers, LP sleeves.
box('Remote',(2.693,2.722,.663),(.11,.277,.058),'#333b49',.023)
for i in range(10):
    cyl('Remote keys',(2.666+.054*(i%2),2.631+.044*(i//2),.697),.014,.016,'#db524a' if not i else '#adbcc3',8)
for j in range(3):
    for i in range(6):
        strip('Tuner LED',(3.74+.039*i,4.748,.189+.2*j),(.019,.007,.012+i*.004),'#8be0dc')
for i in (0,1,2):
    strip('Album spine',(3.203+i*.059,4.829,.945),(.03,.008,.192),ivory)
# Brian's typewriter and finished pages on a workbench in the sunroom.
group('Porch_details')
box('Writing desk',(8.963,3.445,.741),(.77,1.8,.097),'#b37448',.032)
for s in (-1,1):
    for t in (-1,1):
        box('Leg',(8.966+.301*s,3.445+.802*t,.365),(.068,.068,.723),D)
block(8.58,2.55,9.34,4.34,0,.8)
box('Typewriter body',(8.949,3.44,.855),(.456,.58,.133),'#477978',.036)
cyl('Platen',(9.087,3.44,1.006),.072,.662,D,16,(pi/2,0,0))
for j in range(4):
    for i in range(10):
        cyl('Typebar',(8.77+j*.052,3.226+i*.048,.937+.019*j),.019,.053+.016*j,ivory,10)
box('Paper',(9.081,3.44,1.18),(.014,.418,.401),ivory,rot=(0,.093,0))
for i in range(8):
    strip('Manuscript',(9.076-.0023*i,3.44,1.293-.026*i),(.012,rng.uniform(.203,.331),.006),D)
for i in range(4):
    box('Draft',(8.936,4.052,.8+i*.012),(.46,.341,.011),ivory,rot=(0,0,.08*i))
action('typewriter','打字机',(8.919,3.4,1.05),1.71)

group('Garage_details')
# Tool wall, motor, workbench and service sockets.
box('Pegboard',(-6.173,7.04,1.671),(.101,2.782,1.389),'#bf8253',.032)
box('Worktop',(-6.471,7.05,.87),(.702,2.897,.097),'#99613d',.017)
for s in (-1,1):
    box('Metal pedestal',(-6.451,7.05+s*1.07,.428),(.628,.686,.831),teal,.021)
    for j in range(4):
        box('Drawer',(-6.784,7.05+s*1.07,.146+.189*j),(.058,.628,.16),'#549199',.014)
        box('Pull',(-6.822,7.05+s*1.07,.149+.189*j),(.051,.225,.036),ivory,.014)
block(-6.85,5.601,-6.09,8.497,0,.95)
for i in range(9):
    y=5.911+.28*i
    rod('Tool handle',(-6.279,y,1.814),(-6.279,y,1.261+.062*(i%3)),.039,D if i%2 else '#d45535')
    if i<4:ring('Spanner',(-6.279,y,1.902),.081,.023,'#bbc3c5',(0,pi/2,0),14)
    else:box('Hammer head',(-6.275,y,1.84),(.119,.207,.088),'#9dabb4',.021)
for s in (-1,1):
    box('Roller track',(-8.45+2*s,5.074,2.687),(.076,2.99,.076),'#7d7e7c')
    box('Strip light',(-8.45+s*.481,6.729,2.97),(.125,1.728,.073),ivory)
