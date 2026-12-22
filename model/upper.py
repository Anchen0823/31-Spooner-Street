"""The dormer level. All local Z coordinates are measured from the carpet.

The two window bays face the street. The stair landing is at the back.
The cartoon changes the plan between shots, so the bath and stair share
the middle third, with a passable, open landing on either side.
"""
import math as m
from kit import *

Z2 = 3.35
ivory, brass, shade = '#fff8e4', '#d2974b', '#654a37'
oak, maple, walnut = '#b58253', '#d4aa70', '#815138'
blue, glass, china = '#597e9d', '#b2d6ec', '#e7f3fe'
ink, steel = '#333749', '#93a8af'
hall, bath, baby = '#b3d4d9', '#ffeaad', '#b9d3f7'
master, chris, meg = '#a7d5d3', '#9ddaca', '#e6e5f7'
mint = '#9edbd6'
quarter = m.pi / 2


def pos(x, y, z):
    return (x, y, z + Z2)


def b(name, x, y, z, w, d, h, color, edge=0, rot=(0, 0, 0)):
    return box(name, pos(x, y, z), (w, d, h), color, edge, rot)


def orb(name, x, y, z, rx, ry, rz, color):
    return ball(name, pos(x, y, z), (rx, ry, rz), color)


def disc(name, x, y, z, r, h, color, rot=(0, 0, 0), sides=20):
    return cyl(name, pos(x, y, z), r, h, color, sides, rot)


def line(name, p, q, r, color):
    return rod(name, pos(*p), pos(*q), r, color)


def solid(x, y, w, d, h, low=0):
    block(x-w/2, y-d/2, x+w/2, y+d/2, Z2+low, Z2+h)


def partition(x, y, length, left, right, along_y=True, door=False):
    """Double-faced trim and plaster. Left face is -X or -Y."""
    def rect(name, across, along, z, thickness, run, height, color):
        if along_y:
            b(name, x+across, y+along, z, thickness, run, height, color)
        else:
            b(name, x+along, y+across, z, run, thickness, height, color)

    bottom = 2.28 if door else 0
    for side, color in [(-1, left), (1, right)]:
        rect('Plaster', side*.03, 0, (2.6+bottom)/2, .06, length, 2.6-bottom, color)
        if door:
            rect('Lintel trim', side*.078, 0, 2.28, .05, length+.14, .10, ivory)
        else:
            rect('Baseboard', side*.073, 0, .07, .035, length, .14, ivory)
    if not door:
        solid(x, y, .12 if along_y else length, length if along_y else .12, 2.6)
    else:
        for sign in [-1, 1]:
            rect('Door jamb', 0, (length/2-.01)*sign, 1.135, .19, .078, 2.27, ivory)
        rect('Door casing', 0, 0, 2.26, .18, length, .05, ivory)


def carpet(name, x1, x2, y1, y2, color):
    b(name, (x1+x2)/2, (y1+y2)/2, -.012, x2-x1, y2-y1, .024, color)


def rug(x, y, w, d, border, color):
    b('Rug border', x, y, .011, w, d, .02, border, .008)
    b('Rug pile', x, y, .022, w-.16, d-.16, .009, color, .004)


def curtain(x, y, w, low, high, color, side=False):
    """Gathered fabric, valance and hanging rod on an inside wall."""
    def xy(a, offset=0):
        return (x+offset, y+a) if side else (x+a, y+offset)
    line('Wooden curtain rail', (*xy(-w/2-.15), high), (*xy(w/2+.15), high), .022, walnut)
    for sign in (-1, 1):
        orb('Finial', *xy((w/2+.16)*sign), high, .045, .045, .045, maple)
        for j in range(3):
            a = (w/2+.025-j*.079)*sign
            px, py = xy(a)
            disc('Curtain fold', px, py, (high+low)/2, .067, high-low, color, sides=10)
    for j in range(6):
        a = (j-2.5)*(w+.18)/6
        rw = (w+.18)/9
        orb('Scalloped valance', *xy(a), high-.065, .086 if side else rw, rw if side else .086, .105, color)


def books(x, y, ground, count, side=False):
    colors = ['#b45b47', '#fcda73', '#527e82', '#646c9c', '#4c688b', '#b94854']
    for j in range(count):
        step = (j-(count-1)/2)*.069
        h = [.24,.28,.23,.28,.26][j%5]
        b('Hardback', x if side else x+step, y+step if side else y, ground+h/2,
          .17 if side else .064, .064 if side else .17, h, colors[j%6], .007)


