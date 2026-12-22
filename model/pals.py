"""Three-dimensional character rigs traced by proportion from the supplied turnarounds.

Local coordinates use one unit per model-sheet pixel. +X is anatomical left.
The collection origin, neck, hips and shoulders are exported in metres.
"""
import math as m
from kit import group, mesh, ball, Vector

TAU = 2*m.pi
INK, HAIR = '#201924', '#2c1f1d'
WHITE, FUR = '#fffefd', '#fafafa'
PEACH, BLUSH = '#ffdbb2', '#efaa84'
SHIRT, SEAM, BUTTON = '#fff34f', '#cb8727', '#ffe851'
RED, PIPING, SHOE = '#db262c', '#881d2a', '#c8d9f9'
COLLAR, GOLD = '#d53129', '#ffca36'
pivots = {'stewie': {}, 'brian': {}}


def metres(point):
    return [round(n*unit, 7) for n in point]


def part(name, center=None):
    group('Rig_'+character+'_'+name)
    if center is not None:
        pivots[character][name] = metres(center)


def patch(name, verts, faces, color):
    ob = mesh(name, [metres(p) for p in verts], faces, color)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def rings(name, rows, color, closed=False, caps=True):
    """Join ordered cross sections. Each section winds about the direction of travel."""
    n = len(rows[0])
    verts = [p for row in rows for p in row]
    faces = []
    for i in range(len(rows) if closed else len(rows)-1):
        current, following = i*n, ((i+1) % len(rows))*n
        for j in range(n):
            k = (j+1) % n
            faces.append((current+j, current+k, following+k, following+j))
    if caps and not closed:
        faces += [tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))]
    return patch(name, verts, faces, color)


def lathe(name, sections, color, n=24):
    # A section is height, width radius, depth radius, X and Y offsets.
    rows = [[(x+rx*m.cos(a*TAU/n),y+ry*m.sin(a*TAU/n),z)
             for a in range(n)] for z,rx,ry,x,y in sections]
    return rings(name, rows, color)


def pebble(name, xyz, radii, color):
    return ball(name, metres(xyz), metres(radii), color)


def pipe(name, points, radius, color=INK, n=6, closed=False):
    """Round brush strokes and soft tubes with rotation-minimizing cross sections."""
    pts = [Vector(p) for p in points]
    rows = []
    for i,p in enumerate(pts):
        prev = pts[i-1] if closed or i else p
        nxt = pts[(i+1)%len(pts)] if closed or i+1<len(pts) else p
        t = (nxt-prev).normalized()
        if not i:
            u = t.orthogonal().normalized()
        else:
            u = (u-t*t.dot(u)).normalized()
        v = t.cross(u)
        r = radius[i] if isinstance(radius,(list,tuple)) else radius
        rows.append([p + r*(u*m.cos(TAU*j/n)+v*m.sin(TAU*j/n)) for j in range(n)])
    if closed:
        # Match the last ring to its nearest sample on the first one.
        first = rows[0]
        shift = min(range(n),key=lambda k:(first[k]-rows[-1][0]).length)
        rows.append(first[shift:]+first[:shift])
    return rings(name,rows,color,caps=not closed)


def ellipse(name, x, y, z, rx, ry, r, color=INK, n=28):
    pipe(name,[(x+rx*m.cos(a*TAU/n),y+ry*m.sin(a*TAU/n),z)
               for a in range(n)],r,color,closed=True)


