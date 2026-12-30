"""Garie Bevan Coatings: the works at night, cut open and seen from the side. 56 metres in four bays of 14: evening, coating, baking, morning. One straight camera, so the bays join without a seam.
   BAY=0..3 S=.25 python night.py       LAYER=front only the oven's front wall, on nothing      ITEM=k the job as it hangs at bay k, on nothing"""
from ukit import *
from objects import tube
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); out=E('OUT','out/night'); RES=E('RES','2k'); BAY=float(E('BAY','2')); W,H=2400,1500; TW=16.0; XL=-4.0
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=7; s.cycles.diffuse_bounces=4; s.cycles.glossy_bounces=4; s.cycles.sample_clamp_indirect=3; photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','0')))
X0,X1=-6,62; YW=5.2; YF=-11.0; HH=9.6
def P(name,c,rough=.6,metal=0,emit=0,bump=0,scale=60):
    m=Mat(name); m.set(Base_Color=srgb(c),Roughness=rough,Metallic=metal)
    if bump: m.bump(m.noise(scale,5,.7),bump,.01)
    if emit: m.b.inputs['Emission Color'].default_value=(*srgb(c),1); m.b.inputs['Emission Strength'].default_value=emit
    return m.m
def scan(name,ident,scale,val=1.0,sat=1.0,rot=(0,0,0),tint=None,rough=(1,0),depth=.01,bump=.6):
    m=Mat(name); q=Scan(m,tex(ident,RES),scale,rot); h=m.t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; m.t.links.new(q.map('Color',True),h.inputs['Color']); c=h.outputs[0]
    if tint: bw=m.t.nodes.new('ShaderNodeRGBToBW'); m.t.links.new(c,bw.inputs[0]); k=m.math('DIVIDE',bw.outputs[0],tint[1]); v=m.t.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=srgb(tint[0]); m.t.links.new(k,v.inputs['Scale']); c=v.outputs[0]
    m.set(Base_Color=c,Roughness=m.math('ADD',m.math('MULTIPLY',q.map('Roughness'),rough[0]),rough[1])); d=q.map('Displacement')
    if d: m.bump(d,bump,depth)
    return m
# brick painted the way British works were painted: green to the shoulder, cream above
wb=scan('brick','painted_brick' if not E('BR') else E('BR'),.42,tint=('#cfc8b4',.42),rough=(.6,.25),depth=.012,bump=.7); sp=wb.t.nodes.new('ShaderNodeSeparateXYZ'); wb.t.links.new(wb.c.outputs['Object'],sp.inputs[0]); src=wb.b.inputs['Base Color'].links[0].from_socket; bw=wb.t.nodes.new('ShaderNodeRGBToBW'); wb.t.links.new(src,bw.inputs[0]); v=wb.t.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=srgb('#1f4a3a'); wb.t.links.new(wb.math('DIVIDE',bw.outputs[0],.56),v.inputs['Scale']); cut_=wb.math('LESS_THAN',sp.outputs[2],1.5); line=wb.math('MULTIPLY',wb.math('GREATER_THAN',sp.outputs[2],1.5),wb.math('LESS_THAN',sp.outputs[2],1.56)); c=wb.mix(cut_,src,v.outputs[0]); c=wb.mix(line,c,srgb('#141a17')); wb.t.links.new(c,wb.b.inputs['Base Color'])
fl=scan('floor','concrete_floor_worn_001',.22,val=float(E('FV','.95')),sat=.4,rough=(.55,.04),depth=.005,bump=.4); box(X0,YF,-.2,X1-X0,YW-YF+.4,.2,fl.m,0,'floor')
st=P('steel','#39443f',.5,.3); wh=P('frame','#dfe2da',.5); dk=P('dark','#15191a',.6); rf=P('roof','#4b534f',.9)
def wall(x0,x1,z0,z1): box(x0,YW,z0,x1-x0,.32,z1-z0,wb.m,0,'wall')
WZ0,WZ1=2.35,6.05; wins=[]; doors=[(1.2,6.2,0,4.3),(48.6,54.4,0,4.3)]
for k in range(4):
    for j in range(3):
        x=k*14+1.35+j*4.25; 
        if any(x<d[1]+.2 and x+3.05>d[0]-.2 for d in doors): continue
        wins.append((x,x+3.05,WZ0,WZ1))
