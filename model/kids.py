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
    return ball(name, xyz(*pos), tuple(scale*a for a in size), color)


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


def form(name, levels, color, n=24, warp=None):
    guide=[tuple(p)+(0,)*(5-len(p)) for p in levels]
    # Midpoints on a cubic guide soften the silhouette, even on a large close-up.
    rows=[]
    for i,b in enumerate(guide[:-1]):
        a,c,d = guide[max(0,i-1)],guide[i+1],guide[min(i+2,len(guide)-1)]
        rows.append(b)
        if c[0]-b[0]>4:
            rows.append(tuple((9*(p+q)-r-s)/16 for r,p,q,s in zip(a,b,c,d)))
    return skin_mesh(name,[ring(*args,n=n,warp=warp) for args in rows+[guide[-1]]],color)


def ink(name,path,r=.72,color=INK,n=6):
    """Parallel-transport a small round pen nib along a spatial curve."""
    pts = [Vector(xyz(*p)) for p in path]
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


def circle(name,nums,color,r=.7,warp=None,n=32):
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
    ink(name,[(x,distance(profile,x,h)-gap,h) for x,h in pts],r,color)


def eye(sign,profile,m):
    """White and eyelid share a curved seam following the cheek, including in profile."""
    cx,cy,rx,ry,depth = (sign*27,80,13.8,15.8,7.2) if m else (sign*15.1,39,9.25,9.45,5.65)
    level = -.57 if m else -.094
    def point(u,v,z=0):
        x,h = cx+u*rx,cy+v*ry
        return (x,distance(profile,x,h)-.75-depth*sqrt(max(0,1-u*u-v*v))-z,h)
    def arc(v):
        q=sqrt(1-v*v)
        return [point(q*sin(pi*j/18),v) for j in range(-9,10)]
    split = asin(level)
    for nm,lo,hi,color,n in [('Lid',-.5*pi+.012,split,LID,6),
                             ('Sclera',split,pi*.5-.012,SNOW,10)]:
        skin_mesh(nm,[arc(sin(lo+(hi-lo)*i/n)) for i in range(n+1)],color,False,False)
    ink('Lash line',arc(level),.83 if m else .72)
    ink('Eye contour',[point(cos(i*tau/36),sin(i*tau/36)) for i in range(37)],.71 if m else .66)
    if m:
        x,y,h=arc(level)[-1 if sign==1 else 0]
        ink('Eyelash',[(x,y,h),(x+4*sign,y+2,h-1.8),(x+6*sign,y+3,h-5.2)],.85)
        ink('Eyelash',[(x-1.8*sign,y-1.2,h-.15),(x+1.2*sign,y,h-5.8)],.76)
    else:
        stroke('Sleepy fold',profile,[(cx+u,cy-11.4+u*u*.05) for u in range(-7,8,2)],.45,'#7D4538')
    x,y,h=point(-sign*.112,.055 if m else .104,.18)
    soft('Pupil',(x,y,h),(1.95,1.22,2.14) if m else (1.58,1.0,1.68),INK)


def curtains(name,levels,color):
    """Bob and shag cuts wrap around the face, with a rolled return at each temple."""
    rows=[]
    for h,rx,ry,cy,angle in levels:
        a=radians(angle)
        row=[]
        for j in range(29):
            t=a+(tau-2*a)*j/28
            row.append((rx*sin(t),cy-ry*cos(t),h))
        for j in range(20,-1,-1):
            t=a+.09+(tau-2*a-.18)*j/20
            row.append((rx*.79*sin(t),cy-ry*.78*cos(t),h))
        rows.append(row)
    skin_mesh(name,rows,color)
    for j in (0,28):
        ink('Temple line',[row[j] for row in rows],.73,'#48202B' if actor=='meg' else '#684120')


