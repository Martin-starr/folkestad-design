"""Sure Powder Coatings: a building that is nothing but its coat. WHAT=white,black,id (any RAL is made of the two).   PORTRAIT=1 for the phone"""
from ukit import *
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); out=E('OUT','out/hull'); RES=E('RES','2k'); W,H=((1240,2100) if por else (2400,1500)); R=random.Random(4)
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=7; s.cycles.diffuse_bounces=3; s.cycles.glossy_bounces=4; s.cycles.transparent_max_bounces=12; s.cycles.sample_clamp_indirect=4; photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','0')))
def plain(name,c,rough=.6,metal=0,emit=0):
    m=Mat(name); m.set(Base_Color=srgb(c),Roughness=rough,Metallic=metal)
    if emit: m.b.inputs['Emission Color'].default_value=(*srgb(c),1); m.b.inputs['Emission Strength'].default_value=emit
    return m.m
def B(x,y,z,a,d,h,m,bv=0,name='b'):      # a fast box, no modifiers
    v=[(x,y,z),(x+a,y,z),(x+a,y+d,z),(x,y+d,z),(x,y,z+h),(x+a,y,z+h),(x+a,y+d,z+h),(x,y+d,z+h)]; o=mesh(name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    if bv: q=o.modifiers.new('b','BEVEL'); q.width=bv; q.segments=2
    return o
class Many:
    """Thousands of boxes in one mesh."""
    def __init__(s): s.v=[]; s.f=[]
    def box(s,x,y,z,a,d,h):
        n=len(s.v); s.v+=[(x,y,z),(x+a,y,z),(x+a,y+d,z),(x,y+d,z),(x,y,z+h),(x+a,y,z+h),(x+a,y+d,z+h),(x,y+d,z+h)]; s.f+=[tuple(n+i for i in q) for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    def done(s,name,m,bv=0):
        o=mesh(name,s.v,s.f,m)
        if bv: q=o.modifiers.new('b','BEVEL'); q.width=bv; q.segments=2
        return o
FL=3.55; N=int(E('N','8')); G0=4.9; TOP=G0+N*FL; MX=1.5; LA,LB=int(E('LA','24')),int(E('LB','14')); FD=float(E('FD','.52')); FT=.07      # floors, bays along both sides, depth and thickness of the fins
coat=Many(); dark=Many(); slabm=Many(); ceil=Many(); lampm=Many(); blind=Many(); glassA=Many()
def side(along,L):
    """along='x' (the long front, facing -y) or 'y' (the short side, facing -x)."""
    def P(m,u,v,z,a,d,h):      # u along the wall, v outwards from the glass (positive = towards us)
        if along=='x': m.box(u,-v-d,z,a,d,h)
        else: m.box(-v-d,u,z,d,a,h)
    for f in range(N):
        z=G0+f*FL
        P(coat,0,-.02,z-.36,L*MX,.20,.86)                                    # the band at every floor
        P(coat,0,.16,z-.40,L*MX,.10,.05); P(coat,0,.16,z+.48,L*MX,.10,.05)
        P(glassA,0,-.10,z+.5,L*MX,.02,FL-.86)
        P(dark,0,-.14,z+.5,L*MX,.12,.06); P(dark,0,-.14,z+FL-.42,L*MX,.12,.06)
        P(slabm,0,-9,z-.34,L*MX,8.8,.50); P(ceil,0,-9,z+FL-.46,L*MX,8.8,.05)
        for b in range(L):
            u=b*MX
            P(dark,u-.03,-.14,z+.5,.06,.14,FL-.9)
            if R.random()<.45: h=R.choice((.5,.9,1.4,2.2,2.6)); P(blind,u+.05,-.32,z+FL-.46-h,MX-.1,.02,h)
            if R.random()<.55: P(lampm,u+.25,-3.2,z+FL-.52,1.0,.18,.04)
            if R.random()<.35: P(lampm,u+.25,-6.0,z+FL-.52,1.0,.18,.04)
    for tier in range((N+1)//2):                                             # fins over two floors, 7.1 m long, every 750 mm, each turned a little more than the one before
        z0=G0+tier*2*FL-.30+.06; hgt=min(2*FL-.12,TOP-z0+.7)
        for b in range(L*2):
            u=(b+.5)*MX/2; ph=u*float(E('WK','.42'))+tier*float(E('WT','1.15'))+(0 if along=='x' else 2.1); th=math.radians(float(E('WA','58'))*math.sin(ph)+float(E('WB','6'))); c_,s_=math.cos(th),math.sin(th); n=len(coat.v); hw,hd=.030,.27; Q=[(-hw,-hd),(-hw*.4,-hd-.02),(hw*.4,-hd-.02),(hw,-hd),(hw,hd),(hw*.4,hd+.02),(-hw*.4,hd+.02),(-hw,hd)]
            pts=[(u+x*c_-y*s_,.36+x*s_+y*c_) for x,y in Q]
            for z in(z0,z0+hgt): coat.v+=[(a,-v_,z) if along=='x' else (-v_,a,z) for a,v_ in pts]
            m_=len(Q); coat.f+=[tuple(n+i for i in range(m_)),tuple(n+2*m_-1-i for i in range(m_))]+[(n+i,n+i+m_,n+(i+1)%m_+m_,n+(i+1)%m_) for i in range(m_)]
            for z in(z0+.10,z0+hgt-.14): P(coat,u-.02,.0,z,.04,.14,.05)
    P(coat,0,-.02,TOP-.36,L*MX,.30,1.25); P(coat,0,.0,G0-.46,L*MX,.68,.10)
    P(dark,0,-2.6,G0-.40,L*MX,2.6,.05)                                      # soffit over the pavement
    for b in range(0,L+1,3): P(slabm,b*MX-.25,-1.2,0,.5,.5,G0-.4)
    P(glassA,0,-2.5,0,L*MX,.03,G0-.4)
    for b in range(L*1+1): P(dark,b*MX-.035,-2.54,0,.07,.12,G0-.4)
    P(dark,0,-2.55,2.6,L*MX,.13,.08); P(slabm,0,-12,-.02,L*MX,9.6,.06)
side('x',LA); side('y',LB)

def coatm(v): m=Mat('coat'); m.set(Base_Color=(v,v,v),Roughness=float(E('CR','.36'))); m.b.inputs['Specular IOR Level'].default_value=float(E('CS','.5')); return m.m
WH,BK=coatm(.86),coatm(0.0); co=coat.done('coat',WH); dk=plain('dark','#24292c',.42,.4); dark.done('dark',dk); con=Mat('conc'); cs=Scan(con,tex('concrete_slab_wall',RES),.3); con.set(Base_Color=cs.map('Color',True),Roughness=.8); slabm.done('slab',con.m); ceil.done('ceil',plain('ceil','#d9d8d2',.9,0,float(E('CEILE','0')))); lampm.done('lamp',plain('lamp','#fff1d6',.5,0,float(E('LAMP','5')))); blind.done('blind',plain('blind','#e7e4dc',.85))
g=Mat('glass'); t=g.t; tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.46,.53,.53,1); gl=t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.015; gl.inputs[0].default_value=(.95,.98,1,1); fr=t.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value=float(E('GIOR','1.9')); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(fr.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
glassA.done('glass',g.m)
B(.3,.3,-.1,LA*MX-.6,LB*MX+14,TOP,plain('core','#8d8f8c',.9)) if E('CORE') else None
# the street
pv=Mat('pave'); ps=Scan(pv,tex(E('PAVE','large_sandstone_blocks_01'),RES),.16); pv.set(Base_Color=pv.mix(.35,ps.map('Color',True),srgb('#c4c1b8')),Roughness=pv.math('ADD',pv.math('MULTIPLY',ps.map('Roughness'),.7),.12)); pv.bump(ps.map('Displacement'),.5,.01); B(-90,-90,-.2,200,200,.2,pv.m)
if not E('BARE'):
    for i,(n,x,y,r,sc) in enumerate([q.split(':') for q in E('TREES','tree_small_02:-3.4:-7.5:40:1.05').split(';') if q]):
        o=bring(n,E('TRES','1k')); lod=[q for q in o if 'LOD0' in q.name] or o; [D.objects.remove(q,do_unlink=True) for q in o if q not in lod]; a,b=bounds(lod); e=D.objects.new('tree',None); bpy.context.collection.objects.link(e); e.location=((a.x+b.x)/2,(a.y+b.y)/2,a.z); refresh()
        for q in lod: M=q.matrix_world.copy(); q.parent=e; q.matrix_parent_inverse=e.matrix_world.inverted(); q.matrix_world=M
        e.location=(float(x),float(y),0); e.rotation_euler=(0,0,math.radians(float(r))); e.scale=(float(sc),)*3; refresh()
if E('POLE'):      # a street lamp, for scale
    px,py,ph=[float(v) for v in E('POLE').split(',')]; pm=plain('pole','#3a4044',.45,.6); cyl((px,py,ph/2),.055,ph,pm,(0,0,0),32,0,'pole'); cyl((px,py,.6),.085,1.2,pm,(0,0,0),32,0,'pole'); tube([(px,py,ph-.05),(px+.02,py-.02,ph+.05),(px+.35,py-.30,ph+.10),(px+.75,py-.62,ph+.10)],.035,pm); hb=B(px+.62,py-.86,ph+.045,.62,.26,.07,pm,.02); hb.rotation_euler=(0,0,0); B(px+.68,py-.82,ph+.038,.46,.18,.01,plain('led','#fff4e0',.5,0,3))
# the sky the eye sees, and the town the glass sees
A,Bx=E('SKYN','kloofendal_48d_partly_cloudy_puresky'),E('CITY','canary_wharf'); sky(A,E('SKYR','2k')); sky(Bx,'2k'); photo.hdri(Bx,1.0,float(E('ROTB','60')),'2k'); nt=s.world.node_tree; o_=[n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0]; b1=[n for n in nt.nodes if n.type=='BACKGROUND'][0]; b1.inputs[1].default_value=float(E('SKY','.9')); e1=[n for n in nt.nodes if n.type=='TEX_ENVIRONMENT'][0]; cl=nt.nodes.new('ShaderNodeVectorMath'); cl.operation='MINIMUM'; cl.inputs[1].default_value=(4,4,4); nt.links.new(e1.outputs[0],cl.inputs[0]); nt.links.new(cl.outputs[0],b1.inputs[0])
e2=nt.nodes.new('ShaderNodeTexEnvironment'); e2.image=D.images.load(f"{MATS}/{A}_{E('SKYR','2k')}.hdr"); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=math.radians(float(E('ROT','0'))); tc=[n for n in nt.nodes if n.type=='TEX_COORD'][0]; nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],e2.inputs[0]); b2=nt.nodes.new('ShaderNodeBackground'); nt.links.new(e2.outputs[0],b2.inputs[0]); b2.inputs[1].default_value=float(E('SKYB','1.0')); lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(b1.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o_.inputs[0])
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; q=D.objects.new('sun',l); q.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(q)
sun([float(v) for v in E('SUND','.62,.55,-.50').split(',')],float(E('SUN','4.5')),(1,.94,.85),float(E('SOFT','.5')))
V=lambda k,d:[float(x) for x in E(k,d).split(',')]
a,b=(V('FROM','-13,-19,1.7'),V('TO','6,0,1.7')) if not por else (V('FROM','-12,-20,1.7'),V('TO','4,0,1.7')); cam=camera(a,b,float(E('LENS','26' if not por else '34'))); cam.data.sensor_width=36; cam.data.sensor_fit='VERTICAL' if por else 'HORIZONTAL'; cam.data.shift_x,cam.data.shift_y=V('SH','-.10,.24' if not por else '0,.32'); cam.data.clip_end=900
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
for k in E('WHAT','white').split(','):
    t0=time.time()
    if k=='id':
        s.cycles.use_denoising=False; s.cycles.samples=1; s.cycles.use_adaptive_sampling=False; s.cycles.filter_width=.01; s.render.dither_intensity=0; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; nt.links.remove(o_.inputs[0].links[0])
        def flat(v): m=D.materials.new('f'); m.use_nodes=True; q=m.node_tree; e=q.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(v,v,v,1); q.links.new(e.outputs[0],[n for n in q.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m
        z,on=flat(0),flat(1)
        for q in D.objects:
            if q.type=='MESH' and q is not co and q.name!='glass':
                for i in range(len(q.material_slots)): q.material_slots[i].material=z
            if q.type=='LIGHT': q.hide_render=True
        paint_all([co],on)
    elif k in('white','black'): paint_all([co],dict(white=WH,black=BK)[k])
    else: m=Mat('c'); m.set(Base_Color=srgb(k),Roughness=float(E('CR','.36'))); paint_all([co],m.m)
    render(f"{out}-{k.lstrip('#')}.png"); print(k,'seconds',round(time.time()-t0),flush=True)
