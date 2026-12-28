"""The last full stop: one drop of the same paint, seen from straight above. See-through round it, with its own shadow. OUT=x.png S=1 (2400 px, the drop is 1800) python drop.py"""
import sys,os,math; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy,roller,coat
from studio import *
import photo
from mathutils import Vector
E=os.environ.get; S=float(E('S','.25')); W=int(2400*S); VW=2*2400/1800; SEED=int(E('SEED','4'))
sc=reset(W,W,int(E('SPP','48')),'AgX',0); sc.render.film_transparent=True; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=float(E('EXP','.26')); sc.cycles.max_bounces=8
V=lambda k,d:[float(v) for v in E(k,d).split(',')]
pm=Mat('paint'); pm.set(Base_Color=srgb(E('COL','#2f45e0')),Roughness=.30,Coat_Weight=1.0,Coat_Roughness=.0); pm.b.inputs['Specular IOR Level'].default_value=.10
# the drop: 1 is its radius. Flat on top, steep at the edge, never quite round
nr,na=700,1800; rho=1-(1-np.linspace(0,1,nr))**1.9; a=np.linspace(0,2*np.pi,na,endpoint=False); P,A=np.meshgrid(rho,a,indexing='ij'); H=float(E('H','.31')); k=float(E('KE','2.45')); w=float(E('WOB','1'))
out=1+w*(.0085*np.sin(2*A+.7)+.0055*np.sin(3*A+2.1)+.0032*np.sin(5*A+.3)); R=P*out; X=R*np.cos(A); Y=R*np.sin(A)
Z=H*(1-np.exp(-k*(1-P**2)))/(1-math.exp(-k)); q=(1-P**2)*float(E('FOLD','.010')); Z=Z+q*(1.1*np.sin(2.3*X+1.4*Y+.6)+.8*np.sin(-1.7*X+2.9*Y+2.1)+.5*np.sin(4.1*X+.9*Y+4)+.35*np.sin(1.2*X-4.6*Y+1))
Z=Z*1.0-(P>=1)*.02; roller.grid_mesh('drop',np.stack([X,Y,Z],-1)[::-1],pm.m,True)
def blob(x,y,r,h=.42):
    p=1-(1-np.linspace(0,1,60))**1.8; t=np.linspace(0,2*np.pi,160,endpoint=False); p_,t_=np.meshgrid(p,t,indexing='ij'); roller.grid_mesh('d',np.stack([x+r*p_*np.cos(t_),y+r*p_*np.sin(t_),r*h*(1-np.exp(-2.4*(1-p_**2)))/(1-math.exp(-2.4))],-1)[::-1],pm.m,True)
for q_ in eval(E('DROPS','[]')): blob(*q_)
g=floor(0,40); g.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*srgb('#fbf8f3'),1)
# a plain white room: the paper lights the edge of the drop, the ceiling is dim, and only the window is bright
n=sc.world.node_tree; n.nodes.clear(); N=n.nodes.new; o=N('ShaderNodeOutputWorld'); b1=N('ShaderNodeBackground'); b2=N('ShaderNodeBackground'); tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); rp=N('ShaderNodeValToRGB'); lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); n.links.new(tc.outputs['Generated'],sx.inputs[0]); n.links.new(sx.outputs[2],rp.inputs[0]); n.links.new(rp.outputs[0],b1.inputs[0]); n.links.new(lp.outputs['Is Glossy Ray'],mx.inputs[0]); n.links.new(b2.outputs[0],mx.inputs[1]); n.links.new(b1.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],o.inputs[0])
g0,g1,g2=V('ROOM','.92,.40,.04'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(g0,g0*.985,g0*.95,1); e[1].position=1; e[1].color=(g2,g2,g2*1.05,1); m_=e.new(.38); m_.color=(g1,g1*.99,g1*.97,1); rp.color_ramp.interpolation='EASE'
b1.inputs[1].default_value=float(E('ROOME','1.0')); b2.inputs[0].default_value=(1,.985,.955,1); b2.inputs[1].default_value=float(E('FILL','.36'))
# the window. The top of the drop is almost flat, so it mirrors what hangs above it, and bends it at the edge
def win(cx,cy,z,w,h,e,nx,ny,gap,tilt=0,col=(1,.97,.93)):
    c=Vector((cx,cy,z)); d=(-c).normalized(); u=Vector((0,0,1)).cross(d).normalized(); v=d.cross(u); r_=math.radians(tilt); u,v=u*math.cos(r_)+v*math.sin(r_),v*math.cos(r_)-u*math.sin(r_)
    for i in range(nx):
        for j in range(ny):
            pw,ph=w/nx-gap,h/ny-gap; q=c+u*((i-(nx-1)/2)*w/nx)+v*((j-(ny-1)/2)*h/ny); l=light(q,q+d,pw,e*pw*ph,col,ph); l.rotation_euler=__import__('mathutils').Matrix((u,v,-d)).transposed().to_euler(); l.visible_diffuse=False
w=V('WIN','-2.7,3.5,7.5,5.9,7.4,19'); win(*w[:6],int(E('NX','2')),int(E('NY','3')),float(E('GAP','.34')),float(E('TILT','12')))
w=V('RIM','7,-6,3.2,2.2,7,3'); w[5]>0 and win(*w[:6],1,1,0)
l=bpy.data.lights.new('sun','SUN'); l.energy=float(E('SUN','3.2')); l.angle=math.radians(float(E('SOFT','5'))); l.color=(1,.95,.87); o=bpy.data.objects.new('sun',l); d=Vector(V('DIR','-1.5,1.1,1.25')); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
D=float(E('CAMZ','14')); cam=camera((0,0,D),(0,0,0),50); cam.rotation_euler=(0,0,0); cam.data.sensor_width=36; cam.data.lens=36*D/VW; render(E('OUT','/tmp/drop.png'))