def hands(sign, x, y, h, size):
    r=size
    soft('Palm',(sign*x,y,h),(r*.91,r*1.08,r*1.28),SKIN)
    for k in (-1,0,1):
        cy=y+r*k*.57
        form('Finger',[(h-.31*r,.59*r,.47*r,cy,sign*(x+.07*r)),
                       (h+.39*r,.64*r,.43*r,cy,sign*(x+.12*r)),
                       (h+1.02*r,.56*r,.398*r,cy-.05*r,sign*(x-.05*r)),
                       (h+(1.4-.15*k*k)*r,.414*r,.38*r,cy-.11*r,sign*(x-.31*r)),
                       (h+(1.51-.15*k*k)*r,.23*r,.22*r,cy-.13*r,sign*(x-.41*r))],SKIN,12)
    form('Thumb',[(h-.58*r,.36*r,.38*r,y-.68*r,sign*(x-.12*r)),
                  (h-.21*r,.48*r,.52*r,y-r,sign*(x-.12*r)),
                  (h+.28*r,.4*r,.4*r,y-1.28*r,sign*(x-.2*r)),
                  (h+.5*r,.22*r,.25*r,y-1.33*r,sign*(x-.22*r))],SKIN,12)
    for k in (-.5,.5):
        ink('Knuckle line',[(sign*(x+u*r), y+(k*.574+v)*r,h+w*r)
                              for u,v,w in [(.75,0,.51),(.61,-.05,.87),(.4,-.08,1.13),(.11,-.095,1.3)]],
            .43,'#A75D42')


def sneakers(sign, ch):
    x = sign*(32 if ch else 31.3)
    bottom = 360 if ch else 460
    depth,width=(44,28.6) if ch else (39,32.1)
    def deform(a,u,v,h):
        return u-sign*v*.095,v,h
    layers = [(bottom-30,.33,.56,-6),(bottom-27,.61,.78,-9),
              (bottom-21,.825,.91,-10),(bottom-13,.96,.98,-10),
              (bottom-6,1,1,-10),(bottom-3,1,1,-10)]
    form('Canvas sneaker',[(h,width*u,depth*v,y,x) for h,u,v,y in layers],SNOW,24,deform)
    form('Rubber sole',[(bottom-5, .997*width,depth,-10,x),(bottom-3,1.01*width,1.01*depth,-10,x),
                       (bottom,.98*width,.99*depth,-10,x)],'#E2DFD4',24,deform)
    circle('Sole piping',(bottom-4.8,width,depth,-10,x),'#665B63',.59,deform)
    if ch:
        # Two canvas straps lying directly on the curved instep on both sides of the shoe.
        for offset in (-25,-7):
            rows=[]
            for h,u,v,y in layers[:-1]:
                row=[]
                for side in (-1,1):
                    for k in range(4):
                        f=(k/3-.5)*side
                        d=offset+f*9+(bottom-h)*.23
                        w=width*u*sqrt(max(0,1-((d-y)/(depth*v))**2))
                        row.append(deform(0,x+side*(w+.55),d,h-.35))
                rows.append(row)
            for sl in (slice(0,4),slice(4,8)):
                skin_mesh('Red sneaker tape',[row[sl] for row in rows],'#AA2826',False,False)


# Meg, turnaround at the top right of her model sheet.
start('meg',1.51,460)
SKIN,LID = '#FFDEAD','#FACDA1'
PINK,HAIR,DENIM = '#DF327D','#783423','#5364B2'
joint('body')
soft('Neck',(0,0,154),(17.5,18,24),SKIN)
tee=[(158,22,23,-1),(162,34,32,-1),(173,43,39,-2),(190,47,44,-4),
     (205,48.2,46,-5),(216,45.5,42,-4),(228,40,33,0),
     (245,41.3,34,1.4),(271,46.5,38.3,2),(281,49,40,2),
     (289,49.2,40.3,2)]
form('Ringer tee',tee,PINK,32)
def hem(a,x,y,h):
    return x,y,h+6*cos(a)**2
form('Tee trim',[(277,47.8,39.8,2),(279,49.4,41.6,2),(288,50.6,42.2,2),
                 (290,50.2,41.9,2)],SNOW,32,hem)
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
                    (284,10.8,12,-7,61*s),(289,9,10,-7,61*s)],SKIN,18)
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
      (88,55.5,54,1),(108,55,54,1),(121,52.2,51,.5),(132,46,46,-2),
      (141,34,36,-5),(146,22,26,-7),(148,12,17,-9)]
form('Meg face',face,SKIN,48)
curtains('Chestnut bob',[(35,49,45,0,65),(50,56.8,57,1,55),(63,60.2,61,1,51),(79,65,68,4,49),
          (111,71,72,6,48),(125,71,72,6,47),(138,67,69,6,44),
          (148,56,61,8,36),(154,38,48,8,29),(157,24,32,7,23)],HAIR)