def lamp(x, y, base, color, tall=False, action_id=None):
    """Profiled porcelain base and a stepped pleated fabric shade."""
    height = 1.28 if tall else .35
    radius = .23 if tall else .177
    disc('Foot', x, y, base+.022, radius*.73, .044, brass)
    disc('Lamp spindle', x, y, base+height/2, .023, height, brass)
    if not tall:
        orb('Glazed porcelain base', x, y, base+.178, .092, .092, .134, color)
        disc('Gilt waist', x, y, base+.17, .095, .024, brass)
    if action_id:
        group('Act_'+action_id)
        action(action_id, '床头灯', pos(x, y, base+height+.13), 2.2)
    for j in range(6):
        disc('Fabric shade', x, y, base+height+.024+j*.046, radius*(1-.066*j), .048, color)
    disc('Lamp trim', x, y, base+height, radius+.007, .025, brass)
    disc('Lamp piping', x, y, base+height+.27, radius*.69, .024, brass)


group('U_landing')
# Slab and carpet are separate so the ceiling below stays the same color.
for x1,x2,y1,y2 in [(-6,-.78,0,9),(.78,6,0,9),(-.78,.78,0,3.1),(-.78,.78,6.85,9)]:
    b('Upper slab', (x1+x2)/2, (y1+y2)/2, -.082, x2-x1, y2-y1, .116, '#fff3d5')
for x1,x2,y1,y2,c in [
    (-6,-2.07,1.35,4.98,'#ae726d'), (2.07,6,1.35,4.98,'#a66e6e'),
    (-6,-2.07,4.98,8.3,'#965d59'), (2.07,6,4.98,8.3,'#77789d'),
    (-2.07,2.07,1.35,3.1,'#d08b91'), (-2.07,-.78,3.1,8.3,'#b47669'),
    (.78,2.07,3.1,8.3,'#b47669'), (-.78,.78,6.85,8.3,'#b47669')]:
    carpet('Fitted carpet', x1, x2, y1, y2, c)

for sign, front, rear in [(-1,baby,chris),(1,master,meg)]:
    partition(sign*4.035, 4.98, 3.93, front, rear, False)
    for y1,y2,inside,outside,is_door in [
        (1.35,3.1,front,bath,False), (3.1,3.56,front,hall,False),
        (3.56,4.73,front,hall,True), (4.73,4.98,front,hall,False),
        (4.98,5.42,rear,hall,False), (5.42,6.59,rear,hall,True),
        (6.59,8.3,rear,hall,False)]:
        c1,c2 = (inside,outside) if sign<0 else (outside,inside)
        partition(sign*2.07, (y1+y2)/2, y2-y1, c1, c2, door=is_door)
    x = sign*.805
    for i in range(16):
        y = 3.15+i*(6.85-3.15)/15
        post = i in (0,15)
        size = .115 if post else .045
        b('Newel post' if post else 'Baluster', x, y, .46, size, size, .92, maple if post else ivory, .007)
        if post:
            b('Newel cap', x, y, .98, .15, .15, .07, oak, .018)
            orb('Newel ball', x, y, 1.055, .062, .062, .065, maple)
    b('Handrail', x, 5, .929, .115, 3.79, .093, oak, .023)
    b('Bottom rail', x, 5, .056, .086, 3.79, .11, oak, .01)
    solid(x, 5, .1, 3.78, .995)

partition(-1.45, 3.1, 1.12, bath, hall, False, True)
partition(.56, 3.1, 2.90, bath, hall, False)
partition(2.04, 3.1, .06, bath, hall, False)
partition(-2.04, 3.1, .06, bath, hall, False)
curtain(0, 8.135, 1.63, .58, 2.025, '#81a6be')


def dresser(x, y, width, depth, height, color, face, drawers=3):
    """Drawers with inset fronts. Face N/S/E/W is the side with the handles."""
    along = face in 'EW'
    sign = 1 if face in 'NE' else -1
    def front(distance, off=0):
        return (x+sign*distance, y+off) if along else (x+off, y+sign*distance)
    w,d = (depth,width) if along else (width,depth)
    b('Chest', x, y, height*.5, w-.04, d-.04, height-.045, color, .02)
    b('Overhanging top', x, y, height-.026, w+.03, d+.03, .052, color, .016)
    solid(x, y, w, d, height)
    dh = (height-.105)/drawers
    for row in range(drawers):
        z = .04 + dh*(row+.5)
        b('Drawer front', *front(depth/2), z, .042 if along else width-.08,
          width-.08 if along else .042, dh-.023, color, .011)
        for off in ([-width*.24,width*.24] if width>.75 else [0]):
            orb('Brass pull', *front(depth/2+.041, off), z, .036, .036, .03, brass)


