"""Ground floor. Dimensions in metres, with the front door at the origin.
The upstairs stairwell and the shell are shared with upper.py and the exterior.
"""
from kit import *
from math import cos, sin, atan2, pi, sqrt

sea, aqua, sun = '#99cdd1', '#a7dbc6', '#f5e77a'
cream, teal, ocean = '#f1d3a8', '#51a094', '#377a91'
trim, butter, pine = '#68999b', '#efc578', '#4e8179'
oak, honey, teak, dark = '#a76c3f', '#c5904f', '#794831', '#53362b'
pink, mauve, plum = '#d7a6ce', '#c696c0', '#976793'
ivory, ink, steel = '#fff9e7', '#282c35', '#a3adb4'
glass, gold = '#addbeb', '#edb650'


def solid(name, x, y, w, d, h, color, r=0, z=0):
    block(x-w/2,y-d/2,x+w/2,y+d/2,z,z+h)
    return box(name,(x,y,z+h/2),(w,d,h),color,r)


def panel(name, x, y, z, w, h, t, col, side, bevel=0):
    """Thin panels parallel to a wall. side gives the room-facing normal."""
    return box(name,(x,y,z),(t,w,h) if side[0] else (w,t,h),col,bevel)


def roomwall(x, y, length, axis, left, right, surround, gap=None, width=1.5):
    # axis x places a partition along X. Finish each side independently.
    along = axis=='x'
    origin = x if along else y
    def pos(cross,alongpos,z):
        return (alongpos,y+cross,z) if along else (x+cross,alongpos,z)
    def span(a,b,h=3.2):
        if b-a < .001: return
        top = h<3.2
        loc=pos(0,(a+b)/2,3.2-h/2)
        sz=(b-a,.16,h) if along else (.16,b-a,h)
        box('Partition',loc,sz,left)
        p=pos(.081,(a+b)/2,3.2-h/2)
        panel('Wallpaper',*p,b-a,h,.005,right,(not along,along))
        if not top:
            block(loc[0]-sz[0]/2,loc[1]-sz[1]/2,loc[0]+sz[0]/2,loc[1]+sz[1]/2,0,3.2)
        for f,col in [(-1,left),(1,right)]:
            for z,t in ((.075,.15),(3.145,.11)):
                if top and z<1: continue
                p=pos(f*.094,(a+b)/2,z)
                edge={sea:trim,aqua:pine,sun:honey,cream:butter}.get(col,trim)
                panel('Skirting' if z<1 else 'Crown',*p,b-a,t,.036,edge,(not along,along),.008)
    if gap is None: return span(origin,origin+length)
    a,b=gap-width/2,gap+width/2
    span(origin,a)
    span(b,origin+length)
    span(a,b,.85)
    for c in [a,b]:
        panel('Door casing',*pos(0,c,1.2),.11,2.40,.26,surround,(not along,along),.012)
    panel('Door header',*pos(0,gap,2.375),width+.135,.13,.265,surround,(not along,along),.012)
    panel('Threshold',*pos(0,gap,.009),width,.018,.20,surround,(not along,along))


group('L_partitions')
roomwall(-.86,.08,5.28,'y',sun,sea,trim,1.37,1.58)
roomwall(.86,2.52,2.84,'y',sea,sea,trim)
roomwall(-.86,5.36,3.56,'y',aqua,sea,trim,7.91,1.47)
roomwall(.86,5.36,3.56,'y',sea,cream,trim,7.91,1.47)
roomwall(-5.91,5.36,4.97,'x',sun,aqua,honey,-2.29,1.46)
roomwall(.94,5.36,4.97,'x',sea,cream,trim,2.02,1.49)
box('Air return',(2.02,5.258,2.766),(1.17,.06,.29),ivory,.014)
for i in range(15):
    box('Air slot',(1.53+.07*i,5.22,2.766),(.026,.025,.225),trim)

group('L_floors')
def floor(name,x1,y1,x2,y2,color):
    box(name,((x1+x2)/2,(y1+y2)/2,-.045),(x2-x1,y2-y1,.09),color)
