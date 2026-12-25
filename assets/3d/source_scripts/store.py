import os as _os; M3D=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))+'/'; RAW=M3D+'Raw_Renders/'; _os.makedirs(RAW,exist_ok=True)
from kit import *; from kit import _obj; import json,time
random.seed(11); reset(); W,D=18.0,12.6; HX,HY=W/2,D/2
VIEWS={'iso':dict(target=(0,0,0),scale=22,az=45,elev=33,res=(1700,1130)),'top':dict(target=(0,-.1,0),scale=21.6,az=90,elev=80,res=(1700,1130)),'dispatch':dict(target=(4.9,-2.9,.6),scale=11.4,az=38,elev=27,res=(1700,1130)),'storage':dict(target=(-4.1,2.0,.9),scale=12.2,az=52,elev=29,res=(1700,1130))}
ZN=['delivery','supply','packaging','staff','rent','utilities']
floorm=mat('#8290A6',.3,noise=.35,bump=.05,scale=2.2,coat=.35); wallm=mat('#2A3D5C',.6,noise=.15,scale=4); org=mat('#FF7816',.4); steel=mat('#B5C1D2',.28,.9); dkst=mat('#3E4F6B',.35,.7); white=mat('#EDF2F9',.4,coat=.3); ply=mat('#C7A06C',.75,noise=.4,scale=6)
with G('rent'):
    platform(W+1.0,D+1.0,-.62,r=.7); poly(rrect(-HX,-HY,HX,HY,.12),0,.05,floorm,.01)
    for i in range(1,6): box(-HX+i*3,0,.049,.018,D-.1,.004,mat('#66748A',.7),0)
    for i in range(1,4): box(0,-HY+i*3.15,.049,W-.1,.018,.004,mat('#66748A',.7),0)
    H_=2.75; box(0,HY+.09,0,W+.36,.18,H_,wallm,.03); box(-HX-.09,0,0,.18,D+.36,H_,wallm,.03)
    box(0,HY+.09,H_,W+.4,.26,.09,mat('#4A6187',.4),.02); box(-HX-.09,0,H_,.26,D+.4,.09,mat('#4A6187',.4),.02)
    box(0,HY-.012,2.2,W,.03,.2,org,.004); box(-HX+.012,0,2.2,.03,D,.2,org,.004); box(0,HY-.01,0,W,.03,.22,mat('#1A2840',.6),0); box(-HX+.01,0,0,.03,D,.22,mat('#1A2840',.6),0)
    for x in (-8.9,-5.9,-2.9,.1,3.1,6.1,8.9): box(x,HY-.03,0,.2,.1,H_,mat('#3A5075',.5),.02)
    for y in (-6.2,-3.1,0,3.1,6.2): box(-HX+.03,y,0,.1,.2,H_,mat('#3A5075',.5),.02)
    # loading dock with roller shutter
    box(-HX+.02,-4.3,0,.08,2.5,2.05,mat('#0F1A2C',.6),.01)
    for i in range(6): box(-HX+.07,-4.3,1.15+i*.15,.05,2.4,.135,steel,.02)
    for d in (-1.3,1.3): box(-HX+.08,-4.3+d,0,.12,.1,2.1,mat('#F5C518',.5),.02)
    # door and safety signs
    box(8.0,HY-.03,0,.95,.06,1.95,mat('#38517A',.4),.02); box(8.0,HY-.07,1.1,.6,.02,.5,mat('#9FE4F2',.1,emit=.6),.01); box(8.35,HY-.08,.95,.06,.05,.14,steel,.02); box(8.0,HY-.04,2.0,.7,.03,.16,mat('#2DD4A2',.4,emit=1.4),.01)
    # electrical panel, fire extinguisher, notice board
    box(-HX+.12,-1.9,.9,.18,.75,1.0,mat('#9AA9BF',.4,.4),.02)
    for q in range(3): sph(-HX+.22,-2.1+q*.2,1.72,.025,mat(('#2DD4A2','#F5C518','#2DD4A2')[q],.3,emit=4))
    cyl(-HX+.2,-2.75,.5,.09,.42,mat('#D7263D',.3,coat=.6),.03); cyl(-HX+.2,-2.75,.92,.03,.08,dkst)
