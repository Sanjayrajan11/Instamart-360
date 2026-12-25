import os as _os; M3D=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))+'/'; RAW=M3D+'Raw_Renders/'; _os.makedirs(RAW,exist_ok=True)
from kit import *; from kit import _obj; import json,time
random.seed(21); reset(); W=20.0; R0=W/2
ZN=['warehouse','residential','commercial','routes','expansion']
org=mat('#FF7816',.4,coat=.4); steel=mat('#B5C1D2',.28,.9); white=mat('#E9EEF6',.5); road=mat('#2A3344',.75,noise=.25,bump=.1,scale=6); kerb=mat('#8C9AB0',.7); grass=mat('#3E7D55',.9,noise=.5,bump=.6,scale=9); pave=mat('#A9B4C5',.7,noise=.2,scale=5)
glass=mat('#2C7F97',.08,.35,coat=1); gldk=mat('#1D4F6B',.08,.4,coat=1); warm=mat('#FFC979',.4,emit=1.9); cool=mat('#8FD9EC',.2,emit=.35,coat=.6); off=mat('#24405C',.12,.3,coat=1)
platform(W+.35,W+.35,-.62,r=1.1)
# roads split the platform into a 3 x 3 grid of blocks
RD=[-3.55,3.55]; RW=1.35; ED=9.55
with G('routes'):
    poly(rrect(-ED-.05,-ED-.05,ED+.05,ED+.05,.8),0,.03,road)
    dash=mat('#F4F7FB',.6,emit=.15); yl=mat('#F5C518',.6,emit=.2)
    for r_ in RD:
        t=-ED+.2
        while t<ED-.1:
            if all(abs(t-c)>1.15 for c in RD): box(t,r_,.03,.34,.035,.006,dash,0); box(r_,t,.03,.035,.34,.006,dash,0)
            t+=.62
    for a in RD:
        for b in RD:
            for s_ in (-1,1):
                for i in range(6): box(a-.5+i*.2,b+s_*.86,.031,.1,.3,.006,dash,0); box(a+s_*.86,b-.5+i*.2,.031,.3,.1,.006,dash,0)
BK=[(-ED,-3.55-RW/2),(-3.55+RW/2,3.55-RW/2),(3.55+RW/2,ED)]
def block(i,j,g,m=pave):
    x0,x1=BK[i]; y0,y1=BK[j]
    with G(g): poly(rrect(x0,y0,x1,y1,.35),.03,.07,kerb,.02); poly(rrect(x0+.07,y0+.07,x1-.07,y1-.07,.3),.08,.035,m,.01)
    return x0,x1,y0,y1
Z0=.115
def windows(x,y,z,w,d,h,fl,nx,ny,lit=.4,frame=None,ww=.62,wh=.55,balc=False,sides=(1,1)):
    """Window grids on the two faces that the camera sees: -y and +x."""
    fh=h/fl
    for f in range(fl):
        zc=z+fh*(f+.52)
        if sides[0]:
            for i in range(nx):
                xx=x-w/2+w*(i+.5)/nx; m=warm if random.random()<lit else (off if random.random()<.6 else cool); _obj(boxmesh(w/nx*ww,.03,fh*wh,.008,1),m,(xx,y-d/2-.004,zc))
                if balc and i%2==0 : _obj(boxmesh(w/nx*.86,.16,.035,.008,1),white,(xx,y-d/2-.08,zc-fh*.32)); _obj(boxmesh(w/nx*.86,.015,.12,.004,1),mat('#9FC6D8',.1,alpha=.45,coat=1),(xx,y-d/2-.155,zc-fh*.32+.07))
        if sides[1]:
            for i in range(ny):
                yy=y-d/2+d*(i+.5)/ny; m=warm if random.random()<lit else (off if random.random()<.6 else cool); _obj(boxmesh(.03,d/ny*ww,fh*wh,.008,1),m,(x+w/2+.004,yy,zc))
