"""The plate on the beach. S=1 is 2400x1500, PORTRAIT=1 the phone. The camera looks straight at it, so nothing leans and the page can lie on the plate."""
import sys,os,math,time; E=os.environ.get; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy, coat, roller
from studio import *
import photo
from mathutils import Vector
S=float(E('S','.3')); SPP=int(E('SPP','24')); POR=int(E('PORTRAIT','0')); OUT=E('OUT','/tmp/beach'); MATS=photo.MATS; V=lambda k,d:[float(v) for v in E(k,d).split(',')]
W,H=(1240,2688) if POR else (2400,1500); W,H=int(W*S),int(H*S)
sc=reset(W,H,SPP,'AgX',0.0); sc.render.film_transparent=False; c_=sc.cycles; c_.max_bounces=10; c_.transmission_bounces=6; c_.transparent_max_bounces=12
photo.look('AgX',E('LOOK','None'),float(E('EXP','.06')))
if E('VIEW','Khronos PBR Neutral'): sc.view_settings.view_transform=E('VIEW','Khronos PBR Neutral')
# ---------------------------------------------------------------- the plate
PW,PH=(2.05,3.14) if POR else (5.6,3.35); TH=.03; R=.05; hr,hx,hy=(.030,[.115,.225,.335],.115) if POR else (.050,[.19,.37,.55],.18); SINK=.02
def rrect(w,h,r,n=10):
    p=[]
    for cx,cz,a0 in((w/2-r,h-r,0),(-w/2+r,h-r,90),(-w/2+r,r,180),(w/2-r,r,270)): p+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return p
