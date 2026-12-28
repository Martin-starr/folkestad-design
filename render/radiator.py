"""One strong picture for the new site in the paint: an old column radiator, painted, against a plain wall. python radiator.py out.png"""
import sys,os,math; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,roller
from studio import *
import photo
from mathutils import Vector
S=float(os.environ.get('S','1')); W,H=int(900*S),int(760*S); sc=reset(W,H,int(os.environ.get('SPP','48')),'AgX',0); WT=os.environ.get('WHITE')=='1'; sc.render.film_transparent=WT; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=.35
wall=Mat('wall'); wall.set(Base_Color=(.93,.93,.92),Roughness=.9); fl=Mat('floor'); fl.set(Base_Color=(.80,.80,.80),Roughness=.6)
WT or (box(-4,.16,-.5,8,.1,4,wall.m,0),box(-4,-4,-.12,8,4.2,.12,fl.m,0))
m=Mat('enamel'); m.set(Base_Color=(.86,.86,.86) if WT else (.10,.105,.115),Roughness=.36,Coat_Weight=.6,Coat_Roughness=.1); r=.026; h=.66; n=11; p=.076
def tube(P,rad): return roller.tube([tuple(q) for q in P],rad,m.m)
def arc(c,rad,a0,a1,k=14,ax=0): return [Vector((c[0],c[1]+rad*math.cos(a),c[2]+rad*math.sin(a))) for a in np.linspace(a0,a1,k)]
for i in range(n):
    x=(i-(n-1)/2)*p
    for y0 in(-.055,.055): tube([Vector((x,y0,.13)),Vector((x,y0,.13+h))],r)
    tube(arc((x,0,.13+h),.055,0,math.pi),r); tube(arc((x,0,.13),.055,math.pi,2*math.pi),r)
    for z in(.115,.145+h): cyl((x,0,z),.040,p*.98,m.m,(0,math.pi/2,0),48,.006)
for x in(-(n-1)/2*p,(n-1)/2*p):
    for y0 in(-.055,.055): tube([Vector((x,y0,.10)),Vector((x,y0-.0,.0))],.019)
xv=(n-1)/2*p; tube([Vector((xv+.03,0,.115)),Vector((xv+.13,0,.115))],.014); cyl((xv+.13,0,.115),.028,.05,m.m,(0,0,0),48,.006); tube([Vector((xv+.13,0,.10)),Vector((xv+.13,0,-.02))],.011); k=Mat('knob'); k.set(Base_Color=(.7,.7,.7) if WT else (.05,.05,.06),Roughness=.4); cyl((xv+.13,0,.17),.026,.05,k.m,(0,0,0),48,.008)
photo.hdri('monochrome_studio_02',.30 if WT else .9,0); l=light((-2.4,-2.4,2.2),(0,0,.5),1.4,120,(1,.97,.93))
cam=camera((-1.05,-3.0,.80),(.02,0,.42),62); render(sys.argv[1])
