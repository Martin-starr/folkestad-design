"""Close-up: one sponge grain lands on old paint, flattens, bites, soaks up the dust and lifts off. First: python foam.py 3 (makes foam.npz, a minute).
   python macro.py .3 .5   single moments, 0 to 1 · python macro.py --film 25   the whole film into OUT/, can be stopped and started again"""
import sys,os,time,math; E=os.environ.get; ARGV=sys.argv[1:]; sys.argv=[sys.argv[0]]
import numpy as np
from films import *
import photo
from mathutils import Vector
S=float(E('S','.5')); SPP=int(E('SPP','40')); OUT=E('OUT','out/m'); PX=int(1080*S)
base(PX,PX,SPP,0); sc=bpy.context.scene; sc.render.film_transparent=False; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=3; sc.cycles.glossy_bounces=4; sc.cycles.transmission_bounces=4
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
z=np.load('foam.npz'); V0=z['v'].astype(np.float64); F=z['f']; Rm=np.array([[math.cos(.5),-math.sin(.5),0],[math.sin(.5),math.cos(.5),0],[0,0,1]]); V0=V0@Rm.T; GC=z['gc'].astype(np.float64)@Rm.T; GS=z['gs'].astype(np.float64); zmin=V0[:,2].min(); V0[:,2]-=zmin; GC[:,2]-=zmin; HH=V0[:,2].max()
me=bpy.data.meshes.new('foam'); me.vertices.add(len(V0)); me.vertices.foreach_set('co',V0.astype(np.float32).ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32)); me.update(); fo=bpy.data.objects.new('foam',me); bpy.context.collection.objects.link(fo); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
def foam_mat():
    m=Mat('foam'); a=m.noise(3.2,4,.6); b=m.noise(26,4,.7); c=m.ramp(m.math('ADD',m.math('MULTIPLY',a,.6),m.math('MULTIPLY',b,.4)),[(.34,srgb('#d6c69c')),(.52,srgb('#efe4c4')),(.70,srgb('#faf4e0'))]); m.set(Base_Color=c,Roughness=.62,Subsurface_Weight=.42,Subsurface_Scale=.09); m.b.inputs['Subsurface Radius'].default_value=(1.0,.72,.42); m.bump(b,.25,.006); return m.m
me.materials.append(foam_mat())
# grit: small sharp grains glued to the struts
rng=np.random.default_rng(7); out=np.linalg.norm(V0-np.array([0,0,HH/2]),axis=1); ico=[]
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); io=bpy.context.object; iv=np.array([v.co[:] for v in io.data.vertices]); iF=np.array([p.vertices[:] for p in io.data.polygons]); bpy.data.objects.remove(io,do_unlink=True)
def stones(cent,size,seed):
    r=np.random.default_rng(seed); vs=[];fs=[];own=[]
    for i,c in enumerate(cent):
        s=size[i]*r.uniform(.62,1.25,3); A=np.linalg.qr(r.normal(size=(3,3)))[0]; v=(iv*(1+r.uniform(-.26,.26,(len(iv),1))))*s@A.T; fs.append(iF+len(vs)*len(iv)); vs.append(v); own+=[i]*len(iv)
    return np.concatenate(vs),np.concatenate(fs),np.array(own)
