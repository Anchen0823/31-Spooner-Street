"""Shared Blender primitives, in metres. Front of the house faces -Y."""
import bpy, math, bmesh
from math import pi, sin, cos, radians, sqrt, atan2
from mathutils import Vector, Euler, Matrix

blocks, actions = [], []
groups, materials = {}, {}
cast = {}
current = None

def group(name):
    global current
    if name not in groups:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        groups[name] = c
    current = groups[name]
    return current

def rgb(hexcode):
    h=hexcode.lstrip('#')
    if len(h)==3: h=''.join(c*2 for c in h)
    def linear(c):
        s=int(c,16)/255
        return s/12.92 if s<=.04045 else ((s+.055)/1.055)**2.4
    return tuple(linear(h[i:i+2]) for i in (0,2,4))

def mat(color):
    if isinstance(color,bpy.types.Material): return color
    if color not in materials:
        m=bpy.data.materials.new(color)
        m.diffuse_color=(*rgb(color),1)
        m.roughness=.87
        materials[color]=m
    return materials[color]

def mesh(name,verts,faces,color):
    d=bpy.data.meshes.new(name)
    d.from_pydata(verts,[],faces)
    d.materials.append(mat(color))
    d.update()
    o=bpy.data.objects.new(name,d)
    current.objects.link(o)
    return o

def box(name,pos,size,color,bevel=0,rot=(0,0,0)):
    a,b,c=(i/2 for i in size)
    verts=[(x,y,z) for z in (-c,c) for x,y in ((-a,-b),(a,-b),(a,b),(-a,b))]
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=mesh(name,verts,faces,color)
    o.location=pos
    o.rotation_euler=rot
    if bevel>0:
        m=o.modifiers.new('Soft edges','BEVEL')
        m.width=min(bevel,.48*min(size))
        m.segments=3 if bevel>.05 else 2
        m.harden_normals=True
    else: o['ink']=True
    return o

def ball(name,pos,radii,color):
    bm=bmesh.new()
    bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=1)
    d=bpy.data.meshes.new(name)
    bm.to_mesh(d)
    bm.free()
    d.materials.append(mat(color))
    for p in d.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,d)
    current.objects.link(o)
    o.location=pos
    o.scale=radii
    return o

def cyl(name,pos,radius,height,color,vertices=20,rot=(0,0,0)):
    n=vertices
    verts=[(radius*cos(i*2*pi/n),radius*sin(i*2*pi/n),z) for z in (-height/2,height/2) for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,verts,faces,color)
    o.location=pos
    o.rotation_euler=rot
    return o

def rod(name,a,b,radius,color):
    a,b=Vector(a),Vector(b)
    return cyl(name,(a+b)*.5,radius,(b-a).length,color,12,(b-a).to_track_quat('Z','Y').to_euler())

def block(x1,y1,x2,y2,z1,z2):
    blocks.append([round(v,4) for v in (min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2),min(z1,z2),max(z1,z2))])

def action(id,label,pos,radius=2):
    actions.append(dict(id=id,label=label,pos=pos,radius=radius))
