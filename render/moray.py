"""Moray Blast: a steel pier on piles in a cold sea, photographed at low water. The page puts the sea back in, live.
   WHAT=old,steel,coat,data S=.25 python moray.py     PORTRAIT=1 for the phone. The camera looks dead level (lens shift, no tilt), the water needs that"""
from ukit import *
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); out=E('OUT','out/moray'); RES=E('RES','2k'); W,H=((1240,2100) if por else (2400,1500)); R=random.Random(7)
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=3; s.cycles.sample_clamp_indirect=4; photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','.1')))
CZ=float(E('CZ','6.3')); HW=4.4      # the eye stands on the harbour wall; high water is 4.4 m above the sand
V=lambda k,d:[float(x) for x in E(k,d).split(',')]
P0=Vector((*V('P0','15.5,14'),0)); P1=Vector((*V('P1','-46,150'),0)) if not por else Vector((*V('P1','-22,150'),0)); 
if por: P0=Vector((*V('P0','8.5,15'),0))
ax=(P1-P0).normalized(); nr=Vector((-ax.y,ax.x,0)); L=(P1-P0).length; DZ=7.3; BW=2.1; SP=8.5
def rod(a,b,r,seg=16,name='rod'): a,b=Vector(a),Vector(b); d=b-a; o=cyl((0,0,0),r,d.length,None,(0,0,0),seg,0,name); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.location=(a+b)/2; return o
def bar(a,b,w,h,name='bar'):
    a,b=Vector(a),Vector(b); d=b-a; o=mesh(name,[(x*w/2,y*h/2,z) for z in(0,d.length) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); up=Vector((0,0,1)) if abs(d.normalized().z)<.95 else nr; q=d.to_track_quat('Z','Y'); z_=d.normalized(); x_=up.cross(z_).normalized(); y_=z_.cross(x_); M=Matrix((x_,y_,z_)).transposed().to_4x4(); M.translation=a; o.matrix_world=M; return o
at=lambda u,v,z:P0+ax*u+nr*v+Vector((0,0,z)); legs=[]; topp=[]
n=int(L/SP)
for i in range(-2,n+1):
    u=i*SP; near=i<9
    for v in(-BW,BW):
        ov=v*1.16; legs.append(rod(at(u,ov,-1.2),at(u,v,DZ-.62),.235,40 if near else 16,'pile'))
        if near: legs.append(rod(at(u,v,DZ-.70),at(u,v,DZ-.60),.33,40,'cap'))
        if near:
            for z in(1.15,3.35,5.55): legs.append(rod(at(u,v*(1+.16*(1-(z+1.2)/(DZ+.6))),z-.09),at(u,v*(1+.16*(1-(z+1.2)/(DZ+.6))),z+.09),.265,32,'collar'))
    e=lambda v,z:v*(1+.16*(1-(z+1.2)/(DZ+.6)))
    legs+=[rod(at(u,e(-BW,1.15),1.15),at(u,e(BW,3.35),3.35),.075),rod(at(u,e(BW,1.15),1.15),at(u,e(-BW,3.35),3.35),.075),rod(at(u,e(-BW,3.35),3.35),at(u,e(BW,5.55),5.55),.075),rod(at(u,e(BW,3.35),3.35),at(u,e(-BW,5.55),5.55),.075),rod(at(u,e(-BW,3.35),3.35),at(u,e(BW,3.35),3.35),.085),rod(at(u,e(-BW,1.15),1.15),at(u,e(BW,1.15),1.15),.085)]
    if i<n:      # every other bay is braced along the pier too
        for v in(-BW,BW):
            if i%2==0: legs+=[rod(at(u,e(v,1.3),1.3),at(u+SP,e(v,5.5),5.5),.065),rod(at(u+SP,e(v,1.3),1.3),at(u,e(v,5.5),5.5),.065)]
    topp.append(bar(at(u,-BW-.5,DZ-.42),at(u,BW+.5,DZ-.42),.30,.40,'cross'))
for v in(-BW,BW):      # plate girders with stiffeners, kerb, railing
    a,b=-2*SP-3,n*SP; topp+=[bar(at(a,v,DZ+.10),at(b,v,DZ+.10),.030,.74,'web'),bar(at(a,v,DZ+.48),at(b,v,DZ+.48),.30,.035,'fl'),bar(at(a,v,DZ-.26),at(b,v,DZ-.26),.30,.035,'fl')]
    sg=1 if v>0 else -1
    for k in range(int((b-a)/1.42)):
        u=a+k*1.42
        if u<95: topp.append(bar(at(u,v+sg*.075,DZ-.24),at(u,v+sg*.075,DZ+.46),.12 if 0 else .022,.13,'stf'))
    for z in(.42,.78,1.14): topp.append(rod(at(a,v+sg*.32,DZ+.5+z),at(b,v+sg*.32,DZ+.5+z),.022 if z<1.1 else .030,12,'rail'))
    for k in range(int((b-a)/1.9)): u=a+k*1.9; topp.append(rod(at(u,v+sg*.32,DZ+.5),at(u,v+sg*.32,DZ+1.64),.024,10,'post'))
dk=bar(at(-2*SP-3,0,DZ+.52),at(n*SP,0,DZ+.52),2*BW+.66,.09,'deck')
for k in range(1,6): u=k*SP*2.5-4; topp+=[rod(at(u,-BW-.32,DZ+.5),at(u,-BW-.32,DZ+4.6),.045,16,'lamp'),rod(at(u,-BW-.32,DZ+4.6),at(u,-BW+.5,DZ+4.75),.035,12,'arm'),bar(at(u,-BW+.35,DZ+4.72),at(u,-BW+.95,DZ+4.76),.16,.09,'head')]
refresh(); from objects import join
LG=join(legs,'legs'); TP=join(topp,'top')
# ---------------------------------------------------------------- what five winters did to it
def weathered(name,paint,top):
    m=Mat(name); t=m.t; q1=Scan(m,tex('rusty_metal_05',RES),.55); q2=Scan(m,tex('rusty_metal_04',RES),.42); q3=Scan(m,tex('coast_land_rocks_01',RES),.6); sp=t.nodes.new('ShaderNodeSeparateXYZ'); ge=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(ge.outputs['Position'],sp.inputs[0]); z=sp.outputs[2]; n1=m.noise(.9,5,.6); n2=m.noise(5,6,.7)
    wob=m.math('ADD',z,m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),1.5),m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),.9)))
    def up(a,b): r=t.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; t.links.new(wob,r.inputs['Value']); r.inputs['From Min'].default_value=a; r.inputs['From Max'].default_value=b; return r.outputs[0]
    r1,r2=q1.map('Color',True),q2.map('Color',True); rust=m.mix(m.ramp(n1,[(.42,(0,0,0)),(.6,(1,1,1))]),r1,r2); rust=m.mix(.35,rust,srgb('#6b3018'))
    pt=m.mix(m.ramp(m.math('ADD',m.math('MULTIPLY',n2,.6),m.math('MULTIPLY',n1,.4)),[(.50,(0,0,0)),(.60,(1,1,1))]),srgb(paint),rust); st=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(m.math('MULTIPLY',sp.outputs[0],3.0),st.inputs[0]); t.links.new(m.math('MULTIPLY',sp.outputs[1],3.0),st.inputs[1]); t.links.new(m.math('MULTIPLY',z,.25),st.inputs[2]); run=m.noise(1.0,5,.7,vec=st.outputs[0]); pt=m.mix(m.math('MULTIPLY',m.ramp(run,[(.50,(0,0,0)),(.68,(1,1,1))]),.75),pt,srgb('#7a3d20'))
    c=m.mix(up(4.6,6.2),rust,pt); weed=m.mix(m.ramp(n2,[(.4,(0,0,0)),(.65,(1,1,1))]),srgb('#23281a'),m.mix(.5,q3.map('Color',True),srgb('#3c4422'))); vo=t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=26; t.links.new(m.c.outputs['Object'],vo.inputs['Vector']); bar_=m.math('MULTIPLY',m.math('LESS_THAN',vo.outputs[0],.30),m.math('GREATER_THAN',m.noise(2.2,4,.6),.50)); band=m.math('MULTIPLY',up(1.0,2.0),m.math('SUBTRACT',1.0,up(2.9,3.9))); c=m.mix(m.math('SUBTRACT',1.0,up(1.4,3.1)),c,weed); c=m.mix(m.math('MULTIPLY',m.math('MULTIPLY',bar_,band),.85),c,m.ramp(vo.outputs[0],[(.05,srgb('#2f2b22')),(.10,srgb('#8d8a7b')),(.17,srgb('#cfccbd')),(.29,srgb('#a5a292'))]))
    wet=m.math('SUBTRACT',1.0,up(3.6,4.6)); hs=t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=.62; hs.inputs['Saturation'].default_value=1.1; t.links.new(c,hs.inputs['Color']); c=m.mix(wet,c,hs.outputs[0]); m.set(Base_Color=c,Roughness=m.math('SUBTRACT',.82,m.math('MULTIPLY',wet,.46))); m.bump(m.math('ADD',m.math('ADD',q1.map('Displacement'),m.math('MULTIPLY',n2,.7)),m.math('MULTIPLY',m.math('MULTIPLY',bar_,band),.8)),.8,.018); return m.m