floor('Living room carpet',.86,.04,5.96,5.36,teal)
floor('Piano room carpet',.86,5.36,5.96,8.96,teal)
floor('Entrance and rear hall',-.86,.04,.86,8.96,teal)
floor('Formal dining carpet',-5.96,5.36,-.86,8.96,ocean)
floor('Kitchen grout',-5.96,.04,-.86,5.36,'#8ab2b7')
for i in range(9):
    for j in range(9):
        box('Linoleum',(-5.96+(i+.5)*5.1/9,.04+(j+.5)*5.32/9,.002),
            (5.1/9-.012,5.32/9-.012,.004),('#acd5d8','#b2d8dc')[(i+j)%2])

group('L_staircase')
n=18
tread,rise=4.3/n,3.35/n
for i in range(n):
    y,z=2.55+tread*(i+.5),rise*(i+1)
    box('Riser %02d'%(i+1),(0,y,(z-.035)/2),(1.56,tread,z-.035),oak)
    box('Tread %02d'%(i+1),(0,y-.014,z-.025),(1.56,tread+.034,.05),honey,.012)
box('Stair back',(0,6.853,1.6),(1.564,.024,3.2),sea)
box('Hall moulding',(0,6.876,.08),(1.56,.04,.16),trim,.01)
for s in [-1,1]:
    x=.685*s
    rod('Handrail',(x,2.56,1.02),(x,6.85,4.35),.043,teak)
    for i in range(0,n,3):
        y,z=2.55+tread*(i+.5),rise*(i+1)
        rod('Rail support',(x,y,z+.72),(.77*s,y,z+.72),.018,gold)
        rod('Rail bracket',(x,y,z+.72),(x,y,z+.92),.018,gold)
    box('Newel',(x,2.58,.53),(.11,.11,1.06),oak,.012)
    box('Plinth',(x,2.58,.16),(.155,.155,.32),honey,.012)
    ball('Newel cap',(x,2.58,1.095),(.088,.088,.088),honey)


def landscape(x,y,z,w,h,side,variant=0):
    """Small framed relief landscapes: no bitmap textures."""
    nx,ny=side
    def pt(a,b,d):
        return (x-ny*w*a+nx*d,y+nx*w*a+ny*d,z+h*b)
    def pl(label,d,u,v,col,r=0):
        panel(label,*pt(0,0,d),w*u,h*v,.024,col,side,r)
    def shape(name,points,d,col):
        # Front side positive in local right/up coordinates
        mesh(name,[pt(a,b,d) for a,b in points],[tuple(range(len(points)))],col)
    pl('Frame',.016,1,1,teak,.009)
    pl('Gilt',.032,.97,.97,butter,.009)
    pl('Beading',.048,.78,.78,dark,.004)
    pl('Morning sky',.063,.745,.745,'#8dc4e1')
    if variant==3:
        shape('Ocean',[(-.37,-.37),(.37,-.37),(.37,-.055),(-.37,-.055)],.078,'#36779e')
        shape('Sloop hull',[(-.17,-.13),(.18,-.13),(.28,-.045),(-.25,-.045)],.082,teak)
        shape('Mainsail',[(-.2,-.025),(.02,-.025),(.02,.29)],.084,ivory)
        shape('Jib',[(.05,-.025),(.21,-.025),(.05,.21)],.084,ivory)
        return
    shape('Mountain ridge',[(-.37,-.28),(.37,-.28),(.37,.11),(.21,.23),(.06,.12),(-.12,.29),(-.37,.05)],.078,'#81778c')
    shape('Snowcap',[(-.26,.15),(-.13,.18),(-.06,.14),(.02,.15),(-.12,.29)],.08,ivory)
    shape('Pine ridge',[(-.37,-.37),(.37,-.37),(.37,-.02),(.11,-.11),(-.37,-.035)],.082,'#457767')
    shape('Meadow',[(-.37,-.37),(.37,-.37),(.37,-.12),(-.37,-.25)],.084,'#9eb765')
    if variant!=1:
        shape('Lake',[(-.36,-.37),(.37,-.37),(.09,-.17),(-.09,-.17)],.086,glass)
    if variant!=2:
        for i in range(3):
            a=-.12 if variant else .18
            b=-.26+i*.11
            shape('Fir',[(a-.15+i*.026,b),(a+.15-i*.026,b),(a,b+.23)],.09+i*.002,'#2b5744')