def brim(a,x,y,h):
    return x,y,h-8*cos(a)
form('Magenta cap',[(0,5,6,2),(1.3,15,17,2),(5,26,28,2),(10,35,37,2),
                    (18,44,45,2),(28,51,53,2),(40,56,60,1),(53,59.2,63,1)],
     '#EB1681',36,lambda a,x,y,h:(x,y,h-8*min(1,h/43)*cos(a)))
form('Rolled hat edge',[(49,58.5,62.8,1),(51,61.2,64,1),(55,61.7,64.7,1),(57,60.8,63.3,1)],
     '#D91775',36,brim)
circle('Hat seam',(56.8,59.1,62.6,1),'#8F184B',.69,brim)
for s in (-1,1):
    eye(s,face,True)
    # The fine, high oval frame stands clear of the eyeball and curves towards its hinge.
    path=[]
    for k in range(49):
        a=k*tau/48
        x=s*(27.8+23.9*sin(a))
        path.append((x,-62+.0045*x*x,78+28.3*cos(a)))
    ink('Round spectacle frame',path,1.25,INK,8)
    ink('Temple arm',[(s*51,-50,76),(s*53,-41,75),(s*55,-27,75)],1.05)
ink('Nose bridge',[(-5,-61.9,74),(-1.8,-62.4,72.8),(1.8,-62.4,72.8),(5,-61.9,74)],1.16)
form('Pointed nose',[(74,3,4,-52),(84,7,9,-55.5),(91,9.5,13,-58),
                    (94,9,13,-58),(101,6,8,-54),(110,2.3,3,-52.5)],SKIN,22)
ink('Nose line',[(1,-61,75),(7.1,-61,84),(9.2,-64,91),(8.7,-64,94),
                 (5,-62,100),(1,-57,107),(2.1,-54,111)],.81,'#743929')
soft('Lower lip',(0,-49,135),(7.6,6.8,5.8),'#DE4454')
soft('Upper lip',(0,-51.1,129),(9.36,6.5,5.6),'#F05265')
ink('Lip parting',[(-9,-53.8,132),(-6,-56,131.6),(-1,-57.3,131.8),
                    (4,-56.8,131.9),(9,-53.9,132.5)],.79,'#611733')
ink('Lip corner',[(8,-54,132.5),(10,-52,131.7),(12,-50,130)],.66,'#723127')


# Chris, the front elevation and right profile on the lower row of his sheet.
start('chris',1.69,360)
SKIN,LID = '#FFD1AB','#F8BD99'
BLUE,BLOND,PANTS = '#505AB8','#FFF38A','#292733'
joint('body')
tee=[(86,37,37,2),(94,52,43,2),(105,62,49,3),(119,69,54,2),
     (141,70,61,-1),(162,70,66,-4),(185,74,71,-6),(207,77,73,-6),
     (225,77,72,-5),(239,76,69,-4),(244,74,68,-4)]
def dropped(a,x,y,h):
    return x,y,h+8*min(1,max(0,(h-190)/48))*cos(a)**2
form('Oversized blue tee',tee,BLUE,34,dropped)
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
                (237,16.1,18.4,-11,78*s),(244,13,15,-11,78*s)],
         SKIN,24)
    hands(s,78,-11,231,18.5)
    joint('leg'+side,(30*s,2,270))
    form('Trouser leg',[(255,29,41,3,31*s),(271,31.5,42,3,31*s),
                         (288,30.6,39.2,2,30.8*s),(308,29.8,36.7,1,30*s),
                         (330,30,35,0,30.2*s),(340,30.9,35.2,0,30.65*s)],PANTS)
    circle('Hem stitch',(339,30.9,35.2,0,30.65*s),'#171922',.63)
    sneakers(s,True)

joint('head',(0,-3,111))
face=[(11,22,29,0),(20,32.5,39,-1),(31,38.5,44,-2),(42,40,46,-3),
      (53,46,49,-4),(68,50,52.2,-5),(83,51.3,52.5,-6),(98,49.5,51,-7),
      (109,43.5,47.9,-8),(119,35,43,-8),(126,22.5,33,-8),(129,10,21,-8)]
form('Chris face',face,SKIN,44)
curtains('Blond shag',[(24,35.8,41,0,63),(35,45,51,4,65),(51,50,57,5,61),
                        (72,55,63,6,60),(88,55,65,7,61),(101,51,63,7,62),
                        (109,47,60,7,63),(116,38,54,7,62)],BLOND)
