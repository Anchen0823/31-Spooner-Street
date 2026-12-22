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
# Open stringer toward the living room. The steps still stop the walker.
block(.78,2.52,.94,5.36,0,3.2)
for i in range(12):
    y0=2.55+i*4.3/18
    y1=min(5.36,y0+4.3/18)
    z=(i+1)*3.35/18
    box('Stair wall',(.858,(y0+y1)/2,z/2),(.16,y1-y0,z),sea)['ink']=False
    box('Tread return',(.855,(y0+y1)/2-.01,z-.021),(.244,y1-y0+.028,.055),honey,.009)
    if i:
        rod('Baluster',(.843,y0+.103,z),(.843,y0+.103,z+.92),.028,oak)
        for off in [.085,.813]:
            cyl('Turned collar',(.843,y0+.103,z+off),.041,.073,honey,16)
box('Parlour skirting',(.95,3.955,.068),(.041,2.81,.136),trim,.009)
rod('Parlour banister',(.844,2.56,1.026),(.844,5.36,3.20),.056,oak)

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
    x=.685*s if s<0 else .844
    if s<0:rod('Handrail',(x,2.56,1.02),(x,6.85,4.35),.043,teak)
    else:rod('Handrail',(.697,5.25,3.109),(.697,6.85,4.35),.043,teak)
    for i in range(0 if s<0 else 12,n,3):
        y,z=2.55+tread*(i+.5),rise*(i+1)
        rod('Rail support',(.69*s,y,z+.72),(.77*s,y,z+.72),.018,gold)
        rod('Rail bracket',(.69*s,y,z+.72),(.69*s,y,z+.92),.018,gold)
    cyl('Newel',(x,2.58,.53),.065,1.06,oak,24)
    for height,extent in ((.31,.083),(.36,.079),(.83,.072),(.94,.091),(1.02,.093)):
        cyl('Turned band',(x,2.58,height),extent,.051,honey,24)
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
    cyl('Apron',(x,y,.541),.267,.109,oak,36)
    box('Table drawer',(x+.183,y-.183,.55),(.165,.057,.086),honey,.008,(0,0,pi/4))
    ball('Knob',(x+.214,y-.214,.545),(.027,.027,.027),teak)
    cyl('Pedestal',(x,y,.33),.042,.451,oak,28)
    for h,w in ((.151,.07),(.205,.063),(.454,.079)):
        ball('Turned bead',(x,y,h),(w,w,w*.75),honey)
    for a in [0,2*pi/3,4*pi/3]:
        path=[(x+d*cos(a),y+d*sin(a),z) for d,z in ((0,.143),(.119,.116),(.185,.047),(.241,.027))]
        for start,end in zip(path,path[1:]):rod('Scroll foot',start,end,.029,oak)
        ball('Scroll',path[-1],(.046,.046,.031),oak)
    block(x-.265,y-.265,x+.265,y+.265,0,.668)


def puffy(name,center,size,col,tilt=0.0,p=.42,flare=0):
    """A cushion with a soft square cross section, sloping slightly at the back."""
    x,y,z=center
    w,d,h=[a*.5 for a in size]
    steps=44
    verts=[(x+tilt*h,y,z-h)]
    faces=[]
    def curve(q): return (abs(q)**p)*(1 if q>=0 else -1)
    for j in range(1,24):
        a=(j/24-.5)*pi
        b=curve(sin(a))
        for i in range(steps):
            t=i*2*pi/steps
            verts.append((x+curve(cos(a))*w*curve(cos(t))-tilt*h*b,
                          y+curve(cos(a))*d*curve(sin(t))+flare*b,z+b*h))
    verts.append((x-tilt*h,y,z+h))
    for i in range(steps):
        a=1+i
        b=1+(i+1)%steps
        faces.append((0,b,a))
        for j in range(22):
            faces.append((a,b,b+steps,a+steps))
            a+=steps
            b+=steps
        faces.append((a,b,len(verts)-1))
    cushion=mesh(name,verts,faces,col)
    for polygon in cushion.data.polygons: polygon.use_smooth=True