cu=bpy.data.curves.new('plate','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=TH/2; cu.bevel_depth=.003; cu.bevel_resolution=2
def spl(pts):
    s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
    for q,(x,z) in zip(s.points,pts): q.co=(x,z,0,1)
spl(rrect(PW,PH,R))
for x in hx: spl([(-PW/2+x+hr*math.cos(a),PH-hy+hr*math.sin(a)) for a in np.linspace(0,2*math.pi,72,endpoint=False)])
o=bpy.data.objects.new('plate',cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); pl=bpy.context.object; pl.rotation_euler=(math.radians(90),0,0); pl.location=(0,0,-SINK)
m=Mat('paint'); t=m.t; tex=E('TEX','/tmp/plate'); sep=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(m.c.outputs['Object'],sep.inputs[0]); cmb=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(m.math('ADD',m.math('DIVIDE',sep.outputs[0],PW),.5),cmb.inputs[0]); t.links.new(m.math('DIVIDE',sep.outputs[1],PH),cmb.inputs[1])
def img(f,col): i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; i.extension='EXTEND'; i.interpolation='Cubic'; t.links.new(cmb.outputs[0],i.inputs[0]); return i.outputs[0]
q=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(img(tex+'_d.png',0),q.inputs[0]); m.set(Base_Color=img(tex+'_c.png',1),Roughness=q.outputs[0],Coat_Weight=m.math('MULTIPLY',q.outputs[1],float(E('COAT','.55'))),Coat_Roughness=.06); m.b.inputs['Specular IOR Level'].default_value=float(E('SPEC','.35')); m.bump(q.outputs[2],1.0,float(E('BUMP','.004'))); pl.data.materials.clear(); pl.data.materials.append(m.m)
st=Mat('strut'); st.set(Base_Color=srgb('#5a4a40'),Roughness=.7,Metallic=.3)
for x in(-PW*.3,PW*.3): r=box(x-.03,0,0,.06,.06,PH*.8,st.m,.006); r.location=(0,PH*.42,-.1); r.rotation_euler=(math.radians(28),0,0)
# ---------------------------------------------------------------- camera: level, with a shifted lens
DIST,EYE,LENS,HOR=[float(E(k,d)) for k,d in(('DIST','15' if not POR else '8'),('EYE','.80'),('LENS','63' if not POR else '123.7'),('HOR','.61' if not POR else '.655'))]
cam=bpy.data.cameras.new('c'); cam.lens=LENS; cam.sensor_width=36; cam.sensor_fit='HORIZONTAL'; co=bpy.data.objects.new('c',cam); co.location=(float(E('CX','0')),-DIST,EYE); co.rotation_euler=(math.radians(90),0,0); bpy.context.collection.objects.link(co); sc.camera=co; cam.shift_y=(HOR-.5)*H/W; cam.shift_x=float(E('SHX','0')); cam.clip_end=3000; f=LENS/36*W
# ---------------------------------------------------------------- sand and water, as fine as the picture
def tileimg(p): a=cv2.imread(p,cv2.IMREAD_UNCHANGED); a=a if a.ndim==2 else a[...,0]; return a.astype(np.float32)/(65535 if a.dtype==np.uint16 else 255)
def samp(a,x,y,scale,rot=0): n=a.shape[0]; c,s=math.cos(rot),math.sin(rot); return cv2.remap(a,(((x*c-y*s)/scale)%1.0*n).astype(np.float32),(((x*s+y*c)/scale)%1.0*n).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def vn(x,y,sc_,seed):      # smooth value noise in metres
    r=np.random.default_rng(seed); a=r.random((256,256),np.float32); a=np.pad(a,((0,4),(0,4)),'wrap'); return cv2.remap(a,((x/sc_)%256).astype(np.float32),((y/sc_)%256).astype(np.float32),cv2.INTER_CUBIC)
def persp(q,far):
    hz=(1-HOR)*H; rows=int(hz*1.3*q); cols=int(W*1.5*q); ys=np.linspace(EYE*f/far,hz*1.32,rows); d=EYE*f/ys; xs=np.linspace(-.78,.78,cols)*W/f; X=(xs[None,:]*d[:,None]).astype(np.float32)+co.location.x; Y=(d[:,None]*np.ones_like(xs)[None,:]).astype(np.float32)-DIST; return X,Y
def surf(name,X,Y,Z,mat,att=None):
    rows,cols=X.shape; v=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32); idx=np.arange(rows*cols).reshape(rows,cols); fc=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(fc.size); me.loops.foreach_set('vertex_index',fc.ravel()); me.polygons.add(len(fc)); me.polygons.foreach_set('loop_start',np.arange(0,fc.size,4)); me.polygons.foreach_set('loop_total',np.full(len(fc),4)); me.polygons.foreach_set('use_smooth',np.ones(len(fc),bool)); me.update()
    for k,a in(att or {}).items(): b=me.attributes.new(k,'FLOAT','POINT'); b.data.foreach_set('value',a.astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); return o
G=float(E('GRID','1')); X,Y=persp(G,60); rip=tileimg(f'{MATS}/ph_aerial_beach_01/aerial_beach_01_Displacement.jpg'); snd=tileimg(f'{MATS}/ph_damp_beach_sand/damp_beach_sand_Displacement.jpg'); far=1/(1+np.maximum(0,(Y+DIST-7))/14)
bars=(vn(X+Y*.35,Y*2.6,4.2,3)-.5)*1.0+(vn(X-Y*.2,Y*2.2,1.7,5)-.5)*.45; A=float(E('BARS','.055' if not POR else '.040')); hr_=(samp(rip,X,Y,float(E('RIPS','4.2' if not POR else '2.5')),.12)-.5)*float(E('RIPA','.030'))*far; hs=(samp(snd,X,Y,2.3,.7)-.5)*.010*far
Z=bars*A+hr_+hs-float(E('DEEP','.030' if not POR else '.020'))+float(E('NEAR','.012'))*np.clip((-(Y)-5)/6,0,1); Z-=float(E('POOL','.045'))*np.exp(-(np.maximum(np.abs(X+(.0 if POR else .7))-(PW*.36),0)/.55)**2-((Y+(3.0 if POR else 3.6))/(2.6 if POR else 3.1))**2); Z-=.03*np.exp(-(np.maximum(np.abs(X)-PW/2,0)/.25)**2-(Y/.45)**2)      # scoured where the plate stands
# where the sand comes up out of the water: SHOAL = x, y, half width, half depth, height
import ast
for sx,sy,sw,sd_,sh in ast.literal_eval(E("SHOAL",'[[5.2,-5.6,4.2,1.5,.06],[-7.5,3.5,5.0,2.6,.05],[-5.2,-6.6,2.2,.8,.03]]' if not POR else '[[1.6,-3.6,1.5,1.2,.05],[-2.6,3,2.0,2.0,.05]]')):
    u=(X-sx+(vn(X,Y,1.3,71)-.5)*1.6)/sw; v_=(Y-sy+(vn(X,Y,.9,72)-.5)*1.2)/sd_; Z+=sh*np.exp(-(u*u+v_*v_))
# footprints: boots, 30 cm, a step of 70 cm, from the camera to the ladder
def prints(p0,p1,seed=1):
    global Z
    p0,p1=np.array(p0,float),np.array(p1,float); L=np.hypot(*(p1-p0)); d=(p1-p0)/L; n=np.array([-d[1],d[0]]); k=int(L/.66); r=np.random.default_rng(seed)
    for i in range(k):
        c=p0+d*(i*.66+.2)+n*(.095 if i%2 else -.095)+r.normal(0,.015,2); a=(.12 if i%2 else -.12)+r.normal(0,.05); dx=d*math.cos(a)+n*math.sin(a); nx=np.array([-dx[1],dx[0]]); u=(X-c[0])*dx[0]+(Y-c[1])*dx[1]; w_=(X-c[0])*nx[0]+(Y-c[1])*nx[1]; near=(np.abs(u)<.24)&(np.abs(w_)<.14)
        if not near.any(): continue
        half=np.where(u>0,.052-.010*np.abs(u-.07)/.08,.036+.004*(u<-.09)); e=np.maximum(np.abs(u)-.150,np.abs(w_)-half); ins=1/(1+np.exp(np.clip(e/.0035,-40,40))); tread=.5+.5*np.sign(np.sin(u*2*np.pi/.026)); arch=np.exp(-((u+.035)/.03)**2); rim=np.exp(-((e-.012)/.010)**2); Z+=np.where(near,-ins*(.017+.004*tread)*(1-.55*arch)+rim*.0055,0)
for q_ in ast.literal_eval(E("STEPS",'[[5.6,-6.7,2.9,-4.7],[4.9,-5.2,3.0,-4.9]]' if not POR else '[]')): prints(q_[:2],q_[2:])
wet=np.clip(1-(Z)/.030,0,1)**1.4; sm=Mat('sand'); ge=sm.t.nodes.new('ShaderNodeNewGeometry'); mp=sm.t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/2.3,)*3; mp.inputs['Rotation'].default_value=(0,0,.7); sm.t.links.new(ge.outputs['Position'],mp.inputs[0])
def simg(p,col): i=sm.t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(p,check_existing=True); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; sm.t.links.new(mp.outputs[0],i.inputs[0]); return i.outputs[0]
wa=sm.t.nodes.new('ShaderNodeAttribute'); wa.attribute_name='wet'; w=wa.outputs['Fac']; hv=sm.t.nodes.new('ShaderNodeHueSaturation'); hv.inputs['Saturation'].default_value=float(E('SSAT','.8')); hv.inputs['Value'].default_value=float(E('SVAL','2.3')); sm.t.links.new(simg(f'{MATS}/ph_damp_beach_sand/damp_beach_sand_Color.jpg',1),hv.inputs['Color'])
dark=sm.t.nodes.new('ShaderNodeMix'); dark.data_type='RGBA'; dark.blend_type='MULTIPLY'; sm.t.links.new(w,dark.inputs[0]); sm.t.links.new(hv.outputs[0],dark.inputs[6]); dark.inputs[7].default_value=(.42,.40,.38,1); sm.set(Base_Color=dark.outputs[2],Roughness=sm.math('SUBTRACT',.80,sm.math('MULTIPLY',w,.45)),Coat_Weight=sm.math('MULTIPLY',w,.6),Coat_Roughness=.18); sm.bump(simg(f'{MATS}/ph_damp_beach_sand/damp_beach_sand_Displacement.jpg',0),.5,.006); surf('sand',X,Y,Z,sm.m,{'wet':wet})
Xw,Yw=persp(G*.8,1400); dd=Yw+DIST; ca=np.clip((dd-8)/40,0,1); chop=((vn(Xw*1.35+Yw*.3,Yw*1.15-Xw*.2,.19,11)-.5)*.6+(vn(Xw*1.1-Yw*.4,Yw+Xw*.25,.47,17)-.5)*1.4)*float(E('CHOP','.00022'))+(vn(Xw*.35,Yw,.9,12)-.5)*.0035*(.12+ca)+(vn(Xw*.22,Yw,3.6,13)-.5)*.05*np.clip((dd-45)/80,0,1)
ring=np.exp(-(np.maximum(np.hypot(np.maximum(np.abs(Xw)-PW/2,0),Yw)-.02,0)/.06))*.004; wm=bpy.data.materials.new('water'); wm.use_nodes=True; t=wm.node_tree; N=t.nodes; N.clear(); out=N.new('ShaderNodeOutputMaterial'); gl=N.new('ShaderNodeBsdfGlossy'); tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*srgb(E('WATER','#e9efec')),1); fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.34; mx=N.new('ShaderNodeMixShader'); gl.inputs['Roughness'].default_value=float(E('GLR','.030'))
no=N.new('ShaderNodeTexNoise'); tc=N.new('ShaderNodeTexCoord'); mpw=N.new('ShaderNodeMapping'); mpw.inputs['Scale'].default_value=(2.6,3.4,3); t.links.new(tc.outputs['Object'],mpw.inputs[0]); t.links.new(mpw.outputs[0],no.inputs[0]); no.inputs['Detail'].default_value=.6; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=float(E('RIPPLE','.012')); bu.inputs['Distance'].default_value=.01; t.links.new(no.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],gl.inputs['Normal']); t.links.new(bu.outputs[0],fr.inputs['Normal'])
fo=N.new('ShaderNodeAttribute'); fo.attribute_name='foam'; df=N.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(.86,.87,.86,1); mf=N.new('ShaderNodeMixShader'); fm=N.new('ShaderNodeMath'); fm.operation='MULTIPLY'; fm.use_clamp=True; fm.inputs[1].default_value=float(E('REFL','1.65')); t.links.new(fr.outputs[0],fm.inputs[0]); t.links.new(fm.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); t.links.new(fo.outputs['Fac'],mf.inputs[0]); t.links.new(mx.outputs[0],mf.inputs[1]); t.links.new(df.outputs[0],mf.inputs[2]); t.links.new(mf.outputs[0],out.inputs[0])
foam=np.zeros_like(Xw)
for y0,w0,a0,sd in((62,1.6,.9,21),(88,2.6,.8,22),(128,4,.7,23),(210,9,.55,24)):
    yc=y0+(vn(Xw,Xw*0+sd,26,sd)-.5)*16*(y0/80)+(vn(Xw,Xw*0+sd,5,sd+40)-.5)*2; u=(dd-yc)/w0; foam=np.maximum(foam,np.exp(-np.where(u>0,u*2.2,u*.7)**2)*np.clip((vn(Xw,Yw*.4,3.2*(y0/62),sd+80)-.34)*3.2,0,1)*a0)