def steel(): m=Mat('steel'); g_=m.noise(90,4,.75); l=m.noise(.8,4,.55); m.set(Base_Color=m.ramp(l,[(.3,srgb('#a9adae')),(.7,srgb('#c4c8c8'))]),Metallic=.88,Roughness=.56); m.bump(g_,.4,.006); return m.m
def coat(c): m=Mat('coat'); m.set(Base_Color=srgb(c),Roughness=.32); m.bump(m.noise(30,3,.5),.05,.006); return m.m
M=dict(old=(weathered('oldl','#8fa3a6',0),weathered('oldt','#8fa3a6',1)),steel=(steel(),)*2,coat=(coat(E('YEL','#e8a50c')),coat(E('GRY','#8d999c'))))
dm=Mat('deck'); ds=Scan(dm,tex('weathered_plank_siding' if 0 else 'rough_wood',RES),.5); dm.set(Base_Color=ds.map('Color',True),Roughness=.8); dk.data.materials.append(dm.m)
# ---------------------------------------------------------------- sand that the sea has just left
def height(X,Y):
    r=np.random.default_rng(3); Z=-.012*(Y-10)+.42; 
    for a,kx,ky,p in((.16,.021,.034,1.1),(.11,.047,.019,2.7),(.07,.083,.071,.4),(.045,.17,.12,4.0),(.03,.31,.27,2.2)): Z=Z+a*np.sin(X*kx*2+p+1.3*np.sin(Y*ky*1.7+p))*np.cos(Y*ky*2+p*1.7+1.1*np.sin(X*kx*1.3))
    return Z
