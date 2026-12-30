"""Moray Blast, 'Off it comes.': five surfaces side by side, dirty and clean, for a front that wipes down the page.   WHAT=dirty,clean  PORTRAIT=1 (five rows)"""
from ukit import *
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); out=E('OUT','out/pl'); RES=E('RES','2k'); W,H=((1240,2070) if por else (2400,1118))
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=3; s.cycles.sample_clamp_indirect=5; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','.05')))
N=5; PW,PH,GAP=(1.0,2.36,.016) if not por else (2.36,.775,.016)      # each plate, metres
def org(i): return ((i-2)*(PW+GAP),0) if not por else (0,(2-i)*(PH+GAP))
class M2(Mat):
    """A surface in object space, looked at straight on (x right, z up)."""
    def flat(s,rot=False,sc=1.0,off=(0,0)):
        mp=s.t.nodes.new('ShaderNodeMapping'); sx=s.t.nodes.new('ShaderNodeSeparateXYZ'); cb=s.t.nodes.new('ShaderNodeCombineXYZ'); s.t.links.new(s.c.outputs['Object'],sx.inputs[0]); s.t.links.new(sx.outputs[0],cb.inputs[0]); s.t.links.new(sx.outputs[2],cb.inputs[1]); s.t.links.new(cb.outputs[0],mp.inputs[0]); mp.inputs['Scale'].default_value=(sc,)*3; mp.inputs['Location'].default_value=(*off,0); return mp.outputs[0]
    def pic(s,ident,kind,sc,off=(0,0),colour=False):
        d=f'{MATS}/{tex(ident,RES)}'; f=[x for x in os.listdir(d) if x.endswith(f'_{kind}.jpg')]; i=s.t.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(f'{d}/{f[0]}',check_existing=True); i.image.colorspace_settings.name='sRGB' if colour else 'Non-Color'; s.t.links.new(s.flat(sc=sc,off=off),i.inputs[0]); return i.outputs[0]
    def hsv(s,c,h=.5,sa=1,v=1): n=s.t.nodes.new('ShaderNodeHueSaturation'); n.inputs['Hue'].default_value=h; n.inputs['Saturation'].default_value=sa; n.inputs['Value'].default_value=v; s.t.links.new(c,n.inputs['Color']); return n.outputs[0]
    def mul(s,f,a,b): n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type='MULTIPLY'; [s.t.links.new(v,n.inputs[i]) if hasattr(v,'is_output') else setattr(n.inputs[i],'default_value',v if i==0 else (*v,1)) for v,i in((f,0),(a,6),(b,7))]; return n.outputs[2]
bw=lambda m,a,b,f:m.ramp(f,[(a,(0,0,0)),(b,(1,1,1))])
def steel(d):
    m=M2('steel'); A=m.math; h=m.pic('rusty_metal_04','Displacement',.62); n1,n2,n3=m.noise(2.2,6,.68),m.noise(9,6,.7),m.noise(150,4,.75)
    if d: c=m.mix(bw(m,.38,.62,n1),m.pic('rusty_metal_05','Color',.62,colour=True),m.pic('rusty_metal_04','Color',.62,colour=True)); c=m.mix(A('MULTIPLY',bw(m,.55,.70,n2),.6),c,srgb('#3a1d10')); m.set(Base_Color=c,Roughness=.86); m.bump(A('ADD',h,A('MULTIPLY',n2,.8)),1.0,.012)
    else: c=m.mix(A('ADD',A('MULTIPLY',n3,.35),A('MULTIPLY',bw(m,.32,.70,n1),.65)),srgb('#7b8183'),srgb('#c0c5c6')); c=m.mix(A('MULTIPLY',m.ramp(h,[(.30,(1,1,1)),(.46,(0,0,0))]),.6),c,srgb('#4a4f51')); m.set(Base_Color=c,Roughness=.62,Metallic=.55); m.bump(A('ADD',h,A('MULTIPLY',n3,.12)),.8,.006)
    return m.m
