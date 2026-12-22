"""Meg and Chris. Dimensions follow the front/side turnarounds in the supplied sheets."""
from kit import *
from math import tau, asin

pivots = {}
INK = '#251929'
SNOW = '#FFFEF8'


def start(name, height, units):
    global actor, scale, top
    actor, scale, top = name, height/units, height
    pivots[name] = {}


def xyz(x,y,h):
    # Draft in model-sheet coordinates, measuring down from the crown of the hat.
    return x*scale, y*scale, top-h*scale


def joint(name, pos=None):
    group('Rig_'+actor+'_'+name)
    if pos is not None:
        pivots[actor][name] = [round(a,6) for a in xyz(*pos)]


def soft(name, pos, size, color):
    x,y,h=pos
    w,d,r=size
    return skin_mesh(name,[ring(h+r*sin(t),w*cos(t),d*cos(t),y,x,24)
                           for t in [j*(pi-.035)/16 for j in range(-8,9)]],color)


def skin_mesh(name, rows, color, closed=True, caps=True, flip=False):
    count = len(rows[0])
    faces = []
    for i in range(len(rows)-1):
        for j in range(count if closed else count-1):
            a,b = i*count+j, i*count+(j+1)%count
            faces.append((a,a+count,b+count,b))
    if caps:
        faces += [tuple(range(count)),tuple(reversed(range((len(rows)-1)*count,len(rows)*count)))]
    if flip:
        faces = [f[::-1] for f in faces]
    obj = mesh(name,[xyz(*v) for row in rows for v in row],faces,color)
    obj.data.polygons.foreach_set('use_smooth',[True]*len(faces))
    return obj


def ring(h,rx,ry,cy=0,cx=0,n=24,warp=None):
    out = []
    for i in range(n):
        a = i*tau/n
        p = cx+rx*sin(a), cy-ry*cos(a), h
        out.append(warp(a,*p) if warp else p)
    return out


def fair(guide, steps=3):
    """Cubic interpolation through the drawing's landmarks, including both ends."""
    rows = []
    for i,b in enumerate(guide[:-1]):
        a,c,d = guide[max(0,i-1)],guide[i+1],guide[min(i+2,len(guide)-1)]
        for k in range(steps):
            t=k/steps
            rows.append(tuple(p+.5*t*((q-r)+t*((2*r-5*p+4*q-s)+t*(3*(p-q)+s-r)))
                              for r,p,q,s in zip(a,b,c,d)))
    return rows+[guide[-1]]


def form(name, levels, color, n=32, warp=None):
    guide=[tuple(p)+(0,)*(5-len(p)) for p in levels]
    return skin_mesh(name,[ring(*args,n=n,warp=warp) for args in fair(guide)],color)


