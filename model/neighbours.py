"""Exterior scenery beyond the walkable garden. Each lot has a local street-facing -Y axis."""
from kit import *

GROUND = -.28
PANE, PATH = '#b8e2f1', '#cfcdc2'


def lot(name, x, y, wall, seam, trim, roof, reverse=False):
    global origin, turn, paint, joint, frame, slate
    group('Y_Lot_'+name)
    origin, turn = Vector((x, y, GROUND)), pi if reverse else 0
    paint, joint, frame, slate = wall, seam, trim, roof


def place(x, y, z):
    return origin + Vector((x*cos(turn)-y*sin(turn), x*sin(turn)+y*cos(turn), z))


def b(label, x, y, z, w, d, h, color, a=0, pitch=0):
    box(label, place(x,y,z), (w,d,h), color, rot=(pitch,0,turn+a))


def panel(label, points, color):
    mesh(label,[place(*p) for p in points],[tuple(range(len(points)))],color)


def shell(x,y,w,d,h,rise,front=False,base=0,porch=0):
    """Barn gable along X, or a cross gable along Y. The porch recess is under the eave."""
    b('Clapboards', x,y+(d+porch)/2,base+h/2,w,d-porch,h,paint)
    for n in range(1,int(h/.32)):
        z=base+n*.32
        panel('Facing',[(u,y+porch-.012,v) for u,v in
                        [(x-w/2,z),(x+w/2,z),(x+w/2,z+.022),(x-w/2,z+.022)]],joint)
        for s in (-1,1):
            u=x+s*(w/2+.012)
            panel('Siding',[(u,y+a,v) for a,v in
                          [(porch,z),(d,z),(d,z+.02),(porch,z+.02)]],joint)
    for s in (-1,1):
        b('Corner board',x+s*(w/2-.04),y+porch,base+h/2,.14,.15,h,frame)
    a=pi/2 if front else 0
    length, half = (d,w/2) if front else (w,d/2)
    slope=atan2(rise,half)
    z=base+h
    def at(u,v,t):
        return (x+u*cos(a)-v*sin(a),y+d/2+u*sin(a)+v*cos(a),z+t)
    for s in (-1,1):
        panel('Gable',[at(s*length/2,v,t) for v,t in
                       [(-half,0),(half,0),(0,rise)]],paint)
        for n in range(1,int(rise/.32)):
            t=n*.32
            r=half*(1-t/rise)
            panel('Gable siding',[at(s*(length/2+.012),v,q) for v,q in
                  [(-r,t),(r,t),(r,t+.021),(-r,t+.021)]],joint)
        edge=half+.22
        b('Slate',*at(0,s*edge*.5,rise-edge*.5*rise/half+.035),
          length+.45,edge/cos(slope)+.075,.15,slate,a,-s*slope)
        b('Fascia',*at(0,s*edge,-.22*rise/half),
          length+.48,.115,.165,'#173840',a)
        if length>4:
            for i in range(4):
                u=length*((i*.271)%1-.39)
                v=s*(.28+.17*(i%3))*half
                b('Shingle',*at(u,v,rise-abs(v)*rise/half+.036+.083/cos(slope)),
                  .47,.03,.01,'#132f3b',a,-s*slope)


def window(x,y,z,w,h,n=2,m=2,a=0,shutters=False):
    def trim(label,u,v,t,l,d,k,c):
        b(label,x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+t,l,d,k,c,a)
    trim('Casing',0,-.05,0,w+.16,.1,h+.15,frame)
    trim('Sky',0,-.115,0,w,.035,h,PANE)
    trim('Top light',0,-.138,h*.295,w,.019,h*.41,'#a1d4e7')
    for i in range(1,n):
        trim('Mullion',w*(i/n-.5),-.16,0,.068,.065,h,frame)
    for j in range(1,m):
        trim('Sash',0,-.165,h*(j/m-.5),w,.07,.074,frame)
    trim('Sill',0,-.105,-h/2-.099,w+.34,.24,.094,frame)
    if shutters:
        for s in (-1,1):
            u=s*(w/2+.36)
            trim('Shutter',u,-.064,0,.48,.12,h+.07,frame)
            for j in range(8):
                trim('Louver',u,-.135,h*(j-3.5)/9,.36,.055,.043,joint)


def dormer(x,y,z,arched=False):
    shell(x,y,1.55,2.9,1.51,.93,True,z)
    window(x,y,z+.75,1,1.14)
    if arched:
        for r,depth,col in [(.582,.055,frame),(.494,.127,PANE)]:
            panel('Arched fanlight',[(x+r*cos(pi*i/16),y-depth,z+1.31+r*sin(pi*i/16))
                                      for i in range(17)],col)
        b('Fanlight divider',x,y-.15,z+1.56,.064,.06,.49,frame)


