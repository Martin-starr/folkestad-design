"""The old company sign on the quay, half painted. S=1 is 2400x1500, PORTRAIT=1 the phone. The lens is shifted sideways: the face stays a perfect rectangle, so the page can lie on it, and the side of the sign still shows."""
import sys,os,math,time,ast; E=os.environ.get; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy, coat, roller
from studio import *
import photo
from mathutils import Vector,Matrix
S=float(E('S','.3')); SPP=int(E('SPP','24')); POR=int(E('PORTRAIT','0')); OUT=E('OUT','/tmp/quay'); MATS=photo.MATS; V=lambda k,d:[float(v) for v in E(k,d).split(',')]; F=lambda k,d:float(E(k,str(d)))
W,H=(1240,2688) if POR else (2400,1500); W,H=int(W*S),int(H*S); CSSW=393 if POR else 1440
sc=reset(W,H,SPP,'AgX',0.0); sc.render.film_transparent=False; c_=sc.cycles; c_.max_bounces=8; c_.transparent_max_bounces=10
photo.look('AgX','None',F('EXP',.0)); sc.view_settings.view_transform=E('VIEW','Khronos PBR Neutral')
# ---------------------------------------------------------------- lens
PW,PH=(2.05,2.95) if POR else (5.6,2.9); LEG=F('LEG',.36); DEP=F('DEPTH',.24 if not POR else .16); DIST=F('DIST',15 if not POR else 9); EYE=F('EYE',.9); SW=F('SW',1084 if not POR else 353); TOP=F('TOPY',72 if not POR else 92); CX=F('CX',-5.0 if not POR else -2.3); OFF=F('OFFX',0)
k=W/CSSW; f=SW/PW*DIST*k; gy=(TOP+(PH+LEG)*SW/PW)*k; HOR=(gy-EYE*f/DIST)/H; cam=bpy.data.cameras.new('c'); cam.sensor_width=36; cam.sensor_fit='HORIZONTAL'; cam.lens=f/W*36; co=bpy.data.objects.new('c',cam); co.location=(CX,-DIST,EYE); co.rotation_euler=(math.radians(90),0,0); bpy.context.collection.objects.link(co); sc.camera=co; cam.clip_end=20000; cam.shift_y=(HOR-.5)*H/W; SHX=(-CX*f/DIST-OFF*k)/W; cam.shift_x=SHX
def px(x,y,z): d=y+DIST; return (W*(.5-SHX)+(x-CX)*f/d)/k,(H*HOR-(z-EYE)*f/d)/k
def world_at(cx,cy): d=EYE*f/((cy*k)-H*HOR); return CX+((cx*k)-W*(.5-SHX))*d/f, d-DIST      # where on the ground a css pixel is
print('SIGN css',[round(v,1) for v in(*px(-PW/2,0,LEG+PH),*px(PW/2,0,LEG))],'horizon',round(HOR*H/k),'ground',round(gy/k),'foot of frame',[round(v,1) for v in world_at(0,H/k)],flush=True)
def cbox(x,y,z,a,d,h,mat=None,bv=.02): return box(x-a/2,y-d/2,z-h/2,a,d,h,mat,bv)
# ---------------------------------------------------------------- the sign
def rrect(w,h,r,n=8):
    p=[]
    for cx,cz,a0 in((w/2-r,h-r,0),(-w/2+r,h-r,90),(-w/2+r,r,180),(w/2-r,r,270)): p+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return p
def slab(name,w,h,r,d,bev):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=d/2-bev; cu.bevel_depth=bev; cu.bevel_resolution=3; p=rrect(w-2*bev,h-2*bev,r); s=cu.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u=True
    for q,(x,z) in zip(s.points,p): q.co=(x,z+bev,0,1)
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.rotation_euler=(math.radians(90),0,0); return o
pl=slab('sign',PW,PH,.018,DEP,.007); pl.location=(0,DEP/2,LEG); tex=E('TEX','/tmp/sg'); m=Mat('paint'); t=m.t; sep=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(m.c.outputs['Object'],sep.inputs[0]); cmb=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(m.math('ADD',m.math('DIVIDE',sep.outputs[0],PW),.5),cmb.inputs[0]); t.links.new(m.math('DIVIDE',sep.outputs[1],PH),cmb.inputs[1])
def img(f_,col): i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f_); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; i.extension='EXTEND'; i.interpolation='Cubic'; t.links.new(cmb.outputs[0],i.inputs[0]); return i.outputs[0]
q=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(img(tex+'_d.png',0),q.inputs[0]); m.set(Base_Color=img(tex+'_c.png',1),Roughness=q.outputs[0],Coat_Weight=m.math('MULTIPLY',q.outputs[1],F('COAT',.5)),Coat_Roughness=.08); m.b.inputs['Specular IOR Level'].default_value=F('SPEC',.35); m.bump(q.outputs[2],1.0,F('BUMP',.004)); pl.data.materials.clear(); pl.data.materials.append(m.m); sd_=Mat('side'); _sx=sd_.t.nodes.new('ShaderNodeSeparateXYZ'); sd_.t.links.new(sd_.c.outputs['Object'],_sx.inputs[0]); sd_.set(Base_Color=sd_.mix(sd_.ramp(sd_.math('ADD',sd_.math('MULTIPLY',sd_.math('SUBTRACT',_sx.outputs[0],.585 if not POR else 9),50),.5),[(.0,(0,0,0)),(1.0,(1,1,1))]),srgb(E('SIDEC','#2034cc')),srgb('#8d7a5c')),Roughness=.75); sd_.b.inputs['Specular IOR Level'].default_value=.12; pl.data.materials.append(sd_.m)
for f_ in pl.data.polygons:
    if f_.normal.z<.6: f_.material_index=1