def lamp(x,y,z):
    cyl('Lamp foot',(x,y,z+.028),.12,.056,teak)
    ball('Ceramic lamp',(x,y,z+.215),(.115,.115,.198),gold)
    cyl('Stem',(x,y,z+.405),.024,.12,teak)
    verts=[(x+r*cos(i*pi/10),y+r*sin(i*pi/10),z+h)
           for h,r in ((.39,.237),(.677,.158)) for i in range(20)]
    mesh('Linen shade',verts,[(i,(i+1)%20,(i+1)%20+20,i+20) for i in range(20)]
         +[tuple(range(20,40)),tuple(reversed(range(20)))], '#ffdf91')
    for h,r in ((.39,.24),(.672,.16)):
        cyl('Shade trim',(x,y,z+h),r,.018,'#c98954')


def side_table(x,y):
    cyl('Round table',(x,y,.64),.305,.057,honey,30)
    cyl('Table lip',(x,y,.607),.278,.038,teak,30)
    for a in [0,2*pi/3,4*pi/3]:
        rod('Table leg',(x+.22*cos(a),y+.22*sin(a),.03),(x+.17*cos(a),y+.17*sin(a),.6),.031,oak)
    block(x-.265,y-.265,x+.265,y+.265,0,.668)


def puffy(name,center,size,col,tilt=0.0,p=.42):
    """A cushion with a soft square cross section, sloping slightly at the back."""
    x,y,z=center
    w,d,h=[a*.5 for a in size]
    steps=20
    verts=[(x+tilt*h,y,z-h)]
    faces=[]
    def curve(q): return (abs(q)**p)*(1 if q>=0 else -1)
    for j in range(1,12):
        a=(j/12-.5)*pi
        b=curve(sin(a))
        for i in range(steps):
            t=i*2*pi/steps
            verts.append((x+curve(cos(a))*w*curve(cos(t))-tilt*h*b,
                          y+curve(cos(a))*d*curve(sin(t)),z+b*h))
    verts.append((x-tilt*h,y,z+h))
    for i in range(steps):
        a=1+i
        b=1+(i+1)%steps
        faces.append((0,b,a))
        for j in range(10):
            faces.append((a,b,b+steps,a+steps))
            a+=steps
            b+=steps
        faces.append((a,b,len(verts)-1))
    cushion=mesh(name,verts,faces,col)
    for polygon in cushion.data.polygons: polygon.use_smooth=True


group('L_living')
cy=2.72
solid('Sofa base',2.45,cy,1.14,3.07,.35,mauve,.064,.055)
box('Sofa skirt',(2.47,cy,.1),(1.14,3.085,.136),pink,.022)
for i in range(22):
    y=cy+(i-10.5)*.138
    box('Pleat',(3.041,y,.077),(.023,.013,.096),mauve,.004)
for i in range(3):
    y=cy+(i-1)*.876
    puffy('Sofa backrest',(2.09,y,.867),(.43,.904,1.14),pink,.13)
    puffy('Seat cushion',(2.65,y,.479),(.93,.875,.247),pink)
for s in (-1,1):
    y=cy+s*1.433
    puffy('Upholstered wing',(2.055,y,1.008),(.32,.344,.975),mauve,.19)
    puffy('Armrest',(2.6,y,.57),(1.02,.29,.61),pink)
    puffy('Rolled arm',(2.622,y,.82),(1.035,.355,.339),pink,p=.68)
    ball('Button',(3.141,y,.82),(.013,.024,.024),plum)
    for angle in (pi/4,-pi/4):
        box('Tuck',(3.139,y,.82),(.01,.124,.008),plum,rot=(angle,0,0))

landscape(.945,2.926,2.12,.56,.62,(1,0),1)
landscape(.945,4.244,2.12,.56,.62,(1,0),0)
for i,col in enumerate((teak,'#db9159','#8bb9cb','#dd9860','#8bb9cb')):
    cyl('Concentric rug',(4.104,cy,.008+i*.004),1.082-i*.241 if i else 1.095,.006,col,64)
side_table(2.339,.854)
lamp(2.339,.854,.669)

group('L_media')
solid('TV stand',5.556,cy,.609,1.7,.49,honey,.022)
box('Stand top',(5.55,cy,.505),(.674,1.756,.064),oak,.017)
box('Media recess',(5.245,cy,.312),(.02,.94,.192),dark,.009)
box('Cable box',(5.213,cy,.27),(.091,.624,.088),ink,.008)
for s in (-1,1):
    box('Cabinet door',(5.225,cy+s*.647,.242),(.05,.296,.368),oak,.01)
    ball('Knob',(5.19,cy+s*.572,.248),(.025,.025,.025),gold)