def roof(x,y,z,w,d,kind=0):
    box(x,y,z,w+.04,d+.04,.05,mat('#C5CFDD',.6),.015); box(x,y,z+.02,w-.1,d-.1,.04,mat('#56657C',.8),0)
    box(x-w*.2,y+d*.15,z+.05,w*.26,d*.26,.2,mat('#8595AC',.6),.02)
    if kind%2==0: cyl(x+w*.24,y-d*.2,z+.05,.11,.24,mat('#3C4A60',.6),.02,None,20)
    for q in range(2): box(x+w*.05+q*.22,y+d*.28,z+.05,.16,.16,.11,steel,.02); cyl(x+w*.05+q*.22,y+d*.28,z+.16,.055,.015,mat('#2A3344',.6),0,None,16)
    if kind%3==1:
        for q in range(3): _obj(boxmesh(.24,.34,.02,.005,1),mat('#16305A',.12,.3,coat=1),(x-w*.28+q*.27,y-d*.24,z+.14),0,(math.radians(22),0,0))
def apartment(x,y,w,d,fl,c,rz=0,balc=True):
    h=fl*.34; box(x,y,Z0,w+.12,d+.12,.1,mat('#7E8CA3',.7),.02); box(x,y,Z0+.08,w,d,h,mat(c,.65,noise=.12,scale=6),.035)
    for sx in (-1,1): box(x+sx*(w*.5-.02),y-d/2+.02,Z0+.08,.09,.09,h+.02,mat('#F1F4F9',.6),.01)
    box(x+w/2-.02,y+d/2-.02,Z0+.08,.09,.09,h+.02,mat('#F1F4F9',.6),.01)
    box(x,y-d/2+.0,Z0+.08,.09,.06,h,mat('#F1F4F9',.6),.01); windows(x,y,Z0+.14,w,d,h-.06,fl,max(3,int(w/.3)),max(3,int(d/.3)),.42,balc=balc); roof(x,y,Z0+.08+h,w,d,int(x*10+y))
    box(x,y-d/2-.06,Z0,.34,.14,.24,mat('#33435C',.4),.015); box(x,y-d/2-.12,Z0+.25,.5,.3,.03,org,.01)
def tower(x,y,w,d,h,g=glass,crown=True):
    box(x,y,Z0,w+.25,d+.25,.3,mat('#C9D3E0',.5),.03); box(x,y,Z0+.3,w,d,h,g,.05,seg=3); fr=mat('#A9C9D6',.25,.7)
    n=int(h/.3)
    for i in range(1,n): _obj(boxmesh(w+.02,d+.02,.022,.004,1),fr,(x,y,Z0+.3+i*h/n))
    for i in range(int(w/.26)+1): xx=x-w/2+.04+i*(w-.08)/int(w/.26); box(xx,y-d/2-.006,Z0+.3,.022,.02,h,fr,0)
    for i in range(int(d/.26)+1): yy=y-d/2+.04+i*(d-.08)/int(d/.26); box(x+w/2+.006,yy,Z0+.3,.02,.022,h,fr,0)
    for i in range(int(n*w/.26*.24)): xi=random.randrange(int(w/.26)); f=random.randrange(n); _obj(boxmesh((w-.08)/int(w/.26)*.86,.012,h/n*.8,.002,1),warm,(x-w/2+.04+(xi+.5)*(w-.08)/int(w/.26),y-d/2-.002,Z0+.3+(f+.5)*h/n))
    for i in range(int(n*d/.26*.24)): yi=random.randrange(int(d/.26)); f=random.randrange(n); _obj(boxmesh(.012,(d-.08)/int(d/.26)*.86,h/n*.8,.002,1),warm,(x+w/2+.002,y-d/2+.04+(yi+.5)*(d-.08)/int(d/.26),Z0+.3+(f+.5)*h/n))
    windows(x,y-.0,Z0,w+.25,d+.25,.3,1,5,5,.9)
    if crown: box(x,y,Z0+.3+h,w*.72,d*.72,.28,mat('#33516B',.3,.5),.03); box(x,y,Z0+.58+h,w*.5,d*.5,.12,steel,.02); cyl(x,y,Z0+.7+h,.018,.7,steel,0,None,10); sph(x,y,Z0+1.42+h,.035,mat('#FF3B30',.3,emit=5))