for s in (-1,1):
    eye(s,face,False)
    soft('Ear',(s*40,-13.7,43),(6.6,8.7,9.5),SKIN)
    ink('Ear curl',[(s*44.2,-19,46),(s*45.6,-17,42),(s*45.3,-17.7,40),
                    (s*44.1,-19,39),(s*43.3,-19.8,41)],.63,'#93503C')
    def lock(label,tufts):
        form(label,[(h,w,d,y,s*x) for h,x,y,w,d in tufts],BLOND,12)
        ink('Lock edge',[(s*(x-.72*w),y-.72*d,h) for h,x,y,w,d in tufts],.63,'#794B20')
    lock('Sideburn',[(25,30,-20,2,3),(34,35,-26,5,7),(45,36,-27,3.5,5),
                     (54,33,-30,.47,1.2)])
    lock('Hair flick',[(46,42,-18,4,5),(59,45,-23,4,6),(73,49,-26,3,4),
                      (82,55,-24,.68,.91)])
    lock('Long lock',[(61,47,-13,5,9),(78,50,-17,5.5,10),(94,48,-22,5,9),
                      (106,44,-24,3,5),(117,39,-28,.51,.9)])
    lock('Back flick',[(71,45,18,6,12),(86,49,17,6,12),(99,50,16,3.6,9),
                       (108,55,13,.6,.8)])
form('Long nose',[(35,3,4,-48),(41,5,8,-50),(47,7.5,11,-54),(54,10,13,-57),
                  (59,10.4,13.2,-58),(64,9.3,10.8,-57),(67,6.4,7.6,-55),
                  (68,3,5,-54)],SKIN,24)
ink('Nose outline',[(3.8,-52.6,38),(6.5,-59,46),(9.1,-63.2,53),
                     (10,-62.2,59),(8.4,-62.3,64),(5.6,-60.2,67),
                     (1,-59.6,68),(-4.4,-60.1,67.4),(-7.8,-61.8,65),
                     (-10,-61.5,61)],.75,'#673729')
stroke('Crooked mouth',face,[(-10,111),(-8.7,109.6),(-4.1,108.6),(.6,108.8),
                             (6,109.7),(9,108.4),(8.8,105.6),(7.4,103.2)],.88)
stroke('Mouth crease',face,[(8.2,109),(9.5,110.7),(9.3,112.1),(7,113.6),
                             (4.8,113.5)],.64)
for s in (-1,1):
    stroke('Chin curl',face,[(s*x,h) for x,h in [(8.5,114.7),(9.8,117),
         (8.4,119.5),(5.7,121),(3.1,120.5),(.8,119),(0,116.8)]],.69,INK,1)

# Black cap with an amber panel, an arched peak and a studded rear tab.
AMBER, CROWN = '#FFA829','#171824'
cap=[(.5,6,8,2),(2,14.5,17.5,2),(5.8,23,26.2,2),(10,29,34,1),
     (16.5,35,41,.6),(23,39.4,45.2,.1),(28,40.2,46.2,0)]
skin_mesh('Black cap',[ring(*row,n=36) for row in cap],CROWN)
rows=[]
for h,w,d,y in cap:
    rows.append([((w+.54)*sin(t/10),y-(d+.62)*cos(t/10),h-.1) for t in range(-10,11)])
skin_mesh('Orange front panel',rows,AMBER,False,False)
soft('Button',(0,2,1.1),(3.65,4.3,1.1),AMBER)
form('Cap peak',[(23.4,22,13,-44),(24.8,31,21.5,-43),(26.7,33.3,23.7,-42),
                 (28.2,32,23,-42)],AMBER,36,lambda a,x,y,h:(x,y,h+x*x*.0045))
circle('Brim piping',(27.7,32.9,23.5,-42),'#5A321C',.7,lambda a,x,y,h:(x,y,h+x*x*.0045))
soft('Rear tab',(0,46.5,24.2),(14.2,2.4,3.4),AMBER)
for x in (-7,0,7):
    soft('Snap',(x,48.6,24.2),(1.3,.55,1.3),CROWN)

# The jaw overhangs the neckline, leaving the paired chin marks in view.
for obj in groups['Rig_chris_head'].objects:
    obj.location.y -= 7*scale