def hull(d):
    m=M2('hull'); A=m.math; sz=m.t.nodes.new('ShaderNodeSeparateXYZ'); m.t.links.new(m.c.outputs['Object'],sz.inputs[0]); n1,n2,n3=m.noise(1.6,6,.66),m.noise(7,6,.72),m.noise(70,4,.7); st=m.t.nodes.new('ShaderNodeMapping'); st.inputs['Scale'].default_value=(9,1,.8); m.t.links.new(m.c.outputs['Object'],st.inputs[0]); run=m.noise(1,6,.7,vec=st.outputs[0])
    if d: c=m.mix(n2,srgb('#5d1f1c'),srgb('#84332b')); c=m.mix(bw(m,.50,.60,n1),c,srgb('#2c3f63')); c=m.mix(A('MULTIPLY',bw(m,.44,.66,run),.8),c,srgb('#39431f')); c=m.mix(A('MULTIPLY',bw(m,.56,.70,n2),.7),c,srgb('#5d6a35')); m.set(Base_Color=c,Roughness=.7); m.bump(A('ADD',A('MULTIPLY',n2,.9),A('MULTIPLY',n3,.35)),1.0,.012)
    else: c=m.mix(n1,srgb('#dfe0da'),srgb('#f0f0eb')); c=m.mix(A('MULTIPLY',bw(m,.62,.74,n2),.35),c,srgb('#b9b6a6')); m.set(Base_Color=c,Roughness=.42); m.bump(n3,.18,.002)
    return m.m
def brick(d):
    m=M2('brick'); A=m.math; sc=.86; c=m.hsv(m.pic('brick_wall_006','Color',sc,colour=True),.5,1.02,1.28); h=m.pic('brick_wall_006','Displacement',sc); ro=m.pic('brick_wall_006','Roughness',sc); r=ro
    if d:
        c=m.mul(.55,c,m.mix(m.noise(1.4,5,.6),(.42,.40,.38),(.95,.93,.90))); g=m.t.nodes.new('ShaderNodeTexImage'); g.image=D.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'spray-p.png' if por else 'spray.png')); mp=m.flat(sc=1.0); v=m.t.nodes.new('ShaderNodeMapping'); m.t.links.new(mp,v.inputs[0]); v.inputs['Location'].default_value=(.5,.5,0); v.inputs['Scale'].default_value=(1/PW,1/PH,1); m.t.links.new(v.outputs[0],g.inputs[0]); g.extension='CLIP'; k=A('MULTIPLY',g.outputs['Alpha'],A('SUBTRACT',1.0,A('MULTIPLY',m.ramp(h,[(.16,(1,1,1)),(.34,(0,0,0))]),.45))); c=m.mix(k,c,g.outputs['Color']); r=photo.mixf(m,k,ro,.38)
    m.set(Base_Color=c,Roughness=r); m.bump(h,1.0,.020); return m.m
def stone(d):
    m=M2('stone'); A=m.math; sc=.50; off=(.13,.21); c=m.hsv(m.pic('large_sandstone_blocks_01','Color',sc,off,True),.472,.92,1.55); h=m.pic('large_sandstone_blocks_01','Displacement',sc,off); n1,n2=m.noise(1.3,6,.66),m.noise(10,6,.72); st=m.t.nodes.new('ShaderNodeMapping'); st.inputs['Scale'].default_value=(7,1,.6); m.t.links.new(m.c.outputs['Object'],st.inputs[0]); run=m.noise(1,6,.72,vec=st.outputs[0])
    if d: soot=m.mix(n2,srgb('#1b1b1d'),srgb('#35343a')); k=A('ADD',.60,A('MULTIPLY',A('ADD',A('MULTIPLY',n1,.5),A('MULTIPLY',run,.6)),.52)); k=A('MINIMUM',.97,A('MAXIMUM',.72,k)); c=m.mix(k,c,soot); c=m.mix(A('MULTIPLY',bw(m,.62,.72,n2),.40),c,srgb('#6b7058'))
    m.set(Base_Color=c,Roughness=.9); m.bump(A('ADD',h,A('MULTIPLY',n2,.10)),1.0,.024); return m.m