def house(x,y,c,rc,rz=0,s=1.0):
    def f():
        box(0,0,0,1.0,.82,.56,mat(c,.7,noise=.1,scale=6),.02); me=bpy.data.meshes.new('gb'); a,b,h=.6,.52,.42; me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a,0,h),(a,0,h)],[],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0)]); o=_obj(me,mat(rc,.75,bump=.35,noise=.25,scale=24),(0,0,.55)); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.03
        box(-.02,-.42,0,.2,.03,.36,mat('#5A3422',.5),.01); box(.3,-.415,.2,.22,.02,.2,warm,.005); box(-.32,-.415,.2,.22,.02,.2,warm,.005); box(.505,.0,.2,.02,.26,.2,warm,.005); box(.28,.2,.8,.12,.12,.3,mat('#8A5A48',.8),.01); box(-.02,-.55,0,.3,.24,.03,mat('#9FACBF',.8),.005)
    join_move(f,x,y,Z0,rz,s)
def shop(x,y,w,c,name,rz=0):
    def f():
        box(0,0,0,w,.8,.62,mat('#E6E9F0',.6),.02); box(0,-.405,.05,w-.14,.02,.34,mat('#FFD79A',.2,emit=1.5),.005); box(0,-.43,.02,.02,.02,.4,steel,0); n=int(w/.14)
        for i in range(n): _obj(boxmesh(w/n,.34,.02,.004,1),mat(c if i%2 else '#F8FAFC',.6),(-w/2+(i+.5)*w/n,-.54,.45),0,(math.radians(18),0,0))
        box(0,-.42,.5,w-.1,.05,.15,mat('#142338',.4),.01); text(name,0,-.452,.575,.115,mat('#FFFFFF',.4,emit=1.4),(math.pi/2,0,0)); box(.1,.1,.62,.24,.24,.14,steel,.02); box(-w*.3,.12,.62,.3,.2,.1,mat('#7D8CA3',.6),.02)
    join_move(f,x,y,Z0,rz)
def lamp(x,y,d=1):
    m=mat('#33435C',.4,.5); cyl(x,y,Z0,.022,.92,m,0,None,10); tube([(x,y,Z0+.9),(x+.1*d,y,Z0+1.0),(x+.26*d,y,Z0+1.0)],.017,m,res=2); _obj(boxmesh(.16,.07,.03,.01,2),mat('#FFE7B8',.3,emit=7),(x+.27*d,y,Z0+.98))
def car(x,y,rz,c):
    def f():
        b=mat(c,.2,coat=1); _obj(boxmesh(.62,.3,.13,.05,4),b,(0,0,.13)); _obj(boxmesh(.36,.27,.13,.05,4),mat('#1A2A3F',.06,coat=1),(-.02,0,.24)); _obj(boxmesh(.28,.24,.02,.008,1),b,(-.02,0,.305))
        for a in (-.19,.19):
            for d in (-.15,.15): cyl(a,d,.065,.065,.05,mat('#10151F',.6),.01,(math.pi/2,0,0),16)
        for d in (-.09,.09): _obj(boxmesh(.02,.06,.03,.005,1),mat('#FFF3CF',.3,emit=4),(.305,d,.14)); _obj(boxmesh(.02,.06,.03,.005,1),mat('#FF3B30',.3,emit=2),(-.305,d,.14))
    join_move(f,x,y,.035,rz)
