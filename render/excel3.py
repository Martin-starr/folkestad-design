"""Excel Powder Coatings: old metal things waiting along a Suffolk-pink wall. Layers from one camera: old (as brought), white and black paint (any colour is made of those two), id (which thing is which).
   WHAT=old,white,black,id [EVE=1: after sunset, the lamp is lit] S=.25 SPP=16 OUT=out/x python excel3.py     PORTRAIT=1 for the phone"""
from ukit import *
EVE=bool(E('EVE'))
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); out=E('OUT','out/excel'); RES=E('RES','2k'); W,H=((1240,2100) if por else (2400,1500))
def scan(name,ident,scale,val=1.0,sat=1.0,rot=(0,0,0),tint=None,rough=(1,0),depth=.01,bump=.6,spec=None):
    m=Mat(name); s=Scan(m,tex(ident,RES),scale,rot); c=s.map('Color',True); h=m.t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; m.t.links.new(c,h.inputs['Color']); c=h.outputs[0]
    if tint:      # the scan gives the light and dark, the tint the colour
        bw=m.t.nodes.new('ShaderNodeRGBToBW'); m.t.links.new(c,bw.inputs[0]); k=m.math('DIVIDE',bw.outputs[0],tint[1]); v=m.t.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=srgb(tint[0]); m.t.links.new(k,v.inputs['Scale']); c=v.outputs[0]
    m.set(Base_Color=c,Roughness=m.math('ADD',m.math('MULTIPLY',s.map('Roughness'),rough[0]),rough[1])); d=s.map('Displacement')
    if d: m.bump(d,bump,depth)
    if spec is not None: m.b.inputs['Specular IOR Level'].default_value=spec
    return m
def old(ident,scale,rot=(0,0,0),val=1.0,sat=1.0): return scan('old',ident,scale,val,sat,rot,depth=.004,bump=.9).m
def chip(c,ident='rusty_metal_04',scale=1.4,keep=.50,sc=11,rot=(0,0,0)):      # old paint that has let go in flakes, rust where it did
    m=scan('old',ident,scale,1.0,1.0,rot,depth=.004,bump=.9); t=m.t; src=m.b.inputs['Base Color'].links[0].from_socket; rs=m.b.inputs['Roughness'].links[0].from_socket; M=m.math; g=t.nodes.new('ShaderNodeNewGeometry'); n=M('ADD',M('MULTIPLY',m.noise(sc,8,.70),.70),M('MULTIPLY',m.noise(2.2,4,.6),.30)); q=M('SUBTRACT',n,M('MULTIPLY',M('SUBTRACT',g.outputs['Pointiness'],.5),.75)); k=m.ramp(q,[(keep-.006,(0,0,0)),(keep+.006,(1,1,1))]); hal=m.ramp(q,[(keep,(1,1,1)),(keep+.05,(0,0,0))])
    pc=m.mix(m.noise(3.2,5,.6),srgb(c),tuple(v*.72 for v in srgb(c))); pc=m.mix(M('MULTIPLY',hal,.42),pc,srgb('#8a5a3a')); t.links.new(m.mix(k,src,pc),m.b.inputs['Base Color']); t.links.new(m.mix(k,rs,(.46,.46,.46)),m.b.inputs['Roughness']); m.bump(k,.8,.0016); return m.m
def paint_(v):
    m=Mat('coat'); m.set(Base_Color=(v,v,v),Roughness=.30); m.bump(m.noise(140,2,.4),.05,.002); return m.m