surf('water',Xw,Yw,chop+ring,wm,{'foam':foam*float(E('FOAM','1'))}); bpy.data.objects['water'].visible_shadow=False
# the sea bed further out: a plain dark floor under the far water
sb=Mat('bed'); sb.set(Base_Color=srgb(E('SEA','#7d8a8a')),Roughness=1.0); bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1540,-.35)); q=bpy.context.object; q.scale=(5000,2990,1); q.data.materials.append(sb.m)
# ---------------------------------------------------------------- somebody works here
def ladder(x,y,rot,h=1.72):
    b4=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MATS}/m_wooden_ladder/wooden_ladder.gltf'); new=[o for o in bpy.data.objects if o not in b4]; ms=[o for o in new if o.type=='MESH']; bpy.context.view_layer.update(); zs=[(o.matrix_world@Vector(c)).z for o in ms for c in o.bound_box]; k=h/(max(zs)-min(zs)); e=bpy.data.objects.new('ladder',None); bpy.context.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.scale=(k,k,k); e.location=(x,y,-.045-min(zs)*k); e.rotation_euler=(0,0,math.radians(rot)); return e,k
if E('LADDER','1')=='1':
    lx,ly,lr,lh=V('LAD','2.52,-.85,-70,1.80') if not POR else V('LAD','.80,-.62,-70,1.12'); ladder(lx,ly,lr,lh)
