"""Shared 3D design kit for the Instamart 360 models: one camera, one light rig, one material set."""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=HERE+"/tex/"; FNT="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
def H(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)/255>.04045 else int(h[i:i+2],16)/255/12.92 for i in (1,3,5))+(1,)
M={}; MESH={}; GROUP=[None]
class G:
    def __init__(s,n): s.n=n
    def __enter__(s): s.o=GROUP[0]; GROUP[0]=s.n
    def __exit__(s,*a): GROUP[0]=s.o
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); M.clear(); MESH.clear()
def mat(hexc,rough=.5,metal=0,emit=0,alpha=1,noise=0,bump=0,scale=8,coat=0,trans=0,img=None,name=None):
    k=(hexc,rough,metal,emit,alpha,noise,bump,scale,coat,trans,img)
    if k in M: return M[k]
    m=bpy.data.materials.new(name or f"m{len(M)}_{hexc}"); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=H(hexc); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    if emit: I['Emission Color'].default_value=H(hexc); I['Emission Strength'].default_value=emit
    if alpha<1: I['Alpha'].default_value=alpha
    if coat: I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.12
    if trans: I['Transmission Weight'].default_value=trans; I['IOR'].default_value=1.3
    if img:
        n=t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(TEX+img,check_existing=True); t.links.new(n.outputs[0],I['Base Color'])
        if emit: t.links.new(n.outputs[0],I['Emission Color'])
    if noise or bump:
        c=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6; t.links.new(c.outputs['Object'],n.inputs['Vector'])
        if noise and not img:
            x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='OVERLAY'; x.inputs['Factor'].default_value=noise; x.inputs[6].default_value=H(hexc); t.links.new(n.outputs[0],x.inputs[7]); t.links.new(x.outputs[2],I['Base Color'])
        if noise:
            r=t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=max(.03,rough-.12); r.inputs['To Max'].default_value=min(1,rough+.12); t.links.new(n.outputs[0],r.inputs['Value']); t.links.new(r.outputs[0],I['Roughness'])
        if bump:
            u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.02; t.links.new(n.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],I['Normal'])
    M[k]=m; return m
def _obj(me,m,loc,rz=0,rot=None,scale=None,name='o'):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot or (0,0,rz)
    if scale: o.scale=scale
    if GROUP[0]: o['g']=GROUP[0]
    if m is not None:
        if not me.materials: me.materials.append(None)
        o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m
    return o
def _smooth(me):
    for p in me.polygons: p.use_smooth=True
def boxmesh(sx,sy,sz,bev,seg):
    k=('b',round(sx,3),round(sy,3),round(sz,3),round(bev,3),seg)
    if k in MESH: return MESH[k]
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    bev=min(bev,min(sx,sy,sz)*.48)
    if bev>0: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=seg,profile=.7,affect='EDGES')
    me=bpy.data.meshes.new('box'); bm.to_mesh(me); bm.free()
    if bev>0:
        _smooth(me)
        for p in me.polygons:
            if max(abs(c) for c in p.normal)>.999: p.use_smooth=False
    MESH[k]=me; return me
def box(x,y,z,sx,sy,sz,m,bev=.02,rz=0,seg=2,rot=None): return _obj(boxmesh(sx,sy,sz,bev,seg),m,(x,y,z+sz/2),rz,rot)
def cylmesh(r,h,r2,bev,v):
    k=('c',round(r,3),round(h,3),round(r2,3),round(bev,3),v)
    if k in MESH: return MESH[k]
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=v,radius1=r,radius2=r2,depth=h)
    if bev>0: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6],offset=min(bev,h*.45,max(r,r2)*.45),segments=3,profile=.7,affect='EDGES')
    me=bpy.data.meshes.new('cyl'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=abs(p.normal.z)<.999
    MESH[k]=me; return me
def cyl(x,y,z,r,h,m,bev=0,rot=None,v=32,r2=None): return _obj(cylmesh(r,h,r if r2 is None else r2,bev,v),m,(x,y,z+h/2 if rot is None else z),0,rot)
def sph(x,y,z,r,m,s=(1,1,1),rot=None):
    k=('s',)
    if k not in MESH:
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=1); me=bpy.data.meshes.new('sph'); bm.to_mesh(me); bm.free(); _smooth(me); MESH[k]=me
    return _obj(MESH[k],m,(x,y,z),0,rot,(r*s[0],r*s[1],r*s[2]))
