"""The street elevation, garage, screened porch, and the walk to the red door."""
from kit import *
import random
rng=random.Random(310)
cream='#fff0a2';gold='#e4a937'; ochre='#ba732c'; wood='#98502f'
roof='#1e454b'; ridge='#112d38'; shale='#36595a'; eave='#173b41'
glass='#b8e2f1'; white='#fff2d5'; door='#be3741'
def poly(name,xz,y,depth,color):
    n=len(xz)
    pts=[(x,sy,z) for sy in (y,y+depth) for x,z in xz]
    faces=[tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)]
    return mesh(name,pts,faces,color)

# A wall frame has a local horizontal coordinate, and positive depth points indoors.
def frame(x,y,a):
    cs,sn=round(cos(a)),round(sin(a))
    def xy(u,v):return (x+u*cs-v*sn,y+u*sn+v*cs)
    def b(label,u,v,z,w,d,h,c,bev=0):
        return box(label,(*xy(u,v),z),(w,d,h),c,bev,(0,0,a))
    def pane(collection,u,z,w,h,tint,v=0):
        # The face normal points outside, so the glass can be clear from indoors.
        old=__import__('kit').current.name
        group(collection)
        corners=[(*xy(u+du*w/2,v),z+dz*h/2) for du,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        mesh('Screen fabric' if 'Screen' in collection else 'Windowpane',corners,[(0,1,2,3)],tint)
        group(old)
    def solid(u1,u2,bottom,top,tint,base=0):
        if u2-u1<.001 or top-bottom<.001:return
        u=(u1+u2)/2
        b('Clapboard',u,0,(bottom+top)/2,u2-u1,.18,top-bottom,cream)
        b('Interior paint',u,.094,(bottom+top)/2,u2-u1,.01,top-bottom,tint)['ink']=False
        for j in range(1,28):
            z=base+j*.285
            if bottom+.03<z<top-.03 and u2-u1>.35:
                length=(u2-u1)*rng.uniform(.35,.97)
                start=rng.uniform(u1,u2-length)
                b('Siding',start+length/2,-.094,z,length,.014,.017,'#dcba6c')['ink']=False
    def wall(width,z0,z1,windows,exits,tints):
        limits=[-width/2]+[e[0] for e in tints]
        holes=[(u-w/2,u+w/2,z0,z0+h) for u,w,h,_,_ in exits]
        for u,w,h,cz,*args in windows:holes.append((u-w/2,u+w/2,cz-h/2,cz+h/2))
        cuts=sorted(set(limits+[-width/2,width/2]+[v for hole in holes for v in hole[:2]]))
        for l,r in zip(cuts,cuts[1:]):
            m=(l+r)/2
            if not -width/2<=m<=width/2:continue
            tint=next(c for limit,c in tints if limit>=m)
            hole=next((v for v in holes if v[0]<m<v[1]),None)
            if hole:
                solid(l,r,z0,hole[2],tint,z0)
                solid(l,r,hole[3],z1,tint,z0)
            else:solid(l,r,z0,z1,tint,z0)
        prev=-width/2
        for u,w,h,id,c in sorted(exits)+[(width/2,0,0,None,None)]:
            block(*xy(prev,-.09),*xy(u-w/2,.09),z0,z1)
            prev=u+w/2
            if not id:break
            for t in (-1,1): b('Jamb',u+t*(w/2+.04),0,z0+h/2,.105,.255,h+.06,ochre)
            b('Lintel',u,0,z0+h+.045,w+.18,.25,.12,ochre)
            if id=='garage':
                action(id,'车库卷门',(*xy(u,-.24),1.15),3.3)
            else:action(id,{'front':'红色前门','back':'后院门','west':'车库侧门','east':'廊门','screen':'纱窗门','shed':'工具间门'}[id],(*xy(u,0),z0+1.1),2.35)
            old=__import__('kit').current.name
            group('Act_'+id)
            if id=='screen':
                for sign in (-1,1):
                    b('Screen stile',u+sign*(w-.119)/2,0,h/2,.119,.099,h,'#864527',.008)
                    b('Brass hinge',u-.45,-.058,h/2+sign*.83,.118,.023,.122,'#b27a41',.009)
                for z,d in ((.105,.21),(1.015,.122),(h-.064,.128)):
                    b('Screen cross rail',u,0,z,w,.1,d,'#935230',.009)
                pane('Screen_door',u,h/2,w-.16,h-.18,'#aec0bc')
                for sign in (-1,1):
                    b('Handle plate',u+.456,sign*.054,1.22,.09,.019,.31,'#704831',.008)
                    b('Brass grip',u+.456,sign*.103,1.22,.031,.095,.222,'#fcc44c',.014)
                group(old)
                continue
            b('Door',u,0,z0+h/2,w,.09,h,c)
            if id=='garage':
                for k in range(1,5):b('Roller',u,-.051,z0+h*k/5,w,.02,.024,'#998d80')
                b('Pull',u,-.08,z0+.45,.4,.07,.075,ridge)
            else:
                for sign in (-1,1):
                    for k in (-1,1):
                        for oz in (.6,1.78):
                            b('Raised panel',u+k*w*.222,sign*.055,z0+oz,w*.345,.035,.88,'#912e36' if id=='front' else '#84432d')
                            b('Panel inset',u+k*w*.222,sign*.079,z0+oz,w*.28,.017,.795,'#d54743' if id=='front' else '#bb7347')
                    ball('Brass',(*xy(u+w*.36,sign*.135),z0+1.12),(.069,.069,.069),'#ffd655')
            group(old)
        for u,w,h,cz,*args in windows:
            if __import__('kit').current.name=='Sunroom':
                pane('Screen_porches',u,cz,w,h,'#a1b6b1')
                for sign in (-1,1):
                    b('Screen post',u+w*.5*sign,0,cz,.08,.215,h+.11,'#f5da85')
                    b('Screen rail',u,0,cz+h*.5*sign,w+.08,.222,.087,'#ffe89a')
                b('Porch ledge',u,0,cz-h*.5-.045,w+.1,.298,.085,'#f3d88c',.012)
                continue
            dormer=z0>3 and y==1.35
            if not dormer:pane('Glazing',u,cz,w,h,glass)
            for v in ([.108] if dormer else [-.105,.108]):
                clr=ochre if v<0 else white
                for i in ([-1,1] if dormer else [-1,0,1]):
                    b('Stile',u+i*w/2,v,cz,.089,.116,h+.1,clr)
                    b('Sash',u,v,cz+i*h/2,w+.12,.119,.09,clr)
                b('Sill',u,v,cz-h/2-.064,w+.21,.235,.081,clr)
            if args and args[0]:
                for k in [-1,1]:
                    px=u+k*(w/2+.43)
                    b('Shutter',px,-.125,cz,.625,.112,h+.18,gold)
                    for j in range(11):
                        b('Louver',px,-.189,cz+(j-5)*.121,.5,.028,.054,'#c98c35')['ink']=False
    return wall

group('House_lower')
box('Foundation',(0,4.5,-.235),(12.15,9.13,.30),'#c0aa8d')
blue='#99cdd1';yellow='#f5e77a';mint='#a7dbc6';peach='#f1d3a8'
frame(0,0,0)(12,-.01,3.92,[(k*3.75,1.65,1.55,1.77,True) for k in (-1,1)],[(0,1.45,2.46,'front',door)],[(-.86,yellow),(6,blue)])
frame(0,9,pi)(12,0,3.92,[(k*3.4,1.8,1.35,1.79) for k in (-1,1)],[(0,1.24,2.43,'back',wood)],[(-.86,peach),(.86,blue),(6,mint)])
for s in (-1,1):
    frame(6*s,4.5,s*pi/2)(9,0,3.35,[(((2.4 if s<0 else 1.25)-4.5)*s,1.4,1.3,1.75)],[(-.15*s,1.2,2.43,'west' if s<0 else 'east',wood)],[(.86*s,mint if s<0 else blue),(4.5,yellow if s<0 else peach)])
    for y in [0,9]:box('Corner',(6*s,y,1.77),(.225,.235,3.85),'#f5db8e')
poly('Pediment',[(-1.13,2.53),(1.13,2.53),(0,3.31)],-.35,.34,gold)
for s in [-1,1]:
    box('Porch trim',(s*.55,-.23,2.97),(1.45,.55,.13),wood,0,(0,s*.617,0))
    box('Porch trim',(s*.55,-.24,3.036),(1.49,.57,.065),'#f6b64c',0,(0,s*.617,0))
for y in (0,9):
    s=1 if y else -1
    for i in range(2):
        box('Step',(0,y+s*(.32+.52*i),-.158-i*.07),(2-i*-.13,.61,.30-i*.14),'#dfcdb9',.027)

group('House_upper')
# Interior knee walls sit behind the two descending eaves.
frame(0,1.35,0)(12,3.34,5.32,[(k*3.1,1.3,1.15,4.475) for k in [-1,1]],[],[(-2.07,'#b9d3f7'),(2.07,'#ffeaad'),(6,'#a7d5d3')])
frame(0,8.3,pi)(10.4,3.34,6.18,[(k*3.4,1.6,1.2,4.65) for k in [-1,0,1]],[],[(-2.07,'#e6e5f7'),(2.07,'#b3d4d9'),(5.2,'#9ddaca')])
for s in (-1,1):
    frame(6*s,4.5,s*pi/2)(9,3.35,5.6,[(j*1.4,1.18,1.18,4.87) for j in [-1,1]],[],[(.48*s,'#9ddaca' if s<0 else '#a7d5d3'),(4.5,'#b9d3f7' if s<0 else '#e6e5f7')])
    # Trim rectangular gable wall pieces along the roof slope.
    block(s*5.15,7.6,s*6,8.4,3.35,6)
    g=poly('Gable',[(-2.9,5.6),(2.9,5.6),(0,8.46)],-.09,.18,cream)
    g.location=(s*6,4.5,0);g.rotation_euler.z=s*pi/2
    for j, col in enumerate((('#b9d3f7','#9ddaca') if s<0 else ('#a7d5d3','#e6e5f7'))):
        lo,hi=((1.61,4.98),(4.98,7.39))[j]
        box('Upper plaster',(s*5.906,(lo+hi)/2,5.79),(.01,hi-lo,.38),col)['ink']=False
    box('Knee wall',(s*5.55,8.3,3.993),(.9,.18,1.304),'#9ddaca' if s<0 else '#e6e5f7')
    for j in range(9):
        z=5.68+.29*j
        box('Gable siding',(s*6.099,4.5,z),(.013,(8.42-z)*1.97,.022),'#d9b96c')['ink']=False
# Clip top corners on the two ends only.
bpy.context.view_layer.update()
for o in __import__('kit').current.objects:
    if abs(o.location.x)<5.75 or o.name.startswith('Gable'):continue
    if not any((p:=o.matrix_world@Vector(c)).z>3.92+min(p.y,9-p.y) for c in o.bound_box):continue
    bm=bmesh.new();bm.from_mesh(o.data)
    for c,n in [((0,0,3.94),(0,-1,1)),((0,9,3.94),(0,1,1))]:
        cut=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=o.matrix_world.inverted()@Vector(c),plane_no=o.matrix_world.to_3x3().transposed()@Vector(n),clear_outer=True)
        edges=[e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
        if edges:bmesh.ops.holes_fill(bm,edges=edges)
    if bm.verts:bm.to_mesh(o.data)
    else:o.hide_render=True;o.hide_set(True)
    bm.free()
box('Upper ceiling',(0,4.5,6.005),(11.9,4.8,.12),white)
box('Rear ceiling',(0,7.565,6.005),(10.4,1.47,.12),white)
group('Roof')
def slope(x0,x1,y0,y1,back=False):
    mid=(y0+y1)/2
    z=4.0+mid
    yy=9-mid if back else mid
    ang=(-1 if back else 1)*pi/4
    box('Roof',( (x0+x1)/2,yy,z),(x1-x0,(y1-y0)*sqrt(2),.16),roof,0,(ang,0,0))
    box('Plaster',((x0+x1)/2,yy,z-.115),(x1-x0,(y1-y0)*sqrt(2),.035),white,0,(ang,0,0))['ink']=False
    for _ in range(int((x1-x0)*(y1-y0)*1.25)):
        dx=rng.uniform(.18,.56)
        if x1-x0<dx:continue
        x=rng.uniform(x0+dx/2,x1-dx/2)
        y=rng.uniform(y0+.05,y1-.05)
        col=rng.choice((shale,eave,ridge))
        box('Shingle',(x,9-y if back else y,4.122+y),(dx,.027,.018),col,0,(ang,0,0))['ink']=False
        if rng.random()<.48:
            box('Shingle',(x+dx/2,9-y-.065 if back else y+.065,4.187+y),(.021,.2,.017),col,0,(ang,0,0))['ink']=False
def scribe_dormer(piece):
    # Cut the projecting roof back to its valley along the main pitch.
    rotation=piece.rotation_euler.to_matrix()
    for vertex in piece.data.vertices:
        height=piece.location.z+(rotation@vertex.co).z
        vertex.co.y=min(vertex.co.y,height-3.98-piece.location.y)
    piece.data.update()

for a,b in [(-6.36,-4.02),(-2.18,2.18),(4.02,6.36)]:slope(a,b,-.28,4.52)
for x in (-3.1,3.1):
    slope(x-.92,x+.92,-.28,.264)
    slope(x-.92,x+.92,1.34,4.52)
    # Dormer surrounds and side cheeks project out of the main slope.
    for s in [-1,1]:
        box('Dormer cheek',(x+s*.872,.859,4.90),(.096,.99,.99),cream)
        box('Dormer cheek',(x+s*.872,1.36,5.325),(.096,.105,.18),cream)
        scribe_dormer(box('Dormer roof',(x+s*.483,1.178,5.885),(1.44,1.92,.12),roof,0,(0,s*.69,0)))
        box('Dormer fascia',(x+s*.483,.21,5.88),(1.47,.085,.115),ridge,0,(0,s*.69,0))
    poly('Dormer gable',[(x-.92,5.36),(x+.92,5.36),(x,6.21)],.315,1.02,cream)
    for s in [-1,1]:
        box('Cheek',(x+s*.795,.325,4.87),(.26,.15,1.12),cream)
        for j in range(5):
            z=4.53+.208*j
            box('Cheek siding',(x+s*.926,.36+.5*(z-4.35),z),(.012,z-4.35,.021),'#cda858')['ink']=False
        box('Dormer corner',(x+s*.89,.316,4.948),(.074,.205,1.082),'#f7df92')
    for z in (5.536,5.729,5.922):
        box('Gable siding',(x,.307,z),((6.21-z)*2.08,.027,.022),'#d7b266')['ink']=False
    for i in [-1,0,1]:
        box('Dormer window',(x+i*.64,.21,4.855),(.078,.145,1.165),ochre)
        box('Dormer sash',(x,.22,4.855+.546*i),(1.36,.152,.078),ochre)
    # Line the recess through the roof. The outer sill sits above the bedroom sill.
    group('Glazing')
    mesh('Dormer pane',[(x+u,.305,v) for u,v in [(-.65,4.315),(.65,4.315),(.65,5.416),(-.65,5.416)]],[(0,1,2,3)],glass)
    group('Roof')
    inset=[(x+u,1.369,v) for u,v in [(-.65,3.9),(.65,3.9),(.65,5.05),(-.65,5.05)]]
    outer=[(x+u,.317,v) for u,v in [(-.65,4.34),(.65,4.34),(.65,5.39),(-.65,5.39)]]
    mesh('Painted window recess',inset+outer,[(i,(i+1)%4,4+(i+1)%4,i+4) for i in range(4)],white)
    box('Dormer sill',(x,.225,4.28),(1.82,.275,.153),cream)
    box('Dormer sill trim',(x,.141,4.345),(1.532,.189,.069),gold,.009)
for a,b in [(-6.36,-5.2),(5.2,6.36)]:slope(a,b,-.28,4.52,True)
slope(-5.2,5.2,-.28,.7,True)
slope(-5.2,5.2,2.58,4.52,True)
box('Shed dormer',(0,7.34,6.48),(10.62,2.48,.15),roof,0,(-.202,0,0))
for s in [-1,1]:
    cheek=poly('Cheek',[(6.39,6.49),(8.34,4.54),(8.34,6.27),(6.39,6.67)],-.06,.12,cream)
    cheek.location=(s*5.154,0,0)
    cheek.rotation_euler.z=pi/2
    lining=poly('Dormer plaster',[(6.86,5.98),(8.27,4.57),(8.27,5.98)],-.061,.122,'#9ddaca' if s<0 else '#e6e5f7')
    lining.location=(s*5.151,0,0)
    lining.rotation_euler.z=pi/2
    box('Verge',(s*6.34,2.12,6.12),(.13,6.87,.195),ridge,0,(pi/4,0,0))
    box('Verge',(s*6.34,6.88,6.12),(.13,6.87,.195),ridge,0,(-pi/4,0,0))
    box('Gutter',(0,4.5+s*4.81,3.69),(12.82,.16,.18),ridge)
box('Ridge',(0,4.5,8.52),(12.84,.24,.16),ridge)
for i in range(8):
    box('Brick chimney',(2.57,5.12,7.56+i*.2),(1,.87,.198),'#af4140')
    for j in (0,1):
        box('Mortar',(2.19+j*.48+(i%2)*.22,4.675,7.56+i*.2),(.017,.022,.19),'#743438')['ink']=False
box('Flashing',(2.57,5.12,9.19),(1.14,1,.16),'#943439')
box('Chimney pot',(2.57,5.12,9.275),(.84,.72,.015),'#4d3236')


def wing(mid,w,front,back,z,grade):
    span=(back-front)*.5
    # Eaves stop at the shared wall, keeping the upper windows unobstructed.
    center=mid+(.125 if mid>0 else -.125)
    for sign in (-1,1):
        box('Wing roof',(center,(back+front)/2+sign*span*.5,z+grade*span*.5),(w+.25,(span+.52)*sqrt(1+grade**2),.165),roof,0,(-sign*math.atan(grade),0,0))
        box('Wing eave',(center,(back+front)/2+sign*(span+.22),z-grade*.22),(w+.25,.154,.17),ridge)
        g=poly('Wing gable',[(-span,z-.045),(span,z-.045),(0,z+span*grade)],-.07,.14,cream)
        inset=0 if mid*sign>0 else .105
        g.location=(mid+sign*(w*.5-inset),front+span,0);g.rotation_euler.z=sign*pi/2
    box('Ceiling',(mid,(back+front)/2,z-.028),(w-.09,2*span,.087),white)
    box('Base',(mid,(back+front)/2,-.15),(w,2*span,.3),'#ccc1ab')
group('Garage')
wing(-8.45,4.9,3.6,10,3.1,.48)
frame(-8.45,3.6,0)(4.9,0,3.1,[],[(0,4.04,2.54,'garage','#ede0ca')],[(2.45,'#bea98e')])
frame(-10.9,6.8,-pi/2)(6.4,0,3.1,[],[(1.83,1.1,2.42,'shed',wood)],[(3.2,'#bea98e')])
for x,y,w,d in [(-8.45,10,4.9,.16),(-6,9.5,.18,1)]:
    box('Garage siding',(x,y,1.55),(w,d,3.1),cream)
    block(x-w/2,y-d/2,x+w/2,y+d/2,0,3.1)
for x in (-10.3,-7.6):
    for i in range(2):
        for j in range(2):
            box('Moving box',(x+i*.74,9.35,j*.61+.306),(.71,.85,.604),'#c38a52',.012)
            box('Packing tape',(x+i*.74,9.33,j*.61+.306),(.11,.84,.616),'#f1d590')
    block(x-.36,8.88,x+1.1,9.8,0,1.23)
for i in range(4):
    cyl('Spare tyre',(-10.12,7.54,.132+i*.259),.427,.253,'#323340')
    cyl('Hub',(-10.12,7.54,.132+i*.259),.232,.262,'#939a9e')
block(-10.56,7.1,-9.69,7.97,0,1.06)
group('Sunroom')
wing(7.74,3.48,1.1,7.6,2.94,.405)
frame(7.74,1.1,0)(3.48,0,2.94,[(-1.12,1.009,2.047,1.72),(1.12,1.009,2.047,1.72)],[(0,1.05,2.43,'screen',wood)],[(1.74,white)])
frame(9.48,4.35,pi/2)(6.5,0,2.94,[(i*1.565,1.457,2.047,1.72) for i in [-1.5,-.5,.5,1.5]],[],[(3.25,white)])
frame(7.74,7.6,pi)(3.48,0,2.94,[(i*.799,1.477,2.047,1.72) for i in (-1,1)],[],[(1.74,white)])
for j in range(5):
    z=3.045+j*.219
    box('Porch gable siding',(9.557,4.35,z),(.015,(4.25-z)*4.89,.021),'#c8a451')['ink']=False
for s in [-1,1]:
    box('Porch verge',(9.693,4.35+s*1.747,3.549),(.103,3.83,.156),ridge,0,(-s*math.atan(.405),0,0))
    box('Corner upright',(9.485,4.35+s*3.25,1.396),(.24,.234,2.91),cream)
box('Screen doorstep',(7.74,.793,-.171),(1.57,.639,.209),'#b3a88e',.032)
box('Screen threshold',(7.74,.989,-.044),(1.22,.378,.088),'#eadfba',.016)
for x in (6.8,8.5):
    for i in (-1,1):
        for j in (-1,1):
            box('Bench leg',(x+i*.31,6.39+j*.33,.25),(.076,.078,.5),wood)
    box('Cushion',(x,6.39,.48),(.97,.94,.2),'#68b3a8',.08)
    box('Cushion',(x,6.79,.9),(.99,.22,1),'#68b3a8',.08,(-.16,0,0))
    block(x-.47,5.93,x+.47,6.9,0,1.42)
group('Garden')
box('Concrete drive',(-8.45,-2.18,-.185),(4.4,11.64,.211),'#d2d0c4',0,(.0135,0,0))
for j in range(5):
    y=-7.94+j*2.31
    box('Concrete joint',(-8.45,y,-.073+.0135*y),(4.4,.02,.01),'#97887d')
box('Path',(0,-4.4,-.234),(1.84,7.22,.09),'#dfd8be',0,(.016,0,0))
for j in range(10):
    for side in [-1,1]:
        x=side*rng.uniform(.18,.62)
        y=-1.32-j*.672+rng.uniform(-.135,.135)
        o=cyl('Flagstone',(x,y,-.115+.016*y),rng.uniform(.113,.269),.027,rng.choice(['#aaa093','#beb6a4','#978f82']),11,(.016,0,rng.random()*pi))
        o.scale.y=.74
for sign in [-1,1]:
    for i in range(16):
        x=sign*(1.32+i*.312)
        z=rng.uniform(.23,.48)
        ball('Hedge',(x,-.59,z-.29),(.501,.612,z+.16),rng.choice(['#227543','#318043','#22623d']))
        ball('Hedge',(x,-.76,z+.05),(.386,.446,z*.82),'#398842')
        for j in range(4):
            ball('Leaf',(x+rng.uniform(-.22,.22),-1.05,z+.19+rng.uniform(-.08,.06)),(.079,.058,.044),'#60a14b')
    block(1.05*sign,-1.08,5.98*sign,-.14,-.28,.57)
# Street-side red mailbox, door and flag.
box('Mailbox post',(-1.88,-7.36,.32),(.14,.14,1.24),'#604332')
box('Mailbox',(-1.88,-7.36,1.013),(.455,.724,.444),'#b92f38',.13)
box('Mailbox lid',(-1.88,-7.726,1.015),(.423,.04,.41),'#d54c49',.07)
box('Pull',(-1.88,-7.77,1.128),(.14,.042,.031),'#512f37')
group('Act_mail')
box('Flag',(-1.64,-7.43,1.226),(.022,.045,.42),'#6d3933')
box('Flag',(-1.638,-7.35,1.402),(.026,.18,.132),'#ec4d39')
block(-2.109,-7.74,-1.654,-6.98,-.28,1.24)
action('mail','信箱旗',(-1.88,-7.36,1.02),2)

group('Station_wagon')
cx=-8.45
cy=-1.86
def car(label,x,y,z,dims,color,r=0,rot=(0,0,0)):
    return box(label,(cx+x,cy+y,z),dims,color,r,rot)
red='#bc2935';rim='#f4e8d6';tire='#262338'
car('Body',0,0,.578,(2.36,5.46,.913),red,.16)
car('Roof',0,-.52,1.863,(2.25,3.75,.173),red,.076)
car('Cabin',0,-.53,1.405,(2.133,3.58,.87),'#779eb0',.055)
car('Windshield',0,1.513,1.395,(2.153,.104,1.078),'#99c5d6',.04,(.56,0,0))
for s in [-1,1]:
    car('Pillar',s*1.074,1.515,1.395,(.109,.132,1.081),red,.024,(.56,0,0))
    for dy in (-2.24,-1.11,.14,1.22):car('Pillar',s*1.085,dy,1.41,(.106,.112,.966),red,.02)
    for dy in (-1.86,1.758):
        q=(cx+s*1.124,cy+dy,.273)
        for r,d,c in [(.448,.258,tire),(.253,.276,'#a7a3a5'),(.153,.302,rim)]:
            cyl('Wheel',q,r,d,c,32,(0,pi/2,0))
    car('Tail light',s*.897,-2.736,.744,(.385,.058,.23),'#ff6860',.028)
    car('Headlamp',s*.805,2.727,.797,(.529,.058,.245),'#ffeac0',.024)
    car('Side mirror',s*1.213,1.217,1.26,(.278,.148,.189),red,.058)
    car('Bumper',0,s*2.733,.41,(2.409,.131,.175),'#c4c5c2',.035)
    car('Pinstripe',s*1.185,0,.85,(.026,5.231,.035),rim)
    for j in (-.996,.367):car('Handle',s*1.194,j,.92,(.043,.215,.046),rim,.014)
car('Plate',0,-2.753,.659,(.586,.038,.218),'#fff2b7')
car('Rear glass trim',0,-2.312,1.32,(2.19,.091,.093),red)
for j in (-1.92,.6):car('Roof rack',0,j,1.992,(2.259,.074,.089),tire,.022)
block(cx-1.21,cy-2.77,cx+1.21,cy+2.77,-.22,1.95)
action('car','旅行车喇叭',(cx+1,cy+.74,1.19),3.35)