gv=Mat('galv'); gv.set(Base_Color=srgb(E('GALV','#a9adad')),Metallic=.75,Roughness=.46); g2=Mat('galv2'); g2.set(Base_Color=srgb('#8d9090'),Metallic=.8,Roughness=.5); LX=PW*.34
for x in(-LX,LX):
    cbox(x,DEP/2,LEG/2+.2,.12 if not POR else .09,.12 if not POR else .09,LEG+.4,gv.m,.008); cbox(x,DEP/2,.010,.30 if not POR else .22,.30 if not POR else .22,.034,g2.m,.003)
    for a in(-1,1):
        for b in(-1,1): u=(.11 if not POR else .08); cyl((x+a*u,DEP/2+b*u,.030),.011,.034,g2.m,(0,0,0),6,.001)
# ---------------------------------------------------------------- ground helpers
def tileimg(p): a=cv2.imread(p,cv2.IMREAD_UNCHANGED); a=a if a.ndim==2 else a[...,0]; return a.astype(np.float32)/(65535 if a.dtype==np.uint16 else 255)
def samp(a,x,y,scale,rot=0): n=a.shape[0]; c,s=math.cos(rot),math.sin(rot); return cv2.remap(a,(((x*c-y*s)/scale)%1.0*n).astype(np.float32),(((x*s+y*c)/scale)%1.0*n).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def vn(x,y,sc_,seed): r=np.random.default_rng(seed); a=r.random((256,256),np.float32); a=np.pad(a,((0,4),(0,4)),'wrap'); return cv2.remap(a,((x/sc_)%256).astype(np.float32),((y/sc_)%256).astype(np.float32),cv2.INTER_CUBIC)
def fb(x,y,s,seed,o=4): return sum(vn(x+7*i,y-5*i,s/2**i,seed+i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
def persp(q,near,far,h): y0,y1=h*f/far,h*f/near; rows=int((y1-y0)*q)+2; cols=int(W*1.24*q); ys=np.linspace(y0,y1,rows); d=h*f/ys; xs=np.linspace(SHX-.62,SHX+.62,cols)*W/f; return (xs[None,:]*d[:,None]).astype(np.float32)+CX,(d[:,None]*np.ones_like(xs)[None,:]).astype(np.float32)-DIST
def surf(name,X,Y,Z,mat,att=None):
    rows,cols=X.shape; v=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32); idx=np.arange(rows*cols).reshape(rows,cols); fc=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(fc.size); me.loops.foreach_set('vertex_index',fc.ravel()); me.polygons.add(len(fc)); me.polygons.foreach_set('loop_start',np.arange(0,fc.size,4)); me.polygons.foreach_set('loop_total',np.full(len(fc),4)); me.polygons.foreach_set('use_smooth',np.ones(len(fc),bool)); me.update()
    for k_,a in(att or {}).items(): b=me.attributes.new(k_,'FLOAT','POINT'); b.data.foreach_set('value',a.astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); return o
# ---------------------------------------------------------------- the quay: poured concrete, joints, a big puddle in front of the sign
G=F('GRID',1.0); KY=F('KERB',4.6); near=EYE*f/(H*(1-HOR)*1.05); X,Y=persp(G,near,KY+DIST+.2,EYE); CN=E('CONC','dirty_concrete'); CS=F('CSC',3.0); disp=tileimg(f'{MATS}/ph_{CN}/{CN}_Displacement.jpg'); JX,JY=F('JX',3.6),F('JY',3.4); jx0,jy0=F('JX0',.9),F('JY0',1.35)
gx=np.abs(((X-jx0)/JX+.5)%1-.5)*JX; gyj=np.abs(((Y-jy0)/JY+.5)%1-.5)*JY; ix=np.floor((X-jx0)/JX).astype(int); iy=np.floor((Y-jy0)/JY).astype(int); rs=np.random.default_rng(3).random((64,64,3)); sl=rs[ix%64,iy%64]
jw=.008+.004*vn(X,Y,.11,9); jd=np.minimum(gx,gyj)+(vn(X,Y,.035,19)-.5)*.010; joint=1/(1+np.exp(np.clip((jd-jw)/.0022,-40,40)))
Z=(sl[...,0]-.5)*.010+(sl[...,1]-.5)*.006*((X-jx0)/JX%1-.5)+(fb(X,Y,2.6,5)-.5)*F('ROLLZ',.030)+(samp(disp,X,Y,CS,.3)-.5)*F('CDISP',.0028)+F('DRY',.0075)
a=V('PUD','-.35,-3.1,3.3,2.9,.030' if not POR else '0,-2.2,1.5,2.0,.026'); u=np.maximum(np.abs(X-a[0]+(fb(X,Y,1.4,33)-.5)*1.5)-a[2]*.62,0)/(a[2]*.42); v_=np.maximum(np.abs(Y-a[1]+(fb(X,Y,1.1,43)-.5)*1.3)-a[3]*.62,0)/(a[3]*.42); Z-=a[4]*np.exp(-(u*u+v_*v_)); Z+=F('NEARUP',.022)*np.clip((-F('NEARY',6.55 if not POR else 4.9)-Y+(fb(X,Y,1.2,53)-.5)*1.2)/.7,0,1); Z-=joint*.016
wet=np.clip(1-Z/F('WETZ',.009),0,1)**.8; sm=Mat('conc'); ge=sm.t.nodes.new('ShaderNodeNewGeometry'); mp=sm.t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/CS,)*3; mp.inputs['Rotation'].default_value=(0,0,.3); sm.t.links.new(ge.outputs['Position'],mp.inputs[0])
def simg(p,col): i=sm.t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(p,check_existing=True); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; sm.t.links.new(mp.outputs[0],i.inputs[0]); return i.outputs[0]
wa=sm.t.nodes.new('ShaderNodeAttribute'); wa.attribute_name='wet'; w=wa.outputs['Fac']; ja=sm.t.nodes.new('ShaderNodeAttribute'); ja.attribute_name='joint'; hv=sm.t.nodes.new('ShaderNodeHueSaturation'); hv.inputs['Saturation'].default_value=F('CSAT',.45); hv.inputs['Value'].default_value=F('CVAL',1.32); bc_=sm.t.nodes.new('ShaderNodeMix'); bc_.data_type='RGBA'; bc_.inputs[0].default_value=F('CFLAT',.30); bc_.inputs[7].default_value=(*srgb(E('CMEAN','#8f8c86')),1); sm.t.links.new(simg(f'{MATS}/ph_{CN}/{CN}_Color.jpg',1),bc_.inputs[6]); sm.t.links.new(bc_.outputs[2],hv.inputs['Color'])
dk=sm.t.nodes.new('ShaderNodeMix'); dk.data_type='RGBA'; dk.blend_type='MULTIPLY'; sm.t.links.new(w,dk.inputs[0]); sm.t.links.new(hv.outputs[0],dk.inputs[6]); dk.inputs[7].default_value=(.27,.268,.265,1); jk=sm.t.nodes.new('ShaderNodeMix'); jk.data_type='RGBA'; jk.blend_type='MULTIPLY'; sm.t.links.new(ja.outputs['Fac'],jk.inputs[0]); sm.t.links.new(dk.outputs[2],jk.inputs[6]); jk.inputs[7].default_value=(.22,.21,.20,1)
sm.t.links.new(sm.math('SUBTRACT',.40,sm.math('MULTIPLY',w,F('WETSPEC',.30))),sm.b.inputs['Specular IOR Level']); sm.set(Base_Color=jk.outputs[2],Roughness=sm.math('SUBTRACT',.78,sm.math('MULTIPLY',w,.50)),Coat_Weight=sm.math('MULTIPLY',w,F('WETC',.10)),Coat_Roughness=.20); sm.bump(simg(f'{MATS}/ph_{CN}/{CN}_Displacement.jpg',0),F('CBUMP',.35),.004); surf('quay',X,Y,Z,sm.m,{'wet':wet,'joint':joint})
def watermat(name,rough,scale,strength,dist,refl,tint):
    wm=bpy.data.materials.new(name); wm.use_nodes=True; t=wm.node_tree; N=t.nodes; N.clear(); out=N.new('ShaderNodeOutputMaterial'); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=rough; tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*srgb(tint),1); fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.34; mx=N.new('ShaderNodeMixShader'); no=N.new('ShaderNodeTexNoise'); tc=N.new('ShaderNodeTexCoord'); mpw=N.new('ShaderNodeMapping'); mpw.inputs['Scale'].default_value=scale; t.links.new(tc.outputs['Object'],mpw.inputs[0]); t.links.new(mpw.outputs[0],no.inputs[0]); no.inputs['Detail'].default_value=1; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=strength; bu.inputs['Distance'].default_value=dist; t.links.new(no.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],gl.inputs['Normal']); t.links.new(bu.outputs[0],fr.inputs['Normal'])
    fm=N.new('ShaderNodeMath'); fm.operation='MULTIPLY'; fm.use_clamp=True; fm.inputs[1].default_value=refl; t.links.new(fr.outputs[0],fm.inputs[0]); t.links.new(fm.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0]); return wm
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,(KY-DIST)/2,0)); q=bpy.context.object; q.name='puddle'; q.scale=(80,KY+DIST,1); q.data.materials.append(watermat('pud',F('GLR',.022),(2.2,2.8,3),F('RIPPLE',.010),.01,F('REFL',1.35),'#dfe3e0')); q.visible_shadow=False
# ---------------------------------------------------------------- kerb, bollard, sea, land, a ship
km=Mat('kerb'); km.set(Base_Color=srgb(E('KERBC','#a9a69d')),Roughness=.75); kn=km.noise(3,6) if hasattr(km,'noise') else None
for i in range(-3,12): x0=CX+i*3.0-.4; cbox(x0+1.5,KY+.2,.13,2.985,.40,.30,km.m,.018)
wl=Mat('wall'); wl.set(Base_Color=srgb('#5b5a55'),Roughness=.9); cbox(0,KY+.36,-1.2,200,.12,2.2,wl.m,.0)
iron=Mat('iron'); iron.set(Base_Color=srgb(E('IRON','#2b2a28')),Roughness=.48,Metallic=.2)
def lathe(name,prof,mat,loc,n=96):
    a=np.linspace(0,2*np.pi,n,endpoint=False); v=[(r*math.cos(t_),r*math.sin(t_),z) for r,z in prof for t_ in a]; fc=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; o=mesh(name,v,fc,mat); o.location=loc
    for p in o.data.polygons: p.use_smooth=True
    return o