def tube(pts,r,m,cyc=False,res=5,bez=True):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True
    if bez:
        s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=cyc
        for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    else:
        s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=cyc
        for p,q in zip(s.points,pts): p.co=(*q,1)
    c.materials.append(m); return _obj(c,None,(0,0,0))
def tor(x,y,z,R,r,m,rot=(0,0,0)):
    k=('t',round(R,3),round(r,3))
    if k not in MESH:
        bm=bmesh.new(); A,B=44,14; V=[[bm.verts.new(((R+r*math.cos(b*2*math.pi/B))*math.cos(a*2*math.pi/A),(R+r*math.cos(b*2*math.pi/B))*math.sin(a*2*math.pi/A),r*math.sin(b*2*math.pi/B))) for b in range(B)] for a in range(A)]
        for a in range(A):
            for b in range(B): bm.faces.new((V[a][b],V[(a+1)%A][b],V[(a+1)%A][(b+1)%B],V[a][(b+1)%B]))
        me=bpy.data.meshes.new('tor'); bm.to_mesh(me); bm.free(); _smooth(me); MESH[k]=me
    return _obj(MESH[k],m,(x,y,z),0,rot)
def poly(pts,z,h,m,bev=0,seg=3):
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y,z)) for x,y in pts]); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,0,h),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6],offset=bev,segments=seg,profile=.7,affect='EDGES')
    me=bpy.data.meshes.new('poly'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=abs(p.normal.z)<.99 and abs(p.normal.z)>.01
    return _obj(me,m,(0,0,0))
def rrect(x0,y0,x1,y1,r,n=10):
    o=[]
    for cx,cy,a in ((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)): o+=[(cx+r*math.cos(math.radians(a+90*i/n)),cy+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]
    return o
def text(s,x,y,z,size,m,rot=(0,0,0),ext=.004,al='CENTER',bev=0):
    c=bpy.data.curves.new('tx','FONT'); c.body=s; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.align_x=al; c.align_y='CENTER'; c.font=bpy.data.fonts.load(FNT,check_existing=True); c.materials.append(m)
    return _obj(c,None,(x,y,z),0,rot)
def plane(x,y,z,sx,sy,m,rot=(0,0,0)):
    """Flat picture with UVs, facing +Z before rotation."""
    k=('pl',)
    if k not in MESH:
        me=bpy.data.meshes.new('pl'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[],[(0,1,2,3)]); u=me.uv_layers.new(); 
        for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
        MESH[k]=me
    return _obj(MESH[k],m,(x,y,z),0,rot,(sx,sy,1))
def packmesh():
    """Unit carton. The two long faces carry the printed design, the other faces take its plain edge colour."""
    k=('pack',)
    if k in MESH: return MESH[k]
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); u=bm.loops.layers.uv.new()
    for f in bm.faces:
        n=f.normal
        for l in f.loops:
            c=l.vert.co
            if abs(n.y)>.9: l[u].uv=((c.x+.5) if n.y<0 else (.5-c.x),c.z+.5)
            elif abs(n.x)>.9: l[u].uv=((c.y+.5) if n.x>0 else (.5-c.y),c.z+.5)
            else: l[u].uv=(.03+.02*(c.x+.5),.95+.02*(c.y+.5))
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.03,segments=2,profile=.7,affect='EDGES'); me=bpy.data.meshes.new('pack'); bm.to_mesh(me); bm.free(); _smooth(me)
    for p in me.polygons:
        if max(abs(c) for c in p.normal)>.999: p.use_smooth=False
    MESH[k]=me; return me
def pack(x,y,z,sx,sy,sz,i,rz=0): return _obj(packmesh(),mat('#FFFFFF',.42,img=f"pack{i%24:02d}.png",coat=.25),(x,y,z+sz/2),rz,None,(sx,sy,sz))
def carton(x,y,z,sx,sy,sz,rz=0): return _obj(packmesh(),mat('#C79A68',.85,img="carton.png",bump=.15,scale=40),(x,y,z+sz/2),rz,None,(sx,sy,sz))
def bag(x,y,z,s=.36,rz=0,h=None):
    h=h or s*1.15; _obj(packmesh(),mat('#FF7816',.55,img="bag.png"),(x,y,z+h/2),rz,None,(s,s*.8,h))
    c,q=math.cos(rz),math.sin(rz); w=s*.2; tube([(x-w*c,y-w*q,z+h-.01),(x-w*.8*c,y-w*.8*q,z+h+s*.26),(x+w*.8*c,y+w*.8*q,z+h+s*.26),(x+w*c,y+w*q,z+h-.01)],s*.035,mat('#FFE3CC',.6),res=2)