def light(x,y):
    b('Bracket',x,y-.16,1.88,.08,.36,.11,'#75491d')
    for z,w,h,c in [(2,.22,.32,'#fff4c1'),(1.83,.28,.09,'#795420'),(2.2,.32,.11,'#906023')]:
        b('Lantern',x,y-.31,z,w,w,h,c)
    for s in (-1,1):
        b('Lantern rail',x+.107*s,y-.415,2,.025,.025,.34,'#684026')
    cyl('Finial',place(x,y-.31,2.285),.071,.12,'#efbb41',8)


def entrance(x,y,tint,cove=False):
    b('Door frame',x,y-.085,1.54,1.61,.15,2.7,frame)
    b('Front door',x,y-.18,1.52,1.29,.08,2.51,tint)
    for s in (-1,1):
        for h in (.94,2.12):
            b('Door inset',x+.31*s,y-.234,h,.48,.04,.95,frame)
            b('Door panel',x+.31*s,y-.258,h,.38,.04,.84,tint)
    ball('Brass knob',place(x+.54,y-.34,1.53),(.075,)*3,'#ffc84b')
    if cove:
        panel('Segmental pediment',[(x+.94*cos(pi*i/16),y-.18,2.92+.32*sin(pi*i/16))
                                     for i in range(17)],frame)
        b('Lintel',x,y-.18,2.91,1.95,.31,.12,frame)
        for s in (-1,1):
            light(x+s*1.27,y)
    for i in range(2):
        b('Step',x,y-.55-i*.46,.095-.04*i,1.98,.92,.39-.16*i,PATH)


def garage(x,y,w,curb,door,lights=False):
    b('Garage casing',x,y-.054,1.34,w+.29,.12,2.73,frame)
    b('Garage door',x,y-.13,1.28,w,.08,2.56,door)
    for i in range(1,4):
        b('Garage slat',x,y-.18,.64*i,w,.03,.031,joint)
    for j in (-1,0,1):
        cx=x+j*w*.328
        b('Garage glass',cx,y-.192,2.15,w*.256,.049,.31,PANE)
        for s in (-1,1):
            b('Garage mullion',cx+w*s*.044,y-.224,2.15,.032,.032,.34,frame)
    if lights:
        for s in (-1,1):
            light(x+s*(w/2+.41),y)
    b('Concrete drive',x,(curb+y)/2,-.034,w+.09,y-curb,.113,PATH)


def shrub_shape():
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
    bm.verts.index_update()
    shape=([tuple(vert.co) for vert in bm.verts],
           [[vert.index for vert in f.verts] for f in bm.faces])
    bm.free()
    return shape


evergreen=shrub_shape()


def shrubs(x,y,n,side=False):
    for i in range(n):
        u,v=(x,y+.68*i) if side else (x+.68*i,y)
        for dx,dz,r,c in [(0,.37,.57,'#25673a'),(.12,.59,.42,'#338043')]:
            obj=mesh('Evergreen',*evergreen,c)
            obj.location=place(u+dx,v,dz+.095*sin(i*1.2))
            obj.scale=(r,r,.87*r)
            obj.data.polygons.foreach_set('use_smooth',[True]*len(evergreen[1]))


def mail(x):
    b('Cedar post',x,-7.58,.5,.105,.14,1.03,frame)
    b('Mailbox',x,-7.58,1.12,.36,.61,.26,'#415069')
    cyl('Mailbox arch',place(x,-7.58,1.25),.18,.61,'#415069',14,(pi/2,0,turn))
    b('Mail flag',x+.189,-7.56,1.21,.045,.21,.063,'#b73537')


# Joe's recessed porch, ramp, bench, paired fanlights and glazed double garage.
lot('Joe',-22.85,0,'#e2ddc9','#b1a089','#b68e65','#21474b')
shell(-3.95,-.8,8.35,9.2,3.59,4.12,porch=1.75)
for x in (-6.32,-1.48):
    dormer(x,.43,4.74,True)
window(-6.2,.95,1.91,1.56,1.56,shutters=True)
entrance(-2.55,.95,'#945b38')
for x in (-7.95,-.34):
    b('Porch post',x,-.71,1.81,.134,.134,3.44,frame)
    for h in (.52,3.08):
        b('Porch capital',x,-.71,h,.195,.195,.31,frame)
