"""Excel, further down the page. PIC=one | many   one chair, then the whole batch.   PIC=bar   one twisted gate bar in its four states, very close."""
from ukit import *
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); PIC=E('PIC','one'); out=E('OUT','out/ex2'); RES=E('RES','2k'); W,H=((1240,2100) if por else (2400,1500))
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=4; s.cycles.sample_clamp_indirect=5; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','.18')))
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=D.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
def tinted(name,ident,scale,tint,rough=(.6,.38),depth=.012,bump=.5):
    m=Mat(name); q=Scan(m,tex(ident,RES),scale); bw=m.t.nodes.new('ShaderNodeRGBToBW'); m.t.links.new(q.map('Color',True),bw.inputs[0]); k=m.math('DIVIDE',bw.outputs[0],tint[1]); v=m.t.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=srgb(tint[0]); m.t.links.new(k,v.inputs['Scale']); m.set(Base_Color=v.outputs[0],Roughness=m.math('ADD',m.math('MULTIPLY',q.map('Roughness'),rough[0]),rough[1])); m.bump(q.map('Displacement'),bump,depth); return m.m
photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','.55')),120)
if PIC in('one','many'):
    box(-60,-60,-.2,120,120,.2,tinted('floor','painted_plaster_wall',.30,('#e2a596',.35)),0,'floor'); o=[q for q in bring('outdoor_table_chair_set_01',RES) if 'chair_02' in q.name][0]; [D.objects.remove(q,do_unlink=True) for q in list(D.objects) if q.type=='MESH' and 'outdoor' in q.name and q is not o]
    a,b=bounds([o]); M=o.matrix_world.copy(); M.translation-=Vector(((a.x+b.x)/2,(a.y+b.y)/2,a.z)); o.matrix_world=M; refresh(); base_=o.matrix_world.copy()
    C=['#c1121c','#f3a505','#1f64a8','#2f8351','#f1ece1','#e75b12','#0e0e10','#7fb2d8','#1f5f55','#e9c5b8','#76689a','#d8b23a']; ms=[]
    for c in C: m=Mat('c'); m.set(Base_Color=srgb(c),Roughness=.30); m.bump(m.noise(140,2,.4),.05,.002); ms.append(m.m)
    hero_=None
    if E('HM') in('white','black'): m=Mat('h'); v=.88 if E('HM')=='white' else 0.0; m.set(Base_Color=(v,v,v),Roughness=.30); m.bump(m.noise(140,2,.4),.05,.002); hero_=m.m
    if E('HM')=='old':
        m=Mat('h'); q=Scan(m,tex('rusty_metal_04',RES),1.4); M_=m.math; g_=m.t.nodes.new('ShaderNodeNewGeometry'); nn=M_('ADD',M_('MULTIPLY',m.noise(12,8,.70),.70),M_('MULTIPLY',m.noise(2.2,4,.6),.30)); qq=M_('SUBTRACT',nn,M_('MULTIPLY',M_('SUBTRACT',g_.outputs['Pointiness'],.5),.75)); kp=.500; k_=m.ramp(qq,[(kp-.006,(0,0,0)),(kp+.006,(1,1,1))]); hl=m.ramp(qq,[(kp,(1,1,1)),(kp+.05,(0,0,0))])      # flakes of old green paint, rust where it let go
        pc=m.mix(m.noise(3.2,5,.6),srgb('#7f9d80'),tuple(v*.72 for v in srgb('#7f9d80'))); pc=m.mix(M_('MULTIPLY',hl,.42),pc,srgb('#8a5a3a')); m.set(Base_Color=m.mix(k_,q.map('Color',True),pc),Roughness=m.mix(k_,q.map('Roughness'),(.46,.46,.46))); m.bump(k_,.8,.0016); hero_=m.m
    r=random.Random(int(E('SEED','8'))); nx,ny=(15,13) if not por else (9,19); dx,dy=.80,.86; hero=(nx//2,ny//2); last={}
    for j in range(ny):
        for i in range(nx):
            if PIC=='one' and (i,j)!=hero: continue
            c=o.copy(); c.data=o.data.copy(); bpy.context.collection.objects.link(c); w=0 if (i,j)==hero else r.choice([k for k in range(len(C)) if k not in(last.get((i-1,j)),last.get((i,j-1)))]); last[(i,j)]=w; c.data.materials.clear(); c.data.materials.append(hero_ if (i,j)==hero and hero_ else ms[w]); jit=0 if (i,j)==hero else 1
            c.matrix_world=Matrix.Translation(((i-nx//2)*dx+r.gauss(0,.012)*jit,(j-ny//2)*dy+r.gauss(0,.012)*jit,0))@Matrix.Rotation(math.radians(float(E('CR','-38'))+r.gauss(0,1.2)*jit),4,'Z')@base_
    o.hide_render=True; sun((.80,.42,-.42),5.6,(1,.86,.70),.7)
    el=math.radians(float(E('EL','34'))); d=30; cam=camera((0,-d*math.cos(el),d*math.sin(el)+.4),(0,0,.4),float(E('LENS','128' if not por else '118'))); cam.data.sensor_width=36; cam.data.sensor_fit='VERTICAL' if por else 'HORIZONTAL'
else:
    n,m_=3600 if S>.8 else 1700,56; Lb,a=.62,.0085; X=np.linspace(-Lb/2,Lb/2,n); sq=[]      # a square bar with soft corners, turned once every 62 mm
    for k in range(m_): t=k/m_*2*math.pi; c_,s_=math.cos(t),math.sin(t); r_=a/max(abs(c_)**6+abs(s_)**6,1e-9)**(1/6); sq.append((r_*c_,r_*s_))
    sq=np.array(sq); th=X/float(E('PITCH','.105'))*2*math.pi/2; V=np.zeros((n,m_,3)); V[...,0]=X[:,None]; V[...,1]=sq[None,:,0]*np.cos(th)[:,None]-sq[None,:,1]*np.sin(th)[:,None]; V[...,2]=sq[None,:,0]*np.sin(th)[:,None]+sq[None,:,1]*np.cos(th)[:,None]
    i=np.arange(n-1)[:,None]; j=np.arange(m_)[None,:]; F=np.stack(np.broadcast_arrays(i*m_+j,(i+1)*m_+j,(i+1)*m_+(j+1)%m_,i*m_+(j+1)%m_),-1).reshape(-1,4); o=mesh('bar',[tuple(v) for v in V.reshape(-1,3)],[tuple(int(q) for q in f) for f in F]); [setattr(p,'use_smooth',True) for p in o.data.polygons]
    m=Mat('bar'); q=Scan(m,tex('rusty_metal_04',RES),7.0); q2=Scan(m,tex('rusty_metal_05',RES),9.0); sx=m.t.nodes.new('ShaderNodeSeparateXYZ'); m.t.links.new(m.c.outputs['Object'],sx.inputs[0]); n1=m.noise(55,4,.6); n2=m.noise(260,4,.7); pos=m.math('ADD',sx.outputs[0],m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),.030),m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),.012)))
    cuts=[float(v) for v in E('CUTS','-.052,.0,.052' if not por else '-.066,.004,.070').split(',')]
    def st(a_,w): r=m.t.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; m.t.links.new(pos,r.inputs['Value']); r.inputs['From Min'].default_value=a_-w; r.inputs['From Max'].default_value=a_+w; return r.outputs[0]
    f1,f2,f3=st(cuts[0],.0009),st(cuts[1],.0035),st(cuts[2],.0030); BL=E('COL','#14603f'); rust=m.mix(.35,q.map('Color',True),q2.map('Color',True)); g=m.noise(2600,3,.8); g2=m.noise(900,4,.7); sc=m.ramp(m.math('ADD',m.math('MULTIPLY',g,.6),m.math('MULTIPLY',g2,.4)),[(.36,srgb('#8d9294')),(.52,srgb('#b2b6b7')),(.66,srgb('#d2d5d5'))]); pc=m.mix(m.ramp(g,[(.40,(0,0,0)),(.64,(1,1,1))]),srgb('#7fae98'),srgb('#94bfab'))
    c=m.mix(f1,rust,sc); c=m.mix(f2,c,pc); c=m.mix(f3,c,srgb(BL)); mf=photo.mixf; m.set(Base_Color=c,Roughness=mf(m,f3,mf(m,f2,mf(m,f1,q.map('Roughness'),.52),1.0),.27),Metallic=m.math('MULTIPLY',f1,m.math('SUBTRACT',.9,m.math('MULTIPLY',f2,.9)))); m.b.inputs['Specular IOR Level'].default_value=.34; m.b.inputs['Sheen Weight'].default_value=0
    dis=m.math('ADD',m.math('MULTIPLY',q.map('Displacement'),1.0),m.math('MULTIPLY',n2,.5)); hh=mf(m,f3,mf(m,f2,mf(m,f1,m.math('MULTIPLY',dis,1.6),m.math('MULTIPLY',g,float(E('GB','.045')))),m.math('ADD',m.math('MULTIPLY',g,float(E('GP','.030'))),.10)),m.math('ADD',m.math('MULTIPLY',m.noise(170,2,.4),.10),.13)); m.bump(hh,1.0,.0011); o.data.materials.append(m.m)
    wl=tinted('wall','painted_plaster_wall',float(E('WS','2.0')),('#e2a596',.35),depth=.004,bump=.8); w=box(-3,float(E('WY','.034')),-2,6,.1,4,wl,0,'wall'); sun((.62,.60,-.52),5.2,(1,.88,.74),.6); light((-.5,-.6,.7),(0,0,0),.5,5,(1,.97,.93))
    if por: o.rotation_euler=(0,math.radians(90),0)
    cam=camera((0,-.62,.0),(0,0,.0),float(E('LENS','92' if not por else '118')),float(E('FST','32')),.61); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.shift_y=float(E('SHY','0')); cam.data.shift_x=float(E('SHX','0' if not por else '-.20')); cam.data.clip_start=.01
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh(); t0=time.time()
if E('BORDER'): b_=[float(v) for v in E('BORDER').split(',')]; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b_
render(f"{out}-{PIC}{'-'+E('HM') if E('HM') else ''}.png"); print(PIC,'seconds',round(time.time()-t0),flush=True)