def van(x,y,rz,c='#F4F7FB',s=1.0):
    def f():
        b=mat(c,.25,coat=.8); _obj(boxmesh(.72,.4,.46,.05,4),mat('#F4F7FB',.3,coat=.6),(-.17,0,.34)); _obj(boxmesh(.36,.38,.32,.07,4),b,(.33,0,.25)); _obj(boxmesh(.14,.34,.13,.03,3),mat('#16263B',.06,coat=1),(.42,0,.36))
        for d in (-1,1): _obj(boxmesh(.62,.006,.12,.002,1),org,(-.17,d*.202,.3)); text('GROCERY',-.17,d*.208,.43,.1,mat('#FF6A00',.5),(math.pi/2,0,0 if d<0 else math.pi))
        for a in (-.32,.3):
            for d in (-.19,.19): cyl(a,d,.09,.09,.06,mat('#10151F',.6),.01,(math.pi/2,0,0),18)
        for d in (-.12,.12): _obj(boxmesh(.02,.07,.04,.005,1),mat('#FFF3CF',.3,emit=4),(.51,d,.2))
    join_move(f,x,y,.035,rz,s)
# ---- centre: the dark store
x0,x1,y0,y1=block(1,1,'warehouse')
with G('warehouse'):
    cx,cy=-.35,.55; w,d,h=3.9,2.9,1.45; wall=mat('#EDF1F7',.5,noise=.06,scale=5); box(cx,cy,Z0,w+.1,d+.1,.12,mat('#33435C',.6),.02); box(cx,cy,Z0+.1,w,d,h,wall,.05)
    box(cx,cy,Z0+h-.18,w+.04,d+.04,.24,org,.03); box(cx,cy,Z0+h+.1,w-.16,d-.16,.06,mat('#6A7A93',.7,noise=.2,scale=5),.02)
    for i in range(12): xx=cx-w/2+.2+i*(w-.4)/11; box(xx,cy-d/2-.008,Z0+.14,.03,.02,h-.36,mat('#CBD4E1',.6),0)
    for i in range(9): yy=cy-d/2+.2+i*(d-.4)/8; box(cx+w/2+.008,yy,Z0+.14,.02,.03,h-.36,mat('#CBD4E1',.6),0)
    _obj(boxmesh(2.5,.07,.42,.04,3),mat('#0F1C33',.35,coat=.5),(cx-.35,cy-d/2-.05,Z0+1.03)); text('DARK STORE',cx-.35,cy-d/2-.1,Z0+1.03,.27,mat('#FFFFFF',.4,emit=2.2),(math.pi/2,0,0),.01)
    for i in range(3):      # loading bays on the right face
        yy=cy-.95+i*.92; box(cx+w/2+.02,yy,Z0+.02,.06,.7,.76,mat('#0E1829',.6),.01); [box(cx+w/2+.05,yy,Z0+.4+q*.095,.03,.66,.085,steel,.01) for q in range(4)]; box(cx+w/2+.05,yy,Z0+.8,.12,.78,.05,org,.01); box(cx+w/2+.12,yy,Z0,.24,.62,.1,mat('#F5C518',.5),.01)
        for q in range(2): carton(cx+w/2+.32,yy-.16+q*.3,Z0,.2,.22,.18)
    for i in range(4): box(cx-1.45+i*.62,cy-d/2-.03,Z0+.08,.42,.03,.52,mat('#FFD79A',.2,emit=1.4),.01)
    box(cx-1.45+1.0,cy-d/2-.22,Z0+.66,2.6,.42,.04,org,.01)
    for a,b in ((-1.2,.6),(-.2,.75),(.9,.3)): box(cx+a,cy+b,Z0+h+.15,.5,.4,.24,mat('#A7B4C7',.5,.3),.03); cyl(cx+a,cy+b,Z0+h+.39,.14,.03,mat('#2A3344',.6),0,None,24)
    for i in range(6): _obj(boxmesh(.4,.56,.025,.006,1),mat('#14305E',.1,.3,coat=1),(cx-1.5+i*.45,cy-.62,Z0+h+.27),0,(math.radians(20),0,0))
    for i in range(6): box(-2.45+i*.5,y0+.45,Z0,.03,.62,.006,mat('#FFFFFF',.6,emit=.3),0)
    for i,c in enumerate(('#F4F7FB','#479BFF','#F4F7FB','#2DD4A2')): scooter(-2.2+i*.5,y0+.5,Z0,math.radians(-90),c,.42)
    for i in range(3): bag(.15+i*.26,y0+.95,Z0,.17)
    worker(-.15,y0+.72,Z0,1.0,hold='bag',s=.42); worker(1.05,y0+.55,Z0,.3,s=.42,pose='walk'); worker(1.95,1.2,Z0,1.2,hold='box',s=.42)