ys=np.concatenate([np.arange(4,40,.10),np.arange(40,160,.45),np.arange(160,900,8.0)]); xs=np.concatenate([np.arange(-420,-60,8.0),np.arange(-60,-26,.5),np.arange(-26,30,.12),np.arange(30,60,.5),np.arange(60,430,8.0)]); X,Y=np.meshgrid(xs,ys); Z=height(X,Y)
for i in range(-2,n+1):      # the current digs a hollow round every pile, and the hollow keeps its water
    for v in(-BW*1.16,BW*1.16): p=at(i*SP,v,0); d2=(X-p.x)**2+(Y-p.y)**2; Z=Z-.26*np.exp(-d2/1.1)+.05*np.exp(-d2/5)
Vv=np.stack([X,Y,Z],-1).reshape(-1,3); ny,nx=X.shape; q=np.arange((ny-1)*(nx-1)); r_=q//(nx-1); c_=q%(nx-1); p=r_*nx+c_; F=np.stack([p,p+1,p+nx+1,p+nx],1); me=D.meshes.new('sand'); me.vertices.add(len(Vv)); me.vertices.foreach_set('co',Vv.astype('f4').ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i4')); me.update(); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); sand=D.objects.new('sand',me); bpy.context.collection.objects.link(sand)
sm=Mat('sand'); a1=Scan(sm,tex('aerial_beach_01',RES),.11); a2=Scan(sm,tex('damp_beach_sand_02',RES),.45); g=sm.t.nodes.new('ShaderNodeNewGeometry'); sp=sm.t.nodes.new('ShaderNodeSeparateXYZ'); sm.t.links.new(g.outputs['Position'],sp.inputs[0])
c=sm.mix(.55,a1.map('Color',True),a2.map('Color',True)); hs=sm.t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.62; hs.inputs['Value'].default_value=float(E('SV','.95')); sm.t.links.new(c,hs.inputs['Color']); c=hs.outputs[0]; n1=sm.noise(.16,5,.6); wet=sm.ramp(sm.math('ADD',sm.math('MULTIPLY',sp.outputs[2],-.9),sm.math('MULTIPLY',n1,1.0)),[(.10,(0,0,0)),(.55,(1,1,1))]); pool=sm.t.nodes.new('ShaderNodeMapRange'); pool.interpolation_type='SMOOTHSTEP'; sm.t.links.new(sm.math('ADD',sp.outputs[2],sm.math('MULTIPLY',sm.math('SUBTRACT',n1,.5),.30)),pool.inputs['Value']); pool.inputs['From Min'].default_value=.16; pool.inputs['From Max'].default_value=.02; pw=pool.outputs[0]
c=sm.mix(sm.math('MULTIPLY',wet,.55),c,srgb('#4a463e')); c=sm.mix(sm.math('MULTIPLY',pw,.75),c,srgb('#3c4442')); sm.set(Base_Color=c,Roughness=sm.math('MAXIMUM',.045,sm.math('SUBTRACT',sm.math('SUBTRACT',.72,sm.math('MULTIPLY',wet,.44)),sm.math('MULTIPLY',pw,.62)))); sm.b.inputs['Specular IOR Level'].default_value=.6; bh=sm.math('MULTIPLY',sm.math('ADD',a1.map('Displacement'),sm.math('MULTIPLY',a2.map('Displacement'),.2)),sm.math('SUBTRACT',1.0,sm.math('MULTIPLY',pw,.94))); sm.bump(bh,.75,.05); sand.data.materials.append(sm.m)
# a few boulders with weed, and the harbour's own mark
def prop(nm,loc,rot=0,scale=1.0,sub=None):
    o=bring(nm,RES); o=[q for q in o if not sub or sub in q.name] if sub else o; a,b=bounds(o); c=(a+b)/2; e=D.objects.new(nm,None); bpy.context.collection.objects.link(e); e.location=(c.x,c.y,a.z); refresh()
    for q in o:
        if q.parent is None or q.parent not in o: Mw=q.matrix_world.copy(); q.parent=e; q.matrix_parent_inverse=e.matrix_world.inverted(); q.matrix_world=Mw
    e.rotation_euler=(0,0,math.radians(rot)); e.scale=(scale,)*3; e.location=loc; refresh(); return o
