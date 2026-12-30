"""Sureline: the stair in pieces, every part laid out on the workshop floor and seen from straight above.  WHAT=old,steel,white,black,id   PORTRAIT=1"""
from ukit import *
from objects import make_stair, prism, join, tube
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); out=E('OUT','out/kn'); RES=E('RES','2k'); W,H=((1240,2100) if por else (2400,1500)); rr=random.Random(3)
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=4; s.cycles.sample_clamp_indirect=5; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','.1')))
fm=Mat('floor'); q=Scan(fm,tex(E('FLOOR','concrete_floor_worn_001'),RES),.26); h=fm.t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.35; h.inputs['Value'].default_value=float(E('FV','2.1')); fm.t.links.new(q.map('Color',True),h.inputs['Color']); fm.set(Base_Color=fm.mix(.22,h.outputs[0],srgb('#cfd6d6')),Roughness=fm.math('ADD',fm.math('MULTIPLY',q.map('Roughness'),.6),.3)); fm.bump(q.map('Displacement'),.4,.006); box(-20,-20,-.2,40,40,.2,fm.m,0,'floor')
R_,n=1.12,15; da=1.12*2*math.pi/n; P=[]
def tread():
    w=da*1.32; pts=[(R_*math.cos(-w/2+w*k/14),R_*math.sin(-w/2+w*k/14)) for k in range(15)]+[(.11*math.cos(w*.42-w*.84*k/6),.11*math.sin(w*.42-w*.84*k/6)) for k in range(7)]; t=prism('tread',pts,.045,None,'z',0); bevel(t,.007,2,.9); c=cyl((.0,0,.06),.115,.12,None,(0,0,0),48,.008); hole=cyl((0,0,.06),.078,.5,None,(0,0,0),40,0); refresh(); j=join([t,c],'tread'); cut(j,hole); holes=[]
    for a in(-w*.36,w*.36): b=cyl(((R_-.045)*math.cos(a),(R_-.045)*math.sin(a),.0),.013,.3,None,(0,0,0),20,0); cut(j,b)
    refresh(); return j
T=tread(); tools=[o for o in D.objects if o.hide_render and o.type=='MESH']; T=join([T],'tread'); [D.objects.remove(o,do_unlink=True) for o in tools]
def inst(o,x,y,rot=0,z=0,name='p'): c=o.copy(); c.data=o.data; bpy.context.collection.objects.link(c); c.location=(x,y,z); c.rotation_euler=(0,0,math.radians(rot+rr.gauss(0,.35))); P.append(c); return c
bal=join([cyl((0,0,.0125),.0115,.95,None,(math.pi/2,0,0),20,.001),cyl((0,.47,.0125),.016,.02,None,(math.pi/2,0,0),6,.001),cyl((0,-.44,.0125),.016,.012,None,(math.pi/2,0,0),6,.001)],'bal')
def arc(r,a0,a1): return tube([(r*math.cos(a0+(a1-a0)*k/60),r*math.sin(a0+(a1-a0)*k/60),.026) for k in range(61)],.026)
pole=join([cyl((0,0,.08),.075,3.9,None,(0,math.pi/2,0),64,.004)],'pole'); base_=join([cyl((0,0,.025),.2,.05,None,(0,0,0),64,.008)]+[cyl((.14*math.cos(k*math.pi/2+.78),.14*math.sin(k*math.pi/2+.78),.06),.022,.03,None,(0,0,0),6,.003) for k in range(4)],'base')
nut=join([cyl((0,0,.008),.012,.016,None,(0,0,0),6,.0015)],'nut'); land=join([box(-.75,-.47,0,1.5,.94,.05,None,.006,'land')]+[cyl((x,y,.05),.02,.012,None,(0,0,0),6,.002) for x in(-.70,-.24,.24,.70) for y in(-.43,.43)],'landing')
rail=join([cyl((0,0,.021),.021,1.52,None,(0,math.pi/2,0),24,.002)],'rail'); post=join([cyl((0,0,.014),.014,.92,None,(math.pi/2,0,0),16,.001)],'post')
if not por:      # the whole floor, 9.4 metres wide: a band of treads, a row with room for the words at its left, a row with the long pieces
    for k in range(15): up=k%2==0; inst(T,-4.025+k*.575,2.06 if up else 1.04,-90 if up else 90)
    for k,r in enumerate((1.05,.93,.81,.69,.57)): o=arc(r,math.radians(14),math.radians(166)); o.location=(-.36,-.50,0); P.append(o)
    for k in range(29): inst(bal,1.16+k*.112,.06)
    inst(pole,-2.37,-1.10); inst(base_,-.05,-1.10)
    for k in range(3): inst(rail,-3.56,-1.50-k*.11)
    for k in range(8): inst(post,.52+k*.095,-1.42)
    for j in range(6):
        for i in range(13): inst(nut,1.62+i*.066,-1.14-j*.066,rr.uniform(0,60))
    for k in range(2): inst(rail,-1.55,-1.50-k*.11)
    inst(land,3.55,-1.42)
    B=9.4