box('TV base',(5.46,cy,.571),(.357,.716,.055),ink,.019)
box('TV pedestal',(5.457,cy,.665),(.102,.212,.15),ink,.014)
box('Flat panel TV',(5.389,cy,1.135),(.146,1.575,.925),ink,.029)
box('Dark screen',(5.31,cy,1.145),(.018,1.465,.824),'#364450',.008)
ball('Standby LED',(5.307,cy+.661,.703),(.009,.012,.009),'#ff6152')
action('tv','电视',(5.29,cy,1.134),2.77)
group('Act_tv')
for i,col in enumerate(('#fbf2e3','#fcd256','#52d4de','#6fda8c','#e875cc','#fc686b','#5b82ce')):
    box('Test pattern',(5.292,cy+(i-3)*.209,1.235),(.012,.209,.644),col)
    box('Signal bars',(5.292,cy+(i-3)*.209,.823),(.012,.209,.18),
        ('#234475','#f2ebd6','#9d679c','#222634','#38424a','#323c4c','#2a3143')[i])

group('L_hifi')
solid('Stereo cabinet',3.855,5.024,1.602,.39,.749,ink,.021)
for x in (3.296,4.414):
    box('Speaker',(x,4.821,.385),(.452,.035,.696),'#525662',.015)
    for z,r in ((.25,.164),(.572,.091)):
        cyl('Woofer',(x,4.798,z),r,.025,ink,28,(pi/2,0,0))
        cyl('Dust cap',(x,4.779,z),r*.48,.024,'#3f424e',20,(pi/2,0,0))
for z in (.19,.39,.59):
    box('Receiver',(3.855,4.801,z),(.61,.067,.144),'#848995',.009)
    box('Display',(3.855,4.762,z),(.35,.018,.059),'#35485e')
    for x in (3.618,4.092):
        cyl('Dial',(x,4.756,z),.035,.023,ink,16,(pi/2,0,0))
for i,col in enumerate(('#2c7188','#415d72','#73c5c3','#c47457')):
    box('Record sleeve',(3.205+i*.059,5,.922),(.054,.334,.352),col,.005)
ball('Vase',(4.291,5.022,.922),(.114,.114,.163),'#f7dfac')
cyl('Vase lip',(4.291,5.022,1.054),.085,.057,'#f1c596')
for i in range(5):
    b=4.291+.15*cos(i*2.42),5.022+.082*sin(i*2.42),1.305+.05*sin(i)
    rod('Stem',(4.291,5.022,1.054),b,.008,pine)
    ball('Flower',b,(.059,.054,.068),('#e97458','#f9cb59')[i%2])
side_table(5.192,4.901)
lamp(5.192,4.901,.669)
for i in range(3):
    landscape(3.302+i*.54,5.274,1.863+.266*(i%2),.38,.486,(0,-1),i)


def curtains(x,y,z,w,h,side,col,shading):
    nx,ny=side
    def pt(a,b,d):
        return (x-ny*a+nx*d,y+nx*a+ny*d,z+b)
    rod('Curtain rail',pt(-w*.61,h*.54,.16),pt(w*.61,h*.54,.16),.024,teak)
    for sign in (-1,1):
        ball('Finial',pt(sign*w*.61,h*.54,.16),(.052,.052,.052),honey)
        for i in range(4):
            a=(.532-i*.044)*w*sign
            p=pt(a,0,.139+i%2*.041)
            panel('Drape',*p,.065*w,h*1.08,.097,col if i%2 else shading,side,.031)
    if col=='#edadd8':
        for i in range(12):
            p=pt((i-5.5)*w*.091,h*.465,.229)
            panel('Valance',*p,.104*w,.238,.09,col if i%2 else shading,side,.033)


def chair(x,y,nx,ny,finish=oak):
    def pt(a,b,z): return x+ny*a+nx*b,y-nx*a+ny*b,z
    box('Chair seat',(x,y,.463),(.46,.46,.071),finish,.044)
    block(x-.224,y-.224,x+.224,y+.224,0,1)
    for i in (-1,1):
        for j in (-1,1):
            rod('Chair leg',pt(.185*i,.185*j,.018),pt(.16*i,.16*j,.455),.028,finish)
    for i in range(-2,3):
        rod('Spindle',pt(i*.093,-.177,.47),pt(i*.095,-.205,1.015-.019*i*i),
            .023 if abs(i)==2 else .016,finish)
    for i in range(-2,2):
        rod('Bentwood',pt(i*.095,-.205,1.015-.019*i*i),
            pt((i+1)*.095,-.205,1.015-.019*(i+1)**2),.031,finish)