with G('utilities'):   # lighting, cooling and air units
    for x in (-6.6,-3.2,.2,3.6,7.0): box(x,HY-.09,2.46,2.3,.09,.07,mat('#FFF1D6',.3,emit=9),.02)
    for y in (-3.9,-.6,2.7): box(-HX+.09,y,2.46,.09,2.0,.07,mat('#FFF1D6',.3,emit=9),.02)
    box(-1.05,HY-.2,1.62,1.15,.3,.36,white,.06); box(-1.05,HY-.36,1.68,.95,.02,.07,dkst,0)
def decal(s,n,x,y,c,rz=0,sz=.46):
    m=mat(c,.5,emit=.35); k=sz/.46; cyl(x,y,.062 if k==1 else .015,.36*k if k==1 else .22,.014,m,0,None,40); text(str(n),x,y,.08 if k==1 else .035,.46*k,mat('#0B1220',.5),(0,0,rz)); text(s,x+.55*k,y,.068 if k==1 else .02,sz,m,(0,0,rz),al='LEFT')
def zone(x0,x1,y0,y1,c,tint,g):
    with G(g):
        poly(rrect(x0,y0,x1,y1,.14),.05,.012,mat(tint,.35,noise=.2,scale=3,coat=.3)); m=mat(c,.4,emit=1.0)
        for a in (((x0+x1)/2,y0,x1-x0,.075),((x0+x1)/2,y1,x1-x0,.075),(x0,(y0+y1)/2,.075,y1-y0),(x1,(y0+y1)/2,.075,y1-y0)): box(a[0],a[1],.058,a[2],a[3],.012,m,0)
Z={'supply':(-8.55,-.7,-.55,6.0),'inbound':(-8.55,-4.4,-6.0,-1.25),'packaging':(-3.75,2.2,-6.0,-2.35),'utilities':(.3,8.65,2.45,6.0),'delivery':(3.0,8.65,-6.0,1.3),'staff':(-3.75,2.2,-1.95,-.95)}
zone(*Z['supply'],'#479BFF','#34507C','supply'); zone(*Z['inbound'],'#2DD4A2','#2F6458','supply'); zone(*Z['packaging'],'#9B87F5','#514A85','packaging'); zone(*Z['utilities'],'#22D3EE','#235F74','utilities'); zone(*Z['delivery'],'#FF7816','#8A4A1C','delivery')
with G('supply'): decal('INVENTORY',1,-7.9,-.12,'#6FB1FF')
with G('packaging'): decal('PICK AND PACK',2,-3.25,-5.62,'#B8A9FF')
with G('utilities'): decal('COLD',3,.8,2.95,'#5FE3F5')
with G('delivery'): decal('DISPATCH',4,3.55,-5.55,'#FFA260')
# ---- racks
def rack(x,y0,L,double=True):
    n=int(round(L/1.45)); 
    for i in range(n+1):
        for px in (-.4,.4): box(x+px,y0+i*L/n,.06,.07,.07,2.28,mat('#2F62B5',.4,.3),.01)
        for zz in (.5,1.2,1.9): box(x,y0+i*L/n,zz,.8,.03,.03,mat('#2F62B5',.4,.3),0)
    for lv in range(4):
        z=.2+lv*.56
        for px in (-.4,.4): box(x+px,y0+L/2,z-.07,.05,L,.08,org,.01)
        box(x,y0+L/2,z,.8,L-.06,.03,mat('#C9D3E0',.4,.6),0)
        for sd in (-1,1):
            y=y0+.12
            while y<y0+L-.2:
                if lv==3:
                    w=random.uniform(.44,.62)
                    if y+w<y0+L and random.random()<.86: carton(x+sd*.2,y+w/2,z+.03,.37,w*.94,random.uniform(.3,.44))
                    y+=w+.05; continue
                i=random.randrange(24); w=random.uniform(.17,.25); h=random.uniform(.28,.42); cnt=random.choice((2,3,3,4)); kind=random.random()
                for q in range(cnt):
                    if y+w>y0+L-.08: break
                    if kind<.7: pack(x+sd*.21,y+w/2,z+.03,w,.3,h,i,math.pi/2 if sd>0 else -math.pi/2)
                    elif kind<.85:
                        for r_ in (0,.13): bottle(x+sd*(.28-r_),y+w/2,z+.03,1.25,('#2DD4A2','#F5C518','#FB7185','#8A5A2B')[i%4],('#F8FAFC','#FF7816')[i%2])
                    else:
                        for r_ in (0,.14):
                            can(x+sd*(.29-r_),y+w/2,z+.03,1.2,('#FB7185','#479BFF','#F5C518','#2DD4A2')[i%4]); can(x+sd*(.29-r_),y+w/2,z+.24,1.2,('#FB7185','#479BFF','#F5C518','#2DD4A2')[i%4])
                    y+=w+.015
                y+=.04
