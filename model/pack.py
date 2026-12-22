"""Bake collections to compact indexed meshes for the tour. Preserve separate moving parts."""
import struct, gzip, json
from kit import *
from array import array

def export(out):
    out.mkdir(exist_ok=True)
    graph=bpy.context.evaluated_depsgraph_get()
    buf=bytearray()
    doc={'asset':{'version':'2.0','generator':'Spooner Street / Blender'},'scene':0,'scenes':[{'nodes':[]}],
         'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],
         'materials':[{'name':'Paint','doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':1}},
                      {'name':'Ink','pbrMetallicRoughness':{'baseColorFactor':[.019,.027,.04,1]}}]}
    def acc(values,size,typ=5126,**extra):
        if len(buf)%4:buf.extend(b'\0'*(-len(buf)%4))
        a=array({5126:'f',5125:'I',5123:'H'}[typ],values).tobytes()
        doc['accessors'].append(dict(bufferView=len(doc['bufferViews']),componentType=typ,
                                    count=len(values)//size,type={1:'SCALAR',3:'VEC3',4:'VEC4'}[size],**extra))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(a)))
        buf.extend(a)
        return len(doc['accessors'])-1
    def axis(v):return (v.x,v.z,-v.y)
    for name,col in groups.items():
        pos=[];nrm=[];clr=[];idx=[];ink=[]
        for obj in col.objects:
            if obj.type!='MESH' or obj.hide_render:continue
            o=obj.evaluated_get(graph)
            m=o.data
            m.calc_loop_triangles()
            matx=o.matrix_world
            if name.startswith('Rig_'):
                actor=name.split('_')[1]
                matx=graph.objects['Actor_'+actor].matrix_world.inverted() @ matx
            mn=matx.inverted_safe().transposed().to_3x3()
            points=[axis(matx@v.co) for v in m.vertices]
            colors=[tuple(round(c*65535) for c in ma.diffuse_color[:3])+(65535,) for ma in m.materials]
            if not colors:colors=[(65535,)*4]
            lookup={};edgeids={}
            for tri in m.loop_triangles:
                normal=axis((mn@tri.normal).normalized()) if not tri.use_smooth else None
                for v in tri.vertices:
                    key=(v,normal,tri.material_index)
                    if key not in lookup:
                        j=len(pos)//3
                        lookup[key]=j
                        edgeids[v]=j
                        pos.extend(points[v])
                        nrm.extend(normal or axis((mn@m.vertices[v].normal).normalized()))
                        clr.extend(colors[tri.material_index])
                    idx.append(lookup[key])
            if obj.get('ink') and not name.startswith('Y_') and obj.name.split('.')[0] not in ('Roof','Clapboard','Partition','Wallpaper','Plaster','Upper slab','Upper ceiling','Rear ceiling','Fitted carpet','Wing roof','Living room carpet','Entrance and rear hall'):
                for e in m.edges:
                    a,b=e.vertices
                    if a in edgeids and b in edgeids:ink.extend((edgeids[a],edgeids[b]))
        if not idx:continue
        vtype=5125 if len(pos)//3>65534 else 5123
        pa=acc(pos,3,min=[min(pos[k::3]) for k in range(3)],max=[max(pos[k::3]) for k in range(3)])
        prim=[dict(attributes={'POSITION':pa,'NORMAL':acc(nrm,3),'COLOR_0':acc(clr,4,5123,normalized=True)},indices=acc(idx,1,vtype),material=0)]
        if ink:prim.append(dict(attributes={'POSITION':pa},indices=acc(ink,1,vtype),mode=1,material=1))
        doc['scenes'][0]['nodes'].append(len(doc['nodes']))
        doc['nodes'].append(dict(mesh=len(doc['meshes']),name=name))
        doc['meshes'].append(dict(primitives=prim,name=name))
    if len(buf)%4:buf.extend(b'\0'*(-len(buf)%4))
    doc['buffers']=[dict(byteLength=len(buf))]
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    data=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(buf),len(js),0x4e4f534a)+js+struct.pack('<II',len(buf),0x004e4942)+buf
    (out/'house.glb.gz').write_bytes(gzip.compress(data,compresslevel=6,mtime=0))
    (out/'tour.json').write_text(json.dumps(dict(blocks=blocks,actions=actions,cast=cast),ensure_ascii=False,indent=1),encoding='utf8')
    print('Exported',len(doc['nodes']),'groups',len(data),'bytes',len(blocks),'colliders',len(actions),'actions',flush=True)
