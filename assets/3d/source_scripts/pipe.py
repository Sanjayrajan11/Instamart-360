import os as _os; M3D=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))+'/'; RAW=M3D+'Raw_Renders/'; _os.makedirs(RAW,exist_ok=True)
from kit import *; from kit import _obj; import json,time
random.seed(5); reset()
C={'src':'#479BFF','py':'#22D3EE','sql':'#2DD4A2','pq':'#9B87F5','bi':'#FF7816'}; ZN=list(C)
org=mat('#FF7816',.35,coat=.5); steel=mat('#C3CDDB',.22,.95); dk=mat('#1B2C47',.35,noise=.15,scale=3,coat=.5); navy=mat('#0E1A2E',.3,coat=.6); white=mat('#EEF3FA',.4,coat=.3)
S=4.6; q=S/math.sqrt(2)*1.0   # stages sit on the screen-horizontal diagonal
POS=[(-2*q+i*q, -(-2*q+i*q)*-1) for i in range(5)]
POS=[((i-2)*q,(i-2)*q) for i in range(5)]
def base(x,y,c,g):
    with G(g):
        poly([(x+a,y+b) for a,b in rrect(-1.5,-1.5,1.5,1.5,.42)],-.5,.36,mat('#101C31',.3,coat=.6),.05); poly([(x+a,y+b) for a,b in rrect(-1.44,-1.44,1.44,1.44,.4)],-.14,.045,mat(c,.4,emit=2.2)); poly([(x+a,y+b) for a,b in rrect(-1.5,-1.5,1.5,1.5,.42)],-.095,.115,dk,.03)
        ln=mat('#3A557F',.5,emit=.12)
        for i in range(-2,3): box(x+i*.52,y,.02,.012,2.9,.004,ln,0); box(x,y+i*.52,.02,2.9,.012,.004,ln,0)
def gear(x,y,z,r,h,m,n=12,rot=None,hub=None):
    pts=[]
    for i in range(n*4): a=2*math.pi*i/(n*4); k=r*(1.0 if i%4 in(1,2) else .8); pts.append((k*math.cos(a),k*math.sin(a)))
    def f():
        poly(pts,0,h,m,.012,2); cyl(0,0,h-.005,r*.42,.03,hub or steel,.01); cyl(0,0,h+.02,r*.16,.03,navy,0)
    e=join_move(f,x,y,z)
    if rot: e.rotation_euler=rot
    return e
# floor grid shared by the whole platform
with G('floor'):
    pass
for (x,y),k in zip(POS,ZN): base(x,y,C[k],k)
# connectors: lit rails and chevrons between stages
for i in range(4):
    (x0,y0),(x1,y1)=POS[i],POS[i+1]; a=(x0+1.5*.98,y0+.55); 
    with G('link'):
        L=0; mx,my=(x0+x1)/2,(y0+y1)/2
        # an L-shaped channel keeps to the isometric axes
        pth=[(x0+1.48,y0+.55),(x0+q*.5+.66,y0+.55),(x0+q*.5+.66,y1-1.48)]
        for off,m,w,z in ((0,mat('#142339',.35,coat=.5),.62,-.28),(0,mat('#0A1322',.4),.46,-.17)):
            (ax,ay),(bx,by),(cx,cy)=pth
            box((ax+bx)/2,ay,z,abs(bx-ax)+w,w,.12,m,.03); box(bx,(by+cy)/2,z,w,abs(cy-by)+w*.0,.12,m,.03)
        glow=mat('#FF5E00',.4,emit=1.5)
        for d in (-.12,.12): 
            tube([(ax,ay+d,-.045),(bx-d*1,ay+d,-.045),(bx-d,cy,-.045)],.018,glow,bez=False)
        for t in (.35,.75): 
            px=ax+(bx-ax)*t; poly([(px-.1,ay-.1),(px+.02,ay-.1),(px+.12,ay),(px+.02,ay+.1),(px-.1,ay+.1),(px,ay)],-.05,.03,mat('#FF6A0A',.4,emit=1.1))
        for t in (.4,.85):
            py_=by+(cy-by)*t; poly([(bx-.1,py_-.1),(bx,py_),(bx+.1,py_-.1),(bx+.1,py_+.02),(bx,py_+.12),(bx-.1,py_+.02)],-.05,.03,mat('#FF6A0A',.4,emit=1.1))