bx,by=V('BOLL','-2.98,3.55' if not POR else '1.9,3.4'); BOL=E('BOLLARD','0')=='1'
if BOL: pf=np.array([(0,.0),(.30,.0),(.302,.018),(.298,.036),(.27,.050),(.205,.066),(.170,.10),(.156,.16),(.154,.22),(.158,.28),(.176,.325),(.215,.358),(.246,.392),(.258,.43),(.250,.468),(.214,.498),(.14,.516),(.06,.523),(0,.524)]); tt=np.linspace(0,len(pf)-1,160); i0=np.clip(np.floor(tt).astype(int),0,len(pf)-2); fr_=(tt-i0)[:,None]; P0,P1,P2,P3=[pf[np.clip(i0+k_,0,len(pf)-1)] for k_ in(-1,0,1,2)]; cr=.5*((2*P1)+(-P0+P2)*fr_+(2*P0-5*P1+4*P2-P3)*fr_**2+(-P0+3*P1-3*P2+P3)*fr_**3); cr[:,0]=np.maximum(cr[:,0],0); lathe('bollard',[tuple(v_) for v_ in cr],iron.m,(bx,by,.01),160)
if BOL and E('ROPE','1')=='1':
    rm=Mat('rope'); rm.set(Base_Color=srgb(E('ROPEC','#d9d3c2')),Roughness=.9); rr_=np.random.default_rng(5); an_=np.linspace(0,2*np.pi*3.25,420); rz=.115+an_/(2*np.pi)*.047+.004*np.sin(an_*2.3); rad_=.180+.006*np.sin(an_*1.7+1); pts=[(bx+math.cos(q_+2.2)*r_,by+math.sin(q_+2.2)*r_,.01+z_) for q_,r_,z_ in zip(an_,rad_,rz)]; e0=np.array(pts[-1]); e1=np.array([bx+.62,KY+.05,.315]); e2=np.array([bx+.86,KY+.46,.10]); pts+=[tuple(e0+(e1-e0)*t_+np.array([0,0,-.05*math.sin(math.pi*t_)])) for t_ in np.linspace(.03,1,30)]+[tuple(e1+(e2-e1)*t_) for t_ in np.linspace(.1,1,12)]
    p_=np.array(pts); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p_,axis=0),axis=1))]; n_=int(L_[-1]/.004); lt=np.linspace(0,L_[-1],n_); p_=np.stack([np.interp(lt,L_,p_[:,k_]) for k_ in range(3)],1); tg=np.gradient(p_,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; up=np.array([.2,.1,1.]); n1_=np.cross(tg,up); n1_/=np.linalg.norm(n1_,axis=1)[:,None]; n2_=np.cross(tg,n1_)
    for k_ in range(3): ph_=lt/.050*2*np.pi/1.0+k_*2*np.pi/3; roller.tube([tuple(v_) for v_ in p_+(n1_*np.cos(ph_)[:,None]+n2_*np.sin(ph_)[:,None])*.0098],.0112,rm.m)
SEA=-1.7; Xs,Ys=persp(F('SGRID',.7),KY+DIST+.55,9000,EYE-SEA); dd=Ys+DIST; amp=1/(1+(dd/260)**1.2); Zs=SEA+((fb(Xs*.55+Ys*.12,Ys,2.2,51,3)-.5)*.16+(fb(Xs*.4,Ys,9,61,3)-.5)*.34)*F('WAVES',1)*np.clip(amp+.25,0,1); sw=Mat('sea'); cd=sw.t.nodes.new('ShaderNodeCameraData'); hz=sw.math('SUBTRACT',1.0,sw.math('POWER',2.718,sw.math('DIVIDE',cd.outputs['View Distance'],-F('HAZE',2600)))); ns=sw.t.nodes.new('ShaderNodeTexNoise'); mps=sw.t.nodes.new('ShaderNodeMapping'); mps.inputs['Scale'].default_value=(.7,1.9,1); sw.t.links.new(sw.c.outputs['Object'],mps.inputs[0]); sw.t.links.new(mps.outputs[0],ns.inputs[0]); ns.inputs['Detail'].default_value=4
sw.set(Base_Color=srgb(E('SEAC','#54707c')),Roughness=.16); sw.bump(ns.outputs[0],.5,.12); AIRC=E('AIRC','#dfe5e8')
def hazed(M,amount):      # lay the air over a material
    t=M.t; out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; em=t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*srgb(AIRC),1); em.inputs[1].default_value=F('AIRE',.85); mi=t.nodes.new('ShaderNodeMixShader'); src=out.inputs[0].links[0].from_socket; t.links.new(src,mi.inputs[1]); t.links.new(em.outputs[0],mi.inputs[2])
    if isinstance(amount,(int,float)): mi.inputs[0].default_value=amount
    else: t.links.new(amount,mi.inputs[0])
    t.links.new(mi.outputs[0],out.inputs[0])