if E('POLE','1')=='1':
    a=V('POLEAT','1.175,.90,-1.25,.10') if not POR else V('POLEAT','.695,.90,-.9,-.05')      # x on the plate, height, how far out its foot stands, sideways lean
    r=roller.make(E('COL','#2f45e0'),L=.23,q=.8,handle='#26241f'); top=Vector((a[0],-TH/2-.031,a[1])); foot=Vector((a[0]+a[3],a[2],-.02)); al=Mat('pole'); al.set(Base_Color=srgb('#c9b38c'),Roughness=.5); d=(foot-top); ln=d.length
    X_=d.normalized(); Y_=Vector((0,-1,0)).cross(X_).normalized(); Z_=X_.cross(Y_); from mathutils import Matrix; r.matrix_world=Matrix(((X_.x,Y_.x,Z_.x,top.x),(X_.y,Y_.y,Z_.y,top.y),(X_.z,Y_.z,Z_.z,top.z),(0,0,0,1)))
    p0=top+X_*.30+Z_*.066; p1=p0+X_*(ln-.30); roller.tube([tuple(p0),tuple(p1)],.0125,al.m)
def paintcan(x,y,z,rz=0,R=.082,Hh=.19):
    tin=Mat('tin'); tin.set(Base_Color=srgb('#cfd2d3'),Metallic=1.0,Roughness=.24); lb=Mat('lab'); lb.set(Base_Color=srgb('#e9e4d8'),Roughness=.5); pn=Mat('pn'); pn.set(Base_Color=srgb(E('COL','#2f45e0')),Roughness=.14,Coat_Weight=1.0,Coat_Roughness=.03); cyl((x,y,z+Hh/2),R,Hh,tin.m,(0,0,0),96,.003); cyl((x,y,z+Hh*.47),R+.0008,Hh*.70,lb.m,(0,0,0),96,0)
    a=np.linspace(0,2*np.pi,160,endpoint=False); u=np.linspace(0,1,30); ln=.030+.055*np.maximum(0,np.sin(a*3+1))**3+.05*np.maximum(0,np.sin(a*7+2.2))**8; A,U=np.meshgrid(a,u); r_=R+.0035-.001*U; roller.grid_mesh('runs',np.stack([x+np.cos(A)*r_,y+np.sin(A)*r_,z+Hh+.004-U*ln[None,:]],-1),pn.m,True); cyl((x,y,z+Hh-.004),R*1.02,.014,pn.m,(0,0,0),96,.003)
    wire=Mat('wire'); wire.set(Base_Color=srgb('#b9bcbd'),Metallic=1.0,Roughness=.3); th_=np.linspace(0,np.pi,40); roller.tube([(x+math.cos(t)*R*1.05,y-.045*math.sin(t),z+Hh*.86-.07*math.sin(t)) for t in th_],.0022,wire.m)