with G('supply'):
    for x in (-7.75,-5.95,-4.15,-2.35): rack(x,.95,4.8)
    for i,x in enumerate((-7.75,-5.95,-4.15,-2.35)): box(x,.86,1.86,.62,.04,.3,mat('#0F1C33',.4),.02); text('ABCD'[i],x,.835,2.01,.24,mat('#FFFFFF',.4,emit=1),(math.pi/2,0,0))
# ---- inbound: pallets, pallet jack, crates, half-unloaded van stock
def pallet(x,y,layers,rz=0):
    for q in (-.42,0,.42): box(x,y+q,.06,1.15,.12,.09,ply,.01)
    for q in range(6): box(x-.48+q*.192,y,.15,.15,1.0,.03,ply,.005)
    for l in range(layers):
        for a in (-.28,.28):
            for b in (-.25,.25):
                if l<layers-1 or random.random()<.7: carton(x+a,y+b,.18+l*.42,.53,.47,.41)
with G('supply'):
    pallet(-7.7,-2.15,3); pallet(-6.25,-2.15,2); pallet(-7.75,-3.75,2)
    for k,(x,c) in enumerate(((-5.15,'#2DD4A2'),(-5.15,'#FF7816'))):
        for l in range(4-k): _obj(boxmesh(.7,.5,.24,.04,3),mat(c,.45),(x,-2.0-k*.75,.19+l*.25))
    # pallet jack
    box(-6.2,-4.85,.12,1.0,.14,.07,org,.02); box(-6.2,-4.55,.12,1.0,.14,.07,org,.02); box(-5.62,-4.7,.1,.2,.42,.36,org,.05); tube([(-5.56,-4.7,.4),(-5.3,-4.7,1.05)],.03,dkst); tube([(-5.3,-4.88,1.05),(-5.26,-4.7,1.12),(-5.3,-4.52,1.05)],.025,mat('#0E131C',.6)); cyl(-5.6,-4.7,.12,.09,.12,mat('#0E131C',.6),.01,(math.pi/2,0,0)); carton(-6.25,-4.7,.2,.7,.55,.45); carton(-6.25,-4.7,.65,.55,.45,.34)
    # rice sacks
    for q,(x,y) in enumerate(((-7.9,-5.35),(-7.35,-5.35),(-7.62,-5.35))): _obj(boxmesh(.55,.7,.2,.09,5),mat('#EDE4CC',.9,bump=.4,scale=40),(x,y,.17+(.2 if q==2 else 0)))
# ---- conveyor from racks to dispatch
with G('packaging'):
    bl=mat('#141B28',.65); box(-.1,-.35+.1,.06,6.3,.12,.42,dkst,.02)
    for px in (-3.0,-1.5,0,1.5,2.9): 
        for py in (-.5,.0): box(px,py,.06,.08,.08,.5,dkst,.01)
    box(-.05,-.25,.52,6.4,.72,.07,mat('#5C6F8F',.35,.6),.02); box(-.05,-.25,.585,6.3,.56,.02,bl,0)
    for i in range(22): box(-3.05+i*.285,-.25,.604,.012,.55,.004,mat('#33415A',.6),0)
    for i,(x,t) in enumerate(((-2.7,'c'),(-1.75,'b'),(-.8,'c'),(.15,'b'),(1.05,'b'),(1.95,'c'),(2.7,'b'))):
        carton(x,-.25,.61,.42,.38,.3) if t=='c' else bag(x,-.25,.61,.34)
# ---- packing counters
def counter(x,y,L):
    box(x,y,.06,L-.2,.74,.68,mat('#33466B',.5),.03); box(x,y,.74,L,.88,.06,mat('#E4EBF5',.3,coat=.4),.02); box(x,y-.375,.14,L-.3,.012,.5,mat('#425A88',.45),.01)
    for q in range(int(L/1.0)): box(x-L/2+.6+q*1.0,y-.385,.3,.5,.02,.05,steel,.01)
