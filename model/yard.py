"""Spooner Street. World coordinates are in metres, with north along +Y."""

from kit import *

import math
import random
from collections import defaultdict
from mathutils import Vector


GROUND = -.28
rng = random.Random(3101)
rand = rng.uniform
pick = rng.choice
tau = math.tau
cos = math.cos
sin = math.sin
parts = defaultdict(lambda: ([], []))


def append_shape(verts, faces, color, smooth=False):
    """Batch small geometry by surface type within each editable landscape layer."""
    points, cells = parts[color, smooth]
    i = len(points)
    points.extend(verts)
    cells.extend([i + u for u in f] for f in faces)


def finish(label):
    for (color, smooth), (verts, faces) in parts.items():
        obj = mesh(label, verts, faces, color)
        if smooth:
            obj.data.polygons.foreach_set('use_smooth', [True] * len(faces))
    parts.clear()


def make_sphere():
    phi = (math.sqrt(5) + 1) / 2
    points = [Vector(p).normalized() for p in [
        (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
        (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
        (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)
    ]]
    faces = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),
             (1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
             (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),
             (4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    coarse = points.copy(), faces
    idx = {}

    def edge(a,b):
        key = tuple(sorted((a,b)))
        if key not in idx:
            idx[key] = len(points)
            points.append((points[a] + points[b]).normalized())
        return idx[key]

    fine = []
    for a,b,c in faces:
        d,e,f = edge(a,b),edge(b,c),edge(c,a)
        fine.extend([(a,d,f),(d,b,e),(e,c,f),(d,e,f)])
    return coarse, (points, fine)


spheres = make_sphere()


def crown(x, y, z, rx, ry, rz, color, fine=True, irregularity=.065):
    points, faces = spheres[fine]
    a = rand(0, tau)
    s, c = sin(a), cos(a)
    vs = []
    for u,v,w in points:
        r = rand(1-irregularity, 1+irregularity)
        vs.append((x + (u*c-v*s)*rx*r, y + (u*s+v*c)*ry*r, z+w*rz*r))
    append_shape(vs, faces, color, True)


def branch(path, color, count=9, smooth=True):
    """Tapered tube through (x, y, z, radius) samples."""
    centers = [Vector(p[:3]) for p in path]
    vs, fs = [], []
    axis = Vector((1,0,0))
    for i, center in enumerate(centers):
        normal = (centers[min(i+1,len(path)-1)] - centers[max(i-1,0)]).normalized()
        if abs(axis.dot(normal)) > .96:
            axis = Vector((0,1,0))
        b = normal.cross(axis).normalized()
        axis = b.cross(normal)
        for k in range(count):
            a = k*tau/count
            vs.append(tuple(center + path[i][3]*(cos(a)*axis + sin(a)*b)))
            if i:
                j, l = i*count+k, i*count+(k+1)%count
                fs.append((j-count, l-count, l, j))
    fs.append(tuple(reversed(range(count))))
    fs.append(tuple(range(len(vs)-count, len(vs))))
    append_shape(vs, fs, color, smooth)


def slab(x1, x2, y1, y2, bottom, z1, z2, color):
    vs = [(x1,y1,bottom), (x2,y1,bottom), (x2,y2,bottom), (x1,y2,bottom),
          (x1,y1,z1), (x2,y1,z1), (x2,y2,z2), (x1,y2,z2)]
    fs = [(3,2,1,0), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7), (4,5,6,7)]
    append_shape(vs, fs, color)


# Suburban pavement in separate rectangular pours, with no painted centreline.
group('Y_Spooner_Street')
box('Front lawn', (0,46,-.5), (204,108,.44), '#64B45B')
box('South verge', (0,-63.5,-.5), (204,89,.44), '#64B45B')
box('Asphalt', (0,-13.5,-.55), (204,7,.30), '#758595')
for south in (False, True):
    lo, hi = (-19,-17) if south else (-10,-8)
    z = -.27
    curb1, curb2 = (hi,hi+.18) if south else (lo-.18,lo)
    edges = [-102,*[-10.65-i*2.35 for i in reversed(range(39))], -8.45,
             *[-6.25+i*2.35 for i in range(46)],102]
    for left, right in zip(edges, edges[1:]):
        tapered = not south and left >= -10.65 and right <= -6.25
        front = -.39 if tapered else z
        color = pick(('#DCD6C4','#DBD4C4','#E1DAC8'))
        slab(left,right,lo+.004,hi-.004,-.63,front-.014,z-.014,'#9F9B90')
        slab(left+.011,right-.011,lo,hi,-.6,front,z,color)
        slab(left,right,curb1,curb2,-.53,-.395,-.395,'#A6ACAC')
    slab(-102,102,curb1-.018,curb1,-.53,-.391,-.391,'#596778')
    slab(-102,102,curb2,curb2+.018,-.53,-.391,-.391,'#596778')
for x in (-18.2, 6.2, 23.8):
    slab(x-.405,x+.405,-10.41,-10.045,-.51,-.386,-.386,'#536170')
    for n in range(11):
        u = x-.37+.07*n
        slab(u,u+.047,-10.37,-10.085,-.41,-.38,-.38,'#354655')
finish('Walkway and curb')


def fence(x, y, length, along_y=False):
    def place(u,v,w):
        return (x-v,y+u,GROUND+w) if along_y else (x+u,y+v,GROUND+w)

    def rail(name, u, v, w, a, b, c, color):
        box(name, place(u,v,w), (b,a,c) if along_y else (a,b,c), color)

    for h in (.36,1.31):
        rail('Rails',length/2,-.065,h,length,.065,.115,'#AB6E45')
    n = round(length/.245)
    for i in range(n):
        u = (i+.5)*length/n
        dx = (length/n-.007)*.5
        h = 1.59+rand(-.028,.028)
        profile = [(-dx,0),(dx,0),(dx,h-.05),(dx-.05,h),(-dx+.05,h),(-dx,h-.05)]
        verts = [place(u+a,b,c) for b in (-.035,.035) for a,c in profile]
        faces = [(0,1,2,3,4,5),(11,10,9,8,7,6)]
        faces.extend((j,j+6,(j+1)%6+6,(j+1)%6) for j in range(6))
        append_shape(verts,faces,pick(('#EBAD70','#E8A96C','#E3A166','#E6A668')))
    for i in range(round(length/3)+1):
        if along_y and i == round(length/3):
            continue
        u = 3*i
        rail('Post',u,-.055,.87,.16,.18,1.74,'#BC8051')
        rail('Post cap',u,-.055,1.75,.205,.215,.062,'#DB9C60')
    if along_y:
        block(x-.15,y,x+.15,y+length,GROUND,1.5)
    else:
        block(x,y-.15,x+length,y+.15,GROUND,1.5)


group('Y_Cedar_fence')
fence(-15,15,30)
fence(-15,6,9,True)
fence(15,6,9,True)
finish('Dog-ear panels')


def oak(x, y, s, hero=False):
    def limb(path, col='#975734', sides=8):
        branch([(x+a*s, y+b*s, GROUND+c*s, r*s) for a,b,c,r in path],col,sides)

    block(x-.56*s,y-.56*s,x+.56*s,y+.56*s,GROUND,4*s)
    limb([(0,0,-.1,.89),(.025,0,.33,.62),(-.06,-.05,1.03,.46),
          (-.17,.09,2.44,.42),(.05,.04,3.65,.38),(-.07,.05,5.21,.28),
          (.3,-.16,7.11,.06)], '#975734',12)
    for i in range(7 if hero else 4):
        a = tau*i/7
        limb([(cos(a)*.21,sin(a)*.21,1.25,.195),
              (.48*cos(a),.48*sin(a),.32,.235),
              (1.13*cos(a),1.13*sin(a),-.04,.115)], '#84472E' if i%3==0 else '#975734')
    for i in range(6):
        a = i*tau/6+.19
        u, v = cos(a), sin(a)
        z = 2.83+rand(0,1.44)
        limb([(-.04,.02,z,.275),(u*1.12,v,4.81,.208),
              (u*1.75,v*1.75,5.55,.14),(u*2.35,v*2.35,7.7,.04)])
        limb([(u*1.43,v*1.43,5.14,.122),(u*2.42-v*.62,v*2.42+u*.62,6.2,.072),
              (u*3.26-v*1.3,v*3.26+u*1.3,7.07,.037)], '#84472E',6)
    if hero:
        limb([(-.2,-.505,1.06,.021),(-.24,-.432,1.64,.048),(-.28,-.392,1.9,.007)],'#6C402B',5)
        limb([(.23,-.311,2.97,.009),(.26,-.302,3.11,.037),(.25,-.263,3.33,.01)],'#6C402B',5)
    # Overlapping lobes form an irregular, scalloped silhouette.
    for z, radius, size, n, palette in [
        (7.14,2.51,2.23,10,('#3E712C','#416F28','#387134')),
        (8.96,2.53,2.46,10,('#528934','#50812D','#50812D')),
        (10.65,1.61,2.05,7,('#5F9230','#639A32','#5A902F')),
        (11.41,.38,1.92,3,('#639A32','#6B9F38'))
    ]:
        for j in range(n if hero else n//2+1):
            a = tau*j/(n if hero else n//2+1)+z
            r = (radius+rand(-.48,.18))*s
            w = size*rand(.9,1.1)*s
            h = GROUND+(z+rand(-.4,.4))*s
            color = pick(palette)
            crown(x+r*cos(a),y+r*sin(a),h,w,w*.93,w*.9,color)
            if hero:
                for k in (-.25,.17):
                    reach = r+w*rand(.63,.78)
                    crown(x+reach*cos(a+k),y+reach*sin(a+k),h+rand(-.79,.79),
                          w*.47,w*.43,w*.45,color)
    crown(x,y,GROUND+8*s,3.64*s,3.74*s,3.52*s,'#42772F')


group('Y_Backyard_oak')
oak(11.5,10.8,1,True)
finish('Oak')
for x,y,size in [(-19,6.4,.8), (30,-1,.76), (-24,-20,.86), (25,-23,.92),
                 (-6,-36,.85), (9,-42,1.05)]:
    group('Y_Lot_Tree_'+str(abs(x)))
    oak(x,y,size)
    finish('Shade tree')


def hedge(x,y,n,s,along_y=True):
    detailed = y > -19
    for i in range(n):
        a = x + (rand(-.09,.09) if along_y else i*.87*s)
        b = y + (i*.87*s if along_y else rand(-.09,.09))
        r = s*rand(.8,1.1)
        crown(a,b,GROUND+.3*r,.73*r,.71*r,.55*r,'#266B39',detailed)
        for j in range(3):
            t = j*tau/3
            c = pick(('#398444','#398444','#357D3F'))
            crown(a+.29*r*cos(t),b+.29*r*sin(t),GROUND+rand(.49,.65)*r,
                  .45*r,.44*r,.455*r,c,detailed)
        crown(a-.08*r,b+.05*r,GROUND+.74*r,.48*r,.42*r,.41*r,'#4D9B4B')


group('Y_Border_hedges')
hedge(14.56,-7.2,16,.98)
hedge(-14.3,-4.9,11,1.15)
hedge(-13.9,14.1,8,1.2,False)
hedge(6.6,14.1,8,1.14,False)
hedge(-19,-19.9,10,1.25,False)
hedge(9,-20,12,1.23,False)
for x1,y1,x2,y2 in [(14,-7.6,15,6),(-15,-5.4,-13.7,6),
                    (-15,13.53,-5.85,15),(6,13.4,15,15)]:
    block(x1,y1,x2,y2,GROUND,1.0)
finish('Privet')


group('Y_Meadow')


def tuft(x, y, scale):
    vertices, faces = [], []
    for j in range(3):
        a = rand(.3,2.84)
        u = x + (j-1)*.068*scale
        h = rand(.06,.17)*scale
        b = .053*scale
        blade = [(u,y,GROUND-.015),(u+b*cos(a),y+b*sin(a),GROUND-.015),
                 (u+(j-1)*.075*scale,y+.035,GROUND+h)]
        vertices.extend(blade)
        faces.append((j*3,j*3+1,j*3+2))
    append_shape(vertices,faces,pick(('#438239','#4D9341','#87C356')))


for i in range(290):
    x, y = rand(-23,23), rand(-8,17)
    if -11.3 < x < 10.1 and y < 11:
        continue
    if i > 197:
        x, y = rand(-24,24),rand(-27,-19.1)
    if -8<y<1.3 and (-22<x<-17 or 16<x<20):continue
    tuft(x,y,rand(.38,.92))
for x,y in [(13.75,-6.91),(13.87,-6.44),(-13.24,-5.32),(-11.23,13.19),
            (-7.08,13.25),(8.15,13.06),(13.88,2.1)]:
    for i in range(4):
        a, b = x+rand(-.33,.33), y+rand(-.26,.26)
        h = rand(.12,.31)
        branch([(a,b,GROUND,.014),(a,b,GROUND+h,.013)],'#347335',4)
        color = pick(('#FFF2C2','#FFF2C2','#FFBD44','#F99B70'))
        for j in range(5):
            t = j*tau/5
            crown(a+.056*cos(t),b+.041*sin(t),GROUND+h+.046*sin(t),
                  .047,.042,.043,color,False)
        crown(a,b-.022,GROUND+h+.015,.04,.04,.04,'#E99A2F',False)
finish('Daisies and grass')
garden_state = rng.getstate()
for side in (-1,1):
    for i in range(19):
        x, y = side*rand(2.13,5.77), rand(-6.89,-2.13)
        tuft(x,y,rand(.53,.97))
        if i % 3 == 0:
            tuft(x+.16,y+.084,rand(.4,.69))
finish('Lawn tufts')
rng.setstate(garden_state)


group('Y_Woodland')
for i in range(84):
    a = tau*i/84
    radius = rand(42,48)
    x,y = radius*cos(a),radius*sin(a)
    h = rand(3.81,7.5)
    w = rand(2.52,4.18)
    col = pick(('#4F9247','#528B4C','#499046','#558B3E'))
    crown(x,y,1.55,w*1.74,w*1.57,3.17,'#387847',False)
    for j in range(3):
        t = j*tau/3
        crown(x+cos(t)*1.2,y+sin(t)*1.2,h*.47,w,w*.82,h*.55,col,False)
for x, y, h in [(-20,20,7.7),(-18.5,18,6.3),(10.7,21,9.24),(8.7,21,8.08),
                (-33,-2,10.22),(23,-15,9.2),(-8,-31,7.43)]:
    branch([(x,y,GROUND,.21),(x,y,h,.06)],'#855836')
    for k in range(5):
        z = .59+h*.145*k
        w = h*(.238-.031*k)
        branch([(x,y,z,w*.65),(x,y,z+.2,w),(x,y,z+h*.373,.025)],
               ('#215E47','#226644','#286F4B','#35774B','#387E4D')[k],11)
for i in range(44):
    a = i*tau/44
    r = rand(66,92)
    crown(r*cos(a),r*sin(a),-1,rand(16,24),rand(16,24),rand(6,12),
          pick(('#74B09C','#7BBAA1','#82BEA4','#70AFA4')))
finish('Distant hills')


def tower(x,y,w,d,h,color,spire=False):
    slab(x-w/2,x+w/2,y-d/2,y+d/2,GROUND,h-.12,h-.12,color)
    slab(x-w*.53,x+w*.53,y-d*.53,y+d*.53,h-.45,h,h,color)
    for row in range(max(0,int((h-4)//1.4))):
        for col in range(4):
            u = x+w*(.215*col-.367)
            z = h-1.38-row*1.4
            v = y-d/2-.017
            append_shape([(u,v,z),(u+.48,v,z),(u+.48,v,z+.72),(u,v,z+.72)],
                         [(0,1,2,3)],'#7992AC')
            u = x + (w/2+.017)*(1 if x < 0 else -1)
            v = y+d*(.215*col-.367)
            append_shape([(u,v,z),(u,v+.48,z),(u,v+.48,z+.72),(u,v,z+.72)],
                         [(0,1,2,3) if x < 0 else (3,2,1,0)],'#7992AC')
    if spire:
        for i in range(3):
            r = (.4-.105*i)*w
            z = h+1.14*i
            slab(x-r,x+r,y-r,y+r,z,z+1.14,z+1.14,color)
        branch([(x,y,h+3.35,.35),(x,y,h+4.85,.08)],'#9CACC0',8,False)
    else:
        slab(x-.24*w,x+.13*w,y-.18*d,y+.16*d,h,h+1.15,h+1.15,color)


group('Y_Quahog')
for x,y,h,shade,art_deco in [
    (-58,52,10,'#A6BEC8',False),(-49,55,12.2,'#A1B8D1',False),
    (-41,55,9.2,'#D4B6B3',False),(-35,50,8.1,'#DDC6A3',True),
    (-27,50,8.6,'#A5B4C2',False),(-16,54,8.1,'#BFC1CB',False),
    (23,56,9,'#B3B9C9',False),(36,56,13.8,'#A7BDCF',False),
    (44,50,10.5,'#A9BFCA',False),(51,54,11,'#BFBDCB',False)
]:
    tower(x,y,rand(4.2,5.6),rand(4,5),h,shade,art_deco)
finish('Downtown')

# Privet hugs the corner of the screened porch, leaving the steps free.
group('Y_Porch_hedges')
hedge(10.042,.91,10,.79)
hedge(8.857,.625,3,.67,False)
hedge(6.334,.384,2,.68)
block(9.59,.53,10.46,7.63,GROUND,.58)
block(8.571,.271,9.59,.971,GROUND,.566)
block(6.137,.11,6.724,1.085,GROUND,.52)
finish('Screen room planting')
