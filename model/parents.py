"""Peter and Lois. The local origin is between the shoes, looking along -Y.

The author-supplied turnarounds give the proportions and the front, quarter
and profile views. All sections, seams and cut lines below are geometry.
"""
from math import sin, cos, pi, sqrt, exp
from mathutils import Vector
from kit import group, mesh

pivots = {
    'peter': {'head': [0,0,1.376]},
    'lois': {'head': [0,0,1.222]},
}
black = '#241d26'
white = '#fffdfb'
skin = '#ffceb0'
shade = '#ac644e'
hair = '#783a25'
green = '#196436'
mint = '#38c4ad'
porcelain = '#ffddb6'


def smooth(name, verts, faces, col):
    obj = mesh(name, verts, faces, col)
    obj.data.polygons.foreach_set('use_smooth', [True]*len(faces))
    return obj


def spline(rows, steps):
    """Interpolate guide sections with a Catmull-Rom curve."""
    path=[rows[0],*rows,rows[-1]]
    out=[]
    for i in range(1,len(path)-2):
        a,b,c,d=path[i-1:i+3]
        for j in range(steps):
            t=j/steps
            out.append(tuple(B+.5*t*((C-A)+t*((2*A-5*B+4*C-D)+t*(3*(B-C)-A+D)))
                             for A,B,C,D in zip(a,b,c,d)))
    return out+[rows[-1]]