van(2.55,.35,math.radians(180)) if False else None
with G('warehouse'): van(2.42,-1.75,math.radians(90),'#FF7816',.95)
# ---- residential: three blocks of apartments and two of houses
AC=['#C98B5A','#8FA3C2','#D9B27C','#6F8DB3','#BF6F50','#D8C4A0']
x0,x1,y0,y1=block(0,1,'residential',grass)
with G('residential'):
    apartment(x0+1.25,y1-1.3,1.7,1.25,9,AC[0]); apartment(x0+1.3,y0+1.2,1.6,1.25,7,AC[1]); apartment(x1-1.05,y1-1.15,1.3,1.3,12,AC[5]); 
    for a,b in ((x1-.55,y0+.5),(x1-.5,y0+1.4),(x1-1.1,y0+.45),(x0+.35,y0+2.6),(x1-1.3,y0+2.5)): tree(a,b,Z0,random.uniform(.75,1.0))
    cyl(x1-1.1,y0+1.35,Z0,.42,.03,mat('#49C3E0',.05,coat=1),0,None,36); tor(x1-1.1,y0+1.35,Z0+.02,.43,.04,white)
x0,x1,y0,y1=block(0,0,'residential',grass)
with G('residential'):
    for i,(a,b,c,rc,rz) in enumerate(((1.05,1.1,'#EAD9C0','#A0452E',0),(2.9,1.05,'#D9E2EE','#4B5F80',0),(4.35,1.15,'#EFE3CF','#A0452E',0),(1.05,3.3,'#CFE0D6','#7A3B2A',0),(2.85,3.3,'#F0E6D6','#4B5F80',0),(4.4,3.25,'#E2D2E8','#8C4A35',0))): house(x0+a,y0+b,c,rc,rz,1.12)
    for a,b in ((.35,2.2),(2.0,2.25),(3.6,2.2),(5.0,2.2),(.3,4.6),(2.0,4.7),(3.7,4.7),(5.1,4.6),(2.0,.45),(3.65,.4)): tree(x0+a,y0+b,Z0,random.uniform(.6,.85))
    box((x0+x1)/2,y0+2.2,Z0,x1-x0-.6,.3,.012,mat('#B8C2D1',.8),0)
x0,x1,y0,y1=block(1,2,'residential',grass)
with G('residential'):
    apartment(x0+1.2,y0+1.5,1.75,1.3,11,AC[3]); apartment(x0+3.5,y0+1.5,1.75,1.3,8,AC[2]); apartment(x0+1.25,y1-1.3,1.7,1.3,14,AC[4]); apartment(x0+3.55,y1-1.3,1.7,1.3,12,AC[1])
    for a,b in ((2.35,.5),(2.35,1.5),(2.4,2.7),(5.2,.5),(5.2,2.7),(4.9,2.6),(.35,2.8)): tree(x0+a,y0+b,Z0,random.uniform(.7,.95))
# ---- commercial: glass towers, offices, shops
x0,x1,y0,y1=block(2,1,'commercial')
with G('commercial'):
    tower(x0+1.45,y1-1.35,1.7,1.6,4.4,glass); tower(x0+4.0,y1-1.45,1.6,1.7,3.1,gldk); 
    shop(x0+1.25,y0+.95,1.6,'#FF7816','CAFE'); shop(x0+3.0,y0+.95,1.5,'#2DD4A2','PHARMACY'); shop(x0+4.6,y0+.95,1.3,'#479BFF','BOOKS')
    for a in (.4,2.2,3.95,5.3): tree(x0+a,y0+2.25,Z0,.65)
    for q in range(3): box(x0+2.75,y1-1.0-q*.7,Z0,.5,.03,.006,white,0)