if E('CAN','1')=='1' and E('LADDER','1')=='1': paintcan(lx+float(E('CANX','-.02')),ly+float(E('CANY','.0')),lh-.045+.002)
# ---------------------------------------------------------------- light
photo.hdri(E('SKY','ingwe_beach_morning'),float(E('SKYE','1.0')),float(E('ROT','0')),E('SKYRES','4k'))
_n=sc.world.node_tree; _bg=[q for q in _n.nodes if q.type=='BACKGROUND'][0]; _en=[q for q in _n.nodes if q.type=='TEX_ENVIRONMENT'][0]; _h=_n.nodes.new('ShaderNodeHueSaturation'); _h.inputs['Saturation'].default_value=float(E('SKYSAT','.45')); _m=_n.nodes.new('ShaderNodeMix'); _m.data_type='RGBA'; _m.blend_type='MULTIPLY'; _m.inputs[0].default_value=1; _m.inputs[7].default_value=(*[float(v) for v in E('WARM','1.05,1.0,.935').split(',')],1); _n.links.new(_en.outputs[0],_h.inputs['Color']); _n.links.new(_h.outputs[0],_m.inputs[6]); _n.links.new(_m.outputs[2],_bg.inputs[0])
if float(E('SUN','2.0'))>0:
    l=bpy.data.lights.new('sun','SUN'); l.energy=float(E('SUN','2.0')); l.angle=math.radians(float(E('SOFT','2.5'))); l.color=(1,.90,.78); so=bpy.data.objects.new('sun',l); az,el=math.radians(float(E('AZ','-128'))),math.radians(float(E('EL','20'))); d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); so.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(so)
if E('TILE'):
    a=V('TILE',''); sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x=a[0],a[2]; sc.render.border_min_y,sc.render.border_max_y=1-a[3],1-a[1]
def px(x,z): return (W*(.5-cam.shift_x)+(x-co.location.x)*f/DIST, H*HOR-(z-EYE)*f/DIST)
k=(1440 if not POR else 393)/W; print('PLATE css',[round(v*k,1) for v in(*px(-PW/2,PH-SINK),*px(PW/2,0))],flush=True)
t0=time.time(); render(OUT+'.png'); print(OUT,W,H,round(time.time()-t0),'s')