def concrete(d):
    m=M2('conc'); A=m.math; sc=.55; c=m.hsv(m.pic('concrete_slab_wall','Color',sc,colour=True),.5,.5,1.35); h=m.pic('concrete_slab_wall','Displacement',sc); n1,n2,n3=m.noise(1.9,7,.70),m.noise(8,7,.74),m.noise(46,5,.72); hh=h
    if d:
        f=A('ADD',A('MULTIPLY',n1,.50),A('ADD',A('MULTIPLY',n2,.34),A('MULTIPLY',n3,.16))); k=bw(m,.470,.478,f); vo=m.t.nodes.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=11; m.t.links.new(m.c.outputs['Object'],vo.inputs['Vector']); di=m.t.nodes.new('ShaderNodeVectorMath'); di.operation='ADD'; ds_=m.t.nodes.new('ShaderNodeVectorMath'); ds_.operation='SCALE'; ds_.inputs['Scale'].default_value=.16; ncol=m.t.nodes.new('ShaderNodeTexNoise'); ncol.inputs['Scale'].default_value=9; ncol.inputs['Detail'].default_value=7; m.t.links.new(m.c.outputs['Object'],ncol.inputs['Vector']); m.t.links.new(ncol.outputs['Color'],ds_.inputs[0]); m.t.links.new(m.c.outputs['Object'],di.inputs[0]); m.t.links.new(ds_.outputs[0],di.inputs[1]); m.t.links.new(di.outputs[0],vo.inputs['Vector']); near=A('SUBTRACT',1.0,bw(m,.485,.560,f)); cr=A('MULTIPLY',m.ramp(vo.outputs[0],[(.002,(1,1,1)),(.012,(0,0,0))]),near); lip=A('MULTIPLY',A('SUBTRACT',1.0,bw(m,.478,.492,f)),k); under=A('MULTIPLY',bw(m,.440,.446,A('ADD',A('MULTIPLY',n1,.50),A('ADD',A('MULTIPLY',n2,.26),A('MULTIPLY',n3,.24)))),A('SUBTRACT',1.0,k)); pt=m.mix(n1,srgb('#2f7a72'),srgb('#4fa196')); pt=m.mix(A('MULTIPLY',cr,.7),pt,srgb('#1d3f3c')); pt=m.mix(A('MULTIPLY',bw(m,.55,.7,n2),.30),pt,srgb('#cfc9b4')); c=m.mul(.5,c,(.72,.69,.64)); c=m.mix(A('MULTIPLY',under,.85),c,srgb('#d8cfb4')); pt=m.mix(A('MULTIPLY',lip,.55),pt,srgb('#9fd0c6')); c=m.mix(k,c,pt); hh=A('ADD',A('ADD',A('MULTIPLY',h,.5),A('MULTIPLY',under,.35)),A('ADD',A('SUBTRACT',A('MULTIPLY',k,.9),A('MULTIPLY',A('MULTIPLY',cr,k),.6)),A('MULTIPLY',lip,.9)))
    m.set(Base_Color=c,Roughness=.86); m.bump(hh,1.0,.012); return m.m
import random as _r
R=_r.Random(5); PL=[]; extra=[]
for i in range(N):
    x,z=org(i); o=box(-PW/2,0,-PH/2,PW,.12,PH,None,.004,'plate'); o.location=(x,0,z); PL.append(o)
def shells(i,n):      # barnacles and a few mussels, thicker towards the bottom
    x,z=org(i); V=[];F=[];CI=[]
    for _ in range(n):
        cx=R.uniform(-PW/2+.02,PW/2-.02); cz=-PH/2+PH*(R.random()**1.55 if not por else R.random()); 
        if math.sin(cx*5+1)+math.sin(cz*4.3)+R.uniform(-1.4,1.4)<0: continue
        r=min(.027,.0040*math.exp(abs(R.gauss(0,.80)))+.0012); hgt=r*R.uniform(.40,.80); k=len(V); m=24; a0=R.uniform(0,6); ov=R.uniform(.74,1.0); sk_=R.uniform(-.16,.16); el=R.uniform(0,3.1)
        for rr,dy,rg in((1.10,0,.13),(.90,.30,.115),(.70,.66,.09),(.49,.96,.06),(.43,1.0,.05),(.385,.80,.03),(.33,.78,.02),(.10,.86,.0)):      # a little volcano of six ribbed plates, its lid shut because the tide is out
            for q in range(m): a_=a0+q/m*6.283; w_=1+rg*math.cos(6*(a_-a0))+rg*.5*math.sin(a_*2+a0)+rg*.34*math.cos(12*a_+el); u_,v_=r*rr*w_*math.cos(a_),r*rr*w_*math.sin(a_)*ov*(1 if rr>.42 else .74); V.append((cx+u_*math.cos(el)-v_*math.sin(el)+sk_*hgt*dy,-hgt*dy,cz+u_*math.sin(el)+v_*math.cos(el)))
        for l in range(7): F+=[(k+l*m+q,k+l*m+(q+1)%m,k+(l+1)*m+(q+1)%m,k+(l+1)*m+q) for q in range(m)]; CI.extend([1 if l==4 else 2 if l>4 else 0]*m)
        F.append(tuple(k+7*m+q for q in range(m))); CI.append(2)
    m=Mat('shell'); n1=m.noise(75,5,.75); n0=m.noise(22,3,.7); m.set(Base_Color=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.5),m.math('MULTIPLY',n0,.5)),[(.36,srgb('#4a4a3c')),(.47,srgb('#8d8876')),(.56,srgb('#bdb7a6')),(.66,srgb('#d9d4c6'))]),Roughness=.9); m.bump(m.noise(320,3,.6),.35,.003); o=mesh('shells',V,F,m.m); mo_=Mat('mouth'); mo_.set(Base_Color=srgb('#2a2a22'),Roughness=.9); o.data.materials.append(mo_.m); li_=Mat('lid'); li_.set(Base_Color=li_.mix(li_.noise(130,3,.7),srgb('#4f4c3f'),srgb('#a49d8a')),Roughness=.8); o.data.materials.append(li_.m); o.data.polygons.foreach_set('material_index',CI); [setattr(p_,'use_smooth',True) for p_ in o.data.polygons]; o.location=(x,-.001,z); extra.append(o)