x0,x1,y0,y1=block(2,2,'commercial')
with G('commercial'):
    tower(x0+1.5,y0+1.5,1.9,1.8,5.6,gldk); tower(x0+4.1,y0+1.55,1.6,1.6,4.0,glass); tower(x0+2.6,y1-1.35,1.7,1.7,7.0,glass); box(x0+4.6,y1-1.3,Z0,1.4,1.7,1.1,mat('#C9D3E0',.5),.04); windows(x0+4.6,y1-1.3,Z0+.05,1.4,1.7,1.0,3,5,6,.5); roof(x0+4.6,y1-1.3,Z0+1.1,1.4,1.7,1)
    for a,b in ((.4,.4),(2.8,.45),(5.3,.4),(.45,3.0),(5.3,3.1)): tree(x0+a,y0+b,Z0,.75)
# front centre: shops and parking
x0,x1,y0,y1=block(1,0,'commercial')
with G('commercial'):
    shop(x0+1.2,y1-1.0,1.7,'#9B87F5','BAKERY'); shop(x0+3.1,y1-1.0,1.6,'#FB7185','FLORIST'); shop(x0+4.75,y1-1.0,1.3,'#22D3EE','SALON')
    poly(rrect(x0+.45,y0+.5,x1-.45,y0+2.7,.15),Z0,.012,mat('#3A465A',.8,noise=.2,scale=6))
    for i in range(8): box(x0+.75+i*.62,y0+2.1,Z0+.012,.03,.9,.006,white,0)
    for i,c in enumerate(('#FB7185','#F4F7FB','','#479BFF','#F5C518','','#2DD4A2')):
        if c: car(x0+1.06+i*.62,y0+2.1,math.radians(90),c)
    for a in (.35,1.9,3.6,5.3): tree(x0+a,y0+.42,Z0,.7)
    for a in (2.15,3.95): tree(x0+a,y1-.55,Z0,.55)
# ---- expansion opportunity: a vacant, serviced plot with a marker
x0,x1,y0,y1=block(2,0,'expansion',grass)
with G('expansion'):
    px,py=x0+2.75,y0+2.85; poly(rrect(px-1.55,py-1.25,px+1.55,py+1.25,.2),Z0,.02,mat('#5B6F63',.9,noise=.4,bump=.5,scale=8)); 
    for a,b,c,d in ((0,-1.25,3.1,.045),(0,1.25,3.1,.045),(-1.55,0,.045,2.5),(1.55,0,.045,2.5)): box(px+a,py+b,Z0+.02,c,d,.03,mat('#2DD4A2',.4,emit=2.2),0)
    for a in (-1,0,1):
        for b in (-.7,.7): box(px+a*1.0,py+b,Z0+.02,.8,.02,.008,mat('#9FF0D3',.5,emit=.6),0)
    pin(px,py,Z0+.02,1.65,'#2DD4A2')
    for a in (-1.5,1.5):
        for b in (-1.2,1.2): cyl(px+a,py+b,Z0,.03,.4,mat('#F5C518',.5),0,None,10)
    _obj(boxmesh(1.2,.05,.5,.02,2),mat('#142338',.4),(px-.0,y0+1.05,Z0+.62)); text('NEW STORE SITE?',px,y0+1.02,Z0+.62,.12,mat('#FFFFFF',.4,emit=1.6),(math.pi/2,0,0)); [cyl(px+a,y0+1.07,Z0,.025,.4,steel,0,None,8) for a in (-.45,.45)]
    for a,b in ((.4,.4),(1.5,.45),(5.2,.5),(5.25,2.2),(5.2,4.8),(.4,4.9),(2.7,5.2),(.4,2.6)): tree(x0+a,y0+b,Z0,random.uniform(.7,1.0))