xs=sorted({X0,X1}|{v for w in wins+doors for v in w[:2]})
for a,b in zip(xs,xs[1:]):
    op=[w for w in wins+doors if w[0]<=a+1e-6 and w[1]>=b-1e-6]
    if not op: wall(a,b,0,HH)
    else: z0,z1=op[0][2:]; (wall(a,b,0,z0) if z0>0 else None); wall(a,b,z1,HH)
for x0,x1,z0,z1 in wins:      # steel windows, five panes wide
    box(x0-.06,YW-.05,z0-.12,x1-x0+.12,.2,.12,P('sill','#a7a799',.8),.01)
    for i in range(6): box(x0+(x1-x0)*i/5-.018,YW+.12,z0,.036,.05,z1-z0,st,0)
    for i in range(6): box(x0,YW+.125,z0+(z1-z0)*i/5-.018,x1-x0,.05,.036,st,0)
for x0,x1,z0,z1 in doors:
    for x in(x0-.14,x1): box(x,YW-.10,0,.14,.3,z1+.14,st,.008)
    box(x0-.14,YW-.104,z1,x1-x0+.28,.308,.14,st,.008); box(x0-.1,YW-.42,z1+.14,x1-x0+.2,.40,.44,P('shutter','#8f9992',.45,.5),.04,'roll')
# roof: beams every 4.7 m, purlins, dark above the lamps
box(X0,-1.2,HH,X1-X0,YW+1.5,.2,rf,0,'roof')
for k in range(15):
    x=k*4.667-4.67+.02
    for z in(HH-.62,HH-.12): box(x-.07,-1.2,z,.14,YW+1.2,.07,st,0)
    for i in range(7): beam=box(x-.025,-1.0+i*.92,HH-.56,.05,.05,.46,st,0)
    if not any(d[0]-.3<x<d[1]+.3 for d in doors): box(x-.09,YW-.2,0,.18,.2,HH,st,0)
# the overhead track the work travels on
box(X0,-.05,4.52,X1-X0,.10,.018,st,0); box(X0,-.008,4.36,X1-X0,.016,.16,st,0); box(X0,-.055,4.345,X1-X0,.11,.018,st,0)
for k in range(15): box(k*4.667-4.67-.02,-.02,4.53,.04,.04,HH-4.6,st,0)
# ---------------------------------------------------------------- the four stations
def prop(n,loc,rot=0,scale=1.0,only=None):
    o=bring(n,E('PRES','2k'),only=only); a,b=bounds(o); c=(a+b)/2; e=D.objects.new(n,None); bpy.context.collection.objects.link(e); e.location=(c.x,c.y,a.z); refresh()
    for q in o:
        if q.parent is None or q.parent not in o: M=q.matrix_world.copy(); q.parent=e; q.matrix_parent_inverse=e.matrix_world.inverted(); q.matrix_world=M
    e.rotation_euler=(0,0,math.radians(rot)); e.scale=(scale,)*3; e.location=loc; refresh(); return o
def lamp(x,y,z,power,col=(1,.86,.66),spot=110):
    prop('hanging_industrial_lamp',(x,y,z)); bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.085,location=(x,y,z+.06)); bu=bpy.context.object; bu.data.materials.append(P('bulb','#ffd9a0',.5,0,float(E('BULBE','60')))); bu.visible_shadow=False; l=D.lights.new('sp','SPOT'); l.energy=power; l.spot_size=math.radians(spot); l.spot_blend=.6; l.shadow_soft_size=.16; l.color=col; o=D.objects.new('sp',l); o.location=(x,y,z+.02); bpy.context.collection.objects.link(o)