def shell(name,verts,n,col):
    end=len(verts)-n
    quads=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
           for i in range(end//n) for j in range(n)]
    return smooth(name,verts,quads+[tuple(reversed(range(n))),tuple(range(end,end+n))],col)


def ball(name, pos, radii, col):
    # Large enough to resolve the eye line in the character selector.
    x,y,z=pos
    w,d,h=radii
    n=40 if max(radii)>.04 else 20
    ring=[]
    for k in range(n//2+1):
        b=min(pi/2-.008,max(.008-pi/2,k*2*pi/n-pi/2))
        for j in range(n):
            a=j*2*pi/n
            ring.append((x+w*cos(b)*sin(a),y-d*cos(b)*cos(a),z+h*sin(b)))
    return shell(name,ring,n,col)


def sections(rows,steps):
    return spline([tuple(r)+(0,)*(5-len(r)) for r in rows],steps)


def surface(rows,steps=3,warp=None):
    """Evaluate the front surface to lay ink strokes directly on the form."""
    path=sections(rows,steps)
    def at(x,z,offset=.002):
        for lo,hi in zip(path,path[1:]):
            if lo[0]<=z<=hi[0]:
                t=(z-lo[0])/(hi[0]-lo[0])
                w,d,y,cx=[a+t*(b-a) for a,b in zip(lo[1:],hi[1:])]
                y-=d*sqrt(max(0,1-((x-cx)/w)**2))
                if warp: x,y,z=warp(x,y,z,0)
                return x,y-offset,z
        raise ValueError((x,z,'outside section range'))
    return at


def shape(name, rows, col, n=32, steps=3, warp=None):
    # z, half width, half depth, optional Y and X displacements
    guide=sections(rows,steps)
    verts=[]
    for z,w,d,y0,x0 in guide:
        for i in range(n):
            a=2*pi*i/n
            x=x0+w*sin(a)
            y=y0-d*cos(a)
            verts.append(warp(x,y,z,a) if warp else (x,y,z))
    return shell(name,verts,n,col)


def pen(name,points,size=.003,col=black,steps=4,n=8):
    # Parallel transport avoids twisting as the line turns a corner.
    path=[Vector(p) for p in spline(points,steps)]
    verts=[]
    u=None
    for i,p in enumerate(path):
        t=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        u=t.orthogonal().normalized() if u is None else (u-t*u.dot(t)).normalized()
        v=t.cross(u)
        for j in range(n):
            a=2*pi*j/n
            verts.append(tuple(p+size*(u*cos(a)+v*sin(a))))
    return shell(name,verts,n,col)


def orbit(name,fn,col=black,width=.003,n=48):
    return pen(name,[fn(i*pi*2/n) for i in range(n+1)],width,col,1)


def patch(name, outline, col, stroke=.0025, line=black):
    # Slightly raised appliqué with a continuous stitched border.
    pts=[Vector(p) for p in outline]
    mid=sum(pts,Vector())/len(pts)
    mid.y-=.004
    smooth(name,[tuple(mid)]+outline,[(0,i+1,(i+1)%len(pts)+1) for i in range(len(pts))],col)
    if stroke: pen(name+' edge',outline+[outline[0]],stroke,line,1)


def eye(s,x,y,z,r,spectacles):
    x*=s
    # The dark margin follows the eye rather than a flat decal.
    depth=r*.74
    ball('Sclera',(x,y,z),(r,depth,r),white)
    ball('Pupil',(x-.004*s,y-depth,z+.002),(.009,.0048,.0095),black)
    orbit('Wire rim' if spectacles else 'Lash line',
          lambda a:(x+r*cos(a),y-.012,z+r*sin(a)),black,.0054 if spectacles else .0037)
    # Curve a lid around the eyeball, stopping short of the pupil.
    if spectacles:
        cols,rows=32,9
        vv=[]
        for k in range(rows):
            b=.50+(pi/2-.50-.004)*k/(rows-1)
            for j in range(cols+1):
                a=pi*(j/cols-.5)
                vv.append((x+r*1.02*sin(a)*cos(b),y-.003-depth*cos(a)*cos(b),z+r*1.02*sin(b)))
        quads=[(i,i+1,i+cols+2,i+cols+1) for i in range(len(vv)-cols-1) if i%(cols+1)<cols]
        smooth('Eyelid',vv,quads,skin)
        pen('Lid line',vv[:cols+1],.0027,black,1)
    else:
        for j in range(3):
            a=.06+j*.33
            p=(x+s*r*cos(a),y-.013,z+r*sin(a))
            pen('Eyelash',[p,(p[0]+s*.009,y-.014,p[2]+.006),
                           (p[0]+s*(.017-.004*j),y-.016,p[2]+.018+.003*j)],.0032)


def hand(s,x,y,z,r,tone=skin):
    # Thumb and three curved fingers.
    ball('Palm',(s*x,y,z),(r*.77,r*1.04,r*.93),tone)
    for i in range(3):
        d=(i-1)*r*.68
        h=(1-.17*abs(i-1))*r
        shape('Finger',[
            (z-1.52*h,.09*r,.09*r,y+d-.23*r,s*(x-.253*r)),
            (z-1.43*h,.29*r,.262*r,y+d-.19*r,s*(x-.192*r)),
            (z-1.15*h,.381*r,.351*r,y+d-.102*r,s*(x+.035*r)),
            (z-.73*h,.421*r,.361*r,y+d,s*(x+.265*r)),
            (z-.32*h,.369*r,.32*r,y+d,s*(x+.206*r)),
            (z-.09*h,.128*r,.157*r,y+d,s*x)],tone,16)
    pen('Thumb',[(s*(x-.18*r),y-.58*r,z+.41*r),
                 (s*(x-.22*r),y-.87*r,z+.038*r),
                 (s*(x-.34*r),y-1.044*r,z-.373*r)],r*.296,tone,4,16)
    ball('Thumb tip',(s*(x-.34*r),y-1.044*r,z-.373*r),(r*.31,r*.31,r*.332),tone)


def peter_head():
    group('Rig_peter_head')
    # A continuous jaw and round cranium. Confine the lower lip and cleft to
    # the front of the face so the cheeks keep a clean profile in side view.
    rows=[
        (1.191,.029,.048,-.302),(1.252,.149,.179,-.167),(1.348,.276,.282,-.031),
        (1.41,.296,.303,.001),(1.447,.296,.299,.005),
        (1.468,.296,.296,.007),(1.49,.296,.295,.007),(1.518,.296,.294,.007),
        (1.537,.295,.294,.006),(1.562,.294,.294,.005),(1.583,.292,.293,.004),
        (1.605,.29,.292,.004),(1.629,.287,.288,.004),(1.653,.284,.28,.005),
        (1.697,.278,.257,.009),(1.75,.256,.231,.016),
        (1.796,.223,.208,.024),(1.844,.175,.17,.03),
        (1.878,.112,.108,.032),(1.895,.02,.019,.032)]
    def jaw(x,y,z,a):
        if y<-.17:
            t=((abs(x)-.049)/.061)**2+((z-1.508)/.051)**2
            y-=.052*exp(-1.12*t*t)-.005*exp(-((x/.011)**2+((z-1.474)/.031)**2))
            y-=.026*exp(-((x/.115)**2+((z-1.607)/.025)**2))
            y+=.012*exp(-((x/.091)**2+((z-1.649)/.015)**2))
        return x,y,z
    shape('Face',rows,skin,112,3,jaw)
    front=surface(rows,3,jaw)
    def trace(name,points,r=.0037,col=black):
        pen(name,[front(x,z) for x,z in spline(points,6)],r,col,1)
    for s in (-1,1):
        trace('Chin contour',[(0,1.484),(s*.012,1.47),(s*.04,1.458),(s*.07,1.46),
                            (s*.097,1.478),(s*.106,1.505),(s*.101,1.528)],.004,'#592e2a')
    trace('Smile',[(-.116,1.659),(-.087,1.646),(-.034,1.638),
                  (.026,1.637),(.081,1.642),(.112,1.654)],.0046)
    for s in (-1,1):
        dz=.005 if s<0 else 0
        trace('Smile corner',[(s*.106,1.664+dz),(s*.114,1.654+dz),(s*.126,1.648+dz)])
        ball('Ear',(s*.25,.012,1.764),(.034,.044,.047),skin)
        pen('Ear fold',[(s*.277,-.013,1.771),(s*.28,.002,1.784),
                         (s*.283,.017,1.773),(s*.282,.004,1.755)],.0034,shade)
        eye(s,.066,-.222,1.761,.056,True)
        pen('Temple',[(s*.121,-.235,1.775),(s*.17,-.193,1.779),
                      (s*.227,-.106,1.787),(s*.253,.013,1.805)],.0043)
    pen('Bridge',[(-.012,-.236,1.771),(0,-.251,1.781),(.012,-.236,1.771)],.0051)
    nose=[(1.656,.009,.011,-.297),(1.663,.034,.037,-.292),
        (1.68,.056,.061,-.286),(1.706,.061,.066,-.282),
        (1.727,.051,.054,-.273),(1.742,.029,.039,-.263),(1.748,.007,.011,-.259)]
    shape('Nose',nose,skin,44)
    pen('Lower nose',[(.057*sin(a),-.308,1.704-.046*cos(a))
         for a in [(j/16-1)*1.08 for j in range(33)]],.0034,'#6e3c2b',1)

    # The cap follows the brow, dips into both sideburns and ends in a
    # swept point above the right lens. Each strand is part of the cap.
    def hairline(a):
        q=abs(a)
        lift=.068*max(0,cos(a))**.7
        dip=.056*exp(-((q-1.18)/.134)**4)
        tip=.014*exp(-((a+.48)/.44)**2)
        z=1.771+lift-dip-tip
        w=.243-.91*(z-1.788)
        d=.226-.73*(z-1.788)
        return w*sin(a),.024-d*cos(a)-.022*max(0,cos(a))**3,z
    n=128
    verts=[]
    for k in range(15):
        b=(pi/2-.006)*k/14
        for j in range(n):
            a=(2*j/n-1)*pi
            x,y,z=hairline(a)
            # Move out over the temple before tapering away at the crown.
            w=cos(b)
            x=w*(x+.017*sin(2*b)*sin(a))+.012*sin(b)
            y=.033+w*(y-.033-.018*sin(2*b)*cos(a))
            verts.append((x,y,z+(1.911-z)*sin(b)))
    shell('Swept crop',verts,n,hair)
    pen('Hairline',[hairline((j/56-1)*1.41) for j in range(113)],.0035,'#4c281e',1)


def peter_body():
    group('Rig_peter_body')
    shape('Seat',[(.388,.082,.176,.013),(.425,.31,.28,.032),
       (.49,.396,.372,.043),(.572,.468,.45,.051),
       (.66,.501,.479,.052),(.729,.472,.458,.051)],green,48)
    def sag(x,y,z,a): return x,y,z-.069*cos(a)
    shape('Belt',[(.653,.493,.48,.041),(.663,.502,.487,.041),
                  (.719,.501,.486,.041),(.73,.484,.468,.041)],'#28252b',32,2,sag)
    ball('Buckle',(0,-.451,.624),(.079,.022,.044),'#ffba29')
    orbit('Buckle bevel',lambda a:(.073*cos(a),-.462,.624+.039*sin(a)),'#975620',.0045)
    for s in (-1,1):
        for a in (.602,1.72,2.58):
            x,y=.505*s*sin(a),.041-.489*cos(a)
            pen('Belt loop',[(x,y,.638-.069*cos(a)),(1.012*x,y-.006,.69-.069*cos(a)),
                 (x,y,.734-.069*cos(a))],.018,green,2,10)
    shape('Shirt',[(.708,.442,.452,.027),(.729,.492,.487,.036),
         (.775,.525,.511,.031),(.862,.526,.495,.023),(.977,.471,.444,.021),
         (1.132,.407,.399,.009),(1.246,.399,.357,.021),(1.373,.374,.312,.037),
         (1.444,.318,.257,.046),(1.467,.218,.171,.031)],white,56,4,
         lambda x,y,z,a:(x,y,z-.054*cos(a)*max(0,(1-z)/.292)))
    pen('Placket',[(0,-.464,.676),(0,-.483,.738),(0,-.479,.827),
         (0,-.438,.963),(0,-.397,1.124),(0,-.354,1.225)],.0043,'#4c4352')
    for z,y in ((.715,-.481),(.879,-.466),(1.047,-.423),(1.173,-.382)):
        ball('Button rim',(-.026,y,z),(.012,.009,.012),black)
        ball('Button',(-.026,y-.004,z),(.008,.008,.008),white)
    for s in (-1,1):
        patch('Collar',[(0,-.367,1.211),(s*.034,-.381,1.2),(s*.068,-.382,1.157),
                (s*.17,-.33,1.223),(s*.266,-.242,1.308),(s*.325,-.148,1.383),
                (s*.291,-.1,1.447),(s*.257,-.192,1.379),(s*.183,-.275,1.306),
                (s*.084,-.346,1.247)],white,.0043,'#463d43')
        pen('Shirt crease',[(s*.236,-.423,.721),(s*.302,-.393,.735),
                      (s*.338,-.374,.761)],.0032,'#696776')
        pen('Sleeve seam',[(s*.397,-.142,1.035),(s*.378,-.18,1.101),
                        (s*.359,-.176,1.145)],.0034,'#696776')


def peter_limb(s,key):
    pivots['peter']['arm'+key]=[s*.368,.025,1.305]
    pivots['peter']['leg'+key]=[s*.195,.025,.517]
    group('Rig_peter_arm'+key)
    shape('Shirt sleeve',[
       (.948,.116,.132,.002,s*.545),(1.022,.146,.164,.006,s*.536),
       (1.139,.153,.171,.011,s*.501),(1.271,.145,.17,.016,s*.439),
       (1.372,.123,.135,.02,s*.371),(1.433,.064,.088,.024,s*.313),
       (1.449,.027,.029,.024,s*.284)],white,32)
    def tilt(x,y,z,a):return x,y,z-.043*sin(a)*s
    shape('Rolled sleeve',[(.941,.121,.142,.003,s*.551),
        (.962,.152,.169,.004,s*.544),(.996,.156,.172,.004,s*.539),
        (1.024,.138,.162,.004,s*.533),(1.043,.157,.167,.004,s*.53),
        (1.074,.149,.159,.004,s*.524),(1.09,.126,.136,.004,s*.518)],white,20,2,tilt)
    for z,x in ((.957,.545),(1.027,.533)):
        orbit('Cuff fold',lambda a:(s*x+.151*sin(a),.004-.168*cos(a),z-.043*sin(a)*s),
              '#686373',.0036,20)
    shape('Forearm',[(.622,.074,.087,-.046,s*.566),(.726,.108,.111,-.017,s*.569),
           (.892,.122,.138,-.005,s*.56),(.996,.126,.134,.006,s*.54),
           (1.056,.096,.097,.008,s*.518)],skin,20)
    hand(s,.57,-.057,.674,.102)
    group('Rig_peter_leg'+key)
    shape('Trousers',[(.098,.181,.206,.001,s*.207),(.116,.196,.218,.003,s*.207),
       (.209,.193,.216,.002,s*.205),(.379,.183,.195,.007,s*.197),
       (.485,.202,.219,.01,s*.2),(.576,.194,.219,.014,s*.192)],green,36,3,
       lambda x,y,z,a:(x,y,z+.044*max(0,cos(a))*max(0,(.24-z)/.142)))
    shape('Brown shoe',[(.002,.192,.245,-.056,s*.204),(.017,.201,.254,-.057,s*.204),
        (.066,.195,.248,-.059,s*.204),(.123,.181,.217,-.082,s*.203),
        (.171,.15,.176,-.101,s*.201),(.194,.083,.114,-.117,s*.201),
        (.205,.016,.032,-.116,s*.201)],'#523533',40)
    orbit('Sole',lambda a:(s*.204+.197*sin(a),-.056-.253*cos(a),.025),'#2e2423',.0064,24)


peter_head()
peter_body()
for s, key in ((1,'L'),(-1,'R')): peter_limb(s,key)


def lois_head():
    group('Rig_lois_head')
    copper = '#f77932'
    face=porcelain
    shape('Lois',[(1.241,.021,.043,-.048),(1.262,.085,.113,-.047),
           (1.301,.148,.172,-.038),(1.361,.187,.196,-.023),
           (1.412,.193,.199,-.011),(1.493,.179,.184,-.007),
           (1.54,.162,.173,-.01),(1.59,.143,.162,-.013),
           (1.652,.125,.145,-.021),(1.696,.078,.091,-.032),
           (1.721,.021,.03,-.031)],face,56)
    # A single bell-shaped bob with two swept banks meeting at a central
    # part. Shape the temples and nape independently of the face.
    guide=sections([(1.248,.049,.068,.064),(1.268,.127,.133,.062),
         (1.307,.217,.191,.05),(1.366,.253,.208,.048),
         (1.422,.251,.216,.047),(1.533,.22,.208,.042),
         (1.623,.18,.209,.034),(1.675,.148,.19,.03),
         (1.721,.108,.145,.034),(1.754,.061,.087,.031),
         (1.76,.012,.022,.031)],6)
    def bob(x,y,z,a):
        # Only the front-facing bangs project beyond the forehead.
        f=max(0,cos(a))
        line=1.621+.066*exp(-(x/.06)**2)
        fringe=.5+.5*(z-line)/sqrt(.00008+(z-line)**2)
        inner=.103*(1-fringe)*exp(-(x/.148)**4)
        y+=f*(inner-fringe*.036)
        return x,y,z-.009*f**2*exp(-(x/.026)**2)*fringe
    shape('Copper bob',guide,copper,112,1,bob)
    for s in (-1,1):
        ball('Ear',(s*.184,-.098,1.38),(.025,.028,.032),face)
        ball('Earring setting',(s*.189,-.128,1.367),(.023,.021,.023),black)
        ball('Stud',(s*.189,-.135,1.367),(.019,.018,.019),'#147f87')
        ball('Glint',(s*.183,-.15,1.374),(.004,.003,.004),'#b3f2f1')
        eye(s,.074,-.17,1.571,.047,False)
        pen('Brow',[(s*.034,-.172,1.631),(s*.066,-.166,1.636),
                     (s*.094,-.156,1.629)],.0033,'#783221')
    # Follow the model sheet's angled bridge and hooked tip in both
    # elevations rather than projecting a line down the centre.
    nose=[(1.375,.007,.01,-.216,.001),(1.389,.019,.027,-.222,.004),
          (1.418,.026,.051,-.232,.016),(1.45,.032,.065,-.242,.024),
          (1.47,.034,.064,-.239,.024),(1.495,.03,.055,-.228,.018),
          (1.538,.028,.043,-.197,.007),(1.569,.024,.027,-.167),
          (1.591,.013,.011,-.156)]
    shape('Nose',nose,face,40)
    profile=surface(nose)
    pen('Nose profile',[profile(x,z) for x,z in spline([
        (.003,1.571),(.011,1.545),(.034,1.501),(.044,1.474),(.046,1.457),
        (.031,1.425),(.004,1.394),(-.003,1.383),(-.002,1.378)],5)],
        .0036,'#803f2f',1)
    pen('Lower lip',[(-.048,-.211,1.33),(-.035,-.222,1.321),(0,-.226,1.311),
                     (.035,-.222,1.321),(.048,-.211,1.33)],.011,'#ce3c42',4,10)
    pen('Upper lip',[(-.057,-.208,1.341),(-.04,-.215,1.339),(-.024,-.222,1.342),
                 (0,-.226,1.336),(.024,-.222,1.342),(.04,-.215,1.339),(.057,-.208,1.341)],
                 .009,'#e44140',4,10)
    pen('Smile',[(-.067,-.201,1.349),(-.049,-.22,1.335),
        (-.029,-.231,1.331),(0,-.236,1.327),(.029,-.231,1.331),(.049,-.22,1.335),
        (.067,-.201,1.349)],.0038,'#502932')


def lois_body():
    group('Rig_lois_body')
    shape('Neck',[(1.128,.038,.061,-.036),(1.183,.056,.079,-.023),
            (1.268,.052,.072,-.012),(1.305,.078,.081,-.011)],'#ffddb6',22)
    shape('Seat',[(.609,.095,.062,.024),(.652,.154,.111,.021),
           (.706,.166,.13,.016),(.779,.151,.123,.009),
           (.805,.131,.106,.004)],'#f3db9e',26)
    def hem(x,y,z,a):
        folds=abs(abs(sin(a))-.62)
        t=max(0,(.808-z)/.093)
        return (x,y,z+t*(.107*folds-.074))
    shape('Blouse',[(.711,.194,.158,.009),(.723,.19,.155,.009),(.772,.165,.14,.005),
          (.861,.149,.129,.006),(.929,.146,.135,.006),
          (1.011,.16,.163,-.019),(1.053,.155,.154,-.016),
          (1.134,.147,.108,.002),(1.186,.134,.091,.005),
          (1.222,.076,.074,.002)],mint,32,2,hem)
    for s in (-1,1):
        patch('Blouse collar',[(0,-.112,1.146),(s*.042,-.135,1.111),
                (s*.096,-.092,1.188),(s*.06,-.041,1.229),(s*.046,-.073,1.19)],
                '#63d1b5',.0037,'#154943')
        pen('Fold',[(s*.079,-.131,.967),(s*.109,-.103,.962),(s*.137,-.07,.976)],.0028,'#17635c')
    pen('Blouse seam',[(0,-.147,.701),(0,-.142,.777),(0,-.128,.868),
         (0,-.147,.948),(0,-.186,1.012),(0,-.166,1.072),(0,-.112,1.148)],
         .0032,'#17615d')
    for z,y in ((.779,-.137),(.866,-.128),(.957,-.159),(1.04,-.182),(1.11,-.139)):
        ball('Button',(-.017,y,z),(.008,.005,.008),'#153c39')


def lois_limb(s,key):
    pivots['lois']['arm'+key]=[s*.144,0,1.124]
    pivots['lois']['leg'+key]=[s*.083,.008,.681]
    group('Rig_lois_arm'+key)
    shape('Sleeve',[(.897,.044,.052,0,s*.205),(.946,.055,.061,0,s*.199),
            (1.024,.06,.065,0,s*.189),(1.121,.055,.061,0,s*.159),
            (1.17,.039,.045,.003,s*.138),(1.182,.014,.018,.003,s*.121)],mint,20)
    shape('Rolled cuff',[(.882,.048,.055,-.003,s*.209),(.897,.061,.068,-.002,s*.206),
            (.921,.062,.069,-.001,s*.203),(.932,.057,.064,0,s*.202),
            (.945,.061,.068,0,s*.202),(.957,.05,.056,0,s*.198)],'#63d1b5',18)
    for z,x in ((.893,.206),(.933,.202)):
        orbit('Cuff seam',lambda a:(s*x+.061*sin(a),-.068*cos(a),z),'#16615f',.0028,18)
    shape('Forearm',[(.635,.024,.029,-.044,s*.228),(.68,.034,.037,-.034,s*.228),
          (.777,.043,.044,-.017,s*.222),(.874,.049,.053,-.005,s*.213),
          (.918,.043,.044,0,s*.206)],'#ffddb6',18)
    hand(s,.228,-.048,.653,.049,porcelain)
    group('Rig_lois_leg'+key)
    def bootcut(x,y,z,a): return x,y,z+.021*max(0,cos(a))*max(0,(.155-z)/.088)
    shape('Slacks',[(.046,.088,.113,-.003,s*.096),(.077,.091,.121,.003,s*.096),
       (.226,.08,.093,.009,s*.091),(.406,.073,.077,.006,s*.081),
       (.556,.081,.089,.009,s*.083),(.646,.089,.106,.008,s*.091),
       (.688,.079,.089,.005,s*.084),(.733,.054,.074,.005,s*.074)],'#f3db9e',24,2,bootcut)
    shape('Pump',[(.003,.082,.144,-.037,s*.097),(.014,.093,.157,-.037,s*.097),
       (.036,.093,.157,-.037,s*.097),(.059,.088,.149,-.042,s*.097),
       (.08,.061,.089,-.061,s*.097),(.087,.014,.043,-.061,s*.097)],'#ad2856',22)
    ball('Instep',(s*.097,-.085,.065),(.077,.087,.038),'#ffddb6')
    orbit('Sole',lambda a:(s*.097+.092*sin(a),-.037-.157*cos(a),.017),'#691635',.0043,20)


lois_head()
lois_body()
for s,key in ((1,'L'),(-1,'R')): lois_limb(s,key)