shells(1,int(E('SHELLS','6800')))
def weld(i):      # two plates of the hull meet here
    from objects import tube
    x,z=org(i); q1=tube([(-PW/2+j*PW/160,-.001-.0035*abs(math.sin(j*1.35)),PH*.16+.002*math.sin(j*.7)) for j in range(161)],.0085); q2=tube([(PW*.16+.002*math.sin(j*.7),-.001-.0035*abs(math.sin(j*1.35)),PH*.16+j*(PH*.34)/120) for j in range(121)],.0085)
    for q in(q1,q2): q.location=(x,0,z)
    return [q1,q2]
WD=weld(1)
def rivets(i):
    x,z=org(i); V=[];F=[]; rows=[-PH*.17,-PH*.17-.16] if not por else [-.10,-.26]
    for rz in rows:
        for q in range(int(PW/.115)+1):
            cx=-PW/2+.06+q*.115
            if cx>PW/2-.03: continue
            k=len(V); m=20; r=.021
            for a in(0,.35,.7,1.05,1.4): V+=[(cx+r*math.cos(a)*math.cos(p/m*6.283),-r*.72*math.sin(a),rz+r*math.cos(a)*math.sin(p/m*6.283)) for p in range(m)]
            for l in range(4): F+=[(k+l*m+p,k+l*m+(p+1)%m,k+(l+1)*m+(p+1)%m,k+(l+1)*m+p) for p in range(m)]
            F.append(tuple(k+4*m+p for p in range(m)))
    o=mesh('rivets',V,F); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.location=(x,-.012,z); lap=box(-PW/2,-.012,-PH/2,PW,.014,(rows[0]+.075)-(-PH/2),None,.003,'lap'); lap.location=(x,0,z); return [o,lap]
RV=rivets(0)
bg=Mat('bg'); bg.set(Base_Color=srgb(E('BG','#0d1a20')),Roughness=1); box(-9,.13,-9,18,.05,18,bg.m,0,'bg')
photo.hdri('ivy_beach_high_tide',float(E('SKY','.62')),float(E('ROT','0')),'4k')
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=D.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
sun([float(v) for v in E('SUND','.72,.42,-.56').split(',')],float(E('SUN','4.4')),(1,.94,.86),1.2)
TW,TH=(5*PW+4*GAP,PH) if not por else (PW,5*PH+4*GAP); cam=camera((0,-20,0),(0,0,0),85,ortho=max(TW,TH) if W>H else max(TW,TH)); cam.data.ortho_scale=TW if not por else TH; cam.data.sensor_fit='HORIZONTAL' if not por else 'VERTICAL'; print('aspect',TW/TH,W/H)
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh(); MK=[steel,hull,brick,stone,concrete]
if E('BORDER'): b_=[float(v) for v in E('BORDER').split(',')]; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b_
for k in E('WHAT','dirty').split(','):
    t0=time.time(); d=k=='dirty'; ms=[f(d) for f in MK]
    for o,m in list(zip(PL,ms))+[(q,ms[0]) for q in RV]+[(q,ms[1]) for q in WD]: o.data.materials.clear(); o.data.materials.append(m)
    for o in extra: o.hide_render=not d
    render(f'{out}-{k}.png'); print(k,'seconds',round(time.time()-t0),flush=True)
