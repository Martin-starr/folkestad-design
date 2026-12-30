"""Sure Powder, the coat itself, second try. 1 unit = 100 microns. A sawn edge seen from the front: bright aluminium, 60 microns of colour, and one human hair lying on top, cut in the same plane so its round end can be measured against the coat.
   WHAT=white,black  PORTRAIT=1  S=.25 SPP=24 OUT=out/m2"""
from ukit import *
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); out=E('OUT','out/m2'); W,H=((1240,2100) if por else (2400,1500))
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=3; s.cycles.transmission_bounces=4; s.cycles.sample_clamp_indirect=5; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','.05')))
V=lambda k,d:[float(x) for x in E(k,d).split(',')]; CO=[]
def smooth(nx,ny,cx,cy,seed):
    q=np.random.default_rng(seed).uniform(-1,1,(cy+3,cx+3)); gx=np.linspace(0,cx,nx); gy=np.linspace(0,cy,ny); ix=gx.astype(int); iy=gy.astype(int); fx=gx-ix; fy=gy-iy; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); A=q[iy][:,ix]; B=q[iy][:,ix+1]; C=q[iy+1][:,ix]; F_=q[iy+1][:,ix+1]; return (A*(1-fx)+B*fx)*(1-fy[:,None])+(C*(1-fx)+F_*fx)*fy[:,None]
XW,YD=16.0,60.0; nx,ny=900,700; x=np.linspace(-XW,XW,nx); y=np.concatenate([np.linspace(0,12,520),np.linspace(12.1,YD,ny-520)])
def sheet(Z,name,mat,low,lip=.0):
    """A surface, its cut face towards us, and a softly rounded edge between them."""
    X,Y=np.meshgrid(x,y); v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(ny-1)[:,None]; j=np.arange(nx-1)[None,:]; F=np.stack(np.broadcast_arrays(i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j),-1).reshape(-1,4); k=len(v); extra=[]; f2=[]
    ed=[(0,0)]+[(-lip*(1-math.cos(a)),-lip*math.sin(a)) for a in np.linspace(.3,math.pi/2,5)] if lip else [(0,0)]
    rows=[np.stack([x,np.full(nx,dy+0.0),Z[0]+dz],-1) for dz,dy in [(a[0],a[1]) for a in ed[1:]]]+[np.stack([x,np.full(nx,-lip),low],-1)]
    allv=np.concatenate([v]+rows); prev=np.arange(nx)
    for q in range(len(rows)): cur=k+q*nx+np.arange(nx); f2.append(np.stack([cur[:-1],cur[1:],prev[1:],prev[:-1]],-1)); prev=cur
    F=np.concatenate([F]+f2); me=D.meshes.new(name); me.vertices.add(len(allv)); me.vertices.foreach_set('co',allv.astype('f4').ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i4')); me.update(); me.validate(); o=D.objects.new(name,me); bpy.context.collection.objects.link(o)
    sm=np.ones(len(F),bool); sm[-(nx-1):]=False; me.polygons.foreach_set('use_smooth',sm); 
    if mat: me.materials.append(mat)
    return o
# metal: extruded aluminium, sawn and polished. Fine lines all one way, a few deeper ones
al=Mat('al'); mp=al.t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,math.radians(float(E('LINE','.6'))),0); mp.inputs['Scale'].default_value=(.0045,1,1); al.t.links.new(al.c.outputs['Object'],mp.inputs[0]); l1=al.noise(16,3,.75,vec=mp.outputs[0]); l2=al.noise(70,3,.8,vec=mp.outputs[0]); l3=al.noise(3.2,3,.6,vec=mp.outputs[0]); deep=al.ramp(l1,[(.64,(0,0,0)),(.70,(1,1,1))]); gr=al.noise(5,5,.6)
al.set(Base_Color=al.mix(al.math('ADD',al.math('MULTIPLY',l2,.55),al.math('MULTIPLY',l3,.35)),srgb('#d3d6d7'),srgb('#f4f5f5')),Metallic=1.0,Roughness=al.math('ADD',.24,al.math('MULTIPLY',l2,.16))); al.bump(al.math('SUBTRACT',al.math('MULTIPLY',l2,.5),al.math('MULTIPLY',deep,.35)),float(E('LB','.34')),.010)
inter=sum(a*smooth(nx,ny,int(32*f),int(60*f),k) for k,(a,f) in enumerate(((.012,1.5),(.010,5),(.006,14)))); peel=sum(a*smooth(nx,ny,max(2,int(32*f)),max(2,int(60*f)),k+9) for k,(a,f) in enumerate(((.055,.22),(.045,.62),(.020,1.5))))
sheet(inter,'alu',al.m,np.full(nx,-12.0)); top=.60+peel; T0=top
CO.append(sheet(top,'coat',None,inter[0],.018))
def coat(v):
    m=Mat('coat'); ge=m.t.nodes.new('ShaderNodeNewGeometry'); sp=m.t.nodes.new('ShaderNodeSeparateXYZ'); m.t.links.new(ge.outputs['True Normal'],sp.inputs[0]); cutf=m.math('GREATER_THAN',m.math('MULTIPLY',sp.outputs[1],-1.0),.92)
    vo=m.t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=7.5; m.t.links.new(m.c.outputs['Object'],vo.inputs['Vector']); pore=m.math('LESS_THAN',vo.outputs[0],.085); fl=m.ramp(m.noise(52,3,.7),[(.36,(.90,.90,.90)),(.60,(1.0,1.0,1.0))]); mx=m.t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[6].default_value=(v,v,v,1); m.t.links.new(cutf,mx.inputs[0]); m.t.links.new(m.mix(m.math('MULTIPLY',pore,.6),fl,(.35,.35,.35)),mx.inputs[7]); m.t.links.new(mx.outputs[2],m.b.inputs['Base Color'])
    m.t.links.new(m.math('ADD',float(E('CR','.21')),m.math('MULTIPLY',cutf,.62)),m.b.inputs['Roughness']); m.bump(m.math('ADD',m.math('MULTIPLY',m.noise(30,3,.6),.10),m.math('MULTIPLY',m.math('MULTIPLY',cutf,m.noise(46,3,.7)),.6)),.30,.02); return m.m
