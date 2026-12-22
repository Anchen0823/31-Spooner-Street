"""Group the family using movable roots, shoulders, hips, necks and tail."""
import importlib
from kit import *

# Front lawn blocking, photographed from across the road.
MARKS={
    'chris':(-2.51,-2.63,-.28,.59),
    'meg':(-1.43,-2.79,-.28,.48),
    'peter':(.17,-2.53,-.123,.39),
    'lois':(1.52,-2.33,-.28,.33),
    'brian':(2.42,-2.53,-.28,.31),
    'stewie':(3.42,-2.52,-.28,.21)
}

def empty(name,col,where):
    root=bpy.data.objects.new(name,None)
    root.empty_display_type='PLAIN_AXES'
    root.empty_display_size=.12
    root.location=where
    col.objects.link(root)
    return root

def assemble(preview=False):
    for f in ('pals','parents','kids'):
        try: mod=importlib.import_module(f)
        except ModuleNotFoundError:
            if preview:continue
            raise
        for actor,axes in mod.pivots.items():
            if 'Rig_'+actor+'_body' not in groups and preview:continue
            x,y,z,angle=MARKS[actor]
            rigs=group('Cast')
            root=empty('Actor_'+actor,rigs,(x,y,z))
            root.rotation_euler.z=angle
            root['中文名']={'peter':'皮特','lois':'露易丝','meg':'梅格','chris':'克里斯','brian':'布莱恩','stewie':'斯图伊'}[actor]
            axes['body']=[0,0,0]
            cast[actor]=dict(joints=axes,mark=[x,y,z,angle])
            for joint,axis in axes.items():
                col=groups['Rig_'+actor+'_'+joint]
                if col.name in bpy.context.scene.collection.children:
                    rigs.children.link(col)
                    bpy.context.scene.collection.children.unlink(col)
                pivot=empty('Joint_'+actor+'_'+joint,rigs,axis)
                pivot.parent=root
                for o in col.objects:
                    o.parent=pivot
                    o.matrix_parent_inverse=Matrix.Translation(-Vector(axis))
    bpy.context.view_layer.update()