rk=[]
if E('ROCKS'):
    for x,y,r,sc in((-9.5,21,20,1.0),(-15.5,30,150,1.25)) if not por else ((-3.6,19,20,.9),): z=float(height(np.array(x),np.array(y))); rk+=prop('coast_rocks_05',(x,y,z-.45),r,sc)
# ---------------------------------------------------------------- the light: a grey morning, photographed
SK=E('SKYN','ivy_beach_high_tide'); SR=E('SKYR','4k'); sky(SK,SR); photo.hdri(SK,float(E('SKY','1.0')),float(E('ROT','0')),SR); nt=s.world.node_tree
l=D.lights.new('sun','SUN'); l.energy=float(E('SUN','1.1')); l.angle=math.radians(14); l.color=(1,.95,.88); q=D.objects.new('sun',l); q.rotation_euler=Vector(V('SUND','.55,.55,-.62')).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(q)
cam=camera((0,0,CZ),(0,10,CZ),float(E('LENS','27' if not por else '30'))); cam.data.sensor_width=36; cam.data.sensor_fit='VERTICAL' if por else 'HORIZONTAL'; cam.data.shift_x,cam.data.shift_y=V('SH','0,-.045' if not por else '0,-.05'); cam.data.clip_end=2000
if E('CAMV'):      # a second picture: one pile, close
    q=V('CAMV',''); D.objects.remove(cam,do_unlink=True); cam=camera(q[:3],q[3:6],float(E('LENS','35')),float(E('FST','8')),None); cam.data.sensor_width=36; cam.data.sensor_fit='VERTICAL' if por else 'HORIZONTAL'; cam.data.shift_x,cam.data.shift_y=V('SH','0,0'); cam.data.clip_end=2000
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
for k in E('WHAT','old').split(','):
    t0=time.time()
    if k=='data':      # height, distance and which part, as plain numbers
        s.cycles.use_denoising=False; s.cycles.samples=1; s.cycles.use_adaptive_sampling=False; s.cycles.filter_width=.01; s.render.dither_intensity=0; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='32'; s.render.image_settings.color_mode='RGB'
        def dat(v): m=D.materials.new('d'); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; ge=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); t.links.new(ge.outputs['Position'],sp.inputs[0]); cb=N('ShaderNodeCombineXYZ'); t.links.new(sp.outputs[2],cb.inputs[0]); t.links.new(sp.outputs[1],cb.inputs[1]); cb.inputs[2].default_value=v; e=N('ShaderNodeEmission'); t.links.new(cb.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],[n_ for n_ in t.nodes if n_.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m
        for o in D.objects:
            if o.type=='MESH': paint_all([o],dat(1 if o is LG else 2 if o in(TP,dk) else 0))
        nt.links.remove([n_ for n_ in nt.nodes if n_.type=='OUTPUT_WORLD'][0].inputs[0].links[0]); q.hide_render=True; render(f'{out}-data.exr')
    else: paint_all([LG],M[k][0]); paint_all([TP],M[k][1]); render(f'{out}-{k}.png')
    print(k,'seconds',round(time.time()-t0),flush=True)
print('CAM',json.dumps(dict(cz=CZ,lens=cam.data.lens,sx=cam.data.shift_x,sy=cam.data.shift_y,por=por)))