def bottle(x,y,z,s,c,cap='#F8FAFC'):
    b=mat(c,.18,coat=.4); cyl(x,y,z,.07*s,.2*s,b,.015*s,v=18); cyl(x,y,z+.2*s,.07*s,.06*s,b,0,v=18,r2=.03*s); cyl(x,y,z+.255*s,.032*s,.05*s,mat(cap,.4),0,v=14); cyl(x,y,z+.06*s,.0715*s,.09*s,mat('#F4F7FB',.5),0,v=18)
def can(x,y,z,s,c): cyl(x,y,z,.06*s,.17*s,mat(c,.25,.3,coat=.3),.008*s,v=18); cyl(x,y,z+.168*s,.054*s,.006*s,mat('#C9D3E0',.25,.9),0,v=18)
def milk(x,y,z,s):
    m=mat('#F6FAFF',.45,img="pack11.png"); _obj(packmesh(),m,(x,y,z+.13*s),0,None,(.13*s,.13*s,.26*s)); w=mat('#E6EEF9',.45)
    me=MESH.get(('roof',))
    if not me: me=bpy.data.meshes.new('roof'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),(-.5,0,.6),(.5,0,.6)],[],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0)]); MESH[('roof',)]=me
    _obj(me,w,(x,y,z+.26*s),0,None,(.128*s,.128*s,.12*s))
def join_move(fn,x,y,z,rz=0,s=1.0):
    """Builds a part at the origin, then parents it to an empty so that it can be placed and rotated as one."""
    old=set(bpy.data.objects); fn(); new=[o for o in bpy.data.objects if o not in old]
    e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.location=(x,y,z); e.rotation_euler[2]=rz; e.scale=(s,s,s); return e
def worker(x,y,z=0,rz=0,vest='#FF7816',cap='#FF7816',pose='stand',s=1.0,skin=None,hold=None):
    sk=mat(skin or random.choice(('#8D5A3B','#B07A52','#C99268','#6F4630')),.55); v=mat(vest,.7,bump=.2,scale=60); tr=mat('#26324A',.8); sh=mat('#10151F',.5); shirt=mat('#E9EEF6',.75); refl=mat('#F2F6C8',.3,emit=.25); hair=mat('#1B1410',.7)
    def f():
        st=.09 if pose!='walk' else .17
        for d,o in ((-.085,-st*.6),(.085,st*.6)):
            q=o if pose=='walk' else 0
            tube([(d,0,.56),(d,q*.5,.32),(d,q,.07)],.062,tr,res=4); sph(d,q+.045,.04,.07,sh,(.85,1.5,.62))
        _obj(boxmesh(.36,.22,.44,.1,5),v,(0,0,.77)); _obj(boxmesh(.30,.20,.12,.05,4),tr,(0,0,.56))
        for zz in (.7,.84): _obj(boxmesh(.368,.228,.03,.012,2),refl,(0,0,zz))
        for d in (-1,1):
            a=(d*.19,0,.94)
            if pose=='pack' or hold: b,c=(d*.25,.12,.76),(d*.13,.3,.79)
            elif pose=='reach': b,c=(d*.24,.16,1.0),(d*.16,.36,1.12)
            elif pose=='walk': b,c=(d*.25,-d*.08,.74),(d*.24,-d*.02+.08*d,.56)
            else: b,c=(d*.26,.02,.74),(d*.24,.08,.56)
            m_=tuple((p+q)/2 for p,q in zip(a,b)); tube([a,m_,b],.056,shirt if vest!='#E9EEF6' else v,res=4); tube([b,c],.043,sk,res=4); sph(*c,.05,sk)
        cyl(0,0,.97,.05,.09,sk,v=16); sph(0,.005,1.14,.115,sk,(.92,1,1.12)); sph(0,-.015,1.175,.118,hair if not cap else mat(cap,.5),(.98,1.02,.9)); 
        if cap: _obj(cylmesh(.1,.02,.1,.008,24),mat(cap,.5),(0,.1,1.17))
        else: pass
        if hold=='bag': bag(0,.36,.64,.26)
        if hold=='box': carton(0,.4,.68,.34,.28,.24)
        if hold=='tablet': _obj(boxmesh(.24,.03,.17,.01,2),mat('#0E1726',.3),(0,.33,.86),0,(-.7,0,0)); _obj(boxmesh(.21,.004,.14,.001,1),mat('#22D3EE',.3,emit=1.6),(0,.316,.872),0,(-.7,0,0))
    return join_move(f,x,y,z,rz,s)