hazed(sw,hz); surf('sea',Xs,Ys,Zs,sw.m)
def land(d,base,amp_,seed,haze,col):
    xs=np.linspace(SHX-.62,SHX+.62,700)*W/f*d+CX; r=fb(xs[None,:].astype(np.float32),np.full((1,700),seed*9.,np.float32),d*.16,seed,5)[0]; hh=np.maximum(0,base+(r-.5)*2*amp_); lm=Mat('land'); lm.set(Base_Color=srgb(col),Roughness=1); hazed(lm,haze); v=[(x,d-DIST,SEA-3) for x in xs]+[(x,d-DIST,SEA+h_) for x,h_ in zip(xs,hh)]; mesh('land',v,[(i,i+1,701+i,700+i) for i in range(699)],lm.m)
if E('LAND','0')=='1': land(8000,F('LANDH',26),40,4,.80,'#51605f'); land(5200,F('LANDH2',4),22,9,.66,'#46534f')
def ship(css,d,L=84,haze=.60):
    x0=CX+((css*k)-W*(.5-SHX))*d/f; y=d-DIST; hu=Mat('hull'); hu.set(Base_Color=srgb(E('HULL','#8c2f22')),Roughness=.6); wh=Mat('white'); wh.set(Base_Color=srgb('#e9e7e0'),Roughness=.6); dkm=Mat('glassy'); dkm.set(Base_Color=srgb('#23282b'),Roughness=.3)
    for M in(hu,wh,dkm): hazed(M,haze)
    z=SEA; o=L/2; pr=[(-o,z-1),(o-5,z-1),(o+1,z+9.5),(o-20,z+9.5),(o-22,z+5.4),(-o+1,z+5.0),(-o-.5,z+3)]; v=[(x0+a_,y-8,b_) for a_,b_ in pr]+[(x0+a_,y+8,b_) for a_,b_ in pr]; n=len(pr); mesh('hull',v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],hu.m)
    for a_,b_,w_,h_,M in((o-13,9.5,17,4,wh),(o-13.5,13.5,15,3.6,wh),(o-13.5,17.1,12,3.4,wh),(o-13,18.6,12.4,1.5,dkm),(o-20,14,3,9,wh),(o-15,24,.5,9,wh),(o-15,22,4,.4,wh),(-o+14,6.2,20,2.4,wh),(-o+34,5.8,9,2.0,hu)): cbox(x0+a_,y,z+b_+h_/2,w_,13 if w_>1 else .5,h_,M.m,.0)
