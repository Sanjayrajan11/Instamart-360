import os as _os; M3D=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))+'/'; RAW=_os.environ.get('I360_RAW',M3D+'Raw_Renders/'); _os.makedirs(RAW,exist_ok=True)
"""Builds the highlight states of the 3D pictures and packs them for Power BI."""
import base64, csv, io, os, sys
from PIL import Image, ImageFilter, ImageChops, ImageEnhance, ImageDraw
SRC=RAW; ROOT=M3D; OUT=ROOT+'Optimised/'; os.makedirs(OUT,exist_ok=True); os.makedirs(ROOT+'Renders',exist_ok=True)
CARD=(26,33,31)
ZC={'delivery':'#FF7816','supply':'#55D6A5','packaging':'#B79AE8','staff':'#F2C14E','rent':'#DDE3DC','utilities':'#5FB4D8','src':'#5FB4D8','py':'#E9C88B','sql':'#55D6A5','pq':'#B79AE8','bi':'#FF7816','warehouse':'#FF7816','residential':'#F2C14E','commercial':'#5FB4D8','routes':'#FF7816','expansion':'#55D6A5'}
rgb=lambda h: tuple(int(h[i:i+2],16) for i in (1,3,5))
def flat(im): b=Image.new('RGBA',im.size,CARD+(255,)); b.alpha_composite(im); return b.convert('RGB')
def state(base,mask,col,k):
    """Dims everything outside the group and adds a thin edge and a soft glow around it."""
    al=base.split()[3]; f=flat(base); g=ImageEnhance.Color(f).enhance(.30); dim=Image.blend(g,Image.new('RGB',f.size,CARD),.56); hi=ImageEnhance.Brightness(ImageEnhance.Color(f).enhance(1.12)).enhance(1.14)
    dim=Image.composite(dim,Image.new('RGB',f.size,CARD),al); m=mask.filter(ImageFilter.GaussianBlur(.6)); r=Image.composite(hi,dim,m)
    big=m.filter(ImageFilter.MaxFilter(5)); edge=ImageChops.subtract(big,m); glow=ImageChops.subtract(m.filter(ImageFilter.GaussianBlur(k)),m).point(lambda v:int(v*.75)); c=Image.new('RGB',f.size,rgb(col))
    r=Image.composite(c,r,glow.point(lambda v:int(v*.8))); return Image.composite(c,r,edge.point(lambda v:int(v*.95)))
def overlay(base,mask,col,k):
    """Transparent layer: dims everything outside the group and adds an edge and a glow. The sharp picture stays in the page background."""
    import numpy as np
    al=np.asarray(base.split()[3],float)/255; m_=mask.filter(ImageFilter.GaussianBlur(.6)); m=np.asarray(m_,float)/255
    edge=np.asarray(ImageChops.subtract(m_.filter(ImageFilter.MaxFilter(5)),m_),float)/255*.95; glow=np.asarray(ImageChops.subtract(m_.filter(ImageFilter.GaussianBlur(k)),m_),float)/255*.62
    rgb_=np.zeros(m.shape+(3,)); a=np.zeros(m.shape)
    def over(c,aa):
        nonlocal rgb_,a
        o=aa+a*(1-aa); rgb_=np.where(o[...,None]>0,(np.array(c)*aa[...,None]+rgb_*(a*(1-aa))[...,None])/np.maximum(o,1e-6)[...,None],rgb_); a=o
    over((20,27,24),al*(1-m)*.74); over((255,255,255),m*.05); over(rgb(col),glow); over(rgb(col),edge)
    return Image.fromarray(np.dstack([rgb_,a*255]).round().clip(0,255).astype('uint8'),'RGBA')