group('L_living')
cy=2.72
solid('Sofa base',2.45,cy,1.14,3.07,.35,mauve,.064,.055)
# Scalloped skirt and fitted piping follow the actual upholstery.
def piping(label,points,radius,color):
    path=[Vector(p) for p in points]
    verts=[];faces=[]
    for i,p in enumerate(path):
        t=(path[(i+1)%len(path)]-path[i-1]).normalized()
        u=t.orthogonal().normalized()
        if i: u=(last-t*last.dot(t)).normalized()
        last=u
        v=t.cross(u)
        for j in range(8):
            a=j*pi/4
            verts.append(p+(u*cos(a)+v*sin(a))*radius)
            b=i*8+j;c=i*8+(j+1)%8
            faces.append((b,c,(c+8)%(len(path)*8),(b+8)%(len(path)*8)))
    seam=mesh(label,verts,faces,color)
    for poly in seam.data.polygons:poly.use_smooth=True

def soft(q,p=.42):return math.copysign(abs(q)**p,q)
def hem(t,h):
    return (2.47+(.592+.009*cos(28*t)-.025*h)*soft(cos(t),.18),
            cy+(1.585+.01*cos(32*t)-.035*h)*soft(sin(t),.18),
            .03+h*.146+(.009*cos(38*t)+.004*cos(18*t))*(1-h))
verts=[];faces=[]
for j in range(3):
    for i in range(288):
        verts.append(hem(i*pi/144,j/2))
        if j:
            a=i+288*j;b=(i+1)%288+288*j
            faces.append((a-288,b-288,b,a))
mesh('Sofa gathered skirt',verts,faces,pink)
piping('Skirt stitch',[hem(i*pi/144,1) for i in range(288)],.009,plum)
piping('Scalloped hem',verts[:288],.0055,plum)
for i in range(3):
    y=cy+(i-1)*.876
    puffy('Sofa backrest',(2.09,y,.867),(.46,.901,1.14),pink,.19)
    puffy('Seat cushion',(2.65,y,.494),(.93,.875,.276),pink)
    ts=[t*pi/40 for t in range(80)]
    piping('Box cushion welt',[(2.65+.465*soft(cos(t)),y+.4375*soft(sin(t)),.494) for t in ts],.007,plum)
    piping('Sofa welt',[(2.09-.108*soft(sin(t)),y+.451*soft(cos(t)),.867+.571*soft(sin(t))) for t in ts],.0095,plum)
    if i<2:
        piping('Backrest seam',[(2.09-.103*soft(sin(t))+.217*soft(cos(t)),y+.438,.867+.535*soft(sin(t))) for t in ts],.009,plum)
for s in (-1,1):
    y=cy+s*1.433
    puffy('Upholstered wing',(2.055,y,1.008),(.395,.344,1.041),mauve,.22,flare=s*.106)
    puffy('Armrest',(2.6,y,.57),(1.02,.30,.61),pink)
    puffy('Rolled arm',(2.622,y,.82),(1.035,.395,.385),pink,p=.56)
    ball('Button',(3.141,y,.82),(.013,.026,.026),plum)
    ball('Fabric',(3.147,y,.82),(.012,.02,.02),mauve)
    for i in range(6):
        a=pi/12+i*pi/3
        rod('Tufting',(3.143,y,.82),(3.132,y+.071*cos(a),.82+.071*sin(a)),.004,plum)

landscape(-.776,2.978,1.927,.546,.641,(1,0),1)
landscape(-.776,4.128,2.595,.546,.641,(1,0),0)
for i,(r,col) in enumerate([(1.046,dark),(1.031,'#dd9860'),(.813,dark),(.801,'#77b3ca'),(.577,dark),(.565,'#dd9860'),(.332,dark),(.321,'#77b3ca')]):
    oval=cyl('Concentric rug',(4.104,cy,.006+i*.0026),r,.004,col,100)
    oval.scale.y=1.46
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
    ball('Leaves',b,(.123,.107,.117),('#1f7151','#33894d')[i%2])
    for j in range(6):
        angle=j*pi/3
        ball('Daisy',(b[0]+.032*cos(angle),b[1]-.103,b[2]+.032*sin(angle)),(.023,.016,.022),'#ed7253')
    ball('Stamen',(b[0],b[1]-.121,b[2]),(.018,.014,.018),gold)
side_table(5.192,4.901)
lamp(5.192,4.901,.669)
box('Turntable',(3.841,5.017,.793),(.581,.362,.092),'#344452',.012)
cyl('Record',(3.791,5.01,.855),.153,.024,ink,48)
cyl('Label',(3.791,5.01,.87),.057,.008,'#d68f55',36)
rod('Pickup',(4.073,5.139,.881),(3.953,4.946,.897),.012,steel)
box('Dust cover',(3.841,5.078,.963),(.586,.297,.026),'#456473',.009,(.87,0,0))
box('Light switches',(2.989,5.25,1.367),(.223,.042,.155),ivory,.012)
for i in range(3):
    box('Toggle',(2.934+i*.057,5.219,1.37),(.028,.03,.069),steel,.006)