# ---- 1 sources
x,y=POS[0]
with G('src'):
    for i in range(3):
        rot=(math.radians(76),0,math.radians(8*i-4)); a,b=x-.95+i*.36,y+.62-i*.38
        o=_obj(boxmesh(.82,1.08,.05,.02,3),white,(a,b,.62),0,rot); p=plane(a,b-.0,.62,.76,1.0,mat('#FFFFFF',.5,img='doc.png'),rot); p.location=Vector((a,b,.62))+Matrix.Rotation(rot[2],3,'Z')@Matrix.Rotation(rot[0],3,'X')@Vector((0,0,.028))
    cw=mat('#DDEBFF',.35,coat=.3)
    for dx,dy,dz,r_ in ((-.42,0,0,.3),(0,.02,.16,.42),(.42,0,.02,.32),(.12,-.12,-.06,.3),(-.16,-.1,-.05,.28)): sph(x+.55+dx*.95,y+.72+dy,1.82+dz,r_,cw,(1,.8,.9))
    _obj(boxmesh(1.25,.42,.3,.14,5),cw,(x+.55,y+.72,1.64)); 
    for d in (-.25,.05,.35): tube([(x+.55+d,y+.72,1.45),(x+.55+d,y+.72,.42)],.012,mat('#7FC4FF',.4,emit=2.5),bez=False)
    # API hub
    def hexa(): poly([(.46*math.cos(math.radians(60*i+30)),.46*math.sin(math.radians(60*i+30))) for i in range(6)],0,.2,mat('#1D5FB8',.3,coat=.7),.04); text('API',0,0,.215,.32,mat('#FFFFFF',.4,emit=.9),(0,0,math.radians(45)),.01)
    join_move(hexa,x+.62,y-.72,.02); 
    for a in (0,60,120,180,240,300):
        ax,ay=x+.62+.72*math.cos(math.radians(a+30)),y-.72+.72*math.sin(math.radians(a+30))
        if abs(ax-x)<1.45 and abs(ay-y)<1.45: tube([(x+.62+.44*math.cos(math.radians(a+30)),y-.72+.44*math.sin(math.radians(a+30)),.08),(ax,ay,.08)],.02,steel,bez=False); sph(ax,ay,.1,.075,mat('#7FC4FF',.3,emit=1.6))
    # structured dataset tiles
    for i in range(3):
        for j in range(3): _obj(boxmesh(.17,.17,.12,.03,3),mat(('#FF7816','#22D3EE','#2DD4A2','#F4F7FB')[(i*2+j)%4],.35,coat=.4),(x-.98+i*.2,y-1.02+j*.2,.09+.0*(i+j)))