def nursery_window(x,y,width,low,high,side=False):
    # Pinched, pleated panels and a continuous scalloped pelmet.
    green='#41ca86'
    def pt(a,d,h):
        return pos(x+d,y+a,h) if side else pos(x+a,y+d,h)
    def cloth(name, fn, cols, rows, color):
        pts=[fn(i/cols,j/rows) for j in range(rows+1) for i in range(cols+1)]
        quads=[(k,k+1,k+cols+2,k+cols+1) for j in range(rows)
               for k in range(j*(cols+1),j*(cols+1)+cols)]
        obj=mesh(name,pts,quads,color)
        for p in obj.data.polygons:p.use_smooth=True
    w=width/2+.135
    rod('Drapery rod',pt(-w-.05,0,high),pt(w+.05,0,high),.022,walnut)
    for s in (-1,1):
        ball('Button finial',pt((w+.059)*s,0,high),(.035,.035,.047),maple)
        def panel(u,v):
            t=abs(v-.36)/(.36 if v<.36 else .64)
            wave=m.cos(8*m.pi*u)
            a=w-.013-u*(.094+t**.68*(.167+.186*v))
            return pt(s*a,.036+(.008+.017*t)*wave,low+(high-low)*v+.012*wave*(1-v)**8)
        cloth('Tied curtain',panel,32,26,green)
        knot=ball('Tieback',pt(s*(w-.066),.038,low+(high-low)*.36),
                  (.087,.054,.024),'#23a973')
        knot.rotation_euler=(0,-s*.5,quarter if side else 0)
    def pelmet(u,v):
        wave=m.cos(30*m.pi*u)
        return pt(w*(2*u-1),.077+.02*wave+.032*m.sin(m.pi*v),
                  high-.249+.29*v+.027*m.cos(12*m.pi*u)*(1-v)**4+.007*wave)
    cloth('Ruffled valance',pelmet,120,8,green)
    for i in range(15):
        a=w*(2*(i+.5)/15-1)
        ball('Rod pocket',pt(a,.055,high),(.073,.077,.052),green)


def applique(name,p,points,face,color):
    # Small flat cutouts. Texture-free so they survive the GLB vertex colour pass.
    x,y,z=p
    if face=='top':verts=[pos(x+u,y+v,z) for u,v in points]
    elif face=='side':verts=[pos(x,y+u,z+v) for u,v in points]
    else:verts=[pos(x+u,y,z+v) for u,v in points]
    mesh(name,verts,[tuple(range(len(verts)))],color)


def star(p,r,face,color):
    applique('Star',p,[(a*m.sin(i*m.pi/5),a*m.cos(i*m.pi/5))
                        for i in range(10) for a in [r if i%2==0 else .48*r]],face,color)


group('U_nursery')
nursery_window(-3.1,1.534,1.34,.47,1.834)
nursery_window(-5.815,3.1,1.23,.81,2.214,True)

# A frieze of ducklings and little stars just below the sloped ceiling.
for wall,x,y,length in [('side',-2.137,3.44,2.96),('side',-5.893,3.44,2.96),('back',-4.015,4.912,3.76)]:
    side=wall=='side'
    b('Wallpaper ribbon',x,y,2.446,.012 if side else length,length if side else .012,.203,'#ffefae')['ink']=False
    def motif(u,v):
        return (x+(.011 if x<-5 else -.011),y+u,2.446+v) if side else (x+u,y-.011,2.446+v)
    for i in range(8 if side else 10):
        u=-length/2+(i+.5)*length/(8 if side else 10)
        def mark(du,v,w,h,c):
            applique('Duckling',motif(u+du,v),[(w*m.cos(k*m.pi/10),h*m.sin(k*m.pi/10))
                                               for k in range(20)],wall,c)
        if i%2:
            star(motif(u,0),.061,wall,'#37a4b5')
        else:
            mark(.012,-.025,.082,.043,'#7399de')
            mark(-.051,.015,.039,.039,'#7399de')
            mark(-.099,.014,.014,.01,'#e2893a')

# Framed bunny print, facing into the nursery.
b('Rabbit frame',-2.16,3.14,1.68,.053,.56,.693,'#fe9c54',.019)
b('Mount',-2.189,3.14,1.68,.012,.489,.619,'#ffecac',.004)
b('Print',-2.198,3.14,1.68,.008,.413,.54,'#94e4e9',.003)
pink='#eba4cb'
for s in [-1,1]:
    for h,d,ry,rz,tilt in [(1.835,.118,.037,.083,.47),(1.642,.08,.033,.066,-.43),(1.493,.058,.064,.03,.15)]:
        orb('Rabbit',-2.206,3.14+s*d,h,.009,ry,rz,pink).rotation_euler.x=tilt*s
orb('Rabbit belly',-2.21,3.14,1.61,.009,.078,.118,pink)
orb('Rabbit bib',-2.219,3.14,1.61,.009,.048,.077,ivory)
orb('Rabbit head',-2.219,3.14,1.761,.009,.093,.093,pink)
for s in [-1,1]:
    orb('Bright eye',-2.229,3.14+s*.032,1.774,.004,.014,.024,ivory)
    orb('Dot',-2.233,3.14+s*.032,1.773,.004,.008,.012,ink)
orb('Rabbit nose',-2.231,3.14,1.746,.004,.014,.01,ink)
for radius, level, color in [(.98,.013,'#db8f4a'),(.87,.023,'#f8d16f'),(.785,.028,'#b4653e')]:
    disc('Round nursery rug', -4.32, 3.07, level, radius, .009, color, sides=40)