sheet=P('sheet','#c9cfcc',.35,.75); panel=P('panel','#dfe3df',.4,.1); warn=P('warn','#d9a21b',.5)
near=lambda x0,x1:(x1>XL+BAY*TW-6 and x0<XL+BAY*TW+TW+6) or E('LAYER') or E('ITEM')
ov=(29.6,40.4); FR=[]      # the oven: from, to. FR holds its front wall
if near(8,14):      # blasting: a steel room without a front, its grid floor, the hose over a hook
    b0,b1=7.6,13.4; gr=P('blk','#2a2f2d',.75,.2); box(b0,-.2,0,.1,4.6,3.95,sheet,0); box(b1-.1,-.2,0,.1,4.6,3.95,sheet,0); box(b0,4.4,0,b1-b0,.1,3.95,gr,0); box(b0,-.2,3.95,b1-b0,4.7,.12,sheet,0)
    for k in range(20): box(b0+.12+k*.285,4.36,.05,.05,.05,3.8,P('rib','#454c49',.6,.3),0)
    for z in(.0,3.95): box(b0-.02,-.24,z if z else 0,b1-b0+.04,.06,.14,warn if not z else sheet,0)
    light((b0+1.4,.6,3.8),(b0+2.4,2,0),1.2,620,(1,.90,.74)); light((b1-1.4,.6,3.8),(b1-2.4,2,0),1.2,620,(1,.95,.86))
if near(8,14):
    ho=P('hose','#15181a',.6)
    def soft(p,n=14):
        p=[Vector(q) for q in p]; p=[p[0]*2-p[1]]+p+[p[-1]*2-p[-2]]; o=[]
        for i in range(1,len(p)-2):
            a,b,c,d=p[i-1:i+3]
            for k in range(n): t=k/n; o.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
        return o+[tuple(p[-2])]
    tube(soft([(b0+4.9,3.9,3.2),(b0+4.92,3.75,2.6),(b0+4.7,3.4,1.2),(b0+4.0,2.6,.25),(b0+3.0,1.9,.08),(b0+2.1,1.5,.07),(b0+1.7,1.0,.35),(b0+1.55,.75,.95),(b0+1.42,.6,1.35)]),.035).data.materials.append(ho); nz=cyl((b0+1.36,.52,1.55),.030,.42,P('nz','#b58a3a',.35,.9),(math.radians(-24),math.radians(-14),0),32,.004); gt=P('grit','#4d4a47',.95,0,0,.6,90); bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=.9,radius2=.12,depth=.34,location=(b1-1.3,2.4,.17)); bpy.context.object.data.materials.append(gt)
if near(15,28):      # the powder booth: white, bright, filters at the back, a hopper beside it
    b0,b1=16.6,25.8; box(b0,-.4,0,.12,4.4,4.05,panel,0); box(b1-.12,-.4,0,.12,4.4,4.05,panel,0); box(b0,3.9,0,b1-b0,.12,4.05,panel,0); box(b0,-.4,4.05,b1-b0,4.42,.14,panel,0); box(b0,-.4,0,b1-b0,4.3,.05,panel,0)
    fm=P('filter','#eef0ea',.9)
    for k in range(11): cyl((b0+.75+k*.77,3.62,1.35),.29,1.7,fm,(0,0,0),40,.02,'filter'); [cyl((b0+.75+k*.77,3.62,1.35+q*.85),.31,.06,sheet,(0,0,0),40,.006) for q in(-1,1)]
    for k in range(3): box(b0+.9+k*2.7,1.2,3.98,1.9,.34,.06,P('tube','#f3fbff',.4,0,float(E('TUBE','7'))),.01,'tube')
    light(((b0+b1)/2,1.4,3.9),((b0+b1)/2,1.4,0),7.5,float(E('BOOTH','115')),(.93,.98,1),size_y=1.4)
    box(b1+.35,.6,0,.9,.9,.95,sheet,.02,'hopper'); cyl((b1+.8,1.05,1.35),.36,.8,P('drum','#2f8f63',.4),(0,0,0),48,.02)
    for z in(3.55,): box(b0-.02,-.44,3.95,b1-b0+.04,.05,.24,P('fascia','#1f6b4c',.45),0)