# ---- 2 python processing
x,y=POS[1]
with G('py'):
    _obj(boxmesh(1.7,1.7,.34,.12,5),mat('#24476E',.28,.35,coat=.6),(x,y,.2)); _obj(boxmesh(1.44,1.44,.3,.1,5),mat('#16304F',.3,.4,coat=.6),(x,y,.5)); poly([(x+a,y+b) for a,b in rrect(-.76,-.76,.76,.76,.12)],.36,.03,mat('#22D3EE',.3,emit=2.6))
    for s_ in (-1,1):
        for i in range(6):
            _obj(boxmesh(.06,.24,.06,.015,2),steel,(x-.62+i*.25,y+s_*.96,.12)); _obj(boxmesh(.24,.06,.06,.015,2),steel,(x+s_*.96,y-.62+i*.25,.12))
    _obj(boxmesh(1.02,1.02,.1,.06,4),mat('#0B1D33',.15,coat=1),(x,y,.69)); text('</>',x,y,.745,.62,mat('#6BE9FA',.3,emit=3),(0,0,math.radians(45)),.02)
    def g1(): gear(0,0,0,.42,.13,mat('#FF7816',.3,.25,coat=.6),12); 
    e=join_move(g1,x-.62,y+.98,1.25); e.rotation_euler=(math.radians(82),0,math.radians(0)); 
    def g2(): gear(0,0,0,.3,.12,mat('#C3CDDB',.22,.95),10)
    e=join_move(g2,x+.06,y+.98,1.5); e.rotation_euler=(math.radians(82),0,0)
    _obj(boxmesh(1.5,.1,.3,.03,2),mat('#24476E',.3,.4),(x-.25,y+1.06,.45)); 
    for i in range(3):   # validation lights and ticks
        def tick(): cyl(0,0,0,.17,.07,mat('#2DD4A2',.3,coat=.6),.02); tube([(-.075,0,.085),(-.02,-.06,.085),(.085,.065,.085)],.02,mat('#FFFFFF',.4,emit=.8),bez=False,res=2)
        join_move(tick,x-.75+i*.0+(-.45 if i==9 else 0)+i*.42,y-1.18,.05,math.radians(45))
# ---- 3 database
x,y=POS[2]
with G('sql'):
    met=mat('#8FB3C9',.25,.85,noise=.1,scale=20); cap=mat('#D9E6F2',.2,.75,coat=.4); cyl(x,y,.02,1.12,.1,navy,.03,None,64)
    for i in range(4):
        z=.14+i*.5; cyl(x,y,z,1.0,.4,met,.06,None,72); cyl(x,y,z+.4,.93,.1,mat('#22D3EE',.3,emit=3.2),0,None,72); cyl(x,y,z+.06,1.012,.05,mat('#5B7F99',.3,.8),0,None,72)
        for j in range(5):
            a=math.radians(-78+j*11); rx,ry=x+1.005*math.cos(a),y+1.005*math.sin(a); sph(rx,ry,z+.25,.035,mat(('#2DD4A2','#2DD4A2','#F5C518','#2DD4A2','#22D3EE')[(j+i)%5],.3,emit=6))
        a=math.radians(-20); _obj(boxmesh(.05,.42,.14,.02,2),mat('#0D2137',.3),(x+1.0*math.cos(a),y+1.0*math.sin(a),z+.24),a)
        for t in range(4): a2=a-.13+t*.087; _obj(boxmesh(.03,.05,.08,.008,1),mat('#22D3EE',.3,emit=2.2),(x+1.03*math.cos(a2),y+1.03*math.sin(a2),z+.24),a2)
    cyl(x,y,2.12,.96,.1,cap,.04,None,72); cyl(x,y,2.22,.62,.03,mat('#0D2137',.3),.01,None,64); text('SQL',x,y,2.262,.52,mat('#6BE9FA',.3,emit=2.5),(0,0,math.radians(45)),.012)
