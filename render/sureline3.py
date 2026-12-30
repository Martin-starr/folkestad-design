"""Sureline Finishing: a doorstep in Cornwall. The stair stands there rusty, is gone, and comes back in any colour.
   WHAT=old,gone,white,black,id S=.25 python sureline.py     PORTRAIT=1 for the phone"""
from ukit import *
from objects import make_stair, prism
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); out=E('OUT','out/sure'); RES=E('RES','2k'); W,H=((1240,2100) if por else (2400,1500)); ST=float(E('STEP','.03'))
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=4; s.cycles.sample_clamp_indirect=5; photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','.10')))
def grid(x0,x1,z0,z1,step,ident,scale,amp,to,name='relief',holes=()):
    """A mesh that follows the height scan. to(u,v,h) puts it in the world; holes are left open."""
    d=f'{MATS}/{tex(ident,RES)}'; f=[x for x in os.listdir(d) if 'Displacement' in x][0]; im=D.images.load(f'{d}/{f}',check_existing=True); w_,h_=im.size; a=np.empty(w_*h_*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(h_,w_,4)[...,0]
    xs=np.linspace(x0,x1,int((x1-x0)/step)+1); zs=np.linspace(z0,z1,int((z1-z0)/step)+1); X,Z=np.meshgrid(xs,zs); u=((X*scale)%1)*(w_-1); v=((Z*scale)%1)*(h_-1); Hh=(a[v.astype(int),u.astype(int)]-.5)*amp
    nz,nx=X.shape; V=np.stack(to(X,Z,Hh),-1).reshape(-1,3); q=np.arange((nz-1)*(nx-1)); r=q//(nx-1); c=q%(nx-1); p=r*nx+c; F=np.stack([p,p+1,p+nx+1,p+nx],1); cx=(X[:-1,:-1]+step/2).ravel(); cz=(Z[:-1,:-1]+step/2).ravel(); ok=np.ones(len(F),bool)
    for hx0,hx1,hz0,hz1 in holes: ok&=~((cx>hx0)&(cx<hx1)&(cz>hz0)&(cz<hz1))
    F=F[ok]; me=D.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i4')); uv=me.uv_layers.new(name='uv'); U=np.stack([X*scale,Z*scale],-1).reshape(-1,2)[F.ravel()]; uv.data.foreach_set('uv',U.astype('f4').ravel()); me.update(); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=D.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def uvmat(name,ident,wash=None,val=1.0,sat=1.0,rough=(1,0),bump=.5,depth=.01,crack=(.30,.52),tint=None):
    m=Mat(name); t=m.t; d=f'{MATS}/{tex(ident,RES)}'; g=t.nodes.new('ShaderNodeUVMap'); g.uv_map='uv'
    def im(k,c=False):
        f=[x for x in os.listdir(d) if x.endswith(f'_{k}.jpg')]; i=t.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(f'{d}/{f[0]}',check_existing=True); i.image.colorspace_settings.name='sRGB' if c else 'Non-Color'; t.links.new(g.outputs[0],i.inputs[0]); return i.outputs[0]
    c=im('Color',True); dp=im('Displacement'); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; t.links.new(c,h.inputs['Color']); c=h.outputs[0]
    if tint: c=m.mix(tint[1],c,srgb(tint[0]))
    if wash:      # many coats of limewash: it lies thick on the stones, thin and grey in the joints
        k=m.ramp(dp,[(crack[0],(0,0,0)),(crack[1],(1,1,1))]); n1=m.noise(.5,5,.6); n2=m.noise(5,6,.7); w1=m.mix(m.math('MULTIPLY',m.ramp(n1,[(.4,(0,0,0)),(.72,(1,1,1))]),.30),srgb(wash[0]),srgb(wash[1])); w1=m.mix(m.math('MULTIPLY',m.ramp(n2,[(.55,(0,0,0)),(.75,(1,1,1))]),.22),w1,srgb('#c9bfae')); stone=c; c=m.mix(k,m.mix(.42,w1,m.mix(.5,c,srgb('#8b8478'))),w1)
        # weather: damp and a little green at the foot, streaks under the gutter, and places where the lime has let go of the stone
        g_=t.nodes.new('ShaderNodeNewGeometry'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g_.outputs['Position'],sp.inputs[0]); M=m.math; n3=m.noise(1.6,6,.65); n4=m.noise(.75,5,.6)
        ft=M('MULTIPLY',M('MAXIMUM',M('SUBTRACT',1.0,M('DIVIDE',M('ADD',sp.outputs[2],M('MULTIPLY',M('SUBTRACT',n3,.5),1.1)),.80)),0.0),1.05); c=m.mix(M('MINIMUM',ft,.66),c,srgb('#8f8f7c'))
        br=M('MULTIPLY',m.ramp(n4,[(.655,(0,0,0)),(.675,(1,1,1))]),m.ramp(n3,[(.40,(0,0,0)),(.50,(1,1,1))])); c=m.mix(M('MULTIPLY',br,.78),c,m.mix(.35,stone,srgb('#a79c88')))
        mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(7,7,.22); t.links.new(g_.outputs['Position'],mp.inputs[0]); ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1; ns.inputs['Detail'].default_value=6; t.links.new(mp.outputs[0],ns.inputs['Vector']); hi=M('MAXIMUM',M('SUBTRACT',1.0,M('DIVIDE',M('SUBTRACT',EZ,sp.outputs[2]),2.6)),0.0); c=m.mix(M('MULTIPLY',M('MULTIPLY',m.ramp(ns.outputs[0],[(.50,(0,0,0)),(.70,(1,1,1))]),hi),.34),c,srgb('#9a988c'))
    m.set(Base_Color=c,Roughness=m.math('ADD',m.math('MULTIPLY',im('Roughness'),rough[0]),rough[1])); nm=t.nodes.new('ShaderNodeNormalMap'); nm.uv_map='uv'; nm.inputs[0].default_value=bump; t.links.new(im('NormalGL'),nm.inputs[1]); t.links.new(nm.outputs[0],m.b.inputs['Normal']); return m
CX=2.0      # the corner of the house
EZ=float(E('EAVE','6.02' if not por else '11.4')); WT=max(8.6,EZ+.2)      # the tall picture sees a taller wall: its eaves are above the frame
D1=(-2.95,-2.03,0,2.02); D2=(.26,1.16,3.56,5.52)      # the other door, and the one upstairs
wl=uvmat('wash',E('STONE','stone_wall'),wash=(E('W1','#fdf5e4'),E('W2','#f1e6d0')),bump=.35,rough=(.3,.6))
w1=grid(-9.5,CX,0,WT,ST,E('STONE','stone_wall'),.34,.044,lambda u,v,h:(u,-h,v),'front',[D1,D2]); w1.data.materials.append(wl.m)
w2=grid(0,7,0,WT,ST*1.5,E('STONE','stone_wall'),.34,.055,lambda u,v,h:(CX+h*.6,u,v),'side'); w2.data.materials.append(wl.m)
gra=uvmat('granite','rustic_stone_wall',val=1.1,sat=.35); 
def slab(x,y,z,a,d,h,name='slab',mt=None):
    o=box(x,y,z,a,d,h,None,.018,name); m=mt or GR; o.data.materials.append(m); return o
def plain(name,c,rough=.8,bump=0,scale=60):
    m=Mat(name); m.set(Base_Color=srgb(c),Roughness=rough)
    if bump: m.bump(m.noise(scale,5,.7),bump,.01)
    return m.m
gm=Mat('gr'); gs=Scan(gm,tex('granite_wall',RES),.9); gm.set(Base_Color=gm.mix(.35,gs.map('Color',True),srgb('#b3aea4')),Roughness=.8); gm.bump(gs.map('Displacement'),.6,.012); GR=gm.m
for d in(D1,D2):      # granite lintel, sill and jambs, then a plank door set back in the wall
    x0,x1,z0,z1=d; slab(x0-.26,-.05,z1,x1-x0+.52,.34,.26); slab(x0-.18,-.09,z0-.13,x1-x0+.36,.42,.13) if d is D1 else slab(x0+.005,-.012,z0-.075,x1-x0-.01,.30,.075)
    for x in(x0-.01,x1-.11+.01): box(x,.13,z0,.11,.10,z1-z0,plain('fr','#eef0ee',.45),.006,'frame')
    box(x0,.13,z1-.10,x1-x0,.10,.10,plain('fr','#eef0ee',.45),.006,'frame'); box(x0,.0,z0,.02,.3,z1-z0,wl.m,0); box(x1-.02,.0,z0,.02,.3,z1-z0,wl.m,0)
    dm=Mat('door'); ds=Scan(dm,tex('blue_painted_planks',RES),.8,(0,90,0)); hh=dm.t.nodes.new('ShaderNodeHueSaturation'); hh.inputs['Saturation'].default_value=float(E('DS','.85')); hh.inputs['Hue'].default_value=float(E('DH','.5')); hh.inputs['Value'].default_value=.85; dm.t.links.new(ds.map('Color',True),hh.inputs['Color']); dm.set(Base_Color=hh.outputs[0],Roughness=.55); dm.bump(ds.map('Displacement'),.5,.01)
    n=6; w_=(x1-x0-.2)/n
    for k in range(n): box(x0+.10+k*w_,.165,z0+.03,w_-.006,.04,z1-z0-.14,dm.m,.004,'plank')
    ir=plain('iron','#23272a',.45); cyl((x1-.19,.13,z0+1.02),.022,.05,ir,(math.pi/2,0,0),24,.004); box(x1-.225,.15,z0+.92,.07,.02,.19,ir,.004)
    for z in(z0+.28,z1-.42): box(x0+.10,.155,z,.62,.014,.045,ir,.004,'hinge')
# dressed granite at the corner, course by course, and what every wall down there needs: a gutter and a pipe
qr=random.Random(12); z=0.0; k=0
qm=Mat('quoin'); qs=Scan(qm,tex('granite_wall',RES),.55); qm.set(Base_Color=qm.mix(.45,qs.map('Color',True),srgb('#b9b2a4')),Roughness=.82); qm.bump(qm.math('ADD',qs.map('Displacement'),qm.math('MULTIPLY',qm.noise(30,5,.7),.25)),.6,.014)
while z<EZ-.02:
    h=qr.uniform(.27,.33); a=(.58 if k%2 else .34)+qr.uniform(-.03,.03); d=(.34 if k%2 else .58); b=box(CX-a,-.052,z+.008,a+.045,d,h-.016,qm.m,.020,'quoin'); b.rotation_euler=(0,0,math.radians(qr.uniform(-.25,.25))); z+=h; k+=1
gi=plain('iron2','#1d2426',.38)
box(-9.6,-.10,EZ+.10,CX+9.75,.16,.12,plain('soffit','#e9e7df',.7),.004,'fascia'); g_=[]; 
for a0,a1 in((-9.6,CX+.20),):
    n_=14; V=[];F=[]
    for xx in(a0,a1):
        for t_ in np.linspace(math.pi,2*math.pi,n_): V+=[(xx,-.175+.068*math.cos(t_),EZ+.115+.068*math.sin(t_)),(xx,-.175+.060*math.cos(t_),EZ+.115+.060*math.sin(t_))]
    m_=2*n_
    for i in range(n_-1): F+=[(2*i,2*i+2,m_+2*i+2,m_+2*i),(2*i+1,m_+2*i+1,m_+2*i+3,2*i+3)]
    F+=[(0,m_,m_+1,1),(m_-2,m_-1,2*m_-1,2*m_-2)]; o=mesh('gutter',V,F); o.data.materials.append(gi); [setattr(p,'use_smooth',True) for p in o.data.polygons]
for xx in np.arange(-9.2,CX+.1,1.05): box(xx,-.245,EZ+.02,.03,.16,.10,gi,.004,'bracket')
from objects import tube
dp=[(CX-.50,-.175,EZ+.05),(CX-.50,-.165,EZ-.04),(CX-.50,-.105,EZ-.20),(CX-.50,-.10,EZ-.34),(CX-.50,-.10,.16),(CX-.50,-.13,.08),(CX-.50,-.20,.03)]; o=tube(dp,.036); o.data.materials.append(gi)
for zz in [EZ-.42-1.79*q for q in range(int((EZ-.9)/1.79)+1)]+[.36]: cyl((CX-.50,-.10,zz),.046,.05,gi,(0,0,0),32,.004,'collar'); box(CX-.56,-.075,zz-.02,.12,.03,.04,gi,.003,'ear')
sl=uvmat('roof','slate_driveway',val=.62,sat=.5,rough=(.7,.2),bump=.8)      # slates, laid in rows
for rw in range(9):
    y0=-.24+rw*.17; z0=EZ+.20+rw*.135
    for i in range(46):
        xx=-9.7+i*.262+(rw%2)*.131
        if xx<CX+.10: b=box(0,0,0,.255,.36,.012,None,.002,'slate'); b.location=(xx,y0,z0); b.rotation_euler=(math.radians(38+qr.uniform(-.6,.6)),0,0); sm_=plain('sl%d'%(i%5),('#4b5357','#565e61','#434a4f','#5c6466','#4f585b')[i%5],.62,.4,24); b.data.materials.append(sm_)
# slate underfoot, a low wall, then the sea
fl=uvmat('slate',E('FLOOR','slate_driveway'),val=1.35,sat=.55,rough=(.8,.12),bump=.8,tint=('#aab0b2',.28)); f=grid(-10,11,-9.6,3.2,ST,E('FLOOR','slate_driveway'),.36,.022,lambda u,v,h:(u,v,h),'floor'); f.data.materials.append(fl.m)
lw=uvmat('hedge',E('LOW','stone_wall'),val=1.05,sat=.55,rough=(.6,.35),bump=.8); l=grid(CX-.2,12,0,float(E('LOWH','.62')),ST,E('LOW','stone_wall'),.55,.10,lambda u,v,h:(u,2.7-h,v),'low'); l.data.materials.append(lw.m)
top=grid(CX-.2,12,0,.5,ST,'rustic_stone_wall',.5,.05,lambda u,v,h:(u,2.7+v,float(E('LOWH','.62'))+h),'cap'); top.data.materials.append(uvmat('cap','rustic_stone_wall',val=1.15,sat=.4).m)
# somebody lives here
def prop(n,loc,rot=0,scale=1.0,tilt=(0,0),**k):
    o=bring(n,RES,**k); a,b=bounds(o); c=(a+b)/2; e=D.objects.new(n,None); bpy.context.collection.objects.link(e); e.location=(c.x,c.y,a.z); refresh()
    for q in o:
        if q.parent is None or q.parent not in o: M=q.matrix_world.copy(); q.parent=e; q.matrix_parent_inverse=e.matrix_world.inverted(); q.matrix_world=M
    e.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),math.radians(rot)); e.scale=(scale,)*3; e.location=loc; refresh(); return o