# the hair: 70 microns, runs away from us, its end cut flush
rs=.35; A0=V('HA','.62,-.10') if not por else V('HA','.30,-.10'); an=math.radians(float(E('HR','21' if not por else '20'))); d0=Vector((math.sin(an),math.cos(an),0)); P=[]; Ltot=float(E('HL','34')); NL=5200
for i in range(NL): t=(i/(NL-1))**1.6*Ltot; bend=float(E('BEND','.013'))*t*t-.00021*t**3; P.append((t,Vector((A0[0],A0[1],0))+d0*t+Vector((-math.cos(an),math.sin(an),0))*bend))
def topz(px,py):
    ix=min(nx-1,max(0,int((px+XW)/(2*XW)*(nx-1)))); iy=min(ny-1,int(np.searchsorted(y,max(0,py)))); return T0[iy,ix]
zc=.60+.055+rs*.985; M=300; vv=np.zeros((NL,M,3)); lv=np.zeros((NL,M)); ang=np.linspace(0,2*math.pi,M,endpoint=False); g=np.random.default_rng(4)
def ring(L,k): return np.sin(ang*1+L*.7+k)*.30+np.sin(ang*3-L*1.9+k*2)*.22+np.sin(ang*7+L*3.1+k)*.16+np.sin(ang*13-L*5.3)*.11+np.sin(ang*29+L*8.1+k)*.06+np.sin(ang*47-L*13.0)*.035
STEP=float(E('SC','.085')); prev=None
for i,(t,p) in enumerate(P):
    q=P[min(i+1,NL-1)][1]-P[max(i-1,0)][1]; d=q.normalized(); up=Vector((0,0,1)); sx=d.cross(up).normalized(); tt=(t/STEP+1.35*ring(t,0)+.55*np.sin(t*2.3))%1.0; r=rs*(1+.012*np.sin(ang*2+.4)) -.0135*(1-tt); vv[i]=np.array(p)[None,:]+np.array([0,0,zc])+np.outer(np.cos(ang)*r,np.array(sx))+np.outer(np.sin(ang)*r*.96,np.array(up)); lv[i]=tt
