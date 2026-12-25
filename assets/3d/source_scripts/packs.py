"""Draws generic, brand-free grocery packaging used as textures in the 3D models."""
from PIL import Image, ImageDraw, ImageFont
import random, os
F="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
P=[("OATS","#F2B544","#7A3E12","sun"),("RICE","#F4EEDD","#2F7D5B","leaf"),("PASTA","#1F5FA8","#FFD45E","wave"),("TEA","#2E7D4F","#F5E9C8","leaf"),("COFFEE","#5A3422","#F0C48A","bean"),("SALT","#E9F0F8","#2B62B8","dot"),("SUGAR","#F7D7E0","#B43A66","dot"),("ATTA","#D99A4E","#5B2B0E","wheat"),
("SOAP","#7FD1E0","#0F5C74","drop"),("SNACKS","#E4572E","#FFE28A","sun"),("JUICE","#F28C28","#FFF3D6","drop"),("MILK","#F6FAFF","#2A7FD4","wave"),("CEREAL","#7B4FC9","#FFE082","sun"),("DAL","#E8B23A","#8A2F12","dot"),("SPICES","#B3261E","#FFD9A0","leaf"),("BISCUIT","#C98A3D","#FFF1D0","dot"),
("NOODLES","#F5C518","#C22A1F","wave"),("GHEE","#FFD766","#8C4A00","drop"),("HONEY","#E59A1A","#4A2300","drop"),("POHA","#8FBF6A","#234D16","leaf"),("CLEAN","#2BB3C0","#F3FFFF","drop"),("COCOA","#3D2217","#E8B27A","bean"),("CORN","#FFCB3D","#2C7A3F","sun"),("MASALA","#8E1F4F","#FFD0A8","leaf")]
def draw(i,name,bg,fg,ic,path):
    w,h=320,448; im=Image.new("RGB",(w,h),bg); d=ImageDraw.Draw(im); r=random.Random(i)
    k=i%4
    if k==0: d.rectangle((0,h*.62,w,h),fill=fg); d.ellipse((w*.18,h*.36,w*.82,h*.82),fill=bg)
    elif k==1: d.polygon([(0,h*.55),(w,h*.38),(w,h),(0,h)],fill=fg)
    elif k==2: d.rectangle((0,h*.12,w,h*.36),fill=fg)
    else: d.rounded_rectangle((w*.1,h*.1,w*.9,h*.42),30,fill=fg)
    cx,cy=w/2,h*(.59 if k!=2 else .64); acc="#FFFFFF" if k in(1,) else fg if k in(0,2,3) else bg
    if ic=="sun":
        d.ellipse((cx-52,cy-52,cx+52,cy+52),fill=acc)
    elif ic=="leaf": d.ellipse((cx-70,cy-34,cx+20,cy+34),fill=acc); d.ellipse((cx-20,cy-40,cx+72,cy+30),fill=acc)
    elif ic=="wave":
        for q in range(4): d.arc((cx-90,cy-50+q*24,cx+90,cy+30+q*24),200,340,fill=acc,width=11)
    elif ic=="bean": d.ellipse((cx-58,cy-40,cx+8,cy+40),fill=acc); d.ellipse((cx-2,cy-30,cx+62,cy+46),fill=acc)
    elif ic=="drop": d.polygon([(cx,cy-74),(cx-44,cy+4),(cx+44,cy+4)],fill=acc); d.ellipse((cx-46,cy-30,cx+46,cy+58),fill=acc)
    elif ic=="wheat":
        for q in range(4): d.ellipse((cx-46,cy-60+q*28,cx-4,cy-34+q*28),fill=acc); d.ellipse((cx+4,cy-60+q*28,cx+46,cy-34+q*28),fill=acc)
    else:
        for q in range(9): x,y=cx-60+(q%3)*60,cy-46+(q//3)*46; d.ellipse((x-16,y-16,x+16,y+16),fill=acc)
    s=64
    f=ImageFont.truetype(F,s)
    while d.textlength(name,font=f)>w*.72: s-=2; f=ImageFont.truetype(F,s)
    ty=h*(.24 if k in(2,) else .26 if k==3 else .2); tc=bg if k in(2,3) else fg
    d.text((cx,ty),name,font=f,fill=tc,anchor="mm")
    d.rectangle((w*.7,h*.9,w*.93,h*.97),fill="#FFFFFF"); x=w*.72
    while x<w*.91: q=r.choice((2,3,5)); d.rectangle((x,h*.91,x+q-1,h*.96),fill="#111"); x+=q+3
    im.save(path)
def build(out="tex"):
    os.makedirs(out,exist_ok=True)
    for i,p in enumerate(P): draw(i,*p,f"{out}/pack{i:02d}.png")
    # cardboard label, delivery bag face, dashboard screens
    im=Image.new("RGB",(384,384),"#FF7816"); d=ImageDraw.Draw(im); d.rounded_rectangle((60,90,324,250),26,fill="#FFFFFF"); d.text((192,170),"GROCERY",font=ImageFont.truetype(F,48),fill="#E05F00",anchor="mm"); d.rectangle((0,300,384,322),fill="#FFFFFF"); im.save(f"{out}/bag.png")
    im=Image.new("RGB",(256,256),"#C79A68"); d=ImageDraw.Draw(im); d.rectangle((0,112,256,144),fill="#DDB98C"); d.rectangle((150,160,236,226),fill="#F4F4F4"); 
    for x in range(156,230,7): d.rectangle((x,196,x+3,220),fill="#222")
    d.rectangle((158,168,214,174),fill="#555"); d.rectangle((158,180,200,185),fill="#888"); d.polygon([(30,226),(46,190),(62,226)],fill="#8A5F33"); d.polygon([(76,226),(92,190),(108,226)],fill="#8A5F33"); im.save(f"{out}/carton.png")
    im=Image.new("RGB",(512,320),"#0B1A30"); d=ImageDraw.Draw(im)
    for q,c in enumerate(("#22D3EE","#2DD4A2","#FF7816")): d.rounded_rectangle((24+q*160,22,168+q*160,82),10,fill="#17304F"); d.rectangle((38+q*160,56,110+q*160,68),fill=c); d.rectangle((38+q*160,36,90+q*160,44),fill="#6F86A6")
    for q in range(6): d.rounded_rectangle((26,104+q*34,486,130+q*34),6,fill="#132844"); d.rectangle((40,113+q*34,150+q*20,121+q*34),fill="#7F97B8"); d.ellipse((450,109+q*34,466,125+q*34),fill=("#2DD4A2","#2DD4A2","#F5C518")[q%3])
    im.save(f"{out}/screen_wms.png")
    im=Image.new("RGB",(1024,640),"#0A1629"); d=ImageDraw.Draw(im); g=ImageFont.truetype(F,30)
    for q,c in enumerate(("#FF7816","#22D3EE","#2DD4A2","#9B87F5")): x=36+q*244; d.rounded_rectangle((x,30,x+220,140),16,fill="#142C4C"); d.rounded_rectangle((x+20,92,x+130,118),6,fill=c); d.rounded_rectangle((x+20,52,x+100,68),4,fill="#6F86A6")
    d.rounded_rectangle((36,166,640,604),18,fill="#10243F"); d.rounded_rectangle((664,166,988,372),18,fill="#10243F"); d.rounded_rectangle((664,398,988,604),18,fill="#10243F")
    H_=[90,120,150,140,190,215,240,270,300,340]
    for q,v in enumerate(H_): d.rounded_rectangle((66+q*56,574-v,66+q*56+36,574),6,fill="#FF7816" if q<9 else "#FFA45C")
    pts=[(84+q*56,574-v-34-(q%3)*12) for q,v in enumerate(H_)]; d.line(pts,fill="#22D3EE",width=7,joint="curve"); [d.ellipse((x-8,y-8,x+8,y+8),fill="#F8FAFC") for x,y in pts]
    d.pieslice((736,192,916,352),-90,140,fill="#FF7816"); d.pieslice((736,192,916,352),140,220,fill="#22D3EE"); d.pieslice((736,192,916,352),220,270,fill="#9B87F5"); d.ellipse((786,232,866,312),fill="#10243F")
    pts=[(690,560),(740,520),(790,535),(840,480),(890,470),(960,424)]; d.polygon(pts+[(960,586),(690,586)],fill="#174A4A"); d.line(pts,fill="#2DD4A2",width=7,joint="curve")
    im.save(f"{out}/screen_bi.png")
    im=Image.new("RGB",(420,560),"#F4F7FB"); d=ImageDraw.Draw(im); d.rectangle((0,0,420,74),fill="#1E3A5F"); d.rectangle((30,28,220,46),fill="#FFFFFF")
    for q in range(5): d.rectangle((30,104+q*28,(390,340,370,300,360)[q],116+q*28),fill="#AEBCCF")
    for q,v in enumerate((60,90,80,130,170)): d.rectangle((40+q*72,520-v,40+q*72+44,520),fill="#FF7816" if q%2 else "#2A7FD4")
    im.save(f"{out}/doc.png")
if __name__=="__main__": build()