if not E('BARE'):
    prop('rubber_boots',(-3.28,-.34,0),24); prop('wooden_bucket_01',(-1.62,-.42,0),0); prop('lifebuoy',(-4.6,-.12,1.35),0)
# the stair, with a landing that reaches the upstairs door
SX,SY=.71,-1.62; o=make_stair(H=3.5,n=15,turn=1.12,R=1.12); top_a=14*(1.12*2*math.pi/15); o.location=(SX,SY,.0); o.rotation_euler=(0,0,math.radians(float(E('TURN','0')))); stair=[o]
if not E('NOLAND'):
    pf=[box(D2[0]-.02,SY+.0,3.50,.94,1.50,.05,None,.006,'land')]
    for x in(D2[0]-.02,D2[1]+.0):
        for y in(SY+.02,SY+.48,SY+.94,-.14): pf.append(cyl((x+.01,y,3.98),.014,.92,None,(0,0,0),14,0))
        pf.append(cyl((x+.01,(SY-.14)/2+.0,4.45),.021,1.52,None,(math.pi/2,0,0),16,0))
    stair+=pf
# where it stood: a clean ring on the slate and four bolts
def spot(x,y,z,r0,r1,c,a,up=(0,0,1),nm='spot',seed=0,wz=1.0):      # a stain: a thin sheet that fades out at its edge
    m=Mat(nm); t=m.t; tc=m.c.outputs['Object']; le=t.nodes.new('ShaderNodeVectorMath'); le.operation='LENGTH'; sc=t.nodes.new('ShaderNodeVectorMath'); sc.operation='MULTIPLY'; sc.inputs[1].default_value=(1,1,1/wz); t.links.new(tc,sc.inputs[0]); t.links.new(sc.outputs[0],le.inputs[0]); M=m.math; n=m.noise(14,5,.65); d=M('ADD',le.outputs['Value'],M('MULTIPLY',M('SUBTRACT',n,.5),r1*.45)); f=M('MULTIPLY',M('SUBTRACT',1.0,M('SMOOTH_MIN',1.0,M('MAXIMUM',M('DIVIDE',M('SUBTRACT',d,r0),r1-r0),0.0),.3)),a); m.set(Base_Color=srgb(c),Roughness=.85); tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(f,mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(m.b.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
    q=1.5; o=mesh(nm,[(-r1*q,-r1*q,0),(r1*q,-r1*q,0),(r1*q,r1*q,0),(-r1*q,r1*q,0)] if up[2] else [(-r1*q,0,-r1*q*wz),(r1*q,0,-r1*q*wz),(r1*q,0,r1*q*wz),(-r1*q,0,r1*q*wz)],[(0,1,2,3)],m.m); o.location=(x,y,z); o.visible_shadow=False; return o
spot(SX,SY,.016,.13,.44,'#8a4a22',.62); spot(SX,SY,.0175,.165,.185,'#b7b4aa',.82); BO=plain('bolt','#5a3a26',.7,.4,90)
for a in(45,135,225,315): cyl((SX+.135*math.cos(math.radians(a)),SY+.135*math.sin(math.radians(a)),.030),.011,.045,BO,(0,0,0),12,.002,'stud'); cyl((SX+.135*math.cos(math.radians(a)),SY+.135*math.sin(math.radians(a)),.024),.021,.018,BO,(0,0,0),6,.001,'nut')
for bx in(D2[0]+.04,D2[0]+.32,D2[1]-.32,D2[1]-.04): spot(bx,-.050,3.31,.012,.075,'#8a4a22',.62,(0,-1,0),'run',wz=4.2); cyl((bx,-.045,3.47),.014,.06,BO,(math.pi/2,0,0),12,.002,'wallbolt')
mk=plain('mark','#d9d6cd',.9); ring=[]
SU=dict(old=('rusty_metal_05',1.0),); mo=Mat('old'); sc=Scan(mo,tex(E('OLD','rusty_metal_04'),RES),1.1); s5=Scan(mo,tex('rusty_metal_05',RES),1.0); mo.set(Base_Color=mo.mix(mo.ramp(mo.noise(1.3,3,.5),[(.36,(0,0,0)),(.58,(1,1,1))]),sc.map('Color',True),s5.map('Color',True)),Roughness=sc.map('Roughness')); mo.bump(sc.map('Displacement'),.9,.004)
def coat(v): m=Mat('coat'); m.set(Base_Color=(v,v,v),Roughness=.27); m.bump(m.noise(140,2,.4),.05,.002); return m.m
WH,BK=coat(.88),coat(0.0)
# light: a clear morning. The photographed sky for the eye and for the soft light, one sun of our own for the shadows
SK=E('SKYN','fransmanshoek_house'); SR=E('SKYR','4k'); sky(SK,SR); photo.hdri(SK,1.0,float(E('ROT','0')),SR); nt=s.world.node_tree; bg=[n for n in nt.nodes if n.type=='BACKGROUND'][0]; en=[n for n in nt.nodes if n.type=='TEX_ENVIRONMENT'][0]; bg.inputs[1].default_value=float(E('SKYB','1.0'))
lp=nt.nodes.new('ShaderNodeLightPath'); cl=nt.nodes.new('ShaderNodeVectorMath'); cl.operation='MINIMUM'; cl.inputs[1].default_value=(6,6,6); nt.links.new(en.outputs[0],cl.inputs[0]); b2=nt.nodes.new('ShaderNodeBackground'); nt.links.new(cl.outputs[0],b2.inputs[0]); b2.inputs[1].default_value=float(E('SKY','.9')); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(b2.outputs[0],mx.inputs[1]); nt.links.new(bg.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0].inputs[0])
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; q=D.objects.new('sun',l); q.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(q)
sun([float(v) for v in E('SUND','-.56,.62,-.62').split(',')],float(E('SUN','5.6')),(1,.92,.80),float(E('SOFT','.6')))
cx=float(E('CAMX','-.55')); cam=camera((cx,-11.6,1.6),(cx,0,1.6),float(E('LENS','34'))) if not por else camera((float(E('CAMX','.62')),-11.6,1.6),(float(E('CAMX','.62')),0,1.6),float(E('LENS','32')))
cam.data.sensor_width=36; cam.data.sensor_fit='VERTICAL' if por else 'HORIZONTAL'; cam.data.shift_y=float(E('SHY','.082' if not por else '.20')); cam.data.clip_end=900
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
if E('LORRY'):
    hs=[plain('h%d'%i,c,.9) for i,c in enumerate(('#d9d2c4','#b9b0a0','#8f8a80','#4b5357'))]
    for i,(hx,hw,hh_) in enumerate(((-19,7,5.0),(-11.4,6.2,4.2),(-3.0,4.4,5.6),(8.2,6.5,4.6),(15.5,7,5.4))): box(hx,-26,0,hw,6,hh_,hs[i%3],0,'over'); v_=[(hx-.2,-26.2,hh_),(hx+hw+.2,-26.2,hh_),(hx+hw+.2,-19.8,hh_),(hx-.2,-19.8,hh_),(hx-.2,-23,hh_+2.0),(hx+hw+.2,-23,hh_+2.0)]; mesh('roof2',v_,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],hs[3]); [box(hx+.9+k*1.9,-19.98,1.0 if k%2 else 0,.9,.03,1.1 if k%2 else 2.0,hs[3],0,'win2') for k in range(int(hw/1.9))]
    box(-40,-19.4,0,80,.4,.9,hs[2],0,'wall2')