def ink(name,path,r=.72,color=INK,n=8):
    """Parallel-transport a small round pen nib along a spatial curve."""
    pts = [Vector(xyz(*p)) for p in (fair(path) if len(path)<14 else path)]
    spine = Vector((0,1,0))
    vs,fs = [],[]
    for i,p in enumerate(pts):
        tangent = (pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
        if abs(spine.dot(tangent))>.97:
            spine = Vector((1,0,0)) if abs(tangent.x)<.9 else Vector((0,0,1))
        across = tangent.cross(spine).normalized()
        spine = across.cross(tangent)
        for j in range(n):
            a = tau*j/n
            vs.append(tuple(p+scale*r*(spine*cos(a)+across*sin(a))))
            if i:
                u,v = i*n+j, i*n+(j+1)%n
                fs.append((u-n,v-n,v,u))
    fs += [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    m = mesh(name,vs,fs,color)
    m.data.polygons.foreach_set('use_smooth',[True]*len(fs))


def circle(name,nums,color,r=.7,warp=None,n=48):
    pts = ring(*nums,n=n,warp=warp)
    ink(name,pts+[pts[0]],r,color)


def distance(profile,x,h):
    for a,b in zip(profile,profile[1:]):
        if h<=b[0]:
            t=max(0,(h-a[0])/(b[0]-a[0]))
            rx,ry,cy=[u+t*(v-u) for u,v in zip(a[1:],b[1:])]
            return cy-ry*sqrt(max(.001,1-(x/rx)**2))
    return profile[-1][3]


def stroke(name,profile,pts,r=.72,color=INK,gap=.52):
    profile=fair(profile)
    ink(name,[(x,distance(profile,x,h)-gap,h) for x,h in pts],r,color)


def eye(sign,profile,m):
    """White and eyelid share a curved seam following the cheek, including in profile."""
    profile=fair(profile)
    cx,cy,rx,ry,depth = (sign*27.5,79.6,13.8,16.4,6.5) if m else (sign*15.9,37.9,9.85,10.25,5.55)
    level = -.63 if m else -.125
    def point(u,v,z=0):
        x,h = cx+u*rx,cy+v*ry+sign*u*(-1.25 if m else 1.05)
        return (x,distance(profile,x,h)-.75-depth*sqrt(max(0,1-u*u-v*v))-z,h)
    def arc(v):
        q=sqrt(1-v*v)
        return [point(q*sin(pi*j/28),v) for j in range(-14,15)]
    split = asin(level)
    for nm,lo,hi,color,n in [('Lid',-.5*pi+.012,split,LID,9),
                             ('Sclera',split,pi*.5-.012,SNOW,16)]:
        skin_mesh(nm,[arc(sin(lo+(hi-lo)*i/n)) for i in range(n+1)],color,False,False)
    ink('Lash line',arc(level),.9 if m else .82)
    ink('Eye contour',[point(cos(i*tau/56),sin(i*tau/56)) for i in range(57)],.71 if m else .66)
    if m:
        x,y,h=arc(level)[-1 if sign==1 else 0]
        ink('Eyelash',[(x,y,h),(x+4.4*sign,y+1,h-.7),(x+7.5*sign,y+3,h-4.3)],.95)
        ink('Eyelash',[(x-1.8*sign,y-1.2,h-.1),(x+1*sign,y,h-1.9),
                        (x+2.3*sign,y+.35,h-5.9)],.81)
    else:
        stroke('Sleepy fold',profile,[(cx+u,cy-11.4+u*u*.05) for u in range(-7,8,2)],.45,'#7D4538')
    x,y,h=point(-sign*.09,.025 if m else .044,.35)
    soft('Pupil',(x,y,h),(2.15,1.32,2.22) if m else (1.75,1.1,1.8),INK)


def curtains(name,levels,color):
    """Bob and shag cuts wrap around the face, with a rolled return at each temple."""
    rows=[]
    for h,rx,ry,cy,angle in fair(levels):
        a=radians(angle)
        row=[]
        for j in range(57):
            t=a+(tau-2*a)*j/56
            taper=max(0,(h-(122 if actor=='meg' else 87))/30)
            drop=taper*(1.9*cos(3*t) if actor=='meg' else 3.6*cos(7*t+.4))
            sweep=.0 if actor=='meg' else .18*taper**2
            row.append((rx*sin(t+sweep),cy-ry*cos(t+sweep),h+drop))
        for j in range(28,-1,-1):
            t=a+.09+(tau-2*a-.18)*j/28
            row.append((rx*.79*sin(t),cy-ry*.78*cos(t),h))
        rows.append(row)
    skin_mesh(name,rows,color)
    for j in (0,56):
        ink('Temple line',[row[j] for row in rows],.86,'#48202B' if actor=='meg' else '#684120')
    # Follow the actual outer surface through the layered tips at the nape.
    for k in (15,26,41):
        points=[]
        for i,row in enumerate(rows[-11:]):
            j=k+i//4
            t=(i%4)/4
            x,y,z=(a*(1-t)+b*t for a,b in zip(row[j],row[j+1]))
            points.append((x*1.01,y*1.01,z))
        ink('Nape curl',points,.69,'#58231B' if actor=='meg' else '#8F5723')


def hands(sign, x, y, h, size):
    r=size
    for k in (-1,0,1):
        cy=y+r*k*.59
        form('Finger',[(h-.12*r,.47*r,.42*r,cy,sign*x),
                       (h+.54*r,.65*r,.43*r,cy,sign*(x+.16*r)),
                       (h+1.03*r,.56*r,.404*r,cy-.05*r,sign*(x+.08*r)),
                       (h+(1.42-.14*k*k)*r,.435*r,.37*r,cy-.11*r,sign*(x-.15*r)),
                       (h+(1.59-.14*k*k)*r,.28*r,.25*r,cy-.13*r,sign*(x-.29*r)),
                       (h+(1.65-.14*k*k)*r,.08*r,.08*r,cy-.15*r,sign*(x-.34*r))],SKIN,18)
    form('Thumb',[(h-.58*r,.36*r,.38*r,y-.68*r,sign*(x-.12*r)),
                  (h-.21*r,.48*r,.52*r,y-r,sign*(x-.12*r)),
                  (h+.28*r,.4*r,.4*r,y-1.28*r,sign*(x-.2*r)),
                  (h+.53*r,.25*r,.26*r,y-1.33*r,sign*(x-.31*r)),
                  (h+.60*r,.09*r,.1*r,y-1.33*r,sign*(x-.35*r))],SKIN,18)
    for k in (-.5,.5):
        ink('Knuckle line',[(sign*(x+u*r), y+(k*.574+v)*r,h+w*r)
                              for u,v,w in [(.77,0,.51),(.61,-.05,.87),(.49,-.08,1.13),(.14,-.12,1.39)]],
            .6,'#994C34')


def sneakers(sign, ch):
    x = sign*(32 if ch else 31.3)
    bottom = 360 if ch else 460
    depth,width=(44,28.6) if ch else (39,32.1)
    def deform(a,u,v,h):
        return u-sign*v*.132,v,h
    layers = [(bottom-30,.33,.56,-6),(bottom-27,.61,.78,-9),
              (bottom-21,.825,.91,-10),(bottom-13,.96,.98,-10),
              (bottom-6,1,1,-10),(bottom-3,1,1,-10)]
    form('Canvas sneaker',[(h,width*u,depth*v,y,x) for h,u,v,y in layers],SNOW,48,deform)
    form('Rubber sole',[(bottom-5, .997*width,depth,-10,x),(bottom-3,1.01*width,1.01*depth,-10,x),
                       (bottom,.98*width,.99*depth,-10,x)],'#E2DFD4',48,deform)
    circle('Sole piping',(bottom-4.8,width,depth,-10,x),'#665B63',.59,deform)
    if ch:
        # Two canvas straps lying directly on the curved instep on both sides of the shoe.
        for offset in (-37,-21):
            rows=[]
            for h,u,v,y in fair(layers[:-1]):
                row=[]
                for side in (-1,1):
                    for k in range(4):
                        f=(k/3-.5)*side
                        d=offset+f*9-(bottom-h)*.19
                        d=max(y-depth*v,d)
                        w=width*u*sqrt(max(0,1-((d-y)/(depth*v))**2))
                        row.append(deform(0,x+side*w*1.025,d-.53,h-.35))
                rows.append(row)
            for sl in (slice(0,4),slice(4,8)):
                skin_mesh('Red sneaker tape',[row[sl] for row in rows],'#AA2826',False,False)


# Meg, turnaround at the top right of her model sheet.
start('meg',1.51,460)
SKIN,LID = '#FFDEAD','#FACDA1'
PINK,HAIR,DENIM = '#E93480','#79331D','#4D5BA9'
joint('body')
soft('Neck',(0,0,154),(17.5,18,24),SKIN)
tee=[(158,22,23,-1),(162,34,32,-1),(173,43,39,-2),(190,47,44,-4),
     (205,48.2,46,-5),(216,45.5,42,-4),(228,40,33,0),
     (245,41.3,34,1.4),(271,46.5,38.3,2),(281,49,40,2),
     (289,49.2,40.3,2)]
form('Ringer tee',tee,PINK,48)
def hem(a,x,y,h):
    return x,y,h+6*cos(a)**2
form('Tee trim',[(277,47.8,39.8,2),(279,49.4,41.6,2),(288,50.6,42.2,2),
                 (290,50.2,41.9,2)],SNOW,44,hem)
circle('Lower shirt seam',(278,49.1,40.6,2),'#9E3059',.67,hem)
# Project a scoop neckline onto the curved shoulder section.
def collar_row(width,drop,offset):
    row=[]
    for i in range(-16,17):
        t = i*pi/32
        x,h = width*sin(t),158+drop*cos(t)
        row.append((x,distance(tee,x,h)-offset,h))
    return row
skin_mesh('Neckline',[collar_row(17.2+.43*i,.6+1.8*i,1.47) for i in range(8)],
          SKIN,False,False)
skin_mesh('Neck binding',[collar_row(20+1.23*i,13+1.7*i,1.7) for i in range(6)],
          SNOW,False,False)
stroke('Fold',tee,[(-12,227),(-6,225.8),(1,225),(8,225.3),(13,226)],.54,'#992857',.82)
form('Waist',[(274,45,37,3),(291,48,40,2),(305,46,37,3),(317,41,27,3)],DENIM)
for s,side in ((1,'L'),(-1,'R')):
    joint('arm'+side,(39*s,0,177))
    form('Forearm',[(192,10,13,1,47*s),(209,14.7,17.5,1,53*s),(237,13.1,16,0,58*s),
                    (261,12.2,15,-3,60*s),(277,11.5,13,-7,61*s),
                    (284,11.1,13.2,-7,61*s),(289,10.6,12.9,-7,61*s),
                    (293,9.4,11.5,-7,61*s),(297,6,8,-8,60*s)],SKIN,32)
    def cuff(a,x,y,h):
        return x,y,h+4.5*sin(a)*s
    form('Sleeve',[(160,5,8,0,32*s),(164,13,16,0,36*s),(175,17,21,0,39*s),
                   (192,18,21,0,47*s),(203,17,20,0,49.8*s)],PINK,22,cuff)
    form('Sleeve trim',[(199,17,20.2,0,49*s),(201,18.5,21.3,0,50*s),
                        (207,18.5,21.3,0,51*s),(209,16,19,0,51.5*s)],SNOW,22,cuff)
    hands(s,61,-7,283,12.3)
    joint('leg'+side,(23*s,2,301))
    form('Flared denim',[(279,18,22,3,22*s),(295,23.7,29,3,23*s),
                         (310,25,32.5,2,24*s),(350,24.9,30,0,25*s),
                         (396,26.3,31,0,26*s),(438,29.3,35,0,28.6*s),
                         (442,29,34.4,0,29*s)],DENIM,24)
    circle('Jean cuff',(438,29.4,35.1,0,28.6*s),'#394977',.63)
    sneakers(s,False)

joint('head',(0,0,145))
face=[(22,29,35,1),(36,49,48,1),(52,54,52,1),(72,55,53,1),
      (88,56,54,1),(108,56.5,55,1),(121,53.2,53,0),(132,46,50,-2),
      (141,34,42,-4),(146,22,31,-7),(149,12,17,-9)]
form('Meg face',face,SKIN,72)
curtains('Chestnut bob',[(35,49,45,0,65),(50,57.8,58,1,55),(63,62.2,62,1,52),
          (79,66.5,67,3,51),(100,71,71,4,48),(117,72,72,5,47),
          (131,69,70,6,45),(141,62,67,7,41),(148,51,60,7,39),
          (153,36,48,8,31),(154,24,34,7,22),(152,17,26,7,17)],HAIR)
def brim(a,x,y,h):
    return x,y,h-8*cos(a)
form('Magenta cap',[(0,5,6,2),(1.3,15,17,2),(5,26,28,2),(10,35,37,2),
                    (18,44,45,2),(28,51,53,2),(40,56,60,1),(53,59.2,63,1)],
     '#EC1681',64,lambda a,x,y,h:(x,y,h-8*min(1,h/43)*cos(a)))
form('Rolled hat edge',[(49,58.5,62.8,1),(51,61.2,64,1),(55,61.7,64.7,1),(57,60.8,63.3,1)],
     '#E61777',64,brim)
circle('Hat seam',(56.8,61.1,63.8,1),'#8F184B',.75,brim,64)
for s in (-1,1):
    eye(s,face,True)
    # The fine, high oval frame stands clear of the eyeball and curves towards its hinge.
    path=[]
    for k in range(73):
        a=k*tau/72
        x=s*(28.5+23.8*sin(a))
        path.append((x,-63+.0045*x*x,78+28.3*cos(a)))
    ink('Round spectacle frame',path,1.1,INK,10)
    ink('Temple arm',[(s*51,-50,76),(s*53,-41,75),(s*55,-27,75)],1.05)
ink('Nose bridge',[(-5,-62.9,75),(-1.8,-63.4,74),(1.8,-63.4,74),(5,-62.9,75)],1.1)
# The point leans into the right lens. The receding underside is a single sweep.
form('Pointed nose',[(74,3,4,-51,-1),(84,6.5,9,-54.5,1.1),(91,8.4,13,-58.4,2.1),
                    (94,8,12.5,-58,2.2),(101,5,7.6,-55,1.2),(110,1.4,2.8,-53.5,-1)],SKIN,36)
ink('Nose line',[(1,-62,75),(7.4,-60.6,84),(10.2,-63,91),(9.8,-63.6,94),
                 (5.8,-60,101),(-.3,-56,110),(.9,-54.7,113)],.88,'#552532')
# Angled, pursed lips, broad along the top and gathered on the lower edge.
def pout(a,x,y,h):
    return x,y,h-.225*x+.022*x*x
form('Lower lip',[(131,6,5,-50),(133,7.5,6,-51),(137,6.8,5.4,-51),
                  (139,4,4.2,-51),(139.8,1,1.5,-51)],'#D82E48',32,pout)
form('Upper lip',[(123.5,2,2,-51,2),(124,5,4.8,-51,1.2),(127,9.6,6.8,-52,.5),
                  (130,9.9,7,-52),(132,8.2,6.7,-52)],'#FF495A',32,pout)
ink('Lip parting',[(-10.6,-54.5,135.4),(-7.8,-56,134.4),(-4,-58,132.6),
                    (1,-59,131.5),(6,-57.65,131.5),(9.8,-54,132)],.81,'#491532')


# Chris, the front elevation and right profile on the lower row of his sheet.
start('chris',1.69,360)
SKIN,LID = '#FFD1AB','#F8BD99'
BLUE,BLOND,PANTS = '#5255B1','#FFF07B','#26232D'
joint('body')
tee=[(86,37,37,2),(94,52,43,2),(105,62,49,3),(119,69,54,2),
     (141,70,61,-1),(162,70,66,-4),(185,74,71,-6),(207,77,73,-6),
     (225,77,72,-5),(239,76,69,-4),(244,74,68,-4)]
def dropped(a,x,y,h):
    return x,y,h+8*min(1,max(0,(h-190)/48))*cos(a)**2
form('Oversized blue tee',tee,BLUE,52,dropped)
circle('Hanging seam',(243.5,74.5,68.3,-4),'#31336C',.68,dropped)
stroke('Belly fold',tee,[(-11,167),(-5,165),(2,164.4),(9,164.9),(14,166)],.67,'#272B65',.73)
form('Seat',[(224,72,61,-1),(248,73.7,61.5,-1),(261,70,56,1),(277,63,43,5),
             (284,59,41,5),(291,45,36,4),(294,25,31,3)],PANTS,32)
for s,side in ((1,'L'),(-1,'R')):
    joint('arm'+side,(57*s,4,128))
    def cuff(a,x,y,h):
        return x,y,h-4.2*sin(a)*s
    form('T-shirt sleeve',[(95,8,15,1,46*s),(102,18,24,1,51*s),(114,23,29.5,1,57*s),
                           (128,26,31.4,1,62*s),(144,26.8,32.3,1,64*s),
                           (153,26.7,32,1,65*s)],BLUE,24,cuff)
    circle('Cuff stitching',(152.6,26.8,32,1,65*s),'#25285D',.74,cuff)
    form('Arm',[(135,21,26,1,65*s),(150,24,29.3,1,67*s),(170,24.4,29,2,70*s),
                (204,21.5,26,1,75.5*s),(217,19.65,23,-4.5,76.5*s),(229,17.83,20.5,-9,77.8*s),
                (237,17.3,20,-11,78*s),(244,15.7,18.7,-11,78*s),
                (249,12,16,-12,77*s),(252,8,12,-13,76*s)],
         SKIN,36)
    hands(s,78,-11,231,18.5)
    joint('leg'+side,(30*s,2,270))
    form('Trouser leg',[(255,29,41,3,31*s),(271,31.5,42,3,31*s),
                         (288,30.6,39.2,2,30.8*s),(308,29.8,36.7,1,30*s),
                         (330,30,35,0,30.2*s),(340,30.9,35.2,0,30.65*s)],PANTS)
    circle('Hem stitch',(339,30.9,35.2,0,30.65*s),'#171922',.63)
    sneakers(s,True)

joint('head',(0,-3,111))
face=[(11,22,29,0),(20,32.5,39,-1),(31,38.5,44,-2),(42,40,46,-3),
      (53,45,49,-4),(68,50,52.2,-5),(83,51.3,52.5,-6),(97,49.5,52,-7),
      (109,44.5,50,-8),(119,35,45,-8),(126,21,36,-8),(129,9,25,-8)]
form('Chris face',face,SKIN,72)
curtains('Blond shag',[(23,37.8,43,0,63),(35,45,51,4,65),(51,50,57,5,61),
                        (72,55,63,6,60),(88,55,65,7,61),(101,51,64,7,62),
                        (109,47,60,7,63),(114,39,53,7,62),(116,25,40,7,64)],BLOND)
for s in (-1,1):
    eye(s,face,False)
    soft('Ear',(s*41,-15,43),(7.15,8.7,9.5),SKIN)
    ink('Ear curl',[(s*45,-21,46),(s*47.6,-18,42),(s*47.3,-18.8,40),
                    (s*45,-21.3,39),(s*44,-23,41)],.72,'#79332A')
    def lock(label,tufts):
        form(label,[(h,w,d,y,s*x) for h,x,y,w,d in tufts],BLOND,20)
        ink('Lock edge',[(s*(x-.72*w),y-.76*d,h) for h,x,y,w,d in tufts],.62,'#6D411E')
    lock('Sideburn',[(23,29,-22,1,2),(31,32,-29,4,6),(43,34,-30,3.2,5),
                     (54,32,-33,.47,.7)])
    lock('Temple wisp',[(24,30,-17,1,2),(33,36,-23,3.4,5),(47,39,-24,2.8,4.5),
                        (60,37,-31,.4,.7)])
    lock('Hair flick',[(43,40,-14,2,3),(56,45,-23,5.5,6.5),(72,48,-26,4,6),
                      (80,50,-30,2,3.7),(87,56,-35,.42,.53)])
    lock('Long lock',[(55,45,-10,4,8),(78,50,-17,6.5,10),(94,50,-22,5,9),
                      (106,49,-24,3,6),(116,46,-32,.41,.66)])
    lock('Back flick',[(69,45,18,4,11),(86,50,16,6,12),(99,52,13,4,9),
                       (112,58,3,.54,.7)])
form('Long nose',[(34,3,4,-47),(41,5.3,9,-50),(47,8,12,-54),(54,10.9,14,-57),
                  (59,10.9,13.7,-58),(64,9.4,11.6,-58),(67,6.4,8.2,-56),
                  (68,3,5,-55)],SKIN,40)
ink('Nose outline',[(4,-52.6,37),(7,-60,46),(10.4,-62.2,53),
                     (10.5,-62.2,59),(8.6,-63.1,64),(5.8,-60.5,67),
                     (1,-60,68),(-4.4,-60.6,67.4),(-8.4,-62.3,65),
                     (-10.6,-62,61)],.78,'#532432')
stroke('Crooked mouth',face,[(-10,111),(-8.7,109.6),(-4.1,108.6),(.6,108.8),
                             (6,109.7),(9,108.4),(8.8,105.6),(7.4,103.2)],.88)
stroke('Mouth crease',face,[(8.2,109),(9.5,110.7),(9.3,112.1),(7,113.6),
                             (4.8,113.5)],.64)
for s in (-1,1):
    stroke('Chin curl',face,[(s*x,h) for x,h in [(8.5,114.7),(9.8,117),
         (8.4,119.5),(5.7,121),(3.1,120.5),(.8,119),(0,116.8)]],.69,INK,1)

# Black cap with an amber panel, an arched peak and a studded rear tab.
AMBER, CROWN = '#FFA829','#171824'
cap=fair([(.5,6,8,2),(2,14.5,17.5,2),(5.8,23,26.2,2),(10,29,34,1),
          (16.5,35,41,.6),(23,39.4,45.2,.1),(28,40.2,46.2,0)])
skin_mesh('Black cap',[ring(*row,n=64) for row in cap],CROWN)
rows=[]
for h,w,d,y in cap:
    rows.append([((w+.54)*sin(t/18),y-(d+.62)*cos(t/18),h-.1) for t in range(-18,19)])
skin_mesh('Orange front panel',rows,AMBER,False,False)
soft('Button',(0,2,1.1),(3.65,4.3,1.1),AMBER)
def peak(a,x,y,h):
    return x,y,h+x*x*.0042+.075*(y+45)
form('Cap peak',[(22.4,22,13,-44),(23.8,31,22.5,-44),(25.7,33.3,25.7,-44),
                 (27.6,32,25,-44)],AMBER,60,peak)
circle('Brim piping',(27.2,32.9,25.5,-44),'#5A321C',.64,peak,64)
soft('Rear tab',(0,46.5,24.2),(14.2,2.4,3.4),AMBER)
for x in (-7,0,7):
    soft('Snap',(x,48.6,24.2),(1.3,.55,1.3),CROWN)

# The jaw overhangs the neckline, leaving the paired chin marks in view.
for obj in groups['Rig_chris_head'].objects:
    obj.location.y -= 7*scale