if near(*ov):      # the oven
    a,b=ov; z1=4.02; y0,y1=-.95,2.6
    box(a,y1,0,b-a,.14,z1,sheet,0); box(a,y0,z1,b-a,y1-y0+.14,.22,sheet,.02,'top'); box(a,y0+.02,0,b-a,y1-y0,.04,P('hot','#6b4630',.8),0)
    gz0,gz1=.92,3.72; n=3; w=(b-a)/n
    F=[box(a,y0-.10,0,b-a,.10,gz0,sheet,0,'f1'),box(a,y0-.10,gz1,b-a,.10,z1-gz1+.22,sheet,0,'f2')]
    for k in range(n+1): F.append(box(a+k*w-.13 if 0<k<n else (a if k==0 else b-.26),y0-.10,gz0,.26,.10,gz1-gz0,sheet,0,'f3'))
    for k in range(n): F+=[box(a+k*w+.13,y0-.115,gz0-.05,w-.26,.02,.05,st,0,'f4'),box(a+k*w+.13,y0-.115,gz1,w-.26,.02,.05,st,0,'f4')]
    for k in range(int((b-a)/.6)+1): F.append(box(a+k*.6-.012,y0-.108,0,.024,.01,gz0-.05,P('seam','#8f9895',.4,.6),0,'f5'))
    F.append(box(b-1.55,y0-.17,.24,.62,.08,.56,P('ctl','#2b3431',.4),.01,'f6')); F.append(box(b-1.46,y0-.18,.58,.44,.02,.14,P('disp','#ff8a3c',.4,0,3.5),0,'f7')); FR=F
    el=P('glow','#ff6a1f',.5,0,float(E('GLOW','4.5')))
    for k in range(15): box(a+.3+k*.72,y1-.06,.35,.07,.05,3.3,el,0,'element')
    for k in range(6): light((a+1+k*1.75,.9,.35),(a+1+k*1.75,.4,3),1.5,float(E('OVEN','60')),(1,.36,.09))
    for x,d in((a,-1),(b,1)): light((x+d*.2,.8,2.0),(x+d*5,0,.6),2.4,float(E('MOUTH','330')),(1,.47,.18),size_y=3.2)
if near(43,56):      # packing: film on a stand, cardboard, a table, all of it ready to go
    for i,(x,y,z,r) in enumerate(((46.2,3.9,0,8),(46.75,4.0,0,-14),(46.4,3.9,.35,20),(47.4,3.8,0,2))): prop('cardboard_box_01',(x,y,z),r,1.25)
    prop('hand_truck',(48.6,4.3,0),168); prop('tool_cart',(44.4,3.6,0),2)
    ro=P('film','#e9f1f2',.25); cyl((47.1,1.9,1.25),.24,1.3,ro,(0,0,0),64,.02); cyl((47.1,1.9,.3),.03,.6,st,(0,0,0),16,0); cyl((47.1,1.9,.02),.36,.04,st,(0,0,0),40,.01)
if near(0,8): prop('industrial_storage_cart',(6.95,4.0,0),4); prop('worn_metal_rack',(.35,4.6,0),0)
if near(26,30): prop('korean_fire_extinguisher_01',(27.6,4.7,0),0); prop('plastic_broom',(28.45,4.75,0),-6)
for k,x in enumerate((3.8,10.5,14.6,21.2,27.4,35.0,42.4,46.6,52.0)):
    if near(x-3,x+3): lamp(x,1.6,4.75,(560,430,520,300,640,420,620,300,120)[k]*float(E('LAMPS','1')))