disc('Play table', -5.43, 2.07, .41, .385, .11, '#ec9854')
for s in (-1,1):
    for t in (-1,1):
        b('Play table leg', -5.43+s*.21, 2.07+t*.21, .19, .085, .085, .38, oak,.02)
solid(-5.43, 2.07, .74, .74, .47)
# Little ladder truck, sized to the orange play table.
fire='#e83f36'
b('Fire engine',-5.43,2.07,.583,.537,.222,.131,fire,.016)
b('Cab',-5.256,2.07,.679,.183,.224,.154,fire,.024)
b('Windshield',-5.164,2.07,.698,.009,.191,.074,'#395777',.004)
b('Chrome bumper',-5.157,2.07,.532,.043,.232,.031,steel,.008)
b('Radiator',-5.158,2.07,.588,.019,.103,.058,ink,.004)
for i in range(4):
    b('Grille',-5.146,2.036+i*.023,.588,.009,.012,.054,steel)
for s in [-1,1]:
    for x in [-5.61,-5.255]:
        disc('Tyre',x,2.07+s*.114,.524,.059,.048,ink,(quarter,0,0))
        disc('Hubcap',x,2.07+s*.14,.524,.035,.011,steel,(quarter,0,0))
    orb('Headlight',-5.159,2.07+s*.081,.586,.014,.021,.021,'#ffdf56')
    disc('Beacon',-5.237,2.07+s*.065,.771,.021,.034,'#ffc035')
    b('Cab window',-5.255,2.07+s*.113,.697,.115,.008,.072,'#395777',.003)
    b('Ladder',-5.518,2.07+s*.044,.747,.429,.022,.034,ink,.005,(0,.34,0))
    b('Safety stripe',-5.516,2.07+s*.111,.602,.292,.008,.016,'#ffd260')
for i in range(7):
    b('Rung',-5.692+i*.056,2.07,.808-i*.02,.017,.092,.017,steel,.004)
lamp(-5.48, 4.45, 0, '#f4da83', True)
solid(-5.48, 4.45, .34, .34, 1.63)
cornflower='#618fd0'
dresser(-4.45,4.63,1.41,.48,.97,cornflower,'S',3)
solid(-4.45,4.63,1.44,.5,2.16,.97)
b('Toy cupboard',-4.45,4.86,1.557,1.406,.047,1.186,'#405f93')
for x in (-5.14,-4.45,-3.76):
    b('Upright',x,4.634,1.561,.046,.493,1.182,cornflower,.007)
for z in (1,1.49,2.125):
    b('Toy shelf',-4.45,4.63,z,1.44,.5,.062,cornflower,.012)
fur='#d78a49'
orb('Teddy',-4.81,4.64,1.71,.143,.119,.18,fur)
orb('Tummy',-4.81,4.55,1.71,.101,.055,.116,'#ffce83')
orb('Teddy head',-4.81,4.592,1.892,.145,.123,.134,fur)
orb('Muzzle',-4.81,4.484,1.858,.082,.042,.059,'#ffce83')
orb('Nose',-4.81,4.442,1.884,.029,.017,.022,ink)
for s in [-1,1]:
    orb('Ear',-4.81+s*.115,4.615,1.989,.053,.041,.056,fur)
    orb('Eye',-4.81+s*.051,4.482,1.924,.015,.016,.016,ink)
    orb('Arm',-4.81+s*.144,4.6,1.723,.048,.058,.119,fur).rotation_euler.y=-s*.32
    orb('Paw',-4.81+s*.096,4.492,1.601,.07,.087,.085,fur)
    orb('Footpad',-4.81+s*.096,4.415,1.601,.043,.014,.056,'#ffce83')
    orb('Octopus eye',-4.108+s*.061,4.441,1.811,.038,.023,.049,ivory)
    orb('Pupil',-4.108+s*.054,4.42,1.799,.019,.011,.024,ink)
orb('Octopus',-4.108,4.581,1.804,.172,.146,.194,'#ef94cf')
orb('Smile',-4.108,4.444,1.739,.043,.014,.029,'#994f84')
for i in range(8):
    a=i*m.pi/4
    foot=orb('Tentacle',-4.108+.144*m.cos(a),4.581+.144*m.sin(a),1.618,.137,.052,.058,'#ef94cf')
    foot.rotation_euler=(0,.29,a)
b('Tape deck', -4.77, 4.61, 1.18, .56, .23, .29, ink, .025)
for x in (-4.935,-4.605):
    disc('Speaker', x, 4.49, 1.17, .092, .017, '#202132', (quarter,0,0))
    disc('Speaker dust cap', x, 4.477, 1.17, .038, .01, '#616579', (quarter,0,0))
b('Cassette window', -4.77, 4.485, 1.175, .123, .013, .092, steel, .005)
books(-4.08,4.62,1.035,6)