def platform(css,d,w,haze):
    """a jacket platform on the horizon: four legs with bracing, three decks, quarters with a helideck, a drilling tower, two cranes, a flare boom. w = width in metres"""
    x0=CX+((css*k)-W*(.5-SHX))*d/f; y=d-DIST; st=Mat('rig'); st.set(Base_Color=srgb('#5d6668'),Roughness=.8); yl=Mat('rigy'); yl.set(Base_Color=srgb('#c9a23a'),Roughness=.7); wt=Mat('rigw'); wt.set(Base_Color=srgb('#cfd2cf'),Roughness=.7)
    for M_ in(st,yl,wt): hazed(M_,haze)
    u=w/70; z=SEA
    def beam(a,b,r,M_=st): roller.tube([(x0+a[0]*u,y+a[1]*u,z+a[2]*u),(x0+b[0]*u,y+b[1]*u,z+b[2]*u)],r*u,M_.m)
    def bx(cx,cz,w_,h_,M_=st,dp=26): cbox(x0+cx*u,y,z+(cz+h_/2)*u,w_*u,dp*u,h_*u,M_.m,.0)
    for sx in(-1,1):
        for sy in(-9,9): beam((sx*21,sy,-6),(sx*16,sy,26),1.5,yl)
    for a_,b_ in(((-20.5,2),(17,20)),((20.5,2),(-17,20)),((-20.5,2),(20.5,2)),((-17.2,19),(17.2,19))): beam((a_[0],-9,a_[1]),(b_[0],-9,b_[1]),.75,yl)
    bx(0,25,58,3.0); bx(1,32,60,1.6); bx(-1,39,56,1.6); [bx(q,28,1.2,12,st) for q in(-27,-15,-3,9,21,27)]; bx(-20,33.4,15,5.4,wt); bx(4,33.4,12,4.6,yl); bx(17,28.2,14,3.6,wt); bx(-19,40.6,18,13,wt); bx(-19,53.6,22,1.1); bx(-28,40.4,5,7,wt)
    for q in(-1,1): beam((9+q*5.5,-6,40.6),(9+q*1.2,-6,74),.5); beam((9+q*5.5,6,40.6),(9+q*1.2,6,74),.5)
    for i in range(6): a0=5.5-4.3*i/6; a1=5.5-4.3*(i+1)/6; z0,z1=40.6+33.4*i/6,40.6+33.4*(i+1)/6; beam((9-a0,-6,z0),(9+a1,-6,z1),.28); beam((9+a0,-6,z0),(9-a1,-6,z1),.28)
    bx(9,40.6,16,4,st); bx(9,73.5,4,2.4,st,6); bx(23,40.6,3,9,wt,3); beam((23,-8,49),(41,-8,62),.55,yl); bx(-6,40.6,2.6,8,wt,3); beam((-6,-8,48.6),(-22,-8,66),.5,yl); beam((28,0,34),(58,0,60),.8); beam((28,0,39),(58,0,60),.45); bx(58,59.5,1.6,3,st,2)