LV=[]
if E('LORRY'):      # the lorry in front of the house: its place as x of the tail, y of its middle
    import lorry; lx,ly=[float(v) for v in E('LORRY').split(',')]; LV,LS=lorry.build(); lorry.park(LV+LS,(lx,ly,0)); [setattr(q,'hide_render',True) for q in stair]; k_=float(E('WIDE','1')); cam.data.sensor_width=36*k_; s.render.resolution_x=int(W*S*k_); cam.data.shift_y/=k_
    if E('BORDER'): b_=[float(v) for v in E('BORDER').split(',')]; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b_
    for k in E('WHAT','lall').split(','):
        t=time.time(); red=Mat('red'); red.set(Base_Color=srgb(E('RED','#bd1e10')),Roughness=.27); red.bump(red.noise(140,2,.4),.05,.002); paint_all(LS,red.m if k.endswith('red') else WH if k.endswith('white') else BK if k.endswith('black') else mo.m)
        if k in('sgone','sshade') and not D.objects.get('pwall'):      # the shadow by itself: a plain wall and a plain floor
            [setattr(q,'hide_render',True) for q in D.objects if q.type in('MESH','CURVE') and q not in LV+LS]; mesh('pwall',[(-40,0,0),(40,0,0),(40,0,9),(-40,0,9)],[(0,1,2,3)],plain('pw','#cfc8ba',.8)); mesh('pfloor',[(-40,-11.5,0),(40,-11.5,0),(40,0,0),(-40,0,0)],[(0,1,2,3)],plain('pf','#7d8286',.8)); refresh()
        if k in('lgone','sgone'): [setattr(q,'hide_render',True) for q in LV+LS]
        else: [setattr(q,'hide_render',False) for q in LV+LS]
        if k in('lshade','sshade'):      # what the lorry takes from the light on wall and floor
            for q in LV+LS: q.visible_camera=False
            [setattr(q,'hide_render',True) for q in LV if q.type=='LIGHT']
        elif k.startswith('lorry'):      # the lorry alone, still standing in this light
            s.render.film_transparent=True
            for q in D.objects:
                if q.type in('MESH','CURVE') and q not in LV+LS: q.visible_camera=False
        render(f'{out}-{k}.png'); print(k,'seconds',round(time.time()-t),flush=True)
    sys.exit(0)