def table(x,y,w,d,col):
    box('Table',(x,y,.749),(w,d,.078),oak,.023)
    for i in [-1,1]:
        for j in [-1,1]:
            a,b=x+i*(w/2-.108),y+j*(d/2-.108)
            cyl('Turned leg',(a,b,.389),.051,.771,oak,12)
    box('Tablecloth',(x,y,.777),(w+.036,d+.036,.055),col,.024)
    for i in [-1,1]:
        box('Tablecloth hem',(x+i*(w/2+.01),y,.639),(.035,d+.031,.299),col,.014)
        box('Tablecloth hem',(x,y+i*(d/2+.01),.639),(w+.031,.033,.299),col,.014)
    block(x-w/2,y-d/2,x+w/2,y+d/2,0,.801)


def place_setting(x,y,nx,ny):
    def pt(a,b,z): return x+ny*a+nx*b,y-nx*a+ny*b,z
    cyl('Breakfast plate',(x,y,.817),.144,.024,ivory,24)
    cyl('Plate stripe',(x,y,.831),.125,.007,steel,24)
    cyl('Porcelain',(x,y,.836),.117,.007,ivory,24)
    cyl('Fried egg',pt(.016,-.026,.852),.072,.016,'#fffdef',16)
    ball('Yolk',pt(.011,-.026,.856),(.032,.032,.019),gold)
    for n in (0,1):
        panel('Bacon',*pt(-.013,.057+.031*n,.849),.141,.023,.016,'#b05e42',(nx,ny),.005)
    rod('Fork',pt(-.205,-.098,.816),pt(-.205,.076,.816),.009,steel)
    for i in (-1,0,1):
        rod('Tine',pt(-.205,.046,.816),pt(-.205+i*.014,.108,.816),.004,steel)
    cyl('Tumbler',pt(.175,.174,.877),.052,.138,glass,16)
    cyl('Orange juice',pt(.175,.174,.865),.053,.088,'#edac46',16)


group('L_breakfast')
table(-3.405,2.721,1.035,1.935,'#e1a2c8')
for s in (-1,1):
    chair(-3.405,2.721+1.106*s,0,-s)
    place_setting(-3.405,2.721+.736*s,0,-s)
    for d in (-1,1):
        chair(-3.405+.672*s,2.721+d*.361,-s,0)
        place_setting(-3.405+.276*s,2.721+d*.361,-s,0)


group('L_kitchen')
counter='#d3dcca'
def cabinets(x,y,side,w,count,upper=False,top=1.72):
    nx,ny=side
    depth=.378 if upper else .606
    z1,z2=(top,2.71) if upper else (.065,.907)
    def pt(a,d,z): return x-ny*a+nx*d,y+nx*a+ny*d,z
    panel('Cupboard',*pt(0,depth/2,(z1+z2)/2),w,z2-z1,depth,oak,side,.008)
    panel('Cornice' if upper else 'Worktop',*pt(0,depth/2+.006,z2+.021),
          w+.011,.055,depth+.043,honey if upper else counter,side,.012)
    if not upper:
        panel('Toe kick',*pt(0,depth/2,.052),w-.032,.096,depth-.05,dark,side)
        p=pt(0,depth/2,0)
        a,b=(depth/2,w/2) if nx else (w/2,depth/2)
        block(p[0]-a,p[1]-b,p[0]+a,p[1]+b,0,z2+.041)
    for i in range(count):
        u=w*((i+.5)/count-.5)
        p=pt(u,depth+.012,(z1+z2)/2)
        panel('Shaker door',*p,w/count-.018,z2-z1-.027,.035,honey,side,.015)
        panel('Inset',*pt(u,depth+.033,p[2]),w/count-.103,z2-z1-.11,.015,'#ca9353',side)
        handle=pt(u+(.5*w/count-.092)*(1 if i%2==0 else -1),
                  depth+.069,z1+.126 if upper else z2-.118)
        ball('Knob',handle,(.027,.027,.027),teak)