# Rail spacing leaves a clear view of the pillow and blanket from the doorway.
cx, cy = -2.75, 2.6
solid(cx,cy,1.02,1.57,1.16)
b('Cot mattress', cx,cy,.51,.97,1.46,.195,ivory,.079)
b('Blue pillow', cx,cy-.515,.715,.72,.379,.165,'#426fc2',.078,(-.31,0,0))
quilt='#78b9ed'
b('Planet quilt',cx,cy+.222,.624,.976,.948,.105,quilt,.046)
b('Folded hem',cx,cy-.219,.676,.993,.135,.052,ivory,.023)
b('Dust ruffle',cx-.482,cy+.223,.365,.042,.947,.536,quilt,.016)
for i in range(12):
    orb('Hem scallop',cx-.481,cy-.203+.077*i,.103,.023,.049,.025,quilt)
for u,v,r in [(-.27,.12,.061),(.11,.53,.055),(.33,.16,.041),(-.1,-.01,.034),
              (.12,.04,.035),(-.34,.475,.036),(.26,.372,.04),(-.16,.381,.044)]:
    star((cx+u,cy+v,.679),r,'top','#235598')
for u,v,r in [(-.132,.449,.043),(.061,.19,.038),(.363,.306,.051),
              (.622,.188,.036),(.474,.547,.054),(.24,.527,.033)]:
    star((cx-.506,cy+u,v),r,'side','#235598')
for side,u,v,r in [(False,.026,.26,.124),(True,.119,.32,.093)]:
    p=(cx-.51,cy+u,v) if side else (cx+u,cy+v,.683)
    orb('Saturn',*p,.011 if side else r,r,r if side else .011,'#f87870')
    a=.31
    for j in range(28):
        def ring(i):
            t=i*m.pi/14
            dx,dz=1.65*r*m.cos(t),.36*r*m.sin(t)
            xx,zz=dx*m.cos(a)-dz*m.sin(a),dx*m.sin(a)+dz*m.cos(a)
            h=.018*m.sin(t)
            return (p[0]-h,p[1]+xx,p[2]+zz) if side else (p[0]+xx,p[1]+zz,p[2]+h)
        line('Saturn ring',ring(j),ring(j+1),.011,'#f6a045')
orb('Mars',cx+.288,cy+.526,.68,.074,.074,.009,'#f4ac4f')
orb('Neptune',cx-.506,cy+.508,.189,.012,.067,.067,'#becc7a')
for sign in (-1,1):
    y = cy+sign*.755
    x = cx+sign*.495
    lemon='#ffda71'
    high=1.12 if sign<0 else .934
    b('Cot end',cx,y,high/2+.058,1.02,.079,high-.11,lemon,.026)
    orb('Arched cot crown',cx,y,high-.039,.512,.042,.117,lemon)
    for t in (-1,1):
        b('Cot post',cx+t*.477,y,high/2,.078,.083,high,lemon,.012)
    for face in ([1] if sign<0 else [-1]):
        for t in [-1,1]:
            star((cx+t*.214,y+face*.044,high-.056),.085,'front','#f4712a')
        moon=[(.09*m.cos(t),.09*m.sin(t)) for t in (.95+(2*m.pi-1.9)*j/24 for j in range(25))]
        moon+=[(.052-.093*m.sin(t),-.073*m.cos(t)) for t in (j*m.pi/20 for j in range(1,20))]
        applique('Crescent', (cx,y+face*.044,high-.043),moon,'front','#f4712a')
    for height in (.396,.893):
        b('Cot rail',x,cy,height,.046,1.5,.047,'#c9c6d1',.018)
    for i in range(5):
        b('Safety guard',x,cy+(i-2)*.351,.647,.042,.05,.513,'#c9c6d1',.018)
line('Mobile support',(cx+.49,cy,.89),(cx+.49,cy,2.05),.019,blue)
line('Mobile arm',(cx+.49,cy,2.05),(cx,cy,2.05),.019,blue)
line('Mobile pivot',(cx,cy,2.05),(cx,cy,1.77),.009,brass)
group('Act_mobile')
action('mobile', '婴儿床吊铃', pos(cx,cy,1.75), 2.2)
for j, angle in enumerate([.35,.35+quarter]):
    dx,dy = .425*m.cos(angle),.425*m.sin(angle)
    h = 1.765-j*.03
    line('Mobile crosspiece',(cx-dx,cy-dy,h),(cx+dx,cy+dy,h),.017,'#45547c')
    for s in [-1,1]:
        x,y = cx+s*dx,cy+s*dy
        z = 1.465+.039*s-j*.046
        color = ['#e895a5','#80c78c','#a997c8','#fed171'][j*2+int(s>0)]
        line('Silk thread',(x,y,h),(x,y,z+.055),.005,ink)
        orb('Wooden bird',x,y,z,.092,.051,.055,color)
        orb('Head',x+s*.062,y,z+.05,.047,.045,.047,color)
        for t in [-1,1]:
            orb('Wing',x-.012*s,y+.036*t,z,.05,.022,.039,ivory)
            orb('Bead eye',x+s*.073,y+.044*t,z+.059,.008,.008,.009,ink)
        orb('Tail feathers',x-.09*s,y,z+.021,.036,.019,.021,color).rotation_euler.y=.59*s
        orb('Beak',x+s*.111,y,z+.04,.035,.022,.017,brass)