# ---------------------------------------------------------------- outside: one night, painted from left to right
def night_sky():
    w,h=10240,1024; u=np.linspace(X0-14,X1+14,w)[None,:].repeat(h,0); v=np.linspace(1,0,h)[:,None].repeat(w,1); t=np.clip(u/56,-.2,1.2)
    lerp=lambda q,st:np.stack([np.interp(q,[a for a,_ in st],[srgb(c)[i] for _,c in st]) for i in range(3)],-1)
    top=lerp(t,[(0,'#5f7fa8'),(.13,'#33507c'),(.3,'#0f1d38'),(.62,'#0b1730'),(.8,'#2f4c78'),(.93,'#86a7c9'),(1.05,'#b6cfe2')]); low=lerp(t,[(0,'#f5b277'),(.12,'#c97a62'),(.28,'#1f3357'),(.62,'#16284a'),(.8,'#a98a93'),(.92,'#fbd2a6'),(1.05,'#ffe9c6')])
    im=low+(top-low)*np.clip(v*1.25,0,1)[...,None]**.8; r=np.random.default_rng(5); dark=np.clip(1-abs(t-.46)/.24,0,1)
    sx=(X1-X0+28)/w; sz=9.0/h
    for _ in range(300):      # stars: small, round, most of them faint
        x,y=int(r.integers(12,w-12)),int(r.integers(12,int(h*.72))); q=r.random()**3; gy,gx=np.mgrid[-5:6,-5:6]; d=np.hypot(gx*sx,gy*sz); im[y-5:y+6,x-5:x+6]+=(np.exp(-(d/(.009+.006*q))**2)*(.35+2.6*q)*dark[y,x])[...,None]*np.array([.95,.97,1.05])
    mx=int((float(E('MOON','39.35'))-(X0-14))/(X1-X0+28)*w); my=int(h*.425); yy,xx=np.mgrid[0:h,0:w]; dx,dz=(xx-mx)*sx/.40,(yy-my)*sz/.40; d=np.hypot(dx,dz); sea=np.zeros((h,w))      # the moon, with its seas
    for a,b_,q,k in((-.34,-.40,.30,.9),(-.02,-.30,.24,.75),(.26,-.22,.22,.9),(.40,.02,.20,.7),(-.50,-.02,.34,.8),(-.30,.28,.24,.55),(.58,-.36,.12,.8),(.10,.10,.14,.35),(-.14,.02,.20,.45)): sea+=k*np.exp(-(((dx-a)/q)**2+((dz-b_)/(q*.86))**2)*1.5)
    ed=np.clip((1.0-d)/.022,0,1); im=im*(1-ed[...,None])+ed[...,None]*np.array([1.10,1.06,.95])*(1-.52*np.clip(sea,0,1.1))[...,None]*(.80+.20*np.sqrt(np.clip(1-d*d,0,1)))[...,None]; im+=((1-ed)*np.exp(-np.clip(d-1,0,99)*.62))[...,None]*np.array([.06,.07,.10])
    for k,(a,b_,c) in enumerate(((.30,.12,.55),(.20,.09,.30),(.10,.05,.13))):      # the moors, each ridge darker
        x=np.linspace(0,1,w); y=a+b_*(.55*np.sin(x*9+k*2.1)+.3*np.sin(x*23+k)+.15*np.sin(x*57+k*3)); m=np.clip((y[None,:]-v)*h/2.5,0,1)[...,None]; hill=(low*.55+top*.25)*c; im=im*(1-m)+hill*m
    i=D.images.new('sky',w,h,float_buffer=True); a=np.ones((h,w,4),'f4'); a[...,:3]=im[::-1]; i.pixels.foreach_set(a.ravel()); return i