gv,gf,go=stones(GC,GS*1.04,3)
gm=bpy.data.meshes.new('grit'); gm.from_pydata((gv+GC[go]).tolist(),[],gf.tolist()); gm.update(); gob=bpy.data.objects.new('grit',gm); bpy.context.collection.objects.link(gob)
m=Mat('grit'); m.set(Base_Color=m.ramp(m.noise(6,2,.5),[(.35,srgb('#3a1f18')),(.55,srgb('#7a3526')),(.7,srgb('#a85a3c'))]),Roughness=.28,Coat_Weight=.3); gm.materials.append(m.m)
# chips of paint and rust that come loose and get caught
NF=420; fr=np.random.default_rng(11); fa=fr.uniform(0,2*math.pi,NF); frad=.35+.75*np.sqrt(fr.uniform(0,1,NF)); f0=np.stack([np.cos(fa)*frad,np.sin(fa)*frad,np.full(NF,.02)],1); fsz=fr.uniform(.016,.062,NF); fv,ff,fo_=stones(f0,fsz,5); fv[:,2]*=.42
fmv=fv.copy(); fm=bpy.data.meshes.new('chips'); fm.from_pydata((fv+f0[fo_]).tolist(),[],ff.tolist()); fm.update(); fob=bpy.data.objects.new('chips',fm); bpy.context.collection.objects.link(fob)
m1=Mat('chipA'); m1.set(Base_Color=srgb('#3f6f5b'),Roughness=.5); m2=Mat('chipB'); m2.set(Base_Color=srgb('#8a3f22'),Roughness=.85); fm.materials.append(m1.m); fm.materials.append(m2.m); fm.polygons.foreach_set('material_index',[int(fr.random()<.55) for i in range(NF) for _ in range(len(iF))])
fvel=np.stack([np.cos(fa)*fr.uniform(.7,2.1,NF),np.sin(fa)*fr.uniform(.7,2.1,NF),fr.uniform(.9,3.2,NF)],1); fcatch=fr.random(NF)<.86; ftarget=V0[fr.choice(np.where((out>.55)&(V0[:,2]<HH*.62))[0],NF,replace=False)]
# the plate
pm,pf,pos=photo.blasted('PaintedMetal006',scale=.115,tint=(.5,.60,.92),steel=('#7d8182','#a2a6a6'),depth=.030,wob=.17,want_pos=True,radial=True)
bpy.ops.mesh.primitive_plane_add(size=26,location=(0,-2,0)); pl=bpy.context.object; pl.data.materials.append(pm)
# light: one softbox from the back right, a cool rim from the left, darkness around
photo.hdri('monochrome_studio_02',.05,30)
wn=sc.world.node_tree; lp=wn.nodes.new('ShaderNodeLightPath'); mx=wn.nodes.new('ShaderNodeMixShader'); bk=wn.nodes.new('ShaderNodeBackground'); bk.inputs[0].default_value=(*srgb('#0c100f'),1); bk.inputs[1].default_value=.22; wo=[n for n in wn.nodes if n.type=='OUTPUT_WORLD'][0]; bg0=[n for n in wn.nodes if n.type=='BACKGROUND' and n is not bk][0]; wn.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); wn.links.new(bg0.outputs[0],mx.inputs[1]); wn.links.new(bk.outputs[0],mx.inputs[2]); wn.links.new(mx.outputs[0],wo.inputs[0])
photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','.1')))
light((3.6,4.4,5.2),(0,0,.6),2.6,float(E('KEY','760')),(1,.95,.87)); light((-4.6,2.6,2.6),(0,0,.9),1.5,240,(.80,.92,1)); light((-1.5,-6,3.2),(0,0,.7),3.4,float(E('FILL','46')),(1,.98,.95))
T=Vector((.02,0,1.02)); cam=camera((-1.4,-8.3,2.55),tuple(T),80,float(E('APER','.17')),None); cam.data.dof.focus_distance=(Vector((-.12,-.72,.95))-Vector(cam.location)).length
def at(t):
    fall=1-sm(0,.24,t); hit=sm(.22,.40,t); rel=sm(.50,.72,t); up=sm(.76,1.0,t)
    sq=hit*(1-rel); h=1-.60*sq; wide=1+.34*sq; lift=1.18*fall**1.5+.92*up**1.6; tilt=.22*fall-.16*up
    def warp(P):
        q=P.copy(); k=q[:,2]/HH; bulge=1+(wide-1)*(1-.45*k)+.10*sq*np.sin(k*math.pi); q[:,0]*=bulge; q[:,1]*=bulge; q[:,2]*=h; 
        if tilt: c,s=math.cos(tilt),math.sin(tilt); y=q[:,0]*c+(q[:,2]-.5)*s; zz=-q[:,0]*s+(q[:,2]-.5)*c+.5; q[:,0]=y; q[:,2]=zz
        q[:,2]+=lift; fl=q[:,2]<.012; q[fl,2]=.012*np.exp((q[fl,2]-.012)*3); return q
    me.vertices.foreach_set('co',warp(V0).astype(np.float32).ravel()); me.update()
    gc=warp(GC); gm.vertices.foreach_set('co',(gv+gc[go]).astype(np.float32).ravel()); gm.update()
    clean=.10+1.42*sm(.26,.52,t); pf[0].default_value=-9 if t<.25 else clean
    a=max(0,(t-.29)/.34); tt=min(1,a); p=f0*(1+.10*sq)[None] if False else f0+fvel*(tt*(1-.42*tt))*.62; p[:,2]=np.maximum(.015,p[:,2]-1.15*tt*tt*.62)
    catch=sm(.50,.74,t); tg=warp(ftarget); p=np.where(fcatch[:,None],p*(1-catch)+tg*catch,p); vis=(frad<clean+.05)&(t>.27); p[~vis]=(0,0,-5)
    spin=t*6; fm.vertices.foreach_set('co',(fmv+p[fo_]).astype(np.float32).ravel()); fm.update()
if '--film' in ARGV:
    n=int(ARGV[ARGV.index('--film')+1]); os.makedirs(OUT,exist_ok=True)
    order=sorted(range(n),key=lambda i:(i%4!=0,i%2!=0,i))
    if E('PART'): k,m=map(int,E('PART').split('/')); order=[i for i in range(n) if i%m==k]      # PART=3/14: this machine's share (farm)
    for i in order:
        f=f'{OUT}/{i:03d}.png'
        if os.path.exists(f): continue
        at(i/(n-1)); a=time.time(); render(f); print(i,round(time.time()-a),flush=True)
else:
    for t in [float(x) for x in ARGV] or [.3]: at(t); a=time.time(); render(f'{OUT}-{t}.png'); print(t,'seconds',round(time.time()-a),flush=True)