group('U_master')
curtain(3.1,1.515,1.34,.46,1.78,'#6b8faf')
curtain(5.815,3.1,1.22,1.09,2.2,'#6b8faf',True)
solid(4.71,3.1,2.24,1.96,1.10)
b('Double bed base',4.71,3.1,.236,2.24,1.93,.38,oak,.042)
b('Fitted sheet',4.695,3.1,.51,2.25,1.936,.324,china,.09)
b('Midnight blue quilt',4.321,3.1,.554,1.53,1.99,.332,'#496e94',.078)
b('Quilt hem',5.011,3.1,.715,.16,1.994,.074,'#6386a5',.034)
b('Headboard',5.767,3.1,.634,.103,1.97,.91,maple,.045)
orb('Arched cherry headboard',5.768,3.1,1.054,.063,.975,.298,maple)
for s in [-1,1]:
    b('Fluffed pillow',5.41,3.1+s*.46,.812,.535,.848,.226,china,.104,(0,-.38,0))
    y = 3.1+s*.956
    disc('Four-poster upright',5.765,y,.693,.056,1.34,oak)
    orb('Headboard finial',5.765,y,1.405,.082,.082,.082,maple)
    dresser(5.45,3.1+s*1.324,.575,.606,.653,maple,'W',2)
lamp(5.45,1.776,.653,'#f5db82')
lamp(5.45,4.424,.653,'#f5db82',action_id='bedlamp')
group('U_master')
dresser(2.481,2.491,1.526,.551,.963,maple,'E',4)
orb('Vanity mirror frame',2.212,2.505,1.561,.066,.495,.706,oak)
orb('Vanity mirror',2.238,2.505,1.561,.06,.446,.648,glass)
b('Jewelry box',2.481,1.975,1.072,.252,.29,.202,'#b66148',.021)
b('Jewelry lid',2.481,1.975,1.186,.265,.309,.045,walnut,.016)
orb('Tiny latch',2.621,1.975,1.149,.015,.028,.022,brass)
for j,c in enumerate(['#ab73a0','#ecae8f']):
    orb('Perfume bottle',2.491,2.872+j*.145,1.052,.054,.051,.085,c)
    disc('Stopper',2.491,2.872+j*.145,1.145,.027,.067,brass)
rug(3.746,3.195,1.724,2.176,'#547f8a','#b8cfd0')


group('U_chris')
# The plaid throw, radio cassette recorder and archive of black VHS tapes
# are modeled in relief so they work in the solid viewport as well.
for j in range(6):
    b('Venetian blind', -5.823,5.9,2.12-.07*j,.069,1.25,.059,ivory,.005,(0,.45,0))
for y in (5.35,6.45):
    line('Blind cord',(-5.79,y,2.16),(-5.79,y,1.725),.006,shade)
solid(-4.69,7.209,2.186,1.114,1.215)
b('Bed frame',-4.69,7.209,.215,2.186,1.114,.366,oak,.025)
b('Mattress',-4.69,7.209,.448,2.153,1.12,.227,ivory,.08)
b('Pine headboard',-5.782,7.209,.603,.105,1.16,1.144,oak,.043)
orb('Pine arch',-5.779,7.209,1.124,.059,.56,.129,oak)
b('Pillow',-5.407,7.209,.681,.537,.88,.207,china,.102,(0,.378,0))
b('Green bedspread',-4.334,7.209,.466,1.59,1.162,.347,'#85b759',.071)
for j in range(5):
    x=-4.975+j*.314
    b('Plaid stripe',x,7.209,.642,.026,1.092,.008,'#648b44')
    b('Plaid hem',x,6.626,.476,.026,.007,.236,'#648b44')
for j in range(4):
    b('Plaid cross stripe',-4.334,6.759+j*.3,.645,1.50,.019,.008,'#a3cc79')

# Sliding wall cabinet. The left door travels over the right door.
solid(-4.587,5.324,1.822,.562,2.14)
b('Cabinet back',-4.587,5.129,1.088,1.821,.076,2.174,shade)
for x in (-5.468,-4.587,-3.706):
    b('Media shelf upright',x,5.268,1.085,.071,.424,2.17,walnut,.011)
for i in range(6):
    h=.108+.387*i
    b('Media shelf',-4.589,5.264,h,1.805,.394,.039,oak,.006)
    if i<5:
        for j in range(10):
            x=-5.384+j*.0815
            b('VHS case',x,5.327,h+.176,.073,.199,.307,ink if (j+i)%4 else '#454a4c',.006)
            b('Tape label',x,5.429,h+.214,.042,.006,.135,'#c7bfa3')
