"""Excel, the four jobs: one object each, stopped halfway. Left half as it came, right half done.   S=.25 SPP=16 OUT=out/x python excel4.py"""
from ukit import *
from objects import make_wheel,lathe
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); out=E('OUT','out/ex4'); RES=E('RES','2k'); W,H=2400,860
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=7; s.cycles.diffuse_bounces=4; s.cycles.sample_clamp_indirect=5; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','.10')))
photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','.62')),120)
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=D.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
# a blue room without corners
G=Mat('ground'); G.set(Base_Color=srgb(E('BLUE','#1b4a78')),Roughness=.92); G.bump(G.noise(70,5,.6),.10,.004); G.b.inputs['Specular IOR Level'].default_value=.15
n=40; R=1.6; pr=[(-14,-9,0)]; V=[];F=[]
P2=[(-9.0,0.0),(1.6,0.0)]+[(1.6+R*math.sin(t),R-R*math.cos(t)) for t in np.linspace(.05,math.pi/2,24)]+[(1.6+R,9.0)]
for x in(-16,16): V+=[(x,y,z) for y,z in P2]
k=len(P2); F=[(i,i+1,k+i+1,k+i) for i in range(k-1)]; o=mesh('room',V,F); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.materials.append(G.m)
def half(old,new,cx,rough=.020):
    """Two materials in one, split where the object's own middle is."""
    m=Mat('half'); t=m.t; t.nodes.remove(m.b); geo=t.nodes.new('ShaderNodeNewGeometry'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['Position'],sx.inputs[0]); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=26; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.68; t.links.new(geo.outputs['Position'],nz.inputs['Vector'])
    p=m.math('ADD',m.math('SUBTRACT',sx.outputs[0],cx),m.math('MULTIPLY',m.math('SUBTRACT',nz.outputs[0],.5),rough*2)); f=m.math('GREATER_THAN',p,0.0); gr=[]
    for q in(old,new):
        g=t.nodes.new('ShaderNodeGroup'); g.node_tree=wrap(q); gr.append(g)
    mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(f,mx.inputs[0]); t.links.new(gr[0].outputs[0],mx.inputs[1]); t.links.new(gr[1].outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m.m
def wrap(mat):
    """A material's surface as a node group."""
    g=D.node_groups.new('w','ShaderNodeTree'); g.interface.new_socket('s',in_out='OUTPUT',socket_type='NodeSocketShader'); go=g.nodes.new('NodeGroupOutput'); mp={}; src=mat.node_tree
    for q in src.nodes:
        if q.type=='OUTPUT_MATERIAL': continue
        c=g.nodes.new(q.bl_idname); mp[q]=c
        for p in q.bl_rna.properties:
            if not p.is_readonly and p.identifier not in('name','label','select','parent','location','width','height','location_absolute'):
                try: setattr(c,p.identifier,getattr(q,p.identifier))
                except Exception: pass
        if q.type=='VALTORGB':
            e=c.color_ramp.elements; c.color_ramp.interpolation=q.color_ramp.interpolation
            while len(e)<len(q.color_ramp.elements): e.new(.5)
            for a,b in zip(e,q.color_ramp.elements): a.position=b.position; a.color=b.color
        for a,b in zip(c.inputs,q.inputs):
            try: a.default_value=b.default_value
            except Exception: pass
        for a,b in zip(c.outputs,q.outputs):
            try: a.default_value=b.default_value
            except Exception: pass
    for l in src.links:
        if l.to_node.type=='OUTPUT_MATERIAL':
            if l.to_socket.name=='Surface': g.links.new(mp[l.from_node].outputs[list(l.from_node.outputs).index(l.from_socket)],go.inputs[0])
        else: g.links.new(mp[l.from_node].outputs[list(l.from_node.outputs).index(l.from_socket)],mp[l.to_node].inputs[list(l.to_node.inputs).index(l.to_socket)])
    return g
def rust(ident,scale,val=1.0,sat=1.0,depth=.004):
    m=Mat('r'); q=Scan(m,tex(ident,RES),scale); h=m.t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; m.t.links.new(q.map('Color',True),h.inputs['Color']); m.set(Base_Color=h.outputs[0],Roughness=q.map('Roughness')); m.bump(q.map('Displacement'),.9,depth); return m.m
def gloss(c,r=.22,coat=.0):
    m=Mat('g'); m.set(Base_Color=srgb(c),Roughness=r); m.b.inputs['Coat Weight'].default_value=coat; m.b.inputs['Coat Roughness'].default_value=.02; m.bump(m.noise(140,2,.4),.04,.002); return m.m
def steel():
    m=Mat('s'); a=m.noise(420,3,.8); b=m.noise(5,4,.6); m.set(Base_Color=m.mix(m.math('ADD',m.math('MULTIPLY',a,.6),m.math('MULTIPLY',b,.4)),srgb('#74797b'),srgb('#b4b8b9')),Roughness=.60,Metallic=.88); m.bump(a,.35,.0015); return m.m
def silver():
    m=Mat('sv'); a=m.noise(900,2,.7); m.set(Base_Color=m.mix(a,srgb('#b9bcbe'),srgb('#dfe1e2')),Roughness=.30,Metallic=.75); m.b.inputs['Coat Weight'].default_value=.6; m.b.inputs['Coat Roughness'].default_value=.05; return m.m
def place(objs,cx,h,rot,y=0,only=None,z=0):
    """Scale to a height, turn, and stand on the floor with its middle at cx."""
    e=group(objs,(0,0,0),rot); a,b=bounds(objs); k=h/(b.z-a.z); e.scale=(k,)*3; refresh(); a,b=bounds(objs); e.location=(cx-(a.x+b.x)/2,y-(a.y+b.y)/2,z-a.z); refresh(); return e
def skin(objs,m,keep=()):
    for o in objs:
        for q in range(max(1,len(o.material_slots))):
            if not o.material_slots: o.data.materials.append(m); continue
            if any(z in (o.material_slots[q].name or '') for z in keep): continue
            o.material_slots[q].material=m
X=[-1.74,-.58,.58,1.74]
PK=Mat('pink'); q_=Scan(PK,tex('painted_plaster_wall',RES),.55); bw=PK.t.nodes.new('ShaderNodeRGBToBW'); PK.t.links.new(q_.map('Color',True),bw.inputs[0]); vv=PK.t.nodes.new('ShaderNodeVectorMath'); vv.operation='SCALE'; vv.inputs[0].default_value=srgb('#e2a596'); PK.t.links.new(PK.math('DIVIDE',bw.outputs[0],.35),vv.inputs['Scale']); PK.set(Base_Color=vv.outputs[0],Roughness=.8); PK.bump(q_.map('Displacement'),.5,.008)
def plinth(cx,w_,h_): b_=box(cx-w_/2,-w_/2+.02,0,w_,w_,h_,PK.m,.010,'plinth'); return h_
# 1 powder coating: a chair from a cafe
a=bring('metal_stool_03',RES); place(a,X[0],1.04,float(E('R1','28'))); skin(a,half(rust('rusty_metal_05',1.5),gloss('#f2a900',.26),X[0]))
# 2 shot blasting: a bench vice
a=bring('bench_vice_01',RES,skip=['wdg'])
for q in a:
    M=q.matrix_world.copy(); q.parent=None; q.parent_type='OBJECT'; q.matrix_world=M; [q.modifiers.remove(z) for z in list(q.modifiers) if z.type=='ARMATURE']
refresh(); pv=Vector((-.002,-.2,.077))
for q in a:
    if q.name.split('_')[-1][:3] in('bar','dia'): q.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(math.radians(float(E('HB','112'))),4,'Y')@Matrix.Translation(-pv)@q.matrix_world
refresh();  place(a,X[1],float(E('H2','.40')),float(E('R2','64')),z=plinth(X[1],.50,.66)); skin(a,half(rust('rust_coarse_01',2.4,.9),steel(),X[1]+float(E('V2','0'))))
# 3 wet spray: a motorcycle tank, drawn station by station
def tank():
    N,M=64,72; V=[]; 
    for i in range(N):
        u=i/(N-1); e=max(1e-3,min(1,min(u/.10,(1-u)/.07))); cap=math.sqrt(1-(1-e)**2); w=(.155*(1-.42*max(0,(u-.30)/.70)**1.25)*(1-.10*max(0,(.30-u)/.30)**2)); top=.235-.085*max(0,(u-.28)/.72)**1.6-.020*max(0,(.28-u)/.28)**2; bot=.030*max(0,(u-.35)/.65)**1.5+.012
        zc=(top+bot)/2; hz=(top-bot)/2
        for j in range(M):
            t=2*math.pi*j/M; c,s_=math.cos(t),math.sin(t); p=2.6; r=1/(abs(c)**p+abs(s_)**p)**(1/p); y=w*r*c; z=hz*r*s_; kn=.030*math.exp(-((u-.66)/.17)**2)*math.exp(-((z+hz*.25)/(hz*.75))**2); y-=math.copysign(min(abs(y),kn),y); V.append((-.29+.58*u,y*cap,zc+z*cap))
    F=[(i*M+j,(i+1)*M+j,(i+1)*M+(j+1)%M,i*M+(j+1)%M) for i in range(N-1) for j in range(M)]+[tuple(range(M)),tuple((N-1)*M+j for j in range(M))[::-1]]; o=mesh('tank',V,F); [setattr(q,'use_smooth',True) for q in o.data.polygons]; sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1; return o
tk=tank(); cap=lathe([(.0,.001),(.0,.036),(.004,.040),(.014,.040),(.018,.036),(.020,.001)],64,'cap'); cap.data.transform(Matrix.Rotation(math.radians(-90),4,'Y')); cap.location=(-.12,0,.232); cap.rotation_euler=(0,math.radians(2),0); ring=lathe([(-.012,.030),(-.012,.050),(.0,.050),(.002,.030)],64,'ring'); ring.data.transform(Matrix.Rotation(math.radians(-90),4,'Y')); ring.location=(-.12,0,.232)
refresh(); place([tk,cap,ring],X[2],float(E('H3','.30')),float(E('R3','16')),z=plinth(X[2],.62,.72)); skin([tk,ring],half(rust('rusty_metal_04',1.1,1.0,.9),gloss('#a3101a',.12,1.0),X[2])); skin([cap],silver())
# 4 alloy wheels
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'excel3.py')).read().split('from objects import lathe\n')[1].split('AL,RB=')[0]); o=make_wheel(1.0,.72,10); w=.36
pr=[(-w+.02,.985),(-w-.03,1.03),(-w-.075,1.13),(-w-.05,1.24),(-w+.04,1.315),(-w+.16,1.345),(-.19,1.35),(-.175,1.31),(-.145,1.31),(-.13,1.355),(-.02,1.358),(-.005,1.315),(.025,1.315),(.04,1.358),(.15,1.355),(.165,1.31),(.195,1.31),(.21,1.35),(w-.16,1.345),(w-.04,1.315),(w+.05,1.24),(w+.075,1.13),(w+.03,1.03),(w-.02,.985),(w-.1,.9),(-w+.1,.9)]; ty=lathe(pr,200,'tyre')
for q in(o,ty): q.data.transform(Matrix.Rotation(math.radians(-90),4,'Z')@Matrix.Rotation(math.radians(9),4,'X'))
place([o,ty],X[3],.68,float(E('R4','14')),z=plinth(X[3],.50,.36)); 
def tired():      # lacquer gone, brake dust burnt in, white bloom where the metal has started to go
    m=Mat('t'); a=m.noise(9,7,.66); b=m.noise(55,5,.7); w_=m.ramp(m.math('ADD',m.math('MULTIPLY',b,.55),m.math('MULTIPLY',a,.45)),[(.52,(0,0,0)),(.56,(1,1,1))]); c=m.mix(m.ramp(a,[(.36,(0,0,0)),(.62,(1,1,1))]),srgb('#5e4a38'),srgb('#2f241c')); c=m.mix(m.math('MULTIPLY',w_,.9),c,srgb('#c4c1b4')); m.set(Base_Color=c,Roughness=.72,Metallic=.15); m.bump(m.math('ADD',m.math('MULTIPLY',w_,.7),m.math('MULTIPLY',b,.4)),.7,.012); return m.m
skin([o],half(tired(),silver(),X[3])); skin([ty],rubber())
sun((.80,.52,-.50),float(E('SUN','5.0')),(1,.88,.74),.7); light((1.5,-3.6,3.2),(0,0,.4),2.6,float(E('KEY','70')),(1,.98,.95),.7)
el=math.radians(float(E('EL','11'))); d=17; z0=float(E('Z0','.56')); cam=camera((0,-d*math.cos(el),d*math.sin(el)+z0),(0,0,z0),float(E('LENS','130'))); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh(); t0=time.time()
if E('BORDER'): b_=[float(v) for v in E('BORDER').split(',')]; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b_
render(f'{out}-four.png'); print('four seconds',round(time.time()-t0),flush=True)