# ---- 4 power query
x,y=POS[3]
with G('pq'):
    pm=mat('#8E79F2',.18,coat=1); gl=mat('#C8BEFF',.12,coat=1)
    fy=.15
    bm=bmesh.new()
    def ring(r,z): return [(r*math.cos(2*math.pi*i/64),r*math.sin(2*math.pi*i/64),z) for i in range(64)]
    prof=[(1.02,2.0),(1.05,1.94),(1.0,1.84),(.36,1.12),(.24,1.02),(.24,.7),(.2,.7),(.2,1.0),(.32,1.1),(.95,1.86),(1.02,2.0)]
    vs=[[bm.verts.new(p) for p in ring(r_,z)] for r_,z in prof[:-1]]
    for a_ in range(len(vs)):
        b_=(a_+1)%len(vs)
        for i in range(64): bm.faces.new((vs[a_][i],vs[a_][(i+1)%64],vs[b_][(i+1)%64],vs[b_][i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('fun'); bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]
    _obj(me,pm,(x-.1,y+fy,.12)); tor(x-.1,y+fy,2.1,1.03,.035,mat('#E4DEFF',.25,emit=.8))
    for px,py_ in ((-.75,-.75),(.75,-.75),(.75,.75),(-.75,.75)): tube([(x-.1+px*.98,y+fy+py_*.98,.03),(x-.1+px*.62,y+fy+py_*.62,1.5)],.035,steel,bez=False)
    cs=['#FF7816','#22D3EE','#2DD4A2','#FB7185','#F5C518','#F4F7FB']
    for i in range(16):   # raw blocks above the filter
        a=random.uniform(0,6.28); r_=random.uniform(.05,.62); sz=random.uniform(.15,.25); _obj(boxmesh(sz,sz,sz,.035,3),mat(cs[i%6],.35,coat=.5),(x-.1+r_*math.cos(a),y+fy+r_*math.sin(a),2.12+random.uniform(0,.42)),0,(random.random()*2,random.random()*2,random.random()*2))
    _obj(boxmesh(.72,2.5,.1,.04,3),mat('#2A2350',.35,coat=.4),(x-.1,y-.25,.09))
    for i in range(4):    # clean, ordered blocks leave on a tray
        _obj(boxmesh(.3,.3,.3,.05,4),mat(('#9B87F5','#22D3EE','#2DD4A2','#FF7816')[i],.3,coat=.6),(x-.1,y+.05-i*.42,.3))
    for i in range(3): _obj(boxmesh(.5,.05,.09-.0*i,.02,2),mat('#E4DEFF',.3,emit=1.2),(x+1.05-i*.0,y-.95+i*.17,.1),0) if False else None
# ---- 5 power bi
x,y=POS[4]
with G('bi'):
    ang=math.radians(12); R=Matrix.Rotation(0,3,'Z'); tilt=math.radians(80)
    _obj(boxmesh(1.0,.62,.07,.03,4),mat('#2A3D5C',.25,.5,coat=.5),(x,y+.35,.06)); _obj(boxmesh(.16,.12,.75,.03,3),mat('#2A3D5C',.25,.5),(x,y+.48,.42))
    c=Vector((x,y+.36,1.42)); rot=(tilt,0,0); _obj(boxmesh(2.36,1.52,.12,.07,5),mat('#111C30',.25,.3,coat=.8),c,0,rot); p=plane(0,0,0,2.2,1.36,mat('#FFFFFF',.35,emit=1.25,img='screen_bi.png'),rot); p.location=c+Matrix.Rotation(tilt,3,'X')@Vector((0,0,.064))
    for i,h in enumerate((.32,.5,.42,.72,.95)): _obj(boxmesh(.24,.24,h,.035,3),mat('#FF7816',.28,coat=.7) if i!=4 else mat('#FFA04D',.28,coat=.7,emit=.35),(x-.95+i*.36,y-.72,.03+h/2))
    tube([(x-.95+i*.36,y-.72,h+.2) for i,h in enumerate((.32,.5,.42,.72,.95))],.028,mat('#22D3EE',.3,emit=2.6)); 
    for i,h in enumerate((.32,.5,.42,.72,.95)): sph(x-.95+i*.36,y-.72,h+.2,.055,mat('#F8FAFC',.3,emit=.8))
    _obj(cylmesh(.36,.12,.36,.03,48),mat('#22D3EE',.3,coat=.6),(x+1.08,y-.98,.1)) ; _obj(cylmesh(.2,.13,.2,.02,48),navy,(x+1.08,y-.98,.105))
lights(1.25,24)
if __name__=='__main__':
    pct=int(sys.argv[1]); spp=int(sys.argv[2]); print('objects',len(bpy.data.objects)); camera((0,0,.8),27,45,33,(2600,560)); fit(.008); t=time.time()
    if 'save' in sys.argv:
        P=M3D; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=P+'premium_data_pipeline.blend',compress=True); glb(P+'premium_data_pipeline.glb'); sys.exit()
    render(RAW+'pipe.png',spp,pct); print('T',time.time()-t)
    if 'mask' in sys.argv: masks(ZN,RAW+'pipe_m_{}.png',pct); print('M',time.time()-t)