def scooter(x,y,z,rz=0,body='#F4F7FB',s=1.0,rider=False):
    b=mat(body,.22,coat=.8); blk=mat('#0E131C',.6); st=mat('#C3CDDB',.22,.95); seat=mat('#1A1F2B',.7,bump=.3,scale=30)
    def f():
        for px in (-.62,.66):
            tor(px,0,.205,.15,.058,blk,(math.pi/2,0,0)); cyl(px,0,.205,.1,.06,st,.01,(math.pi/2,0,0),24); cyl(px,0,.205,.035,.1,blk,.005,(math.pi/2,0,0),16)
            for q in range(5): a=q*2*math.pi/5; _obj(boxmesh(.17,.066,.022,.006,2),st,(px+.055*math.cos(a),0,.205+.055*math.sin(a)),0,(0,-a,0))
        _obj(boxmesh(.62,.27,.07,.03,4),b,(.12,0,.27)); _obj(boxmesh(.5,.22,.02,.008,2),blk,(.12,0,.312))
        _obj(boxmesh(.78,.29,.3,.12,6),b,(-.46,0,.47),0,(0,.1,0)); _obj(boxmesh(.36,.3,.12,.05,4),mat('#26324A',.4),(-.44,0,.32))
        _obj(boxmesh(.66,.26,.1,.05,5),seat,(-.38,0,.655),0,(0,.06,0))
        _obj(boxmesh(.09,.34,.62,.045,5),b,(.45,0,.58),0,(0,-.28,0)); _obj(boxmesh(.26,.16,.08,.04,4),b,(.66,0,.39),0,(0,.1,0))
        tube([(.63,0,.24),(.52,0,.62),(.42,0,.96)],.03,st,res=4); _obj(boxmesh(.16,.24,.15,.05,5),b,(.42,0,.98)); tube([(.36,-.3,1.04),(.42,-.12,1.02),(.42,.12,1.02),(.36,.3,1.04)],.02,blk,res=3)
        sph(.5,0,.98,.06,mat('#FFF6D8',.15,emit=5),(.5,1,1)); _obj(boxmesh(.03,.16,.05,.01,2),mat('#FF3B30',.3,emit=2),(-.86,0,.5))
        for d in (-1,1): tube([(.4,d*.2,1.03),(.4,d*.25,1.2)],.009,st,res=2); sph(.4,d*.25,1.22,.05,blk,(.4,1.1,.8))
        _obj(packmesh(),mat('#FF7816',.55,img="bag.png"),(-.66,0,.98),math.pi/2,None,(.5,.46,.5)); _obj(boxmesh(.49,.53,.05,.02,3),mat('#E9640A',.5),(-.66,0,1.24)); tube([(-.86,.16,.72),(-.86,-.16,.72)],.015,st,res=2)
        cyl(-.3,.2,.27,.035,.4,st,.01,(0,math.pi/2,0),16)
    e=join_move(f,x,y,z,rz,s)
    return e
def tree(x,y,z,s=1.0,c=None):
    cyl(x,y,z,.045*s,.42*s,mat('#6B4A2F',.9,bump=.4,scale=20),0,v=10,r2=.03*s); cs=c or random.choice(('#2F7D4F','#3B8F57','#2A6B47','#4C9A55'))
    lf=mat(cs,.85,noise=.6,bump=.8,scale=14)
    for i in range(6): a=i*1.05+random.random(); r=.13*s*(1 if i else 0); sph(x+r*math.cos(a),y+r*math.sin(a),z+(.55+.09*(i%3))*s,.2*s*random.uniform(.8,1.1),lf)
def platform(W,D,z=-.62,col='#101C31',rim='#FF7816',r=.9):
    poly(rrect(-W/2,-D/2,W/2,D/2,r),z,.42,mat(col,.32,noise=.15,scale=3,coat=.5),.07); poly(rrect(-W/2+.12,-D/2+.12,W/2-.12,D/2-.12,r*.9),z+.42,.06,mat(rim,.4,emit=2.4)); poly(rrect(-W/2+.02,-D/2+.02,W/2-.02,D/2-.02,r),z+.48,.14,mat('#1B2C47',.35,noise=.15,scale=3,coat=.4),.04)