else:      # 5.0 x 8.5 metres, the top fifth left empty for the words
    for k in range(15): row,c=divmod(k,5); up=c%2==0; inst(T,-1.56+c*.78,3.05-row*1.27+(.0 if up else -1.02),-90 if up else 90)
    for k in range(21): inst(bal,-1.84+k*.098,-1.30)
    for k in range(8): inst(bal,.42+k*.098,-1.30)
    for k in range(6): inst(post,1.40+k*.098,-1.30)
    inst(pole,-.28,-2.06).scale=(.80,1,1); inst(base_,1.62,-2.06)
    for k,r in enumerate((.86,.74,.62,.50)): o=arc(r,math.radians(12),math.radians(168)); o.location=(-1.02,-3.40,0); P.append(o)
    inst(land,1.10,-2.94)
    B=5.0
for o in(T,bal,pole,base_,nut,land,rail,post): o.hide_render=True; o.location.z=-9
refresh()
def coat(v): m=Mat('coat'); m.set(Base_Color=(v,v,v),Roughness=.30); m.bump(m.math('ADD',m.math('MULTIPLY',m.noise(70,3,.5),.7),m.math('MULTIPLY',m.noise(420,2,.5),.3)),.22,.0022); return m.m
def mt(k):
    m=Mat(k); oi=m.t.nodes.new('ShaderNodeObjectInfo'); mp=m.t.nodes.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY_ADD'; cb=m.t.nodes.new('ShaderNodeCombineXYZ'); [m.t.links.new(oi.outputs['Random'],cb.inputs[i]) for i in range(3)]; mp.inputs[1].default_value=(37,53,71); m.t.links.new(cb.outputs[0],mp.inputs[0]); m.t.links.new(m.c.outputs['Object'],mp.inputs[2]); keep=m.c
    class C_: outputs={'Object':mp.outputs[0]}
    m.c=C_
    if k=='old': a,b=Scan(m,tex('rusty_metal_04',RES),1.2),Scan(m,tex('rusty_metal_05',RES),1.0); f=m.ramp(m.noise(1.1,3,.5),[(.40,(0,0,0)),(.60,(1,1,1))]); m.set(Base_Color=m.mix(f,a.map('Color',True),b.map('Color',True)),Roughness=a.map('Roughness')); m.bump(a.map('Displacement'),.9,.004)
    else: g=m.noise(300,4,.75); l=m.noise(2,4,.5); m.set(Base_Color=m.ramp(l,[(.3,srgb('#a3a8a9')),(.7,srgb('#c6caca'))]),Metallic=.9,Roughness=.55); m.bump(g,.5,.0012)
    return m.m
MT=dict(old=mt('old'),steel=mt('steel'),white=coat(.88),black=coat(0.0)); photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','.62')),120)
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=D.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
sun((.74,-.50,-.455),float(E('SUN','5.4')),(1,.93,.84),1.2); cam=camera((0,.56 if por else .13,20),(0,.56 if por else .13,0),50,None,None,1); cam.rotation_euler=(0,0,0); cam.data.sensor_fit='HORIZONTAL'; cam.data.ortho_scale=B
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
def dress(m):
    for o in P:
        if o.type=='CURVE': o.data.materials.clear(); o.data.materials.append(m)
    for d in {o.data for o in P if o.type=='MESH'}: d.materials.clear(); d.materials.append(m)
for k in E('WHAT','old').split(','):
    t0=time.time()
    if k=='id':
        s.cycles.use_denoising=False; s.cycles.samples=1; s.cycles.use_adaptive_sampling=False; s.cycles.filter_width=.01; s.render.dither_intensity=0; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.world.node_tree.nodes['Background'].inputs[1].default_value=0
        def flat(v): m=D.materials.new('f'); m.use_nodes=True; q=m.node_tree; e=q.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(v,v,v,1); q.links.new(e.outputs[0],[n for n in q.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m
        paint_all([o for o in D.objects if o.name.startswith('floor')],flat(0)); dress(flat(1)); [setattr(l,'hide_render',True) for l in D.objects if l.type=='LIGHT']
    else: dress(MT[k])
    render(f'{out}-{k}.png'); print(k,'seconds',round(time.time()-t0),flush=True)