with G('packaging'):
    for y in (-3.05,-4.75):
        counter(-.75,y,5.2)
        for i,x in enumerate((-2.7,-1.35,.0,1.3)):
            box(x-.35,y+.28,.8,.05,.05,.32,steel,0); _obj(boxmesh(.5,.05,.34,.03,3),mat('#0D1626',.3),(x-.35,y+.24,1.24),0,(.12,0,0)); plane(x-.35,y+.212,1.243,.45,.28,mat('#FFFFFF',.3,emit=1.5,img='screen_wms.png'),(math.pi/2+.12,0,0)); box(x-.35,y+.02,.8,.36,.13,.02,mat('#1A2334',.5),.008)
            bag(x+.12,y-.05,.8,.33) if (i+int(y))%2 else carton(x+.12,y,.8,.36,.32,.28)
            pack(x+.42,y+.14,.8,.15,.1,.24,i*5+3); milk(x+.44,y-.18,.8,.85)
        cyl(1.72,y,.8,.1,.16,mat('#E9D9B8',.8),.01,(math.pi/2,0,0)); box(-3.2,y+.1,.8,.2,.26,.16,mat('#26324A',.4),.03)
# ---- cold storage
with G('utilities'):
    for i in range(5):
        x=1.25+i*1.6; box(x,5.55,.06,1.5,.8,2.12,mat('#E8EEF6',.3,.1,coat=.5),.05); box(x,5.17,.36,1.3,.05,1.6,mat('#C9F3FB',.2,emit=1.25),.01)
        for lv in range(4):
            z=.46+lv*.39; box(x,5.1,z-.02,1.28,.2,.02,steel,0)
            for j in range(7):
                if random.random()<.94:
                    xx=x-.54+j*.18; k=(i*3+lv)%4
                    if k==0: milk(xx,5.09,z,1.0)
                    elif k==1: bottle(xx,5.09,z,1.05,('#2DD4A2','#FB7185','#F5C518')[(j//3+i)%3])
                    elif k==2: can(xx,5.09,z,1.1,('#479BFF','#FF7816','#F4F7FB')[(j//3+lv)%3]); can(xx,5.09,z+.185,1.1,('#479BFF','#FF7816','#F4F7FB')[(j//3+lv)%3])
                    else: pack(xx,5.09,z,.155,.12,.26,(i*7+lv+j//2)%24)
        _obj(boxmesh(1.34,.02,1.64,.005,1),mat('#DDF7FF',.03,alpha=.13,coat=1),(x,4.96,1.17)); box(x,4.95,.34,.03,.03,1.64,steel,0); box(x+.09,4.93,.85,.03,.04,.6,steel,.01); box(x,5.13,2.02,1.3,.03,.11,mat('#0F2C44',.3),.01); box(x,5.11,2.055,.5,.02,.04,mat('#22D3EE',.3,emit=5),0)
    for i in range(3):
        x=3.3+i*1.95; box(x,3.55,.06,1.6,.8,.62,mat('#F2F6FB',.3,coat=.5),.08); box(x,3.55,.665,1.4,.62,.02,mat('#A8ECF8',.2,emit=.6),0)
        for j in range(5): pack(x-.52+j*.26,3.55+(.12 if j%2 else -.12),.5,.2,.14,.24,(i*4+j*3)%24)
        _obj(boxmesh(1.46,.68,.03,.01,1),mat('#DDF7FF',.03,alpha=.16,coat=1),(x,3.55,.79)); box(x,3.13,.12,1.3,.02,.06,mat('#22D3EE',.3,emit=2.5),0)
# ---- dispatch: handover counter, bag shelves, scooters
with G('delivery'):
    for r_,y in enumerate((.75,)):
        for px in (3.5,5.1,6.7,8.3):
            for py in (-.33,.33): box(px,y+py,.06,.07,.07,1.95,steel,.01)
        for lv in range(3):
            z=.3+lv*.6; box(5.9,y,z,4.85,.72,.045,white,.01)
            for i in range(9):
                if random.random()<.93: bag(3.85+i*.52,y,z+.045,.4)
    box(4.2,-1.0,.06,2.0,.62,.82,mat('#FF7816',.45,coat=.3),.05); box(4.2,-1.0,.88,2.1,.72,.05,mat('#EFF4FA',.3,coat=.4),.02); box(3.7,-.95,.93,.05,.05,.22,steel,0); _obj(boxmesh(.44,.04,.3,.02,2),mat('#0D1626',.3),(3.7,-.97,1.27)); plane(3.7,-.995,1.27,.4,.26,mat('#FFFFFF',.3,emit=1.5,img='screen_wms.png'),(math.pi/2,0,0)); bag(4.4,-1.0,.93,.36); bag(4.85,-1.0,.93,.36)
    for i in range(5): box(3.7+i*1.18,-4.95,.062,.05,1.5,.006,mat('#FFFFFF',.5,emit=.4),0); 
    for i,(x,c) in enumerate(((4.3,'#F4F7FB'),(5.48,'#479BFF'),(6.66,'#F4F7FB'),(7.84,'#2DD4A2'))): scooter(x,-4.35,.06,math.radians(-90),c,1.0)
    scooter(6.95,-1.75,.06,math.radians(-28),'#FB7185',1.0)
# ---- staff desk and people. People belong to the staff group and to the zone they work in
with G('staff'):
    box(-1.9,-1.45,.06,1.7,.6,.66,mat('#2C3E60',.5),.03); box(-1.9,-1.45,.72,1.8,.7,.05,mat('#D9B27C',.5,noise=.3,scale=5),.02)
    for q in (-2.3,-1.6): _obj(boxmesh(.5,.04,.32,.02,2),mat('#0D1626',.3),(q,-1.32,1.05)); plane(q,-1.345,1.05,.46,.28,mat('#FFFFFF',.3,emit=1.5,img='screen_wms.png'),(math.pi/2,0,0)); box(q,-1.32,.77,.05,.05,.14,steel,0)
    text('5  STAFF DESK',-.85,-1.45,.07,.34,mat('#F5C518',.5,emit=.8),al='LEFT')
with G('rent'): decal('INFRASTRUCTURE',6,-8.35,-6.5,'#D5DEEC',0,.3)
PE=[(-2.6,-3.85,0,'pack','packaging',None),(-1.2,-3.85,0,'pack','packaging',None),(.2,-3.85,math.pi,'pack','packaging',None),(-2.0,-5.45,0,'pack','packaging',None),(.6,-5.45,0,'pack','packaging',None),(-1.9,-2.0,0,'pack','',None),
    (-6.85,1.4,1.2,'reach','supply',None),(-5.05,2.9,-1.2,'stand','supply','tablet'),(-3.25,1.9,1.4,'reach','supply','box'),(-1.35,.35,-1.2,'walk','supply','bag'),(-5.35,-3.9,1.8,'stand','supply',None),(-7.0,-3.1,.6,'stand','supply','tablet'),
    (6.0,-1.05,2.6,'walk','delivery','bag'),(4.2,-.15,math.pi,'pack','delivery',None),(8.05,-2.9,.7,'stand','delivery','bag'),(4.9,-2.75,2.8,'walk','delivery','bag'),(2.3,4.4,.1,'reach','utilities',None),(6.9,2.75,.2,'stand','utilities','tablet')]
for x,y,rz,po,g,h in PE:
    with G('staff'+('+'+g if g else '')): worker(x,y,.06,rz,random.choice(('#FF7816','#FF7816','#FF7816','#22D3EE')),random.choice(('#FF7816','#F4F7FB')),po,1.12,hold=h)
with G('packaging+staff'): pass
lights(1.35,12); 
if __name__=='__main__':
    pct=int(sys.argv[1]); spp=int(sys.argv[2]); vs=sys.argv[3].split(','); print('objects',len(bpy.data.objects))
    if 'save' in sys.argv:
        camera(**VIEWS['iso']); P=M3D; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+'premium_dark_store.blend',compress=True); glb(P+'premium_dark_store.glb'); sys.exit()
    for v in vs:
        for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
        camera(**VIEWS[v]); t=time.time()
        if v in('iso','top'): fit(.012)
        if 'nomain' not in sys.argv: render(RAW+f'store_{v}.png',spp,pct); print(v,'T',time.time()-t,flush=True)
        if 'mask' in sys.argv: masks(ZN,RAW+f'store_{v}_m_{{}}.png',pct); print(v,'M',time.time()-t,flush=True)
