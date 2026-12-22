"""Run with Blender 4.5: blender -b -t 4 -P model/build.py"""
import sys, os, json, importlib
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'model'))
from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
for module in ('house','yard','down','upper','detail','portraits','neighbours'):
    if (root/'model'/f'{module}.py').exists(): importlib.import_module(module)
    elif '--preview' not in sys.argv: raise FileNotFoundError(module)
    print('Done',module,flush=True)
bpy.context.view_layer.update()

# Trim upstairs partitions to the gable and the shed dormer.
for name,col in groups.items():
    if not name.startswith('U_'):continue
    for o in col.objects:
        if o.type!='MESH':continue
        bb=[o.matrix_world@Vector(p) for p in o.bound_box]
        if all(p.z<=3.9+p.y and (p.z<=12.9-p.y or (abs(p.x)<5.2 and p.z<=6.0)) for p in bb):continue
        planes=[((0,0,3.90),(0,-1,1))]
        if any(abs(p.x)>5.2 for p in bb):planes.append(((0,9,3.90),(0,1,1)))
        else:planes.append(((0,8.3,6.17),(0,.17,1)))
        bm=bmesh.new()
        bm.from_mesh(o.data)
        for c,n in planes:
            p=o.matrix_world.inverted()@Vector(c)
            normal=o.matrix_world.to_3x3().transposed()@Vector(n)
            cut=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=p,plane_no=normal,clear_outer=True)
            edges=[e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
            if edges:bmesh.ops.holes_fill(bm,edges=edges)
        bm.to_mesh(o.data)
        bm.free()

from cast import assemble
assemble('--preview' in sys.argv)
group('Studio')
def rig(name,typ,loc,aim):
    data=bpy.data.cameras.new(name) if typ=='CAMERA' else bpy.data.lights.new(name,typ)
    obj=bpy.data.objects.new(name,data)
    current=groups['Studio']
    current.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return obj
cam=rig('31 Spooner St','CAMERA',(20.9,-29.1,7.57),(-.56,2.24,3.28))
cam.data.lens=38
scene.camera=cam
scene.frame_end=8
scene.timeline_markers.new("Exterior",frame=1).camera=cam
for frame,(label,eye,look) in enumerate([
        ('Living room',(5.51,1.02,1.40),(2.38,3.14,1.17)),
        ('Kitchen',(-3.37,4.95,1.53),(-3.37,1.2,1.14)),
        ('Piano',(1.47,5.98,1.53),(4.71,7.17,1.07)),
        ('Nursery',(-4.75,3.95,4.88),(-2.84,2.54,4.25)),
        ('Main bedroom',(2.65,4.2,4.88),(4.89,3.13,4.17)),
        ('Chris',(-2.6,5.97,4.88),(-4.87,6.6,4.39)),
        ('Meg',(2.51,5.61,4.88),(4.9,7,4.3))],2):
    c=rig(label,'CAMERA',eye,look)
    c.data.lens=15.5
    c.data.clip_start=.035
    scene.timeline_markers.new(label,frame=frame).camera=c
scene.frame_set(1)
portrait=rig('The Griffins','CAMERA',(3.91,-12.4,1.64),(.8,-3,.643))
portrait.data.lens=45
scene.frame_end=9
scene.timeline_markers.new('Family photograph',frame=9).camera=portrait
scene['tour_metadata']=json.dumps(dict(blocks=blocks,actions=actions,cast=cast),ensure_ascii=False)
sun=rig('Afternoon','SUN',(5,-12,16),(0,0,0))
sun.data.energy=2
sun.data.angle=.18
scene.world=bpy.data.worlds.new('Quahog')
scene.world.color=rgb('#84d5f6')
scene.view_settings.view_transform='Standard'
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=1600
scene.render.resolution_y=900
scene.render.resolution_percentage=100
def shade(s):
    s.type='SOLID'
    s.light='STUDIO'
    s.studio_light='paint.sl'
    s.color_type='MATERIAL'
    s.show_specular_highlight=False
    s.show_cavity=True
    s.cavity_type='BOTH'
    s.show_object_outline=True
    s.object_outline_color=rgb('#2a3643')
    s.background_type='WORLD'
shade(scene.display.shading)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active
            shade(sp.shading)
            sp.overlay.show_overlays=False
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=6
            sp.region_3d.view_location=(0,2.5,2.4)
            sp.region_3d.view_distance=24
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
if '--preview' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'GriffinHouse.blend'),compress=True)
from pack import export
export(root/'web')
