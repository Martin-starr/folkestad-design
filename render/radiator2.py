"""The plumber's one picture: a wide cast-iron column radiator, white enamel, in blue air. Straight from the front, so it stands still in a page. OUT=x.png S=1 python radiator2.py"""
import sys,os,math; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,roller
from studio import *
import photo
from mathutils import Vector
E=os.environ.get; S=float(E('S','1')); W,H=int(2600*S),int(1250*S); sc=reset(W,H,int(E('SPP','64')),'AgX',0); sc.render.film_transparent=True; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=float(E('EXP','.15'))
m=Mat('enamel'); m.set(Base_Color=(.90,.90,.89),Roughness=.30,Coat_Weight=.55,Coat_Roughness=.06); m.bump(m.noise(26,3,.5),.06,.004); brass=Mat('chrome'); brass.set(Base_Color=srgb('#d9dbdc'),Metallic=1.0,Roughness=.16)
r=.0196; h=.60; n=int(E('N','17')); p=.0755; D=(-.105,-.035,.035,.105)
def tube(P,rad,mat=None): return roller.tube([tuple(q) for q in P],rad,mat or m.m)
def arc(c,rad,a0,a1,k=20): return [Vector((c[0],c[1]+rad*math.cos(a),c[2]+rad*math.sin(a))) for a in np.linspace(a0,a1,k)]
for i in range(n):
    x=(i-(n-1)/2)*p
    # one casting: two outer columns joined by a round shoulder, two inner ones that melt into it
    tube([Vector((x,-.105,.130)),Vector((x,-.105,.10+h-.03))]+arc((x,-.075,.10+h-.03),.030,math.pi,math.pi/2,10)+[Vector((x,.075,.10+h))]+arc((x,.075,.10+h-.03),.030,math.pi/2,0,10)+arc((x,.075,.130),.030,0,-math.pi/2,10)+arc((x,-.075,.130),.030,-math.pi/2,-math.pi,10),r)
    for y0 in(-.035,.035): tube([Vector((x,y0,.10)),Vector((x,y0,.10+h))],r*.96)
    for z in(.128,.10+h-.045): cyl((x,0,z),.034,p*1.0,m.m,(0,math.pi/2,0),56,.008)
for x in(-(n-1)/2*p,(n-1)/2*p):
    for y0 in(-.105,.105): tube([Vector((x,y0,.10)),Vector((x,y0-.012 if y0<0 else y0+.012,.0))],.016)
xv=(n-1)/2*p+p*.5
cyl((xv+.012,0,.128),.024,.026,brass.m,(0,math.pi/2,0),6,.002); tube([Vector((xv+.02,0,.128)),Vector((xv+.085,0,.128))],.0125,brass.m); cyl((xv+.085,0,.128),.021,.046,brass.m,(0,0,0),48,.004); tube([Vector((xv+.085,0,.11)),Vector((xv+.085,0,-.08))],.0085,brass.m); cyl((xv+.085,0,.185),.0235,.062,m.m,(0,0,0),48,.006); cyl((xv+.085,0,.222),.019,.014,brass.m,(0,0,0),48,.004)
# blue air: every shadow in the white is the colour of the page
w=sc.world.node_tree; w.nodes.clear(); o=w.nodes.new('ShaderNodeOutputWorld'); b=w.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(*srgb(E('AIR','#2b41e6'))[:3],1); b.inputs[1].default_value=float(E('AIRE','.72')); w.links.new(b.outputs[0],o.inputs[0])
light((-3.3,-2.0,2.7),(0,0,.45),1.1,float(E('KEYE','420')),(1,.975,.94)); light((0,-.4,3.4),(0,0,.4),2.6,95,(1,.98,.95),.8); light((3.4,-2.0,1.4),(0,0,.4),1.0,36,(.72,.79,1))
cam=camera((0,-6.2,.98),(0,0,float(E('AIMZ','.350'))),130); cam.data.sensor_width=36; cam.data.lens=36*6.2/float(E('VW','1.62')); render(E('OUT','/tmp/rad2.png'))