sk=night_sky(); m=D.materials.new('sky'); m.use_nodes=True; t=m.node_tree; e=t.nodes.new('ShaderNodeEmission'); ti=t.nodes.new('ShaderNodeTexImage'); ti.image=sk; t.links.new(ti.outputs[0],e.inputs[0]); e.inputs[1].default_value=float(E('OUTS','1.25')); t.links.new(e.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
pl=mesh('sky',[(X0-14,YW+3,-.6),(X1+14,YW+3,-.6),(X1+14,YW+3,8.4),(X0-14,YW+3,8.4)],[(0,1,2,3)],m); uv=pl.data.uv_layers.new(name='uv'); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; pl.visible_shadow=False
for x0,x1,z0,z1 in wins+doors:      # what falls in through each opening has the colour of its hour
    x=(x0+x1)/2; t_=x/56; c,pw=((1,.62,.36),520*max(0,1-t_/.2)) if t_<.2 else (((.42,.56,1),70) if t_<.8 else ((1,.80,.58),620*min(1,(t_-.78)/.12)))
    if near(x0,x1): light((x,YW+.7,(z0+z1)/2+1.0),(x+(1.2 if t_<.5 else -1.2),YW-6,.0),x1-x0,pw*float(E('WIN','1')),c,size_y=z1-z0)
if BAY>=1.5:      # the sun is up, and it comes in low through the open door
    l=D.lights.new('dawn','SUN'); l.energy=float(E('DAWN','9')); l.angle=math.radians(1.4); l.color=(1,.70,.42); q=D.objects.new('dawn',l); q.rotation_euler=Vector([float(v) for v in E('DAWND','-.42,-.80,-.27').split(',')]).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(q); light((51.5,YW+.9,2.6),(50.0,-4,0),5.2,float(E('DOORL','1500')),(1,.80,.56),size_y=4.0); light((53,-8,5.5),(52,2.5,2.4),7,float(E('MORN','2300')),(1,.80,.58)); light((50,-2,9.0),(51,2,0),6,float(E('MORN2','900')),(1,.86,.70))
if BAY<1.5: light((3.7,YW+.9,2.6),(4.6,-4,0),5.0,float(E('DUSKL','420')),(1,.52,.30),size_y=4.0); light((3,-7,5),(3,3,2),6,float(E('EVE','700')),(1,.66,.46))
w_=s.world.node_tree; w_.nodes['Background'].inputs[0].default_value=(.10,.14,.22,1); w_.nodes['Background'].inputs[1].default_value=float(E('AMB','.35')); light((XL+BAY*TW+8,-10,4.4),(XL+BAY*TW+8,0,3.4),15,float(E('FILL','190')),(.62,.74,1) if 0<BAY<3 else (1,.86,.72))
for l in D.objects:
    if l.type=='LIGHT': l.visible_camera=False; l.visible_glossy=l.data.type!='AREA' or l.data.color[2]<.3 or l.data.energy>800
TL=math.radians(float(E('TILT','8'))); cz=float(E('CZ','3.62')); cam=camera((XL+BAY*TW+TW/2,-60*math.cos(TL),cz+60*math.sin(TL)),(XL+BAY*TW+TW/2,0,cz),50,None,None,TW); cam.data.clip_end=300
# the job: a pair of railings gates on two hooks
def job(x,mt):
    g_=[o for o in bring('large_iron_gate',RES) if not o.name.endswith('gate')]; a,b=bounds(g_); e=D.objects.new('job',None); bpy.context.collection.objects.link(e); e.location=((a.x+b.x)/2,(a.y+b.y)/2,b.z); refresh()
    for q in g_: M=q.matrix_world.copy(); q.parent=e; q.matrix_parent_inverse=e.matrix_world.inverted(); q.matrix_world=M
    e.location=(x,0,3.86); e.scale=(1.0,1.0,1.0); refresh(); paint_all(g_,mt); hk=[]
    for q in(-1.05,1.05): hk.append(tube([(x+q,0,4.40),(x+q,.0,4.05),(x+q+.04,0,3.92),(x+q,0,3.84)],.012)); hk[-1].data.materials.append(st)
    return g_+hk
JM={'rust':lambda:scan('r','rusty_metal_04',.9,depth=.004,bump=.9).m,'steel':lambda:P('s','#b9bdbc',.5,.85,0,.15,260),'powder':lambda:P('p','#3f8f68',.95,0,0,.12,300),'gloss':lambda:P('g','#1c7048',.22)}
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
if E('ITEM'):
    k=E('ITEM'); j=job(XL+BAY*TW+TW/2,JM[k]()); s.render.film_transparent=True
    for o in D.objects:
        if o.type in('MESH','CURVE') and o not in j: o.visible_camera=False
elif E('LAYER')=='front':
    s.render.film_transparent=True
    for o in D.objects:
        if o.type in('MESH','CURVE') and o not in FR: o.visible_camera=False
elif E('JOB'): job(XL+BAY*TW+TW/2,JM[E('JOB')]())
if E('MASK'):      # only what is seen of the sky, white on black
    s.cycles.use_denoising=False; s.cycles.samples=16; s.cycles.use_adaptive_sampling=False; s.render.dither_intensity=0; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.cycles.max_bounces=0; s.world.node_tree.nodes['Background'].inputs[1].default_value=0
    def em(v): m=D.materials.new('k'); m.use_nodes=True; g=m.node_tree; e=g.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(v,v,v,1); g.links.new(e.outputs[0],[n for n in g.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m
    k0,k1=em(0),em(1)
    for q in D.objects:
        if q.type in('MESH','CURVE'):
            if q.type=='CURVE' or not q.data.materials: q.data.materials.clear(); q.data.materials.append(k0)
            for i in range(len(q.material_slots)): q.material_slots[i].material=k1 if q.name=='sky' else k0
        if q.type=='LIGHT': q.hide_render=True
    out+='-mask'
refresh(); t0=time.time(); render(f"{out}-{E('LAYER') or E('ITEM') or 'bay'}{int(BAY) if BAY==int(BAY) else BAY}.png"); print('bay',BAY,'seconds',round(time.time()-t0),flush=True)
