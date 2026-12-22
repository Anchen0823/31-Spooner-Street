"""The three small gilt family portraits above the hi-fi, as painted relief."""
from kit import *

group('L_portraits')
edge,peach,gilt,sky='#39283a','#ffc399','#fdc45f','#88c2db'
white,red,rose='#fff8eb','#ce373e','#e14483'

def portrait(who,x,z,scale):
    depth=5.2
    def shape(color,points):
        nonlocal depth
        depth-=.0011
        mesh(who+' | cut paper',[(x+u*scale,depth,z+v*scale) for u,v in points],
             [tuple(range(len(points)))],color)
    def ellipse(color,u,v,w,h):
        shape(color,[(u+w*cos(i*pi/20),v+h*sin(i*pi/20)) for i in range(40)])
    def rect(color,w,h):
        shape(color,[(-w,-h),(w,-h),(w,h),(-w,h)])
    def eyes(y,spread,size):
        for sign in (-1,1):
            a=sign*spread
            ellipse(edge,a,y,size,size)
            ellipse(white,a,y,size-.008,size-.008)
            ellipse(edge,a+.011,y,.013,.016)
    if who=='Meg':
        disc=cyl('Oval mount',(x,5.24,z),scale*.498,.07,edge,64,(pi/2,0,0))
        disc.scale.y=1.31
        for color,w,h in [(gilt,.481,.634),('#be7638',.394,.55),(edge,.37,.531),(sky,.353,.514)]:
            ellipse(color,0,0,w,h)
        ellipse('#693327',0,.058,.292,.355)
        shape(rose,[(-.194,-.37),(0,-.5),(.194,-.37),(.156,-.205),(0,-.155),(-.156,-.205)])
        ellipse(white,0,-.204,.109,.049)
        ellipse(peach,0,.063,.207,.256)
        ellipse(rose,0,.269,.244,.165)
        shape('#fa669a',[(-.263,.171),(.263,.171),(.24,.27),(-.24,.27)])
        eyes(.083,.098,.098)
        ellipse(rose,0,-.083,.078,.035)
        ellipse(white,0,-.075,.049,.013)
    else:
        box('Walnut mount',(x,5.24,z),(.99*scale,.067,1.203*scale),'#784125',.009)
        for color,w,h in [(gilt,.478,.58),('#cf8b40',.394,.493),(edge,.364,.462),(sky,.345,.444)]:
            rect(color,w,h)
        if who=='Chris':
            shape('#315d98',[(-.345,-.444),(.345,-.444),(.345,-.257),(0,-.176),(-.345,-.257)])
            shape(white,[(-.119,-.18),(0,-.444),(.119,-.18)])
            shape(red,[(-.06,-.223),(-.018,-.31),(-.036,-.444),(.044,-.444),(.018,-.31),(.06,-.223)])
            ellipse('#ffd35f',0,.063,.33,.329)
            ellipse(peach,0,.025,.259,.305)
            ellipse('#252134',0,.274,.307,.159)
            shape('#fa9d25',[(-.284,.262),(.184,.262),(.3,.181),(-.244,.181)])
            eyes(.129,.076,.077)
            ellipse('#ae654d',.045,.012,.077,.069)
            ellipse(peach,.041,.019,.073,.067)
            ellipse(edge,.074,-.14,.061,.011)
        else:
            rect('#aa6980',.344,.437)
            shape('#ffdf58',[(-.27,-.438),(.27,-.438),(.19,-.245),(-.19,-.245)])
            for s in [-1,1]:
                u=.139*s
                shape(red,[(u-.031,-.44),(u+.027,-.44),(u+.044,-.23),(u-.01,-.23)])
                ellipse(gilt,u,-.367,.025,.024)
            shape(peach,[(.344*cos(t),.057+.312*sin(t)*(.71+.29*abs(sin(t)))) for t in (i*pi/30 for i in range(60))])
            eyes(.008,.179,.089)
            for s in [-1,1]:
                u=.179*s
                shape(peach,[(u-.096,.019),(u+.096,.019),(u+.096,.109),(u-.096,.109)])
                shape(edge,[(u-.09,.017),(u+.09,.017),(u+.09,.029),(u-.09,.029)])
            shape(edge,[(-.074,-.162),(.005,-.132),(.096,-.141),(.012,-.157)])
            for j in range(-3,4):
                u=j*.075
                v=.37-.134*(j/3)**2
                shape(edge,[(u-.02,v+.018),(u+.005,v-.04),(u+.001,v+.022)])

portrait('Chris',3.251,1.905,.466)
portrait('Meg',3.858,2.093,.539)
portrait('Stewie',4.468,1.905,.466)