cabinets(-5.903,2.114,(1,0),2.825,5)
cabinets(-5.903,1.173,(1,0),.925,2,True)
cabinets(-5.903,3.348,(1,0),.461,1,True)
cabinets(-3.495,.098,(0,1),4.813,8)
cabinets(-5.317,.098,(0,1),1.125,2,True)
cabinets(-1.883,.098,(0,1),1.659,3,True)
cabinets(-.953,2.605,(-1,0),.631,1)
cabinets(-.953,2.605,(-1,0),.631,1,True)
cabinets(-.953,4.542,(-1,0),1.081,2,True,2.139)
curtains(-3.75,.105,1.76,1.652,1.376,(0,1),'#edadd8','#ce89ba')
curtains(-5.911,2.4,1.75,1.388,1.301,(1,0),'#edadd8','#ce89ba')
curtains(3.75,.101,1.76,1.65,1.43,(0,1),'#f6d889','#dbb264')

box('Sink rim',(-5.572,2.4,.972),(.499,.933,.051),steel,.029)
box('Sink bowl',(-5.55,2.4,.999),(.371,.812,.021),'#66828d',.011)
cyl('Plug',(-5.567,2.4,1.012),.052,.012,steel)
rod('Faucet',(-5.809,2.4,.933),(-5.809,2.4,1.291),.029,steel)
rod('Spout',(-5.809,2.4,1.28),(-5.612,2.4,1.28),.028,steel)
cyl('Aerator',(-5.612,2.4,1.249),.032,.089,steel)
for i in (-1,1):
    cyl('Tap',(-5.809,2.4+i*.137,1.027),.043,.067,steel)
    cyl('Hot and cold',(-5.809,2.4+i*.137,1.066),.021,.01,'#c2514a' if i==1 else '#4c86a2')
box('Dishwasher',(-5.262,3.249,.494),(.056,.57,.85),ivory,.014)
box('Dishwasher controls',(-5.225,3.249,.805),(.021,.57,.115),steel,.006)

solid('Refrigerator',-1.374,4.542,.839,1.032,2.108,'#a6b5c4',.041)
for z,h in ((.719,1.412),(1.772,.667)):
    box('Fridge door',(-1.831,4.542,z),(.118,1.019,h),'#c7d4e4',.032)
    box('Fridge handle',(-1.933,4.166,1.213 if z<1 else 1.723),(.086,.062,.378),'#637082',.022)
for y,z,col,angle in ((4.655,1.784,'#fff1ad',.12),(4.382,1.854,ivory,-.052)):
    box('Reminder',(-1.895,y,z),(.008,.213,.244),col,rot=(angle,0,0))
    cyl('Magnet',(-1.916,y,z+.088),.029,.039,'#dd6f4f',16,(0,pi/2,0))