if E('RIG','1')=='1': platform(F('RIGX',88 if not POR else 1e4),F('RIGD',5200),F('RIGW',128),F('RIGHZ',.40))
if E('SHIP','0')=='1': ship(F('SHIPX',70 if not POR else 60),F('SHIPD',4300 if not POR else 3300))
# ---------------------------------------------------------------- somebody works here
def ladder(x,y,rot,h):
    b4=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MATS}/m_wooden_ladder/wooden_ladder.gltf'); new=[o for o in bpy.data.objects if o not in b4]; ms=[o for o in new if o.type=='MESH']; bpy.context.view_layer.update(); zs=[(o.matrix_world@Vector(c)).z for o in ms for c in o.bound_box]; kk=h/(max(zs)-min(zs)); e=bpy.data.objects.new('ladder',None); bpy.context.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.scale=(kk,kk,kk); e.location=(x,y,-min(zs)*kk+.002); e.rotation_euler=(0,0,math.radians(rot)); return e
def paintcan(x,y,z,R=.140,Hh=.270):
    from PIL import Image,ImageDraw,ImageFont
    tin=Mat('tin'); tin.set(Base_Color=srgb('#cfd2d3'),Metallic=1.0,Roughness=.24); pn=Mat('pn'); pn.set(Base_Color=srgb(E('COL','#2034cc')),Roughness=.16,Coat_Weight=1.0,Coat_Roughness=.03); cyl((x,y,z+Hh/2),R,Hh,tin.m,(0,0,0),128,.003)
    # the label: the colour by its real number, RAL 5002 is ultramarine
    iw,ih=3600,int(3600*Hh*.70/(2*math.pi*R)); im=Image.new('RGB',(iw,ih),(246,242,234)); d=ImageDraw.Draw(im); FN=os.path.expanduser('~/fonts/sw/Switzer_Complete/Fonts/OTF/Switzer-Medium.otf'); k_=iw/(2*math.pi*R); f1=ImageFont.truetype(FN,int(.058*k_)); f2=ImageFont.truetype(FN,int(.0245*k_)); d.text((iw/2,ih*.66),E('LABEL','Folkestad'),(32,52,204),font=f1,anchor='ms'); d.rectangle((0,ih*.86,iw,ih),fill=(32,52,204)); im.save(OUT+'_l.png')
    n_=128; aa=np.linspace(0,2*np.pi,n_+1); lz=[z+Hh*.10,z+Hh*.80]; P_=np.stack([np.stack([x+np.cos(aa+math.radians(-119)+math.pi)*(R+.0009),y+np.sin(aa+math.radians(-119)+math.pi)*(R+.0009),np.full(n_+1,q_)],-1) for q_ in lz]); lb=Mat('lab'); ob=roller.grid_mesh('label',P_,lb.m); uv=ob.data.uv_layers.new(name='UVMap'); vi=np.empty(len(ob.data.loops),np.int32); ob.data.loops.foreach_get('vertex_index',vi); uv.data.foreach_set('uv',np.stack([(vi%(n_+1))/n_,vi//(n_+1)],-1).astype(np.float32).ravel()); i_=lb.t.nodes.new('ShaderNodeTexImage'); i_.image=bpy.data.images.load(OUT+'_l.png'); lb.t.links.new(lb.c.outputs['UV'],i_.inputs[0]); lb.set(Base_Color=i_.outputs[0],Roughness=.5)
    a=np.linspace(0,2*np.pi,420,endpoint=False); rg=np.random.default_rng(11); ln=np.full_like(a,.011)+.004*np.sin(a*3+1)+.003*np.sin(a*8)      # paint over the edge: long, narrow runs with round ends, no two alike
    for a0,w_,l_ in((-2.02,.050,.040),(-1.72,.040,.066),(-1.36,.062,.122),(-1.10,.030,.028),(-2.42,.046,.052),(-2.72,.055,.105),(.4,.05,.07),(1.6,.05,.09),(2.6,.05,.05)): dd=np.abs((a-a0+np.pi)%(2*np.pi)-np.pi)/w_; ln=np.maximum(ln,np.where(dd<1,.011+(l_-.011)*(1-dd**5)**.5,0)+.010*np.exp(-(dd/2.2)**2))
    u=np.linspace(0,1,40); A,U=np.meshgrid(a,u); r_=R+.0042+.0016*np.sin(np.pi*np.clip(U,0,1))**.5-.0036*U**9; roller.grid_mesh('runs',np.stack([x+np.cos(A)*r_,y+np.sin(A)*r_,z+Hh+.004-U*ln[None,:]],-1),pn.m,True); cyl((x,y,z+Hh-.003),R*1.03,.013,pn.m,(0,0,0),128,.004)
    wire=Mat('wire'); wire.set(Base_Color=srgb('#b9bcbd'),Metallic=1.0,Roughness=.3); th_=np.linspace(0,np.pi,40); roller.tube([(x+math.cos(t_)*R*1.05,y-.055*math.sin(t_),z+Hh*.86-.085*math.sin(t_)) for t_ in th_],.0024,wire.m)
def drum(x,y,R=.290,Hh=.88):
    """a 200 litre drum that has stood outside: two rolled hoops, a chime top and bottom, dents, the paint gone where it always goes"""
    dm=Mat('drum'); t=dm.t; base=srgb(E('DRUMC','#5f7480')); n1=dm.noise(7,6,.62); n2=dm.noise(38,5,.6); sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(dm.c.outputs['Object'],sp.inputs[0]); lowz=dm.math('MULTIPLY',dm.math('SUBTRACT',.13,sp.outputs[2]),.75); rk=dm.ramp(dm.math('ADD',dm.math('ADD',dm.math('MULTIPLY',n1,.62),dm.math('MULTIPLY',n2,.38)),dm.math('MAXIMUM',lowz,0.0)),[(.565,(0,0,0)),(.60,(1,1,1))]); rust=dm.ramp(dm.noise(60,6,.7),[(.3,srgb('#2e170d')),(.55,srgb('#5f3118')),(.75,srgb('#8a5220'))]); fade=dm.mix(dm.math('MULTIPLY',n1,.55),base,srgb('#8fa0a8')); dm.set(Base_Color=dm.mix(rk,fade,rust),Roughness=dm.math('ADD',.42,dm.math('MULTIPLY',rk,.45)),Metallic=.0); dm.bump(dm.math('ADD',dm.math('MULTIPLY',rk,-.35),dm.math('MULTIPLY',n2,.12)),.6,.004)
    z=[]; 
    for a_,b_ in((0,0),(R+.006,0),(R+.010,.008),(R+.008,.018),(R,.026)): z.append((a_,b_))
    for h0 in(Hh*.345,Hh*.655): z+=[(R,h0-.030)]+[(R+.013*math.sin(math.pi*t_)**1.3,h0-.022+.044*t_) for t_ in np.linspace(0,1,9)]+[(R,h0+.030)]
    z+=[(R,Hh-.026),(R+.008,Hh-.018),(R+.010,Hh-.007),(R+.006,Hh),(R-.004,Hh),(R-.008,Hh-.006),(R-.010,Hh-.020),(0,Hh-.020)]; na=256; a=np.linspace(0,2*np.pi,na,endpoint=False); P_=[]; zz=np.interp(np.linspace(0,1,1),[0,1],[0,1]); pr=np.array(z); rr=np.random.default_rng(6); dents=[(rr.uniform(-2.6,-.5),rr.uniform(.12,.78)*Hh,rr.uniform(.05,.11),rr.uniform(.004,.012)) for _ in range(7)]
    # finer rings, so that dents have something to bend
    q=[pr[0]]; 
    for u_,v_ in zip(pr[:-1],pr[1:]): n_=max(1,int(np.hypot(*(v_-u_))/.012)); q+=[u_+(v_-u_)*(i_+1)/n_ for i_ in range(n_)]
    q=np.array(q); G=np.stack([np.stack([r_*np.cos(a),r_*np.sin(a),np.full(na,h_)],-1) for r_,h_ in q])
    for a0,h0,s_,dp in dents: g=np.exp(-(((a[None,:]-a0+np.pi)%(2*np.pi)-np.pi)*R/s_)**2-((q[:,1][:,None]-h0)/s_)**2)*(q[:,0][:,None]>R*.9); G[...,0]-=g*dp*np.cos(a)[None]; G[...,1]-=g*dp*np.sin(a)[None]
    o=roller.grid_mesh('drum',G,dm.m,True); o.location=(x,y,-.003); return Hh-.020+.006      # the rolled foot just breaks the water, no gap under it
if E('LADDER','1')=='1': lx,ly=V('LAD','2.98,-.30' if not POR else '1.12,-.45')[:2]; paintcan(lx+F('CANX',-.03),ly+F('CANY',-.06),drum(lx,ly))
if E('POLE','1')=='1':
    a=V('POLEAT','.775,1.80,-1.15,-.40' if not POR else '.86,1.165,-.95,-.150')      # x, height on the sign, how far out the foot stands, sideways lean
    r=roller.make(E('COL','#2f45e0'),L=F('ROLLL',.445 if not POR else .30),q=.8,handle='#26241f'); top=Vector((a[0],-.031,a[1])); foot=Vector((a[0]+a[3],a[2],.004)); al=Mat('pole'); al.set(Base_Color=srgb('#c9b38c'),Roughness=.5); d=(foot-top); ln=d.length
    X_=d.normalized(); Y_=Vector((0,-1,0)).cross(X_).normalized(); Z_=X_.cross(Y_); r.matrix_world=Matrix(((X_.x,Y_.x,Z_.x,top.x),(X_.y,Y_.y,Z_.y,top.y),(X_.z,Y_.z,Z_.z,top.z),(0,0,0,1))); p0=top+X_*.30+Z_*.066; p1=p0+X_*((p0.z+.012)/max(1e-3,-X_.z)); roller.tube([tuple(p0),tuple(p1)],.013,al.m)
if E('TAPE','0')=='1' and not POR:
    tx,tz,tw_,tl=V('TAPEAT','.115,1.735,.046,.40'); tp=Mat('tape'); tp.set(Base_Color=srgb('#e6d29a'),Roughness=.62); tp.bump(tp.noise(160,3,.6),.5,.001); n1_,n2_=120,8; u=np.linspace(0,tl,n1_); st_=tl*.52; ang=np.where(u>st_,((u-st_)/(tl-st_))**1.35*2.5,0.0); dl=u[1]-u[0]; zc_=-np.cumsum(np.cos(ang))*dl; yc_=-np.cumsum(np.sin(ang))*dl; tws=np.where(u>st_,((u-st_)/(tl-st_))**2*.35,0); T_=np.linspace(-.5,.5,n2_)*tw_; P_=np.stack([tx+T_[None,:]*np.cos(tws)[:,None]+.012*np.where(u>st_,((u-st_)/(tl-st_)),0)[:,None],yc_[:,None]-.0035-np.abs(T_)[None,:]*0+T_[None,:]*np.sin(tws)[:,None],np.broadcast_to(LEG+PH-(LEG+PH-tz)+zc_[:,None],(n1_,n2_))],-1); o=roller.grid_mesh('tape',P_,tp.m); so_=o.modifiers.new('s','SOLIDIFY'); so_.thickness=.0006
# ---------------------------------------------------------------- light
photo.hdri(E('SKY','kloofendal_overcast_puresky'),F('SKYE',.66),F('ROT',82),E('SKYRES','2k'))
_n=sc.world.node_tree; _bg=[q for q in _n.nodes if q.type=='BACKGROUND'][0]; _en=[q for q in _n.nodes if q.type=='TEX_ENVIRONMENT'][0]; _h=_n.nodes.new('ShaderNodeHueSaturation'); _h.inputs['Saturation'].default_value=F('SKYSAT',.6); _m=_n.nodes.new('ShaderNodeMix'); _m.data_type='RGBA'; _m.blend_type='MULTIPLY'; _m.inputs[0].default_value=1; _m.inputs[7].default_value=(*V('WARM','1.03,1.0,.97'),1); _n.links.new(_en.outputs[0],_h.inputs['Color']); _n.links.new(_h.outputs[0],_m.inputs[6]); _n.links.new(_m.outputs[2],_bg.inputs[0]); _lp=_n.nodes.new('ShaderNodeLightPath'); _ma=_n.nodes.new('ShaderNodeMath'); _ma.operation='MAXIMUM'; _n.links.new(_lp.outputs['Is Camera Ray'],_ma.inputs[0]); _n.links.new(_lp.outputs['Is Glossy Ray'],_ma.inputs[1]); _mb=_n.nodes.new('ShaderNodeMapRange'); _n.links.new(_ma.outputs[0],_mb.inputs['Value']); _mb.inputs['To Min'].default_value=F('SKYE',.66); _mb.inputs['To Max'].default_value=F('SKYV',1.10); _n.links.new(_mb.outputs[0],_bg.inputs[1])
if F('SUN',4.4)>0:
    l=bpy.data.lights.new('sun','SUN'); l.energy=F('SUN',4.4); l.angle=math.radians(F('SOFT',4)); l.color=(1,.94,.86); so=bpy.data.objects.new('sun',l); az,el=math.radians(F('AZ',-140)),math.radians(F('EL',23)); d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); so.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(so)
if E('TILE'): a=V('TILE',''); sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x=a[0],a[2]; sc.render.border_min_y,sc.render.border_max_y=1-a[3],1-a[1]
t0=time.time(); render(OUT+'.png'); print(OUT,W,H,round(time.time()-t0),'s')