for k in E('WHAT','old').split(','):
    t=time.time()
    for q in stair: q.hide_render=(k=='gone')
    if k=='parts':      # which step every bit of the stair belongs to (1 to 15, 16 the landing, 17 the pole), and whose shadow lies where
        import numpy as np
        from mathutils.bvhtree import BVHTree
        dz,da=3.5/15,1.12*2*math.pi/15; VV=[];FF=[];II=[]
        for q in stair:
            dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.clear(); q.data=me; n=len(me.vertices); par=list(range(n))
            def root(i):
                while par[i]!=i: par[i]=par[par[i]]; i=par[i]
                return i
            for e in me.edges: par[root(e.vertices[0])]=root(e.vertices[1])
            co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); r_=np.array([root(i) for i in range(n)]); pid=np.zeros(n,int)
            if q is not stair[0]: pid[:]=16
            else:
                for c in np.unique(r_):
                    m=r_==c; p=co[m]; rad=np.hypot(p[:,0],p[:,1]).max(); z0,z1=p[:,2].min(),p[:,2].max(); zc=(z0+z1)/2; h=z1-z0
                    if rad<.09 or (z1<.07): v=17
                    elif rad<.13: v=17
                    elif h<.08: v=round(z1/dz)
                    elif h<1.2: v=math.floor((zc-.46+.012)/dz)
                    else: v=None
                    if v is not None and v>17: v=17
                    if v is None: pid[m]=np.clip(np.floor((p[:,2]-.93)/dz+.5).astype(int),1,15)
                    else: pid[m]=v
            at_=me.attributes.new('pid','FLOAT','FACE'); f=np.array([pid[p_.vertices[0]] for p_ in me.polygons],dtype='f4'); at_.data.foreach_set('value',f*14/255); M=np.array(q.matrix_world); b=len(VV); VV+=[tuple(M[:3,:3]@v+M[:3,3]) for v in co]; FF+=[tuple(b+i for i in p_.vertices) for p_ in me.polygons]; II+=list(f.astype(int)); print('parts',q.name,sorted(set(f.astype(int))),flush=True)
        s.cycles.use_denoising=False; s.cycles.samples=1; s.cycles.use_adaptive_sampling=False; s.cycles.filter_width=.01; s.render.dither_intensity=0; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; [nt.links.remove(l) for l in list([n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0].inputs[0].links)]
        def em(src): m=D.materials.new('f'); m.use_nodes=True; g=m.node_tree; e=g.nodes.new('ShaderNodeEmission'); g.links.new(e.outputs[0],[n for n in g.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); [g.links.new(src(g),e.inputs[0]) if src else setattr(e.inputs[0],'default_value',(0,0,0,1))]; return m
        def attr(g): a_=g.nodes.new('ShaderNodeAttribute'); a_.attribute_name='pid'; return a_.outputs['Fac']
        z_,on=em(None),em(attr)
        for q in D.objects:
            if q.type=='MESH' and q not in stair:
                for i in range(len(q.material_slots)): q.material_slots[i].material=z_
            if q.type=='LIGHT': q.hide_render=True
        paint_all(stair,on); render(f'{out}-parts.png')
        # the shadows: from the eye to the wall, from the wall to the sun
        tree=BVHTree.FromPolygons(VV,FF); [setattr(q,'hide_viewport',True) for q in stair]; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); w_,h_=960 if not por else 620,600 if not por else 1050; fr=[cam.matrix_world@v for v in cam.data.view_frame(scene=s)]; o_=cam.matrix_world.translation; tr,br,bl,tl=fr; L=-Vector([float(v) for v in E('SUND','-.56,.62,-.62').split(',')]).normalized(); im=np.zeros((h_,w_),'u1')
        for j in range(h_):
            for i in range(w_):
                p=tl+(tr-tl)*((i+.5)/w_)+(bl-tl)*((j+.5)/h_); hit,loc,nrm,*_=s.ray_cast(dg,o_,(p-o_).normalized())
                if hit:
                    l_=tree.ray_cast(loc+nrm*.004,L)
                    if l_[0] is not None: im[j,i]=II[l_[2]]*14
        i_=D.images.new('sh',w_,h_); a_=np.ones((h_,w_,4),'f4'); a_[...,:3]=(im[::-1,:,None]/255.); i_.colorspace_settings.name='Non-Color'; i_.pixels.foreach_set(a_.ravel()); i_.filepath_raw=os.path.abspath(f'{out}-shade.png'); i_.file_format='PNG'; i_.save(); print('parts seconds',round(time.time()-t),flush=True); continue
    if k=='id':
        s.cycles.use_denoising=False; s.cycles.samples=1; s.cycles.use_adaptive_sampling=False; s.cycles.filter_width=.01; s.render.dither_intensity=0; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; nt.links.remove([n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0].inputs[0].links[0])
        def flat(v): m=D.materials.new('f'); m.use_nodes=True; q=m.node_tree; e=q.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(v,v,v,1); q.links.new(e.outputs[0],[n for n in q.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m
        z,on=flat(0),flat(1)
        for q in D.objects:
            if q.type=='MESH' and q not in stair:
                for i in range(len(q.material_slots)): q.material_slots[i].material=z
            if q.type=='LIGHT': q.hide_render=True
        paint_all(stair,on)
    elif k!='gone': paint_all(stair,{'old':mo.m,'white':WH,'black':BK}[k])
    render(f'{out}-{k}.png'); print(k,'seconds',round(time.time()-t),flush=True)
