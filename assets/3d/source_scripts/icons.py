import os as _os; M3D=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))+'/'; RAW=M3D+'Raw_Renders/'; _os.makedirs(RAW,exist_ok=True)
"""Small 3D weather icons."""
from kit import *; from kit import _obj; import sys
def cloud(x,y,z,s,c='#E3ECF8'):
    m=mat(c,.45,coat=.3)
    for dx,dy,dz,r in ((-.55,0,0,.38),(-.12,.02,.24,.5),(.42,0,.1,.42),(.05,-.15,-.05,.4),(.75,.0,-.06,.28)): sph(x+dx*s,y+dy*s,z+dz*s,r*s,m)
    _obj(boxmesh(1.5*s,.62*s,.44*s,.2*s,5),m,(x+.08*s,y,z-.12*s))
def sun(x,y,z,r):
    sph(x,y,z,r,mat('#FFB627',.3,emit=.55,coat=.5))
    for i in range(10): a=i*math.pi/5; _obj(boxmesh(.09*r/.5,.09*r/.5,.26*r/.5,.03,3),mat('#FFD36B',.35,emit=.5),(x+(r+.24*r/.5)*math.cos(a),y,z+(r+.24*r/.5)*math.sin(a)),0,(0,math.pi/2-a,0))
def drops(x,y,z,s,c='#4FB4FF'):
    for i in range(4): _obj(MESH[('s',)],mat(c,.1,coat=1,emit=.15),(x-.5*s+i*.33*s,y-.1,z-.62*s-(i%2)*.18*s),0,(0,.25,0),(.06*s,.06*s,.15*s))
def bolt(x,y,z,s): 
    o=poly([(.0,.55),(.28,.55),(.1,.12),(.34,.12),(-.12,-.6),(.02,-.08),(-.2,-.08)],0,.12,mat('#FFC933',.3,emit=.9),.02); o.rotation_euler=(math.pi/2,0,0); o.location=(x,y,z); o.scale=(s,s,s)
def moon(x,y,z,r):
    a=sph(x,y,z,r,mat('#DCE6F7',.4,emit=.35,coat=.4)); b=sph(x+r*.52,y-.25*r,z+r*.30,r*.88,mat('#DCE6F7',.4)); b.hide_render=True; b.data=b.data.copy(); a.data=a.data.copy(); m=a.modifiers.new('b','BOOLEAN'); m.object=b; m.operation='DIFFERENCE'; m.solver='EXACT'
K={'moon':lambda:moon(0,0,0,.72),'partlynight':lambda:(moon(.42,.35,.42,.46),cloud(-.12,-.2,-.18,.92)),'sun':lambda:sun(0,0,0,.62),'partly':lambda:(sun(.42,.35,.42,.44),cloud(-.12,-.2,-.18,.92)),'cloud':lambda:(cloud(.4,.5,.28,.7,'#A9BBD3'),cloud(-.1,-.1,-.12,.98)),'rain':lambda:(cloud(0,0,.3,1.0,'#B9C8DC'),drops(0,0,.2,1.0)),'storm':lambda:(cloud(0,0,.34,1.0,'#8FA2BE'),bolt(.05,-.3,-.42,.62),drops(0,0,.16,1.0)),'fog':lambda:(cloud(0,0,.25,.95,'#C3CEDD'),[tube([(-.8+q*.1,-.1,-.42-q*.2),(.8-q*.1,-.1,-.42-q*.2)],.06,mat('#C3CEDD',.5),bez=False) for q in range(3)])}
for k,f in K.items():
    reset(); f(); lights(.32,4.6); camera((0,0,0),2.75,74,10,(256,256)); render(RAW+f'wx_{k}.png',48)
