"""Five blasted profiles cut open: one piece of steel, seen from the cut, every depth to scale (1 unit = 100 um).
   S=.3 python profile.py            the wide picture (3840 at S=1): 3 mm of steel, five fields of .6 mm
   ROW=4 S=.3 python profile.py      one field alone (0..4), for phones: .8 mm of steel
   Writes OUT.png (transparent above the steel) and OUT.json: the cut as points in picture widths, so a page can draw the line exactly on the edge."""
import os,sys,json,math,time; E=os.environ.get; sys.argv=[sys.argv[0]]
import numpy as np
from photo import *
from tooth import field
S=float(E('S','.3')); SPP=int(E('SPP','48')); OUT=E('OUT','out/profile'); ROW=E('ROW'); RZ=(5,25,50,75,125); SEED=[int(x) for x in E('SEEDS','3,4,5,9,7').split(',')]; st=float(E('STEP','1.25'))
DC,HC=60.,float(E('HC','26')); D=float(E('D','18')); 
if ROW is None:
    W=30.; F=600; X=500; PX=3840; UP,DOWN=7.6,5.9
    hs=[]; waves=[]
    n=int(round(15/st)); V=n*st       # neighbours overlap by 2 n and melt into each other over 30 um, like the edge of a masked field
    for i,(r,s) in enumerate(zip(RZ,SEED)):
        l0=X if i==0 else V; r0_=X if i==4 else V; h,l=field(r,F+l0+r0_,D*100+20,st,s,(l0,l0+F)); hs.append(h); print(r,'um, wave',round(l),flush=True)
    t=np.linspace(0,1,2*n); t=t*t*(3-2*t); A=hs[0]
    for h in hs[1:]: A=np.concatenate([A[:,:-2*n],A[:,-2*n:]*(1-t)+h[:,:2*n]*t,h[:,2*n:]],1)
    x0=-1500-X
else:
    ROW=int(ROW); W=8.; PX=1600; UP,DOWN=(1.5,1.65,1.85,2.05,2.5)[ROW],(1.6,1.6,1.7,1.8,2.1)[ROW]; DC,HC,D=30.,float(E('HC','13')),float(E('D','3.6')); X=120; st=min(st,1.0); A,_=field(RZ[ROW],800+2*X,D*100+20,st,SEED[ROW]+20,(X,X+800)); x0=-400-X
reset(int(PX*S),int(PX*S*(UP+DOWN)/W),SPP); sc=bpy.context.scene; sc.cycles.max_bounces=5
nx=A.shape[1]; ys=[0.]; q=st
while ys[-1]<D*100-6: ys.append(ys[-1]+q); q=min(q*1.004,st*3.2)
ys=np.array(ys); r=ys/st; r0=np.minimum(r.astype(int),A.shape[0]-2); fr=(r-r0)[:,None]; Z=A[r0]*(1-fr)+A[r0+1]*fr; ny=len(ys); xs=x0+np.arange(nx)*st
def grid(name,P,nx,ny,mat):
    i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)[None,:]).ravel(); Q=np.stack([i,i+1,i+1+nx,i+nx],1).astype(np.int32); me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(len(Q)*4); me.loops.foreach_set('vertex_index',Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start',np.arange(0,len(Q)*4,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool)); me.update(calc_edges=True); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); return o
XX,YY=np.meshgrid(xs,ys); P=np.stack([XX,YY,Z],-1).reshape(-1,3)/100
m=Mat('tooth'); a=m.noise(9,5,.7); b=m.noise(60,3,.7); m.set(Base_Color=m.ramp(a,[(.3,srgb('#9aa09e')),(.7,srgb('#c3c8c6'))]),Metallic=1.0,Roughness=m.math('ADD',.24,m.math('MULTIPLY',b,.22))); m.bump(m.math('ADD',m.math('MULTIPLY',b,.7),m.math('MULTIPLY',m.noise(22,5,.75),.8)),.5,.022); grid('top',P,nx,ny,m.m)
# the cut: ground and polished, fine lines along it
k=np.array([0,.15,.5,1.4,4,12.]); C=np.stack([np.tile(xs/100,len(k)),np.zeros(nx*len(k)),np.concatenate([A[0]/100-(d if d==0 else d) for d in k])],-1)
c=Mat('cut'); t=c.t; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.10,1,9); t.links.new(c.c.outputs['Object'],mp.inputs[0]); l1=c.noise(2.2,6,.75,0,mp.outputs[0]); l2=c.noise(9,4,.7,0,mp.outputs[0])
c.set(Base_Color=c.ramp(l1,[(.35,srgb('#5b6461')),(.65,srgb('#7d8683'))]),Metallic=1.0,Roughness=.34); c.bump(c.math('ADD',c.math('MULTIPLY',l1,.5),c.math('MULTIPLY',l2,.5)),.22,.05); o=grid('cut',C,nx,len(k),c.m); o.data.flip_normals()
# a low lamp behind the steel: every peak throws its shadow towards you
photo_look=look(lk='AgX - Medium High Contrast',exp=float(E('EXP','0'))); hdri('monochrome_studio_02',float(E('ENV','.35')),float(E('ROT','150')))
q=DC/60; light((-34*q,44*q,40*q),(2*q,5*q,0),15*q,float(E('KEY','34000'))*q*q,(1,.965,.92)); light((30*q,40*q,30*q),(0,4*q,0),22*q,float(E('KEY2','9000'))*q*q,(.88,.95,1)); light((0,-50*q,16*q),(0,0,-3*q),40*q,float(E('FRONT','2600'))*q*q,(.93,.98,1))
# a view camera: film parallel to the cut, so the cut keeps its true shape. The lens looks over the edge, the picture is shifted down
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); bpy.context.collection.objects.link(co); sc.camera=co; co.location=(0,-DC,HC); co.rotation_euler=(math.radians(90),0,0); cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=36*DC/W; cd.shift_y=((UP-DOWN)/2-HC)/W; cd.clip_end=500
a=time.time(); os.makedirs(os.path.dirname(OUT) or '.',exist_ok=True); sc.render.filepath=os.path.abspath(OUT+'.png'); bpy.ops.render.render(write_still=True); print('profile seconds',round(time.time()-a),sc.render.resolution_x,sc.render.resolution_y,'points',len(P),flush=True)
see=(xs>=-W*50)&(xs<=W*50); json.dump(dict(w=W,up=UP,down=DOWN,x=[round(float(v),5) for v in (xs[see]/100/W+.5)],y=[round(float(v),5) for v in ((UP-A[0][see]/100)/W)]),open(OUT+'.json','w'))