solid('Oven',-1.308,3.455,.691,1.038,.938,'#a4a9af',.026)
box('Oven window',(-1.657,3.455,.425),(.061,.876,.489),ink,.023)
box('Oven glass',(-1.691,3.455,.427),(.023,.794,.411),'#506071',.008)
box('Oven pull',(-1.728,3.455,.722),(.172,.852,.044),steel,.018)
box('Cooktop',(-1.308,3.455,.939),(.709,1.061,.036),ivory,.012)
for i in range(4):
    x,y=-1.323+(-.169,.169)[i%2],3.455+(-.268,.268)[i//2]
    cyl('Burner',(x,y,.977),.131,.035,ink)
    cyl('Hotplate',(x,y,.992),.082,.026,'#484e56')
    cyl('Temperature dial',(-1.674,3.155+i*.2,.852),.048,.067,ink,16,(0,pi/2,0))
box('Range hood',(-1.269,3.452,1.9),(.632,1.033,.226),steel,.044)
box('Extractor',(-1.164,3.452,2.338),(.421,.551,.869),steel,.019)
box('Extractor grille',(-1.269,3.452,1.774),(.595,.931,.045),ink,.017)

solid('Coffee maker',-5.658,1.152,.248,.336,.448,ink,.024,.956)
box('Brewer',(-5.53,1.152,1.371),(.441,.358,.147),'#4a5963',.025)
box('Hot plate',(-5.532,1.152,.989),(.462,.34,.074),ink,.012)
ball('Carafe',(-5.424,1.151,1.146),(.113,.121,.123),'#644234')
cyl('Carafe lid',(-5.424,1.151,1.247),.105,.041,steel)
box('Pot handle',(-5.424,1.282,1.163),(.039,.085,.136),ink,.008)
ball('Power indicator',(-5.303,1.24,1.361),(.009,.019,.019),'#93d799')
action('coffee','咖啡机',(-5.42,1.1,1.15),1.85)
box('Toaster',(-2.35,.425,1.105),(.357,.243,.291),steel,.043)
for i in (-1,1):
    box('Bread slot',(-2.35,.425+i*.051,1.254),(.256,.041,.012),ink,.005)
box('Wall phone',(-5.375,5.234,1.604),(.207,.099,.448),ivory,.032)
box('Handset',(-5.424,5.131,1.612),(.078,.094,.401),'#eddfb1',.029)
for i in range(9):
    box('Phone key',(-5.359+.031*(i%3),5.179,1.574+.035*(i//3)),(.021,.017,.019),ink)
for i in range(12):
    def cord(k):
        return (-5.419+.128*k/12,5.123+.073*k/12,1.427-.241*sin(k*pi/12))
    rod('Phone cord',cord(i),cord(i+1),.009,dark)
ball('Oval frame',(-4.187,5.242,1.901),(.318,.054,.428),teak)
ball('Oval matte',(-4.187,5.211,1.901),(.267,.039,.372),glass)
for i in (-1,0,1):
    a,b=-4.187+i*.129,2.056-.137*abs(i)
    rod('Flower stem',(-4.187,5.155,1.614),(a,5.155,b),.01,pine)
    for j in range(6):
        ball('Petal',(a+.057*cos(pi*j/3),5.152,b+.057*sin(pi*j/3)),(.034,.012,.036),pink)
    ball('Flower centre',(a,5.141,b),(.04,.013,.04),gold)


group('L_dining')
table(-3.42,7.213,2.257,1.153,'#f3f2e3')
for i in (-1,1):
    chair(-3.42+1.313*i,7.213,-i,0)
    for j in (-1,1):
        chair(-3.42+.56*j,7.213+i*.731,0,-i)
for x,y in [(-3.42+.56*j,7.213+i*.341) for i in (-1,1) for j in (-1,1)]+[
        (-3.42+i*.898,7.213) for i in (-1,1)]:
    cyl('Dinner plate',(x,y,.819),.171,.027,ivory,26)
    cyl('Rim',(x,y,.837),.151,.011,steel,26)
    cyl('China',(x,y,.845),.136,.011,ivory,26)
    a,b=x+.218,y-.122 if y>7.213 else y+.122
    if x>-2.65 or x<-4.2: a,b=x,y+.258
    cyl('Glass foot',(a,b,.82),.061,.015,glass,14)
    cyl('Stem',(a,b,.894),.011,.159,glass,12)
    ball('Bowl',(a,b,.987),(.079,.079,.079),glass)
    cyl('Wine',(a,b,1.018),.079,.066,'#923e56',18)
    cyl('Lip',(a,b,1.054),.082,.012,glass,18)
ball('Serving platter',(-3.42,7.213,.837),(.373,.225,.039),ivory)
for i in range(5):
    a=-3.64+i*.113
    ball('Roast', (a,7.213,.922),(.091,.134,.075),'#b7734c')
    ball('Parsley',(a,7.066,.89),(.044,.054,.033),'#70965d')

solid('Sideboard',-4.319,5.656,2.077,.404,.817,teak,.026)
box('Serving top',(-4.319,5.66,.84),(2.166,.471,.069),oak,.012)
for i in range(4):
    x=-5.084+i*.51
    box('Sideboard door',(x,5.865,.432),(.483,.05,.673),honey,.012)
    ball('Cabinet knob',(x+.143*(-1 if i%2 else 1),5.904,.494),(.027,.027,.027),gold)
box('Hutch back',(-4.319,5.483,1.632),(2.079,.064,1.525),teak)
for x in (-5.31,-3.328):
    box('Hutch upright',(x,5.607,1.658),(.103,.285,1.565),oak,.015)
for z in (1.362,1.876,2.411):
    box('Hutch shelf',(-4.319,5.612,z),(2.058,.347,.066),honey,.01)
for i in range(5):
    for j in (0,1):
        x,z=-5.06+i*.371,1.574+j*.513
        cyl('Porcelain',(x,5.653,z),.177,.03,ivory,24,(pi/2,0,0))
        cyl('Glaze',(x,5.674,z),.132,.012,'#afcadd',24,(pi/2,0,0))
        cyl('Porcelain',(x,5.684,z),.108,.012,ivory,24,(pi/2,0,0))
landscape(-5.895,7.14,1.891,1.581,1.082,(1,0),2)
for y in (5.974,8.312): landscape(-5.895,y,1.911,.445,.521,(1,0),0)
curtains(-3.4,8.894,1.79,1.81,1.376,(0,-1),'#efaaba','#d18498')

group('L_music')
# Upright, bench and framed sailboat from the opening piano scene.
px,py=5.631,7.127
blackwood='#31353e'
solid('Piano',px,py,.474,1.894,1.383,blackwood,.038)
box('Piano lid',(px,py,1.411),(.563,1.967,.071),ink,.024)
box('Fallboard',(5.361,py,1.076),(.103,1.864,.576),'#424451',.016)
box('Keyboard tray',(5.201,py,.754),(.451,1.859,.107),ink,.013)
for i in (-1,1):
    y=py+.907*i
    box('Cheek',(5.183,y,.862),(.402,.085,.206),blackwood,.019)
    box('Piano leg',(5.094,y,.376),(.107,.102,.714),ink,.017)
    box('Caster foot',(5.268,y,.073),(.632,.108,.081),ink,.016)
    cyl('Caster',(5.085,y,.045),.043,.059,gold,12,(pi/2,0,0))
for i in range(52):
    y=py+(25.5-i)*.033
    key=box('Natural %02d'%(i+1),(5.156,y,.827),(.331,.031,.046),ivory)
    key['ink']=False
    if i%7 not in (1,4) and i<51:
        key=box('Sharp',(5.214,y-.0165,.865),(.212,.023,.037),ink)
        key['ink']=False
for i in (-1,0,1): box('Pedal',(5.302,py+i*.095,.093),(.241,.059,.037),gold,.013)
box('Music stand',(5.29,py,.919),(.147,.731,.037),ink,.008)
for s in (-1,1):
    y=py+.146*s
    box('Music book',(5.29,y,1.137),(.028,.287,.403),ivory,.007)
    for j in range(3):
        for k in range(5):
            z=1.007+.119*j+.009*k
            line=box('Staff',(5.272,y,z),(.005,.245,.002),'#676275')
            line['ink']=False
        for k in range(5):
            z=1.007+.119*j+.009*((j+k*2+s)%5)
            a=y-.098+.047*k
            cyl('Note',(5.269,a,z),.008,.005,ink,8,(0,pi/2,0))
            line=box('Stem',(5.269,a-.007,z+.015),(.004,.003,.029),ink)
            line['ink']=False
block(4.988,py-.94,5.5,py+.94,0,1)
solid('Piano stool',4.603,py,.373,1.127,.106,ink,.021,.393)
box('Velvet cushion',(4.603,py,.504),(.405,1.161,.124),'#a84568',.056)
for i in (-1,1):
    for j in (-1,1):
        box('Bench leg',(4.603+i*.141,py+j*.518,.208),(.064,.064,.416),ink,.012)
landscape(5.896,py,2.073,.814,.706,(-1,0),3)
action('piano','钢琴',(5.24,7.1,.9),2.2)
solid('Settee',3.211,8.398,2.245,.855,.375,'#74985e',.071,.064)
for i in (-1,0,1):
    puffy('Green cushion',(3.211+.653*i,8.28,.476),(.679,.676,.182),'#99bc76')
    puffy('Green back',(3.211+.677*i,8.697,.766),(.709,.347,.947),'#97b274')
for i in (-1,1):
    puffy('Settee arm',(3.211+1.072*i,8.41,.563),(.227,.836,.571),'#87a369')
    side_table(3.211+1.593*i,8.416)
    lamp(3.211+1.593*i,8.416,.669)
box('Salon rug',(3.174,6.817,.016),(1.972,1.734,.026),'#9b5675',.012)
box('Rug field',(3.174,6.817,.032),(1.704,1.466,.011),'#ce8094',.004)
curtains(3.4,8.894,1.79,1.81,1.376,(0,-1),'#f5c055','#d88b45')
landscape(4.241,5.444,1.953,1.274,.919,(0,1),0)


group('L_lights')
for x,y in ((-3.42,2.55),(-3.42,7.21),(3.475,7.13),(3.425,2.6),(0,7.851)):
    cyl('Ceiling rose',(x,y,3.174),.239,.047,butter,24)
    ball('Frosted glass',(x,y,3.143),(.202,.202,.107),'#fdf9df')
    ball('Finial',(x,y,3.041),(.032,.032,.032),honey)