def pin(x,y,z,s=1.0,c='#FF7816'):
    m=mat(c,.25,coat=1,emit=.15); sph(x,y,z+.95*s,.36*s,m); cyl(x,y,z+.02*s,.012*s,.78*s,m,0,None,40,.325*s); cyl(x,y,z+.95*s,.17*s,.76*s,mat('#FFFFFF',.35),.02*s,(math.radians(57),0,math.radians(45)),32); tor(x,y,z+.02,.3*s,.02*s,mat(c,.4,emit=3))
def camera(target=(0,0,.6),scale=19,az=45,elev=33,res=(1800,1170),dist=60,persp=None):
    s=bpy.context.scene; cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); s.collection.objects.link(cam); s.camera=cam; cd.clip_end=300
    if persp: cd.lens=persp
    else: cd.type='ORTHO'; cd.ortho_scale=scale
    e,a=math.radians(elev),math.radians(az); t=Vector(target); cam.location=t+Vector((math.cos(e)*math.cos(a),-math.cos(e)*math.sin(a),math.sin(e)))*dist; cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler(); s.render.resolution_x,s.render.resolution_y=res; return cam
def lights(k=1.0,size=10):
    for x,y,z,p,sz,c in ((3,-14,15,2600,6,'#FFF0DC'),(-13,-9,11,900,10,'#C4DAFF'),(12,9,9,1500,8,'#FFD9B0'),(-6,14,12,1300,8,'#BCD6FF')):
        l=bpy.data.lights.new('l','AREA'); l.energy=p*k*(size/10)**2; l.size=sz*size/10; l.color=H(c)[:3]; o=bpy.data.objects.new('light',l); o.location=(x*size/10,y*size/10,z*size/10); o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=H('#8FA6CC'); w.node_tree.nodes['Background'].inputs[1].default_value=.5
def render(path,spp=96,pct=100,bounces=6,denoise=True):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_denoising=denoise; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=bounces; c.transparent_max_bounces=12; c.use_adaptive_sampling=True; c.adaptive_threshold=.025; c.caustics_reflective=c.caustics_refractive=False
    s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25
    s.render.resolution_percentage=pct; s.render.filepath=path; s.render.use_persistent_data=True; bpy.ops.render.render(write_still=True)
def masks(names,path,pct):
    """One transparent coverage picture for each group, with correct occlusion by the other groups."""
    s=bpy.context.scene; hid=[o for o in bpy.data.objects if o.type=='LIGHT']; ob=[o for o in bpy.data.objects if o.type in('MESH','CURVE','FONT')]
    for o in hid: o.hide_render=True
    for n in names:
        for o in ob: o.is_holdout=n not in str(o.get('g','')).split('+')
        render(path.format(n),12,pct,0,False)
    for o in ob: o.is_holdout=False
    for o in hid: o.hide_render=False
def project(p):
    s=bpy.context.scene; bpy.context.view_layer.update(); v=world_to_camera_view(s,s.camera,Vector(p)); return v.x,1-v.y
def glb(path): bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_apply=True,export_lights=False,export_cameras=False,export_draco_mesh_compression_enable=False,export_image_format='JPEG')

def fit(margin=.02,aspect=None):
    """Centres the orthographic camera on everything that is drawn."""
    sc=bpy.context.scene; cam=sc.camera; bpy.context.view_layer.update(); mi=cam.matrix_world.inverted(); xs=[];ys=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE','FONT') and not o.hide_render:
            for c in o.bound_box: v=mi@(o.matrix_world@Vector(c)); xs.append(v.x); ys.append(v.y)
    w,h=max(xs)-min(xs),max(ys)-min(ys); r=sc.render; a=r.resolution_x/r.resolution_y
    cam.data.ortho_scale=max(w,h*a)*(1+2*margin) if a>=1 else max(h,w/a)*(1+2*margin); M_=cam.matrix_world.copy(); d=M_.to_3x3()@Vector(((max(xs)+min(xs))/2,(max(ys)+min(ys))/2,0)); cam.location=cam.location+d; print('fit',round(cam.data.ortho_scale,2),round(w/h,3))