def alpha(p,size): return Image.open(p).convert('RGBA').split()[3].resize(size,Image.LANCZOS)
def pad(im,size):
    im=im.copy(); im.thumbnail(size,Image.LANCZOS); b=Image.new('RGBA',size,(0,0,0,0)); b.paste(im,((size[0]-im.width)//2,(size[1]-im.height)//2)); return b
def grade(im):
    """Moves the dark navy materials of the original renders to deep emerald. Shapes, light and every other colour stay as rendered."""
    import numpy as np
    a=np.asarray(im.convert('RGBA')).astype(np.float32)/255; c=a[...,:3]; mx=c.max(-1); mn=c.min(-1); d=mx-mn+1e-6; r,g,b=c[...,0],c[...,1],c[...,2]
    h=np.where(mx==b,4+(r-g)/d,np.where(mx==g,2+(b-r)/d,(g-b)/d%6))*60; s=d/(mx+1e-6); st=lambda x,lo,hi: np.clip((x-lo)/(hi-lo),0,1)
    w=st(h,192,206)*(1-st(h,236,248))*(1-st(mx,.50,.80))*st(s,.10,.25); S=s*.80; V=mx*.96; f=160/60-2
    n=np.stack([V*(1-S),V,V*(1-S*(1-f))],-1); o=c*(1-w[...,None])+n*w[...,None]
    return Image.fromarray((np.dstack([o,a[...,3]])*255).round().clip(0,255).astype('uint8'),'RGBA')
rows=[]
LIMIT=23900   # bytes. A Power BI visual cannot read a measure longer than about 32,766 characters, and base64 adds a third
def add(name,im,q=0):
    p=OUT+name.replace('|','_')+'.avif'; lo,hi=20,88; best=None
    while lo<=hi:
        m=(lo+hi)//2; b=io.BytesIO(); im.save(b,'AVIF',quality=m,speed=5,subsampling='4:2:0')
        if b.tell()<=LIMIT: best=(m,b.getvalue()); lo=m+1
        else: hi=m-1
    open(p,'wb').write(best[1]); t=base64.b64encode(best[1]).decode(); QS[name]=best[0]
    rows.extend((name,i//30000+1,t[i:i+30000]) for i in range(0,len(t),30000)); return len(t)
QS={}
def group(kind,view,src,maskf,zones,W,png,layered):
    base=grade(Image.open(SRC+src)); base.save(ROOT+f'Renders/{png}.png'); H=round(W*base.height/base.width); b=base.resize((W,H),Image.LANCZOS); b.save(OUT+png+'.png'); n=0
    if not layered: n+=add(f'{kind}|{view}|all',flat(b))
    for z in zones:
        k=alpha(SRC+maskf.format(z),(W,H)); n+=add(f'{kind}|{view}|{z}',overlay(b,k,ZC[z],W/110) if layered else state(b,k,ZC[z],W/110))
    print(kind,view,(W,H),n//1024,'KB text')
views=[v for v in('iso','top','dispatch','storage') if os.path.exists(SRC+f'store_{v}_m_utilities.png')]
for v in views: group('store',v,f'store_{v}.png',f'store_{v}_m_{{}}.png',['delivery','supply','packaging','staff','rent','utilities'],1000 if v=='iso' else 760,f'premium_dark_store_{v}',v=='iso')
if os.path.exists(SRC+'pipe_m_bi.png'): group('pipe','main','pipe.png','pipe_m_{}.png',['src','py','sql','pq','bi'],1600,'premium_data_pipeline',True)
if os.path.exists(SRC+'city_m_expansion.png'): group('city','main','city.png','city_m_{}.png',['warehouse','residential','commercial','routes','expansion'],1240,'premium_smart_city',True)
for k in('moon','partlynight','sun','partly','cloud','rain','storm','fog'):
    p=SRC+f'wx_{k}.png'
    if os.path.exists(p):
        im=Image.open(p).convert('RGBA'); im.save(ROOT+f'Renders/weather_{k}.png'); im=im.resize((112,112),Image.LANCZOS); im=im.quantize(96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.FLOYDSTEINBERG); q=OUT+f'weather_{k}.png'; im.save(q,optimize=True); rows.append((f'icon|{k}',1,base64.b64encode(open(q,'rb').read()).decode())); print(k,len(rows[-1][2]))
with open(OUT+'scene_images.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(('Scene','Part','Chunk')); w.writerows(rows)
print('quality',min(QS.values()),max(QS.values()),QS)
print('rows',len(rows),'scenes',len({r[0] for r in rows}),'MB',round(os.path.getsize(OUT+'scene_images.csv')/1e6,2))