def cloth(name,pt,n,levels,col,seam,reverse=False,closed=False):
    """Sample a continuous drape. Narrow rows in the weave carry the hem."""
    stride=n if closed else n+1
    vertices=[pt(i/n,t) for t,_ in levels for i in range(stride)]
    faces=[]
    for j in range(len(levels)-1):
        for i in range(n):
            a=j*stride+i
            b=j*stride+(i+1)%stride
            q=(a,b,b+stride,a+stride)
            faces.append(q[::-1] if reverse else q)
    fabric=mesh(name,vertices,faces,col).data
    fabric.materials.append(mat(seam))
    for face in fabric.polygons:
        face.use_smooth=True
        face.material_index=levels[face.index//n][1]


def curtains(x,y,z,w,h,side,col,shading):
    nx,ny=side
    def pt(a,b,d):
        return (x-ny*a+nx*d,y+nx*a+ny*d,z+b)
    # Leave the side cupboards clear of both the hardware and the ruffles.
    rod('Curtain rail',pt(-w*.56,h*.582,.14),pt(w*.56,h*.582,.14),.018,teak)
    for sign in (-1,1):
        ball('Finial',pt(sign*w*.56,h*.582,.14),(.034,.034,.034),honey)
        def drape(u,t):
            # Fan out above the tieback, with three folds that fall free below it.
            taper=abs(t-.395)
            width=.077+(.26 if t>.395 else .21)*taper**.86
            a=.475+.036*taper-width*(.844-u)
            wave=sin(6*pi*u+1.3*t+.4*sin(4*pi*u))
            d=.123+(.012+.037*taper)*wave+.019*sin(pi*u)
            return pt(sign*w*a,h*(-.473+1.052*t)+.012*wave*(1-t),d)
        cloth('Gathered linen',drape,32,
              [(0,0),(.012,1),(.018,0)]+[(i/20,0) for i in range(1,21)],
              col,shading,reverse=sign<0)
        def sash(u,t):
            angle=u*2*pi
            return pt(sign*w*(.445+.05*cos(angle)),
                      h*(-.058+.018*sin(angle)**2+.045*(t-.5)+.005*cos(angle)),
                      .132+.053*sin(angle))
        cloth('Tieback',sash,32,[(0,1),(.12,0),(.88,1),(1,0)],
              col,shading,reverse=sign<0,closed=True)
    def valance(u,t):
        wave=cos(26*pi*u+.37*cos(14*pi*u)+.5*t)
        edge=.599-.236*(1-t)
        return pt(w*(u-.5)*(1.079-.031*sin(pi*t)),
                  h*edge+.009*wave-.01*cos(8*pi*u)*(1-t),
                  .222+.024*wave+.017*cos(2*pi*t)-.022*t)
    cloth('Ruffled valance',valance,128,
          [(0,0),(.038,1),(.061,0),(.18,0),(.38,0),(.56,0),(.664,1),
           (.709,0),(.872,0),(.98,1),(1,0)],col,shading)


def chair(x,y,nx,ny,finish=oak):
    def pt(a,b,z): return x+ny*a+nx*b,y-nx*a+ny*b,z
    box('Chair seat',(x,y,.463),(.46,.46,.071),finish,.044)
    block(x-.224,y-.224,x+.224,y+.224,0,1)
    for i in (-1,1):
        for j in (-1,1):
            rod('Chair leg',pt(.185*i,.185*j,.018),pt(.16*i,.16*j,.455),.028,finish)
    for i in (-1.5,-.5,.5,1.5):
        rod('Spindle',pt(i*.116,-.177,.47),pt(i*.116,-.21,.848),.014,finish)
    panel('Maple chair back',*pt(0,-.21,.924),.459,.267,.054,finish,(nx,ny),.024)
    for i in (-1,1):
        rod('Stretcher',pt(.173*i,-.176,.224),pt(.173*i,.176,.224),.013,finish)


def table(x,y,w,d,col):
    box('Table',(x,y,.749),(w,d,.078),oak,.023)
    for i in [-1,1]:
        for j in [-1,1]:
            a,b=x+i*(w/2-.108),y+j*(d/2-.108)
            cyl('Turned leg',(a,b,.389),.051,.771,oak,12)
    # Lay the cloth around a rounded rectangle. A little extra fabric
    # gathers at the corners and the hem rises over the chair seats.
    def skirt(u,t):
        a=u*2*pi
        cx,cy=cos(a),sin(a)
        scale=(abs(cx)**64+abs(cy)**64)**(-1/64)
        if t<0:
            return (x+cx*scale*(w*.5-.006),y+cy*scale*(d*.5-.006),.805)
        corner=abs(sin(a*2))**28
        wave=sin(32*a)*corner+sin(20*a+.3)*.21
        fold=.008+t**1.4*(.022+.039*corner+.028*wave)
        z=.799-t*(.283+.04*corner+.016*wave)
        return (x+cx*scale*(w*.5+fold),y+cy*scale*(d*.5+fold),z)
    n=288
    mesh('Tablecloth',[skirt(i/n,-1) for i in range(n)],[tuple(range(n))],col)
    cloth('Pleated skirt',skirt,n,
          [(-1,0),(0,0),(.06,0),(.19,0),(.4,0),(.66,0),(.89,0),(.934,1),(.95,0),(1,0)],
          col,'#d88caf' if col!='#f3f2e3' else '#dfd9bb',reverse=True,closed=True)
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
table(-3.405,2.721,1.035,1.935,'#eeafd0')
for s in (-1,1):
    chair(-3.405,2.721+1.106*s,0,-s,'#b86826')
    place_setting(-3.405,2.721+.736*s,0,-s)
    for d in (-1,1):
        chair(-3.405+.672*s,2.721+d*.361,-s,0,'#b86826')
        place_setting(-3.405+.276*s,2.721+d*.361,-s,0)


group('L_kitchen')
counter='#fffbe1'
maple,apricot,caramel='#e9a852','#f4b765','#bb7538'


def splash(x,y,side,length):
    nx,ny=side
    def pt(u,v,z): return x-ny*u+nx*v,y+nx*u+ny*v,z
    n=round(length/.144)
    pitch=length/n
    panel('Grout',*pt(0,.009,1.34),length,.78,.018,'#cfc9a3',side)['ink']=False
    for i in range(n):
        for j in range(5):
            tile=panel('Glazed tile',*pt((i+.5-n/2)*pitch,.022,1.029+j*.156),
                       pitch-.004,.152,.009,('#eeeacd','#f3f0d2')[(i+j)%2],side)
            tile['ink']=False
    panel('Backsplash',*pt(0,.033,1.018),length,.142,.052,'#f3ecd6',side,.01)


splash(-5.90,.875,(1,0),1.54)
splash(-5.90,3.358,(1,0),.431)
splash(-5.266,.103,(0,1),1.252)
splash(-1.966,.103,(0,1),1.814)
splash(-.951,3.14,(-1,0),1.7)


def cabinets(x,y,side,w,count,upper=False,top=1.72):
    nx,ny=side
    depth=.378 if upper else .606
    z1,z2=(top,2.71) if upper else (.065,.907)
    def pt(a,d,z): return x-ny*a+nx*d,y+nx*a+ny*d,z
    panel('Cupboard',*pt(0,depth/2,(z1+z2)/2),w,z2-z1,depth,caramel,side,.008)
    panel('Cornice' if upper else 'Worktop',*pt(0,depth/2+.006,z2+.021),
          w+.011,.055,depth+.043,apricot if upper else counter,side,.012)
    if not upper:
        panel('Toe kick',*pt(0,depth/2,.052),w-.032,.096,depth-.05,'#9a5627',side)
        p=pt(0,depth/2,0)
        a,b=(depth/2,w/2) if nx else (w/2,depth/2)
        block(p[0]-a,p[1]-b,p[0]+a,p[1]+b,0,z2+.041)
    def pull(a,z):
        rod('Knob stem',pt(a,depth+.031,z),pt(a,depth+.06,z),.012,'#86511f')
        ball('Brass rim',pt(a,depth+.059,z),(.025,.025,.025),'#995228')
        ball('Brass pull',pt(a,depth+.067,z),(.021,.021,.021),'#ffca68')
    def front(a,bottom,height,label):
        panel(label,*pt(a,depth+.01,bottom+height/2),w/count-.014,height,
              .033,maple,side,.009)
        panel('Recess',*pt(a,depth+.027,bottom+height/2),w/count-.075,
              height-.061,.006,'#a76427',side)['ink']=False
        panel('Inlay',*pt(a,depth+.031,bottom+height/2),w/count-.086,
              height-.072,.009,apricot,side,.004)
    for i in range(count):
        u=w*((i+.5)/count-.5)
        if not upper and ((nx==1 and i==count-1) or (ny==1 and i==count-1)):
            continue # dishwasher and inaccessible inside corner
        edge=1 if i%2==0 else -1
        top_z=z2-.012
        if not upper:
            front(u,top_z-.183,.183,'Drawer front')
            if nx==1 and i in (2,3):
                for z in (top_z-.066,top_z-.111):
                    panel('Sink vent',*pt(u,depth+.037,z),.208,.013,.007,caramel,side,.002)
            elif not (ny==1 and i==4):
                pull(u,top_z-.093)
            top_z-=.199
        front(u,z1+.012,top_z-z1-.012,'Shaker door')
        if upper or not (ny==1 and i==4): # hidden by the striped dish towel
            pull(u+edge*(.5*w/count-.092),z1+.104 if upper else top_z-.092)
        for height in (z1+.107,top_z-.092):
            a=u-edge*(.5*w/count-.011)
            cyl('Barrel hinge',pt(a,depth+.027,height),.01,.066,'#9b6531',12)
            cyl('Hinge pin',pt(a,depth+.027,height),.011,.022,'#ffd177',12)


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
cyl('Faucet base',(-5.739,2.4,1.024),.048,.086,steel,24)
rod('Faucet',(-5.739,2.4,1.061),(-5.739,2.4,1.134),.025,steel)
def spout(u,v):
    a,b=pi*v,2*pi*u
    r=.023*cos(b)
    return -5.624-(.115+r)*cos(a),2.4+.023*sin(b),1.134+(.135+r)*sin(a)
cloth('Gooseneck',spout,16,[(j/24,0) for j in range(25)],steel,steel,reverse=True,closed=True)
cyl('Aerator',(-5.509,2.4,1.121),.028,.042,steel)
for i in (-1,1):
    cyl('Tap',(-5.739,2.4+i*.137,1.027),.043,.067,steel)
    cyl('Hot and cold',(-5.739,2.4+i*.137,1.066),.021,.01,'#c2514a' if i==1 else '#4c86a2')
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
    box('Dial marker',(-1.709,3.155+i*.2,.863),(.009,.007,.055),ivory,.002,(-.51,0,0))
box('Tea towel',(-1.803,3.455,.607),(.033,.299,.287),'#6abdba',.011)
for z in (.493,.513):
    box('Embroidered stripe',(-1.821,3.455,z),(.006,.296,.008),ivory,.002)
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
box('Toaster',(-5.045,.425,1.105),(.357,.243,.291),steel,.043)
for i in (-1,1):
    box('Bread slot',(-5.045,.425+i*.051,1.254),(.256,.041,.012),ink,.005)

# Ivory microwave on the short run between the dry goods and the window.
mx=-2.495
box('Microwave',(mx,.394,1.164),(.694,.445,.405),'#efedf6',.019)
box('Door gasket',(mx+.071,.619,1.174),(.493,.024,.334),'#656374',.01)
box('Microwave glass',(mx+.079,.635,1.174),(.441,.017,.291),'#446e75',.007)
for i in (-1,1):
    rod('Reflected light',(mx+.144+.035*i,.646,1.147),
        (mx+.075+.035*i,.646,1.219),.003,'#83afb6')
box('Latch',(mx-.192,.649,1.171),(.038,.054,.294),ink,.017)
box('Display',(mx-.272,.622,1.31),(.104,.021,.054),'#26464a',.005)
box('Keypad',(mx-.272,.622,1.177),(.107,.018,.16),'#636574',.004)
for i in range(12):
    box('Key',(mx-.272+.034*(i%3-1),.634,1.234-(i//3)*.038),
        (.029,.012,.032),'#bfbdca' if i!=11 else '#d87169',.004)
box('Release button',(mx-.272,.631,1.043),(.102,.027,.056),ink,.006)
for i in (-1,1):
    for j in (-1,1):
        cyl('Foot',(mx+.275*i,.394+.167*j,.965),.024,.022,ink,12)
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