i=np.arange(NL-1)[:,None]; j=np.arange(M)[None,:]; F=np.stack(np.broadcast_arrays(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j),-1).reshape(-1,4)
me=D.meshes.new('hair'); vs=vv.reshape(-1,3); me.vertices.add(len(vs)); me.vertices.foreach_set('co',vs.astype('f4').ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i4')); me.update(); me.validate(); ha=D.objects.new('hair',me); bpy.context.collection.objects.link(ha); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); at=me.attributes.new('sw','FLOAT','POINT'); at.data.foreach_set('value',lv.astype('f4').ravel())
hm=Mat('hair'); a_=hm.t.nodes.new('ShaderNodeAttribute'); a_.attribute_name='sw'; f=a_.outputs['Fac']; hn=hm.noise(6,4,.6); HC=E('HAIRC','#3c2618,#6b472f').split(','); base=hm.ramp(hn,[(.35,srgb(HC[0])),(.68,srgb(HC[1]))]); edge=hm.ramp(f,[(0.0,(.10,.10,.10)),(.10,(.34,.34,.34)),(.26,(.88,.88,.88)),(.84,(1,1,1)),(.94,(1.9,1.8,1.7)),(1.0,(1.6,1.5,1.4))]); mu=hm.t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; hm.t.links.new(base,mu.inputs[6]); hm.t.links.new(edge,mu.inputs[7]); hm.set(Base_Color=mu.outputs[2],Roughness=float(E('HRO','.62'))); hm.b.inputs['Specular IOR Level'].default_value=.22; me.materials.append(hm.m)
# its cut end: cortex with fine fibres, a darker rim and a pale core
c0=vv[0]; ce=c0.mean(0); nr=40; ev=[tuple(ce)]; ef=[]
for k in range(1,nr+1):
    for q in range(M): w=k/nr; ev.append(tuple(ce+(c0[q]-ce)*w+np.array([0,-.012*(1-w**6),0])))
ef+=[(0,1+(q+1)%M,1+q) for q in range(M)]
for k in range(1,nr): b0,b1=1+(k-1)*M,1+k*M; ef+=[(b0+q,b0+(q+1)%M,b1+(q+1)%M,b1+q) for q in range(M)]
en=mesh('end',ev,ef); [setattr(p,'use_smooth',True) for p in en.data.polygons]; r_=en.data.attributes.new('r','FLOAT','POINT'); r_.data.foreach_set('value',np.array([0]+[k/nr for k in range(1,nr+1) for _ in range(M)],'f4')); em=Mat('end'); ra=em.t.nodes.new('ShaderNodeAttribute'); ra.attribute_name='r'; n1=em.noise(34,4,.7); n2=em.noise(9,4,.6); rr_=em.math('ADD',ra.outputs['Fac'],em.math('MULTIPLY',em.math('SUBTRACT',n2,.5),.10)); EC=E('ENDC','#54382a,#4a3022,#2f1e15,#1c110b').split(','); cc=em.ramp(rr_,[(.0,srgb(EC[2])),(.13,srgb(EC[2])),(.20,srgb(EC[0])),(.72,srgb(EC[1])),(.90,srgb(EC[2])),(.955,srgb(EC[3])),(1.0,srgb(EC[3]))]); em.set(Base_Color=em.mix(em.math('MULTIPLY',em.ramp(n1,[(.5,(0,0,0)),(.62,(1,1,1))]),.22),cc,srgb(EC[3])),Roughness=.62); em.bump(n1,.35,.01); en.data.materials.append(em.m)
# light: a big soft window behind to the left (the gloss), one in front for the metal, dark sides so metal looks like metal
w_=s.world.node_tree.nodes['Background']; w_.inputs[0].default_value=(.62,.68,.74,1); w_.inputs[1].default_value=float(E('SKY','.34'))
light(V('L1','-9,16,13'),(0,2,.5),float(E('L1S','9')),float(E('KEY','5200')),(1,.96,.90)); light(V('L2','-6,-12,6.5'),(0,0,0),6,float(E('FILL','2100')),(1,.97,.93),4); light(V('L5','-2.5,-13,-5.2'),(-.4,0,-.6),float(E('L5S','11')),float(E('MET','1050')),(1,.99,.97),5); light(V('L3','9,-9,3'),(1,0,0),3.4,float(E('SIDE','620')),(.84,.91,1)); light((5,7,5),(.6,2,1),2.2,float(E('RIM','420')),(1,.97,.92))
fl=light((-3,-12,2.5),(0,0,.3),7,float(E('FACE','900')),(1,.98,.95),4); fc=D.collections.new('facelit'); [fc.objects.link(o) for o in CO]; fl.light_linking.receiver_collection=fc
bg=box(-200,130,-60,400,.1,200,None,0,'bg'); bm=Mat('bg'); bm.set(Base_Color=srgb('#c9d0d4'),Roughness=1); bg.data.materials.append(bm.m)
a,b,l=(V('FROM','-1.0,-9.2,3.0'),V('TO','-.10,0,.52'),62) if not por else (V('FROM','-.7,-9.2,3.3'),V('TO','.02,0,.62'),74); cam=camera(a,b,float(E('LENS',l)),float(E('FST','.85')),(Vector((A0[0],0,.6))-Vector(a)).length); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.shift_x,cam.data.shift_y=V('SH','0,.03' if not por else '0,.0')
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
from bpy_extras.object_utils import world_to_camera_view as wv
pr=lambda p:[round(c,4) for c in wv(s,cam,Vector(p))[:2]]; print('MARK coat',{k:[pr((k,-.018,0)),pr((k,-.018,.6))] for k in(-2.2,-1.8,-1.4,-1.0,-.6,-.4)},'hair',pr((A0[0],A0[1],zc-rs*.96)),pr((A0[0],A0[1],zc+rs*.96)),'side',pr(tuple(c0[:,0].min() if i==0 else (A0[1] if i==1 else zc) for i in range(3))),pr(tuple(c0[:,0].max() if i==0 else (A0[1] if i==1 else zc) for i in range(3))))
MM=dict(white=coat(.86),black=coat(0.0))
if E('BORDER'): b_=[float(v) for v in E('BORDER').split(',')]; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b_
for k in E('WHAT','white').split(','):
    t0=time.time(); [(o.data.materials.clear(),o.data.materials.append(MM[k])) for o in CO]; render(f"{out}-micro-{k}.png"); print('micro',k,'seconds',round(time.time()-t0),flush=True)