def cubic(points, n=10):
    a,b,c,d = [Vector(p) for p in points]
    return [(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for t in (j/n for j in range(n+1))]


def polar_loop(name,fn,radius,color=INK,n=36):
    pipe(name,[fn(m.cos(i*TAU/n),m.sin(i*TAU/n)) for i in range(n)],
         radius,color,closed=True)


def eye(x, z, rx, rz, surface, bulge, side, lids, pupil, lid_color):
    """The lid and eyeball share a curved contour. Draw the lid edges in relief."""
    def point(u,v,offset=0):
        px, pz = x+rx*u, z+rz*v
        py = surface(px,pz)-bulge*m.sqrt(max(0,1-u*u-v*v))-offset
        return (px,py,pz)

    # A covered eyeball, followed by the exposed white band. Rows are
    # sampled by elevation for clean, curved cutoffs at the eyelids.
    rows = []
    for k in range(11):
        r = m.sin((k+.015)/10.015*m.pi/2)
        rows.append([point(r*m.cos(j*TAU/36),-r*m.sin(j*TAU/36)) for j in range(36)])
    rings('Lidded eye', rows, lid_color, caps=False)
    polar_loop('Eye contour', lambda u,v:point(u,v,.31), 1.15 if rx>18 else 1.02)

    top,bottom,tilt = lids
    def band(u,v):
        x0 = u*m.sqrt(max(0,1-v*v))
        # Tilt the entire exposed lens, retaining its circular outer edge.
        a = side*tilt
        return (x0*m.cos(a)-v*m.sin(a),v*m.cos(a)+x0*m.sin(a))
    verts,faces = [],[]
    for j in range(11):
        v=bottom+(top-bottom)*j/10
        for i in range(21):
            verts.append(point(*band(m.sin((i-10)*m.pi/20),v),.41))
            k=j*21+i
            if i and j:
                faces.append((k-22,k-21,k,k-1))
    patch('Sclera',verts,faces,WHITE)
    for v in (top,bottom):
        if v<=-.98:
            continue
        pipe('Lid edge',[point(*band(m.sin((j-10)*m.pi/20),v),.84) for j in range(21)],
             1.15 if rx>18 else .98)
    dx,dz,r = pupil
    pebble('Pupil',point(*band(dx*side,dz),.97),(r,1.35,r*1.05),INK)


def stewie_head():
    part('head',(0,0,132))
    def profile(x):
        f=max(.00004,1-(x/118)**2)
        return 98*m.sqrt(f),75.7*f**.73
    def section(x,a):
        ry,rz = profile(x)
        return x,ry*m.cos(a),206+rz*m.sin(a)
    def skin(x,z):
        ry,rz = profile(x)
        return -ry*m.sqrt(max(.0,1-((z-206)/rz)**2))
    def on_face(x,z,lift=1):
        return x,skin(x,z)-lift,z

    xs = [-117.99*m.cos(m.pi*j/48) for j in range(49)]
    rings('Football head',[[section(x,j*TAU/44) for j in range(44)] for x in xs],PEACH)
    for s in (-1,1):
        pebble('Ear',(118*s,-1,202),(7.92,7.8,9.8),PEACH)
        pipe('Ear curl',cubic([(121*s,-7.65,202),(121*s,-8.2,209),
                               (115*s,-8.5,206),(117*s,-8.6,199)]),.95,HAIR)
        eye(s*55.5,184,22.4,22.7,lambda x,z:skin(x,z)-1.23,13.6,s,
            (.298,-.346,.105),(-.012,.221,2.64),PEACH)
        pipe('Raised brow',[on_face(s*(38+31*t),210+12*t,1.1) for t in (i/8 for i in range(9))],
             [.75,1.12,1.29,1.4,1.4,1.4,1.21,.97,.63])

    # Nine individual wisps travel from the back around the crown.
    for j,base in enumerate([-104,-85,-60,-31,0,31,60,85,104]):
        points=[]
        for i in range(21):
            t=i/20
            a=-.035+t*(1.94+.05*(j/4-1)**2)
            x=base+4.1*m.sin(t*m.pi)-2.7*t
            _,y,z=section(x,a)
            out=Vector((x/113,y/98,(z-206)/75.7)).normalized()
            points.append(Vector((x,y,z))+out*(.74+.18*t**7))
        pipe('Hair %02d'%(j+1),points,[.84]+[1.25]*18+[1.03,.59],HAIR)

    # The nose follows the bridge in profile, and has a crisp angular ink edge.
    rows=[]
    for radius,dy,dx,dz in [(1,-2,0,0),(.88,1.1,1.1,-.8),(.57,4.9,3.0,-1.7),
                             (.24,8.8,5.5,-2.9),(.056,10.1,6.4,-3.7)]:
        rows.append([on_face(1+dx+7.4*radius*m.cos(j*TAU/16),
                             171+dz+10.4*radius*m.sin(j*TAU/16),dy) for j in range(16)])
    rings('Nose',rows,PEACH)
    pipe('Nose ink',[on_face(-.1,182,1.35),on_face(2.7,177.7,4.13),on_face(5.7,172.8,8.04),
                     on_face(7.4,167.3,10.8),on_face(3.6,164.4,6.7),on_face(-.7,161.7,1.78)],1.35)
    lip=cubic([(-17,144.5),(-11,151.2),(-3,152.8),(14,152.4)],15)
    pipe('Mouth',[on_face(x,z,1.51) for x,z in lip],1.38)
    for a,b in [((8,157),(16,151)),((5,146),(11,152))]:
        pipe('Smirk',[on_face(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,1.61)
                      for t in (i/6 for i in range(7))],1.11)


def stewie_body():
    part('body')
    lathe('Yellow shirt',[(62,31,29,0,0),(74,40,36,0,0),(93,39,38,0,-2),
                          (113,37,34,0,-2),(130,34,27,0,0),(142,22,19,0,0)],SHIRT)
    lathe('Overalls',[(45,25,20,0,0),(49,37,27,0,0),(57,43.5,33.5,0,0),
                      (69,44.6,38.4,0,-.6),(79,43.4,40.6,0,-1)],RED,32)
    rows=[]
    for j in range(6):
        row=[]
        for i in range(32):
            a=i*TAU/32
            bib=min(1,max(0,(abs(m.sin(a))-.32)/.42))
            rise=(2+20*bib)*j/5
            row.append(((43.4-rise*.096)*m.cos(a),(40.6+.9*m.sin(j*m.pi/5))*m.sin(a)-1,79+rise))
        rows.append(row)
    rings('Curved bib',rows,RED,caps=False)
    pipe('Bib hem',rows[-1],.89,PIPING,closed=True)
    for s in [-1,1]:
        # Front buckles and crossed shoulder straps on the back of the dungarees.
        for path in [
                [(s*22,-36,98),(s*26,-35,112),(s*25,-24,135),(s*20,0,139)],
                [(s*20,0,139),(s*18,39,138),(-s*9,40,109),(-s*22,35,99)]]:
            pts=cubic(path)
            pipe('Suspender',pts,5.63,RED,n=12)
        pebble('Button rim',(22*s,-38.9,97),(8.5,4.7,8.5),PIPING)
        pebble('Button',(22*s,-40.21,97),(7.14,4.34,7.14),BUTTON)
    for side,s in [('L',1),('R',-1)]:
        part('leg'+side,(s*22,0,59))
        lathe('Trouser leg',[(15,21.2,24.8,23*s,0),(17,23.1,26.1,23*s,0),
                            (23,23.1,26.1,23*s,0),(45,22.9,27.3,22.65*s,0),
                            (61,21.9,29,22*s,0),(70,19,28,20*s,0)],RED)
        ellipse('Trouser cuff',23*s,0,18,23.1,26.1,.76,PIPING)
        lathe('Soft shoe',[(.12,21,25,24.8*s,-4),(1.45,24.3,29.5,24.8*s,-4.6),
                          (5.4,25,30.1,24.8*s,-5.1),(11,24.5,29.4,24*s,-4.6),
                          (17,22.4,24.7,23.47*s,-.9),(22,17.4,20.1,23*s,0)],SHOE)
        ellipse('Shoe sole',24.8*s,-4.6,2.7,24.4,29.65,.72,'#7887ae')
        part('arm'+side,(s*35,0,126))
        lathe('Sleeve',[(80,8.7,12,55*s,-3),(83,9.9,12.65,55*s,-3),(91,10,12.9,54.5*s,-2.5),
                        (104,11.3,14.7,50.1*s,-1),(117,12.4,14.8,44.3*s,0),
                        (128,10.8,12.5,38.7*s,0),(134,6,6,34*s,0)],SHIRT,18)
        ellipse('Sleeve trim',55*s,-3,82.2,9.89,12.58,.87,SEAM,20)
        pebble('Palm',(s*55.3,-3,75.7),(8,10.9,10),PEACH)
        for k in range(3):
            pebble('Finger',((55.4-.85*abs(k-1))*s,-9+k*6.3,69.4+abs(k-1)*1.33),
                   (5.36,4.17,7.6),PEACH)
        pebble('Thumb',(s*50.9,-10.9,76),(4.8,4.92,6.1),PEACH)


character,unit='stewie',.86/283.5
stewie_head()
stewie_body()


def brian_head():
    part('head',(0,0,170))
    lathe('Skull',[(162,29,30,0,-1),(164,36,36,0,-1),(171,39,39,0,-1),
                   (183,40,40.5,0,0),(202,43.5,42,0,1),(221,45,43.5,0,1.5),
                   (238,44.6,43.9,0,1.5),(251,43.7,42.8,0,1.5),
                   (260,40.9,39.8,0,1.5),(267,37.6,36.4,0,1.5),
                   (273,32,31.5,0,1.5),(278,24.3,24.3,0,1.5),
                   (281,15.7,16,0,1.5),(282.6,8.5,8.7,0,1.5),
                   (283,1.6,1.6,0,1.5)],FUR,36)
    # Muzzle is a long, nearly cylindrical volume. Its rounded nose cap
    # and underbite are distinct from the skull even in silhouette.
    sections=[(-7,40,39,217.3),(-18,39,39.6,217.3),(-28,38.7,39.85,217),
              (-40,38.5,39.5,217),(-55,38.4,39.1,216.9),(-67,37.5,38.7,216.9),
              (-74,35.9,37,217),(-81,33.1,33.5,217.5),(-87,28.6,28.4,218.4),
              (-92,22.3,22.4,219),(-95,14.2,14.9,219.5),(-97,4.5,4.8,220)]
    rings('Muzzle',[[(rx*m.cos(a*TAU/36),y,z+rz*m.sin(a*TAU/36))
                     for a in range(36)] for y,rx,rz,z in sections],FUR)
    nose=[]
    for i in range(19):
        a=(i/18-.5)*m.pi*.994
        nose.append([(22.4*m.cos(a)*m.cos(t*TAU/36),-94.6-12.1*m.sin(a),
                      220.5+24.15*m.cos(a)*m.sin(t*TAU/36)) for t in range(36)])
    rings('Black nose',nose,'#151420')
    for s in [-1,1]:
        # The ears are attached at the crown and fold forward as they hang.
        lathe('Folded ear',[(235,2.6,5,39*s,-11),(236.5,6.9,10,39.9*s,-11),
                      (239,9.5,12.77,40*s,-10.6),(244,10.73,13.5,40*s,-9.4),
                      (252,10.5,13.2,39*s,-7.6),(263,9.9,11.29,37.3*s,-5.7),
                      (271,9.06,9.65,35*s,-4.5),(276,7.24,7.3,33*s,-3.5),
                      (278.5,4.5,4.6,31.8*s,-3),(279.5,1,1.1,31*s,-3)],FUR,20)
        # Edge of the folded flap, visible from the side and three-quarter views.
        edge=[(42.99,-16.1,261),(44.04,-18.35,254.5),(44.98,-20.24,248),
              (45.61,-21.45,242.8),(46.1,-20.5,239),(44.49,-18.8,236.5),
              (42.69,-13.6,235.19),(44.76,-6.6,235.97),(47.63,-3.22,238.85),(48.6,-1.36,244.6)]
        pipe('Ear crease',[(s*x,y,z) for x,y,z in edge],
             [.22,.64,.83,.87,.91,.96,.97,.86,.59,.18])

        def brow_surface(x,z):
            return -38.4+.0115*x*x+.26*(z-264)
        eye(12.22*s,264.25,12.08,12.05,brow_surface,10.9,s,
            (.166,-.994,-.105),(-.205,.041,1.882),FUR)

    # Flews and the small curve under the chin follow the underside of the snout.
    for s in [-1,1]:
        pipe('Mouth corner',cubic([(0,-42,177.65),(9*s,-41.9,177.95),
             (12.74*s,-39.22,177.88),(17.42*s,-36.14,174.39)]),
             [1.15,1.16,1.17,1.18,1.2,1.19,1.15,1.1,1.04,.93,.4])
    pipe('Lower lip',cubic([(-9,-39.7,171.6),(-3,-41.97,169.5),
                            (8,-41.9,170.15),(10,-39.7,171.94)]),
         [.34,.69,.85,1,1.05,1.13,1.01,.98,.82,.61,.21])


def brian_body():
    part('body')
    # Slightly convex belly, with a flatter back and high shoulders.
    lathe('Torso',[(55,24,26,0,0),(57,31,31,0,-1),(63,38.6,38.1,0,-1.76),
                   (72,44.8,43.5,0,-2.37),(86,49.3,48,0,-2.64),(102,50.3,49.27,0,-2.42),
                   (119,48.9,47.5,0,-1.87),(136,45.9,44.9,0,-1),
                   (149,42.6,41.6,0,0),(158,38.3,37.3,0,0),(170,35.2,34.7,0,-.6)],FUR,32)
    lathe('Red leather collar',[(153,40.8,40.9,0,-1),(153.8,41.84,41.4,0,-1),
                               (156,42.09,42.67,0,-1),(164.55,42.1,42.66,0,-1),
                               (167,41.88,42.15,0,-1),(168.6,40.44,40.95,0,-1)],COLLAR,36)
    ellipse('Collar top',0,-1,167.1,41.94,42.28,.92,'#711920')
    ellipse('Collar edge',0,-1,154.5,41.87,42.17,.91,'#751a20')
    pipe('Tag clasp',[(0,-43.7,155),(0,-43.95,153.4),(0,-44.76,150.5),(0,-45.92,146.9)],1.04,INK)
    pebble('ID disc',(0,-47.6,140.7),(7.84,2.67,7.84),'#733626')
    pebble('Gold tag',(0,-48.84,140.7),(6.94,2.03,6.94),GOLD)
    pipe('Tag glint',[(-4,-50.52,141.2),(-1,-50.95,144.64),(1.46,-50.92,145.48)],
         .75,'#ffef93')
    for side,s in [('L',1),('R',-1)]:
        part('leg'+side,(s*21.8,0,66))
        lathe('Leg',[(11,18,19,22*s,-1),(18,21.7,22.5,22*s,-1),
                     (27,22.21,22.64,22*s,0),(47,22.1,23.8,22*s,0),
                     (62,23.59,26.7,21*s,-.5),(72,22.16,28,20.32*s,-1),
                     (81,19.5,23.5,19.2*s,-.3)],FUR)
        # Wide flat sole and three toes, with two shallow separation creases.
        lathe('Paw',[(.03,18.42,24.2,23.94*s,-7.48),
                     (.74,21.74,27.84,23.94*s,-7.48),
                     (3.29,23.51,30.81,23.94*s,-7.48),
                     (8.75,23.85,31.04,23.94*s,-7.48),
                     (14.4,23.52,29.45,23.94*s,-7.23),
                     (19.6,22.35,27.04,23.2*s,-6.4),
                     (23.8,21.62,22.81,22*s,-2),
                     (26.3,20,21.3,22*s,-.4)],FUR,28)
        for dx in [-7.4,7.4]:
            k=23.94*s+dx
            toe=[(k,-35.94,1.81),(k,-37.26,4.71),(k,-37.5,8.75),
                 (k,-36.72,12),(k,-35.45,15.1),(k,-33.1,18.55)]
            pipe('Toe crease',toe,[.64,.87,.91,.95,.8,.28],INK)
        part('arm'+side,(s*36,0,145))
        lathe('Foreleg',[(83,12.2,14.6,55*s,-5.1),(91.4,14.34,15,55.1*s,-4.4),
                        (106,14.2,15.48,54.4*s,-3.6),(121,14.91,16.64,51.9*s,-2.7),
                        (133,15.54,17.18,47.41*s,-1.6),(143,14.88,16.24,43*s,-.7),
                        (151,11.1,11.34,38.7*s,0),(157,5.2,6,33.07*s,0)],FUR,20)
        pebble('Wrist',(s*55.19,-5.63,85.34),(14.38,15.5,11.77),FUR)
        for j in range(3):
            x=s*(53.95+1.66*(j-1))
            pebble('Digit',(x,-16.55+j*10.5,82.55+(j-1)**2*1.31),
                   (12.33,6.32,9.42),FUR)
        for d in [-10.94,-.82]:
            pipe('Digit crease',[(s*68.91,d,85.87),(s*67.91,d,81.37),
                                   (s*64.39,d,77.15),(s*61.53,d,75.57),(s*57.34,d,74.5)],
                 [.265,.87,.91,.84,.26])
    part('tail',(0,36,75))
    path=cubic([(0,33,78),(0,41,67),(0,53,59),(0,72,61)],12)
    pipe('Tail',path,[11,10.7,10.48,10.1,9.26,8.44,7.14,5.93,4.77,3.72,2.55,1.33,.46],FUR,14)


character,unit='brian',1.10/283
brian_head()
brian_body()