for idx in range(2):
    # Each door is centered on one half of the full-width cabinet.
    mid=-4.587+(.439 if idx==0 else -.439)
    y=5.488+idx*.065
    if idx:
        group('Act_closet')
        action('closet', '录像带柜', pos(mid,y,1.13), 2.37)
    b('Sliding door',mid,y,1.087,.875,.055,2.106,oak,.018)
    b('Paneled insert',mid,y+.031,1.148,.762,.025,1.808,maple,.013)
    disc('Recessed pull',mid-.265,y+.048,1.04,.047,.012,shade,(quarter,0,0))
group('U_chris')
b('Overhead track',-4.587,5.348,2.162,1.937,.579,.088,oak,.014)
dresser(-2.899,7.892,1.22,.497,.914,oak,'S',4)
b('Radio body',-2.901,7.867,1.108,.638,.281,.342,'#414853',.038)
b('Radio handle',-2.901,7.867,1.325,.33,.051,.044,ink,.011)
for dx in (-.186,.186):
    b('Handle upright',-2.901+dx,7.867,1.291,.055,.044,.11,ink,.009)
    disc('Woofer',-2.901+dx,7.721,1.103,.105,.014,'#252839',(quarter,0,0))
    disc('Center dome',-2.901+dx,7.711,1.103,.047,.013,'#6c7182',(quarter,0,0))
b('Tuner',-2.901,7.724,1.148,.122,.019,.066,'#b9ded4')
line('Antenna',(-3.104,7.907,1.229),(-3.304,7.957,1.737),.007,steel)
books(-2.452,7.884,.915,3)
b('Guitar print frame',-2.983,5.066,1.398,.644,.044,1.024,ivory,.011)
b('Poster sky',-2.983,5.091,1.398,.552,.014,.93,'#83bad8')
for x,y,z,rx,rz,col in [(-2.97,5.104,1.142,.153,.135,'#844539'),
                        (-2.97,5.104,1.264,.123,.113,'#ad6241'),
                        (-2.941,5.118,1.208,.079,.092,ivory)]:
    orb('Electric guitar',x,y,z,rx,.01,rz,col)
b('Fretboard',-2.97,5.118,1.494,.058,.012,.509,shade)
b('Headstock',-2.97,5.118,1.749,.091,.014,.144,maple,.005)
for i in range(5):
    b('Fret',-2.97,5.126,1.389+i*.068,.058,.006,.008,brass)
for j in range(3):
    a=2*m.pi*j/3
    line('Tripod',(-3.063,6.896,.217),(-3.063+.24*m.sin(a),6.896+.24*m.cos(a),.02),.012,ink)
disc('Music stand',-3.063,6.896,.594,.016,.878,ink)
b('Sheet music support',-3.063,6.896,1.13,.024,.519,.325,ink,.009,(0,.26,0))
b('Sheet of music',-3.054,6.896,1.137,.016,.432,.301,ivory,.004,(0,.26,0))
for i in range(5):
    b('Staff lines',-3.05+i*.009,6.896,1.068+i*.034,.018,.381,.006,ink)
solid(-3.063,6.896,.27,.407,1.3)


group('U_meg')
curtain(3.4,8.134,1.607,.59,2.037,'#eea9d9')
curtain(5.815,5.9,1.21,.839,2.165,'#eea9d9',True)
solid(4.627,7.393,2.184,1.253,1.121)
b('Bed base',4.627,7.393,.281,2.184,1.253,.44,mint,.037)
b('Candy pink duvet',4.581,7.393,.535,2.151,1.223,.216,'#e8b3ce',.083)
for j in range(15):
    b('Pleated bed skirt',3.632+j*.137,6.784,.287,.144,.057,.414,'#d49cb9',.02,(0,0,.12))
b('Pillow sham',5.37,7.393,.756,.46,.931,.236,'#e09bca',.106,(0,-.37,0))
b('Pillow',5.251,7.393,.779,.471,.81,.195,ivory,.09,(0,-.4,0))
for j in range(7):
    d=(j-3)*.194
    disc('Iron headboard',5.683,7.393+d,.708,.021,1.241-abs(d)*.36,'#90b9c5')
    if j<6:
        line('Headboard arch',(5.683,7.393+d,1.33-abs(d)*.18),
             (5.683,7.587+d,1.33-abs(d+.194)*.18),.03,'#90b9c5')
b('Book ledge',5.766,7.14,1.543,.267,.909,.06,oak,.015)
books(5.745,7.095,1.575,8,True)
for y in (6.78,7.493):
    b('Shelf corbel',5.783,y,1.462,.165,.056,.13,oak,.012)
dresser(5.503,6.403,.587,.586,.648,mint,'W',2)
lamp(5.503,6.403,.648,'#ffd578')
b('Window seat',5.522,5.607,.28,.604,.925,.51,mint,.027)
b('Bench pad',5.481,5.607,.568,.607,.918,.109,'#bf91bc',.036)
solid(5.522,5.607,.604,.925,.66)
for y in (5.398,5.807):
    b('Tufted cushion',5.632,y,.79,.158,.429,.43,'#9fc1dc',.073,(0,-.231,0))
    orb('Tuft',5.551,y,.796,.016,.039,.039,blue)