b('Porch slab',-3.95,.04,.105,8.35,1.82,.41,PATH)
b('Ramp',-2.55,-1.72,.12,1.82,1.87,.078,PATH,pitch=.16)
b('Ramp apron',-.79,-3.07,-.02,5.25,1.04,.099,PATH)
for i in range(4):
    b('Bench back',-6.17,.42,.89+i*.15,2.51,.08,.125,'#75462d')
b('Bench seat',-6.17,.13,.77,2.58,.63,.13,'#80472a')
for s in (-1,1):
    b('Bench leg',-6.17+1.04*s,.14,.53,.13,.44,.52,'#503a2c')
shell(3.34,-1.19,6.25,5.79,3.45,2.64)
garage(3.34,-1.19,4.68,-8,'#cca177',True)
window(6.465,1.75,2.05,4.17,1,4,2,pi/2)
shrubs(7.01,-1,8,True)
for u in (2.47,6.31):
    window(-8.125,u,1.9,1.36,1.49,a=-pi/2,shutters=True)
window(-8.125,3.7,5.11,1.41,1.51,a=-pi/2,shutters=True)
shrubs(-.31,-1.36,2)
mail(.31)


# Quagmire's brass-trimmed yellow door and three-sided projecting bay.
lot('Quagmire',22.65,0,'#bdddea','#90b3c3','#ae925e','#284f56')
shell(-4.51,1.21,4.36,6.24,3.31,2.31)
garage(-4.51,1.21,3.51,-8,'#c4ac80')
shell(1.94,1.98,8.54,7.94,3.72,3.61)
shell(-.76,.79,3.45,3.37,3.56,1.32,True)
entrance(-.76,.79,'#f6be21',True)
window(6.21,6.07,1.92,1.64,1.54,a=pi/2)
b('Bay apron',3.64,1.51,1.6,2.92,1.03,3.2,paint)
window(3.64,1,1.85,2.86,2.56,3,3)
for s in (-1,1):
    window(3.64+s*1.77,1.52,1.85,1.07,2.56,1,3,s*1.025)
    b('Bay plinth',3.64+s*1.72,1.57,.37,1.18,.23,.55,paint,s*1.025)
    b('Bay return',3.64+s*1.89,1.39,3.29,1.48,.14,.16,'#173840',s*.986)
    panel('Bay hip',[(3.64+s*u,v,z) for u,v,z in [(1.49,.77,3.34),(2.32,2,3.34),
                                                    (1.13,2,3.86)]],slate)
panel('Bay roof',[(2.15,.77,3.34),(5.13,.77,3.34),(4.77,2,3.86),(2.51,2,3.86)],slate)
b('Bay fascia',3.64,.8,3.29,3.06,.13,.16,'#173840')
b('Garden walk',-1.55,-2.35,-.02,3.69,1.15,.1,PATH)
b('Garden walk',-.76,-.99,-.015,1.42,1.7,.1,PATH)
shrubs(-2.52,-.1,3,True)
shrubs(.5,-.24,3)
shrubs(6.5,2.23,10,True)
mail(-2.41)


def cottage(name,x,y,tint,seam,trim,door,across=False,twin=False):
    lot(name,x,y,tint,seam,trim,'#314f5f',across)
    shell(0,0,9.44,7.45,3.67,3.59)
    for s in (-1,1):
        window(2.81*s,0,1.91,1.51,1.56,shutters=True)
        window(4.72*s,3.72,4.9,1.17,1.28,a=s*pi/2)
        window(4.72*s,3.72,1.91,1.79,1.52,a=s*pi/2)
        window(2.4*s,7.45,1.91,1.46,1.57,a=pi)
        shrubs(2.72*s-1.05,-.54,4)
        if twin:
            dormer(2.2*s,1,4.47)
    if not twin:
        shell(0,-.17,3.06,3.21,3.57,1.46,True)
    entrance(0,0 if twin else -.17,door)
    b('Brick chimney',3.49,4.33,6.78,.79,.75,1.93,'#b25e51')
    b('Chimney cap',3.49,4.33,7.72,.95,.91,.16,'#8b463e')
    run=abs(y)-20.1 if across else 3.65
    b('Path',0,-run/2,-.027,1.52,run,.1,PATH)


cottage('AcrossPink',-16.12,-24.85,'#edc1c9','#ce929b','#997667','#a63f4c',True,True)
b('Path behind hedge',2.43,-3.86,-.036,5,.98,.1,PATH)
cottage('AcrossSlate',1.7,-24.8,'#b9c8d8','#8fa2b1','#f4dfb7','#6d5368',True)
cottage('RearPeach',-6,20.43,'#ffc882','#e09d66','#c74d38','#824231',False,True)
cottage('RearMint',18.4,22,'#bbd7c7','#95bba4','#eddfb2','#965539')