# block (0,2): park and homes behind
x0,x1,y0,y1=block(0,2,'residential',grass)
with G('residential'):
    apartment(x0+1.2,y1-1.3,1.6,1.3,10,AC[5]); apartment(x0+3.4,y1-1.25,1.7,1.3,13,AC[0]); 
    for i,(a,c,rc) in enumerate(((1.1,'#EAD9C0','#7A3B2A'),(2.85,'#D9E2EE','#4B5F80'),(4.5,'#EFE3CF','#A0452E'))): house(x0+a,y0+1.2,c,rc,0,1.12)
    for a,b in ((.35,2.5),(1.9,2.5),(3.6,2.45),(5.0,2.6),(5.1,4.6)): tree(x0+a,y0+b,Z0,random.uniform(.65,.9))
# ---- lamps, traffic, lit delivery routes, destination pins
with G('routes'):
    for r_ in RD:
        for t in (-8.2,-5.6,-1.6,1.6,5.6,8.2): lamp(t,r_-RW/2-.12,1); lamp(r_+RW/2+.12,t,-1)
    car(-7.4,3.25,0,'#479BFF'); car(6.4,3.86,math.pi,'#F4F7FB'); car(3.86,7.2,math.radians(-90),'#FB7185'); car(-3.25,-8.0,math.radians(90),'#F5C518'); van(6.0,-3.9,0,'#22D3EE',.95); car(-3.86,6.6,math.radians(-90),'#2DD4A2')
    rt=mat('#FF6A0A',.35,emit=2.1); zR=.075
    def route(pts,m=rt):
        o=[]   # rounded corners
        for i,p in enumerate(pts):
            if i in(0,len(pts)-1): o.append(p); continue
            a,b=Vector(pts[i-1]),Vector(pts[i+1]); q=Vector(p); u=(a-q).normalized()*.4; v=(b-q).normalized()*.4
            for t in (0,.25,.5,.75,1): o.append(tuple((q+u)*(1-t)**2+q*2*t*(1-t)+(q+v)*t*t))
        tube([(p[0],p[1],zR) for p in o],.05,m,bez=False,res=3)
    route([(.9,-2.55),(.9,-3.3),(-3.3,-3.3),(-3.3,-7.3),(-4.15,-7.3)]); route([(.9,-3.3),(3.3,-3.3),(3.3,3.3),(3.3,7.6),(2.9,7.6)]); route([(-3.3,-3.3),(-3.3,.2),(-4.2,.2)]); route([(3.3,3.3),(-3.3,3.3),(-3.3,7.0),(-4.15,7.0)]); route([(3.3,.4),(4.2,.4)])
    route([(3.3,-3.3),(3.3,-6.6),(4.25,-6.6)],mat('#2DD4A2',.35,emit=1.8))
    scooter(-1.7,-3.3,.05,math.radians(180),'#F4F7FB',.5); scooter(3.3,1.9,.05,math.radians(90),'#F4F7FB',.5); scooter(-3.3,-5.6,.05,math.radians(-90),'#479BFF',.5); scooter(-.6,3.3,.05,math.radians(180),'#2DD4A2',.5); scooter(-3.3,5.4,.05,math.radians(90),'#F4F7FB',.5)
for (x,y,s,g) in ((-4.35,.2,.95,'residential'),(-4.35,-7.3,.85,'residential'),(2.7,7.6,.85,'residential'),(-4.35,7.0,.8,'residential'),(4.4,.4,.85,'commercial')):
    with G(g+'+routes'): pin(x,y,Z0,s)
lights(1.2,16)
if __name__=='__main__':
    pct=int(sys.argv[1]); spp=int(sys.argv[2]); print('objects',len(bpy.data.objects)); camera((0,0,1),30,45,33,(1800,1150)); fit(.008); t=time.time()
    if 'save' in sys.argv:
        P=M3D; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+'premium_smart_city.blend',compress=True); glb(P+'premium_smart_city.glb'); sys.exit()
    render(RAW+'city.png',spp,pct); print('T',time.time()-t)
    if 'mask' in sys.argv: masks(ZN,RAW+'city_m_{}.png',pct); print('M',time.time()-t)
