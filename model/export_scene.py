"""Export a saved, hand-edited copy without regenerating the source scene."""
import sys, json
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'model'))
from kit import *
from pack import export
scene=bpy.context.scene
if 'tour_metadata' not in scene:
    raise ValueError('Open GriffinHouse.blend or a copy first')
info=json.loads(scene['tour_metadata'])
blocks.extend(info['blocks'])
actions.extend(info['actions'])
cast.update(info.get('cast',{}))
for col in scene.collection.children_recursive:
    if any(o.type=='MESH' for o in col.objects):
        groups[col.name]=col
bpy.context.view_layer.update()
export(root/'web')