base=reset(int(W*S),int(H*S),SPP,'AgX'); s=base; s.render.film_transparent=False; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=4; s.cycles.sample_clamp_indirect=5
photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','.18' if not E('EVE') else '1.15')))
# the place: a rendered cottage wall with its black plinth, and gravel
WT,WS,WM=E('WALLT','painted_plaster_wall'),float(E('WALLS','.30')),float(E('WALLM','.35')); wall=scan('wall',WT,WS,tint=(E('PINK','#e2a596'),WM),rough=(.6,.38),depth=.012,bump=.55,spec=.25); w=wall
# rain has run down it for years: a little darker near the ground, faint streaks from the top
sx=w.t.nodes.new('ShaderNodeSeparateXYZ'); w.t.links.new(w.c.outputs['Object'],sx.inputs[0]); cb=w.t.nodes.new('ShaderNodeCombineXYZ'); w.t.links.new(w.math('MULTIPLY',sx.outputs[0],2.2),cb.inputs[0]); w.t.links.new(w.math('MULTIPLY',sx.outputs[2],.22),cb.inputs[2]); st=w.ramp(w.noise(1.0,6,.62,vec=cb.outputs[0]),[(.46,(0,0,0)),(.74,(1,1,1))]); cl=w.ramp(w.noise(.55,4,.55),[(.35,(0,0,0)),(.7,(1,1,1))]); low=w.ramp(sx.outputs[2],[(.0,(1,1,1)),(.95,(0,0,0))])
bn=[n for n in w.t.nodes if n.type=='BUMP'][0]; hs=bn.inputs['Height'].links[0].from_socket; wave=w.math('ADD',w.math('MULTIPLY',w.noise(.75,3,.5),4.2),w.math('MULTIPLY',w.noise(3.1,3,.55),1.1)); w.t.links.new(w.math('ADD',hs,wave),bn.inputs['Height'])
src=w.b.inputs['Base Color'].links[0].from_socket; c=w.mix(w.math('MULTIPLY',st,.16),src,srgb('#b88273')); c=w.mix(w.math('MULTIPLY',cl,.20),c,srgb('#efc0ae')); c=w.mix(w.math('MULTIPLY',low,.22),c,srgb('#9a6f60')); w.t.links.new(c,w.b.inputs['Base Color'])
box(-14,0,0,28,.4,9,wall.m,0,'wall'); pl=scan('plinth',WT,WS,tint=(E('PLC','#b37c6e'),WM),rough=(.6,.38),depth=.012,bump=.55); box(-14,-.05,0,28,.07,.30,pl.m,.012,'plinth')
gr=scan('gravel',E('GRAVEL','clean_pebbles'),.62,val=float(E('GV','1.25')),sat=.75,rough=(.9,.1),depth=.03,bump=1.0)
import numpy as np
def relief(ident,x0,x1,y0,y1,step,scale,amp):
    """Real stones where the camera is close: the ground is a mesh that follows the height scan."""
    d=f'{MATS}/{tex(ident,RES)}'; f=[x for x in os.listdir(d) if 'Displacement' in x][0]; im=D.images.load(f'{d}/{f}',check_existing=True); n=im.size[0]; a=np.empty(n*im.size[1]*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(im.size[1],n,4)[...,0]
    xs=np.arange(x0,x1+step,step); ys=np.arange(y0,y1+step,step); X,Y=np.meshgrid(xs,ys); u=((X*scale)%1)*(n-1); v=((Y*scale)%1)*(im.size[1]-1); Z=(a[v.astype(int),u.astype(int)]-.5)*amp; ny,nx=X.shape; V=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange((ny-1)*(nx-1)); r=i//(nx-1); q=i%(nx-1); p=r*nx+q; F=np.stack([p,p+1,p+nx+1,p+nx],1)
    me=D.meshes.new('ground'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i4')); me.update(); me.validate(); o=D.objects.new('ground',me); bpy.context.collection.objects.link(o); return o
g=relief(E('GRAVEL','clean_pebbles'),-7,7,-7.6,.02,float(E('STEP','.02')),.62,.030); g.data.materials.append(gr.m); g2=box(-40,-40,-.12,80,40,.1,gr.m,0,'far')
# the things. Each gets a number; the page paints them one at a time
T=[]      # name, meshes, old material
def thing(name,objs,mat): T.append((name,objs,mat))
def put(objs,loc,rot=0,tilt=0,name='g',flat=None):
    a,b=bounds(objs); c=(a+b)/2; e=D.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=(c.x,c.y,a.z); refresh()
    for o in objs:
        if o.parent is None or o.parent not in objs: M=o.matrix_world.copy(); o.parent=e; o.matrix_parent_inverse=e.matrix_world.inverted(); o.matrix_world=M
    refresh(); e.location=loc; e.rotation_mode='XYZ'; e.rotation_euler=(math.radians(tilt),0,math.radians(rot)); refresh(); return e
P=dict(gate=(3.05,-.62,.0,0,-8.5),gate2=(1.66,-.44,.0,0,-6.0),table=(-2.02,-1.30,0,10,0),chair1=(-2.92,-1.66,0,-118,0),chair2=(-1.10,-1.62,0,132,0),lamp=(.74,-.06,1.80,0,0),wheel=(.02,-.27,0,0,-13,12),wheel2=(.66,-.50,0,8,-15,40),can=(-.42,-1.10,0,-38,0)) if not por else dict(gate=(1.16,-.62,.0,0,-8.5),gate2=(9,9,-20,0,0),table=(9,9,-20,0,0),chair1=(-.80,-1.40,0,-140,0),chair2=(9,9,-20,0,0),lamp=(-.30,-.06,1.50,0,0),wheel=(-.04,-.40,0,6,-14,12),wheel2=(9,9,-20,0,0),can=(.62,-1.62,0,-38,0))
R=RES
gt=bring('large_iron_gate',R); L=[o for o in gt if 'left' in o.name]; Rr=[o for o in gt if 'left' not in o.name and not o.name.endswith('gate')]; [D.objects.remove(o,do_unlink=True) for o in gt if o.name=='large_iron_gate']
put(Rr,P['gate'][:3],P['gate'][3],P['gate'][4]); thing('gate',Rr,old('rusty_metal_04',.9))
put(L,P['gate2'][:3],P['gate2'][3],P['gate2'][4]); thing('gate2',L,old('rusty_metal_04',.9,(0,0,40)))
ts=bring('outdoor_table_chair_set_01',R); k={o.name.split('_01_')[-1]:o for o in ts}
put([k['table']],P['table'][:3],P['table'][3]); thing('table',[k['table']],chip('#7fa6b4','rusty_metal_04',1.3,.492,9))
put([k['chair_01']],P['chair1'][:3],P['chair1'][3]); thing('chair1',[k['chair_01']],chip('#7f9d80','rusty_metal_04',1.4,.488,12))
put([k['chair_02']],P['chair2'][:3],P['chair2'][3]); thing('chair2',[k['chair_02']],chip('#e3ddcd','rusty_metal_04',1.5,.495,10,(0,0,50)))
lp=bring('street_lamp_02',R); lm=lp[0]
from mathutils import Euler
e=D.objects.new('lamp',None); bpy.context.collection.objects.link(e); a,b=bounds(lp); 
for o in lp: o.parent=e
PX=.60 if not por else .0; PY=-.34      # the gate pier the lamp hangs on: the same render as the wall, a black foot and a stone cap
box(PX,PY,0,.36,-PY+.02,2.78,wall.m,.012,'pier'); box(PX-.02,PY-.02,0,.40,-PY,.30,pl.m,.012,'pierfoot'); cp=scan('cap','granite_wall',.7,val=.95,sat=.4,rough=(.7,.2)); box(PX-.055,PY-.055,2.78,.47,-PY+.06,.085,cp.m,.014,'cap')
refresh(); e.rotation_euler=(0,0,math.radians(float(E('LROT','-90')))); refresh(); a,b=bounds(lp); e.location=(PX-b.x+.004,(PY+0)/2-(a.y+b.y)/2,P['lamp'][2]); refresh(); print('lamp',a,b); lampm=[m for m in lm.data.materials]
thing('lamp',lp,old('rust_coarse_01',1.2))
from objects import make_wheel
from objects import lathe
def alloy():
    m=Mat('alloy'); g=m.t.nodes.new('ShaderNodeNewGeometry'); pt=m.ramp(g.outputs['Pointiness'],[(.44,(1,1,1)),(.53,(0,0,0))]); n=m.noise(7,6,.65); f=m.noise(60,5,.7); d=m.math('ADD',m.math('MULTIPLY',pt,.75),m.math('MULTIPLY',m.ramp(n,[(.42,(0,0,0)),(.62,(1,1,1))]),.55)); c=m.mix(d,srgb('#a9abab'),srgb('#4a3b2e')); w=m.ramp(m.math('ADD',m.math('MULTIPLY',f,.6),m.math('MULTIPLY',n,.4)),[(.555,(0,0,0)),(.585,(1,1,1))]); c=m.mix(m.math('MULTIPLY',w,.85),c,srgb('#cfcdc2')); m.set(Base_Color=c,Roughness=m.math('ADD',.42,m.math('MULTIPLY',d,.4)),Metallic=.35); m.bump(m.math('ADD',m.math('MULTIPLY',w,.6),m.math('MULTIPLY',f,.35)),.6,.02); return m.m
def rubber():
    m=Mat('rubber'); n=m.noise(9,5,.6); m.set(Base_Color=m.mix(n,srgb('#141414'),srgb('#2b2926')),Roughness=.78); m.bump(m.noise(90,3,.6),.12,.004); return m.m
AL,RB=alloy(),rubber()
def wheel(nm,p,mt):
    o=make_wheel(1.0,.72,int(E('SPOKES','10'))); w=.36; pr=[(-w+.02,.985),(-w-.03,1.03),(-w-.075,1.13),(-w-.05,1.24),(-w+.04,1.315),(-w+.16,1.345),(-.19,1.35),(-.175,1.31),(-.145,1.31),(-.13,1.355),(-.02,1.358),(-.005,1.315),(.025,1.315),(.04,1.358),(.15,1.355),(.165,1.31),(.195,1.31),(.21,1.35),(w-.16,1.345),(w-.04,1.315),(w+.05,1.24),(w+.075,1.13),(w+.03,1.03),(w-.02,.985),(w-.1,.9),(-w+.1,.9)]; ty=lathe(pr,160,'tyre')
    for q in(o,ty): q.data.transform(Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Rotation(math.radians(p[5] if len(p)>5 else 0),4,'X')); q.scale=(.64/2.716,)*3
    ty.data.materials.clear(); ty.data.materials.append(RB); refresh(); put([o,ty],p[:3],p[3],p[4]); thing(nm,[o],mt); return o
wheel('wheel',P['wheel'],AL); wheel('wheel2',P['wheel2'],AL)
wc=bring('watering_can_metal_01',R); put(wc,P['can'][:3],P['can'][3]); thing('can',wc,None)
if not E('BARE'):
    rr=random.Random(11); gs=[o for o in bring('grass_medium_01',RES) if 'LOD0' in o.name and ('tiny' in o.name or 'small' in o.name)]+[o for o in bring('celandine_01',RES) if 'LOD0' in o.name]; [D.objects.remove(o,do_unlink=True) for o in list(D.objects) if o.type=='MESH' and ('grass_medium' in o.name or 'celandine' in o.name) and o not in gs]
    for o in gs: o.location=(0,0,-50)
    for k in range(54 if not por else 30):
        o=rr.choice(gs); c=o.copy(); bpy.context.collection.objects.link(c); w0=4.6 if not por else 2.3; c.location=(rr.uniform(-w0,w0),-.05-abs(rr.gauss(0,.05)),.0); c.rotation_euler=(0,0,rr.uniform(0,6.3)); q=rr.uniform(.6,1.5); c.scale=(q,)*3
keep={}      # the lamp keeps its glass
def dress(kind):
    for i,(n,obs,mt) in enumerate(T):
        for o in obs:
            if n=='can' and kind=='old': o.data.materials.clear(); o.data.materials.append(keep['can']); continue
            if n=='lamp':
                for q,m0 in enumerate(lampm):
                    if q==0: o.material_slots[0].material={'old':mt,'white':WH,'black':BK}[kind]
                continue
            o.data.materials.clear(); o.data.materials.append({'old':mt,'white':WH,'black':BK}[kind])
WH,BK=paint_(.88),paint_(.0); keep['can']=wc[0].data.materials[0]
# late sun from the left, over the visitor's shoulder
photo.hdri(E('SKYN','kloofendal_misty_morning_puresky'),float(E('SKY','.55')),float(E('ROT','120')))
if EVE:
    n=bpy.context.scene.world.node_tree; b=n.nodes['Background']; b.inputs[1].default_value=float(E('DUSK','.16')); e=[q for q in n.nodes if q.type=='TEX_ENVIRONMENT'][0]; mx=n.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(.42,.56,1.0,1); n.links.new(e.outputs[0],mx.inputs[6]); n.links.new(mx.outputs[2],b.inputs[0])
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=D.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
SD=[float(v) for v in E('SUND','.80,.52,-.42').split(',')]; SE=float(E('SUN','5.6')); GS=float(E('GS','.42'))
if not EVE:
    sun(SD,SE*GS,(1,.86,.70),float(E('SOFT','.7'))); sun(SD,SE*(1-GS),(1,.86,.70),float(E('SOFT','.7'))); L2=[o for o in D.objects if o.type=='LIGHT'][-1]; co=D.collections.new('nogate')
    for n,obs,_ in T:
        if n.startswith('gate'): [co.objects.link(o) for o in obs]
    L2.light_linking.blocker_collection=co
    for q in co.collection_objects: q.light_linking.link_state='EXCLUDE'
else:      # after sunset: the last blue of the sky, and the lamp
    g_=[lm.matrix_world@lm.data.vertices[v].co for p_ in lm.data.polygons if p_.material_index!=0 for v in p_.vertices]; lo=Vector([min(v[i] for v in g_) for i in range(3)]); hi=Vector([max(v[i] for v in g_) for i in range(3)]); tip=(lo+hi)/2; print('glass',lo,hi)
    l=D.lights.new('bulb','POINT'); l.energy=float(E('BULB','70')); l.color=(1,.62,.30); l.shadow_soft_size=.035; o=D.objects.new('bulb',l); o.location=tip; bpy.context.collection.objects.link(o)
c0,t0,ln,sh=((0,-9.2,1.45),(0,0,1.45),float(E('LENS','39.5')),(0,float(E('SHY','.018')))) if not por else ((0,-9.4,1.45),(0,0,1.45),float(E('LENS','36.5')),(0,float(E('SHY','.087')))); cam=camera(c0,t0,ln); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL' if not por else 'VERTICAL'; cam.data.shift_x,cam.data.shift_y=sh
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
if E('BORDER'): b_=[float(v) for v in E('BORDER').split(',')]; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b_
for k in E('WHAT','old').split(','):
    t=time.time()
    if k=='id':
        s.cycles.use_denoising=False; s.cycles.samples=1; s.cycles.use_adaptive_sampling=False; s.cycles.filter_width=.01; s.render.dither_intensity=0; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.world.node_tree.nodes['Background'].inputs[1].default_value=0
        def flat(v): m=D.materials.new('f'); m.use_nodes=True; q=m.node_tree; e=q.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(v,v,v,1); q.links.new(e.outputs[0],[n for n in q.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m
        z=flat(0)
        for o in D.objects:
            if o.type=='MESH': 
                for q in range(max(1,len(o.material_slots))):
                    if o.material_slots: o.material_slots[q].material=z
                    else: o.data.materials.append(z)
        for i,(n,obs,mt) in enumerate(T):
            m=flat((i+1)*20/255)
            for o in obs:
                for q in range(len(o.material_slots)): o.material_slots[q].material=m if (n!='lamp' or q==0) else z
        for l in D.objects:
            if l.type=='LIGHT': l.hide_render=True
        print('ids',[(i+1,n) for i,(n,_,_) in enumerate(T)])
    else: dress(k)
    render(f'{out}-{k}.png'); print(k,'seconds',round(time.time()-t),flush=True)