for x in (2.558,3.279):
    dresser(x,7.827,.36,.527,.743,mint,'S',2)
b('Vanity',2.918,7.827,.754,1.186,.572,.063,mint,.025)
solid(2.918,7.827,1.186,.572,.805)
disc('Pleated stool',2.918,7.245,.222,.211,.429,'#c68cb4')
disc('Stool cushion',2.918,7.245,.451,.226,.072,'#efaaca')
solid(2.918,7.245,.404,.404,.502)
orb('Dressing mirror',2.439,7.912,1.159,.204,.052,.343,'#76b5b0')
orb('Glass',2.439,7.891,1.159,.183,.046,.31,glass)
b('Lipstick box',2.978,7.826,.847,.24,.21,.118,'#ae7558',.021)
disc('Perfume',3.219,7.767,.865,.051,.154,'#f7d77d')
disc('Stopper',3.219,7.767,.967,.032,.047,brass)
b('Laptop',4.369,7.378,.667,.335,.449,.027,'#747b89',.012)
b('Laptop display',4.212,7.378,.781,.023,.447,.237,'#747b89',.011,(0,-.214,0))
b('Dark screen',4.228,7.378,.781,.013,.407,.199,'#323a52',.005,(0,-.214,0))
disc('Silver badge',4.195,7.378,.78,.043,.01,ivory,(0,quarter-.214,0))
rug(3.813,5.909,1.969,1.42,'#577293','#89a6ce')


group('U_bath')
# A pink floor, pale yellow walls and a cabinet with a three-bulb mirror.
solid(-1.02,1.847,1.766,.722,.553)
b('Tub surround',-1.02,1.847,.263,1.766,.722,.515,china,.085)
b('Tub rim',-1.02,1.847,.527,1.811,.763,.094,ivory,.046)
b('Basin',-1.02,1.847,.575,1.56,.557,.028,'#a1cbd1',.014)
disc('Drain',-.379,1.847,.597,.042,.018,steel)
line('Tub mixer',(-.188,1.847,.567),(-.188,1.847,.753),.022,steel)
line('Tub faucet',(-.188,1.847,.746),(-.338,1.847,.746),.023,steel)
line('Tub spout',(-.338,1.847,.746),(-.338,1.847,.704),.022,steel)
for j,c in enumerate(['#d98064','#679ebf']):
    disc('Mixer knob',-.196,1.737+j*.22,.609,.032,.069,c)
line('Towel rail',(-1.887,1.575,1.265),(-1.887,2.145,1.265),.017,brass)
for y in [1.575,2.145]:
    line('Towel bracket',(-1.979,y,1.265),(-1.887,y,1.265),.019,brass)
b('Bath towel',-1.884,1.86,1.025,.062,.404,.527,'#ed9dAD',.018)
b('Bath towel hem',-1.851,1.86,.819,.011,.401,.028,ivory,.002)
solid(1.317,1.827,.526,.759,.87)
b('Water tank',1.317,1.565,.609,.489,.199,.499,china,.042)
b('Tank lid',1.317,1.565,.884,.516,.239,.062,ivory,.021)
disc('Flush',1.477,1.572,.929,.034,.025,steel)
orb('Pedestal',1.317,1.884,.213,.173,.236,.208,china)
orb('Toilet bowl',1.317,1.921,.351,.251,.328,.154,china)
orb('Toilet lid',1.317,1.921,.474,.247,.32,.061,ivory)
disc('Flowerpot',1.226,1.56,1.007,.098,.183,oak)
for j in range(5):
    a=j*2*m.pi/5
    orb('Leaves',1.226+.074*m.cos(a),1.554+.059*m.sin(a),1.135,.068,.059,.072,'#598e5f')
    orb('Petals',1.226+.074*m.cos(a),1.554+.059*m.sin(a),1.201,.042,.041,.044,'#ea789a')
dresser(.182,2.714,1.011,.519,.808,'#9ecfda','S',2)
b('Sink',.182,2.714,.842,1.054,.572,.112,china,.048)
orb('Sink basin',.182,2.69,.893,.337,.194,.023,'#82b4c2')
line('Sink mixer',(.182,2.92,.898),(.182,2.92,1.064),.022,steel)
line('Faucet',(.182,2.92,1.064),(.182,2.751,1.064),.022,steel)
b('Medicine cabinet',.182,2.965,1.573,.798,.129,.832,'#93bccc',.025)
b('Vanity mirror',.182,2.896,1.573,.742,.018,.774,'#d8edfa',.008)
b('Light bar',.182,2.938,2.105,.847,.123,.16,oak,.015)
for j in (-1,0,1):
    orb('Globe bulb',.182+j*.254,2.846,2.105,.064,.062,.064,ivory)
rug(.355,1.912,.896,.675,'#e9b2ba','#f3c6c7')
