"""Photo-real layer for the studio: scanned metals (ambientCG, CC0) and measured studio light (Poly Haven, CC0).
   Same shapes and cameras as before. Only the surface and the light change."""
import bpy, math, os
from studio import *
CLOUD=float(os.environ.get('CLOUD','.30')); MATS=os.environ.get('MATS',os.path.expanduser('~/mats'))   # python3 fetch.py fills it
def hdri(name,strength=.8,rot=0.0,res='2k'):
    """Light the scene with a real photo studio instead of a gradient."""
    n=bpy.context.scene.world.node_tree; n.nodes.clear(); N=n.nodes.new; o=N('ShaderNodeOutputWorld'); b=N('ShaderNodeBackground'); e=N('ShaderNodeTexEnvironment'); m=N('ShaderNodeMapping'); t=N('ShaderNodeTexCoord')
    e.image=bpy.data.images.load(f'{MATS}/{name}_{res}.hdr',check_existing=True); m.inputs['Rotation'].default_value[2]=math.radians(rot)
    n.links.new(t.outputs['Generated'],m.inputs[0]); n.links.new(m.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=strength; n.links.new(b.outputs[0],o.inputs[0])
def look(view='AgX',lk='AgX - Medium High Contrast',exp=0.0):
    v=bpy.context.scene.view_settings; v.view_transform=view
    for l in (lk,lk.replace('AgX - ',''),'None'):
        try: v.look=l; break
        except Exception: pass
    v.exposure=exp
class Scan:
    """One scanned surface, box-projected so nothing stretches."""
    def __init__(s,m,ident,scale=.6,rot=(0,0,0),blend=.25):
        t=m.t; s.m=m; s.d=f'{MATS}/{ident}'; s.p=[f for f in os.listdir(s.d)]; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value=tuple(math.radians(a) for a in rot); t.links.new(m.c.outputs['Object'],mp.inputs[0]); s.v=mp.outputs[0]; s.blend=blend
    def map(s,kind,colour=False):
        f=[x for x in s.p if x.endswith(f'_{kind}.jpg')]
        if not f: return None
        i=s.m.t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{s.d}/{f[0]}',check_existing=True); i.image.colorspace_settings.name='sRGB' if colour else 'Non-Color'; i.projection='BOX'; i.projection_blend=s.blend; s.m.t.links.new(s.v,i.inputs[0]); return i.outputs[0]
def mixf(m,f,a,b): return m.math('ADD',m.math('MULTIPLY',a,m.math('SUBTRACT',1.0,f)),m.math('MULTIPLY',b,f))
def blasted(old='PaintedMetal009',axis=(1,0,0),scale=.55,wob=.16,depth=.012,tint=None,steel=('#a3a6a7','#c9cbcb'),new=None,new_rough=.32,want_pos=False,radial=False):
    """Old coating (scanned) -> steel blasted to Sa 2.5 -> new paint. Fronts travel along an axis: f[0] blast, f[1] paint."""
    m=Mat('blasted'); t=m.t; s=Scan(m,old,scale)
    dot=t.nodes.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; dot.inputs[1].default_value=axis; t.links.new(m.c.outputs['Object'],dot.inputs[0]); d=dot.outputs['Value']
    if radial: ln=t.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; t.links.new(m.c.outputs['Object'],ln.inputs[0]); d=ln.outputs['Value']
    n1=m.noise(1.7,3,.55); n2=m.noise(9,6,.72); n3=m.noise(60,3,.7)
    dis=s.map('Displacement'); rgh=s.map('Roughness'); met=s.map('Metalness'); col=s.map('Color',True)
    if tint: # keep the scanned rust, recolour only the paint that is left on it (paint is where green beats red)
        sp=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(col,sp.inputs[0]); g=m.math('SUBTRACT',sp.outputs[1],sp.outputs[0]); k=t.nodes.new('ShaderNodeMapRange'); t.links.new(g,k.inputs['Value']); k.inputs['From Min'].default_value=-.02; k.inputs['From Max'].default_value=.05
        h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=tint[0]; h.inputs['Saturation'].default_value=tint[1]; h.inputs['Value'].default_value=tint[2]; t.links.new(col,h.inputs['Color']); col=m.mix(k.outputs[0],col,h.outputs[0])
    edge=m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),wob*3.2),m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),wob*1.5),m.math('MULTIPLY',m.math('SUBTRACT',dis,.5),wob*.9)))
    pos=m.math('ADD',d,edge); fr=[]; ms=[]
    for k,w in enumerate((.02,.008)):
        v=t.nodes.new('ShaderNodeValue'); v.outputs[0].default_value=-99; fr.append(v.outputs[0]); mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; t.links.new(m.math('SUBTRACT',v.outputs[0],pos),mr.inputs['Value']); mr.inputs['From Min'].default_value=-w; mr.inputs['From Max'].default_value=w; ms.append(mr.outputs[0])
    bare=ms[0]; paint=ms[1]
    # blasted steel: matte and even, the life is in the grain. Big soft clouds look like a picture out of focus, so they stay faint (CLOUD)
    g1,g2=[tuple(a+(b-a)*(.5-.5*CLOUD) for a,b in zip(srgb(steel[0])[:3],srgb(steel[1])[:3])),tuple(b-(b-a)*(.5-.5*CLOUD) for a,b in zip(srgb(steel[0])[:3],srgb(steel[1])[:3]))]
    cloud=m.noise(2.4,4,.55,.3); st=m.ramp(cloud,[(.32,g1),(.7,g2)]); fine=m.math('ADD',m.math('MULTIPLY',m.noise(170,3,.8),.5),m.math('ADD',m.math('MULTIPLY',m.noise(420,2,.7),.3),m.math('MULTIPLY',n3,.2))); speck=m.ramp(fine,[(.36,(.58,.59,.60)),(.50,(.90,.90,.90)),(.64,(1.12,1.12,1.11))]); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.85; t.links.new(st,mx.inputs[6]); t.links.new(speck,mx.inputs[7]); st=mx.outputs[2]
    c=m.mix(bare,col,st); r=mixf(m,bare,rgh,.56); me=mixf(m,bare,met if met else 0.0,.92)
    if new: c=m.mix(paint,c,srgb(new)); r=mixf(m,paint,r,new_rough); me=mixf(m,paint,me,0.0); m.set(Coat_Weight=m.math('MULTIPLY',paint,.55),Coat_Roughness=.08)
    m.set(Base_Color=c,Roughness=r,Metallic=me)
    grit=m.math('ADD',m.math('MULTIPLY',m.noise(210,3,.75),.55),m.math('MULTIPLY',m.noise(480,3,.75),.45))
    h=m.math('ADD',mixf(m,bare,m.math('ADD',dis,.55),m.math('MULTIPLY',grit,.16)),m.math('MULTIPLY',paint,.12)); m.bump(h,1.0,depth); return (m.m,fr,pos) if want_pos else (m.m,fr)
def washed(stone='ph_concrete_slab_wall',axis=(0,0,-1),scale=.35,light='#d9ccb4',crust='#23251f',depth=.006,wob=.10):
    """Stone or concrete under a black crust. One front, f[0]: the crust is gone where it has passed."""
    m=Mat('washed'); t=m.t; s=Scan(m,stone,scale,(90,0,0)); col=s.map('Color',True); dis=s.map('Displacement'); dot=t.nodes.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; dot.inputs[1].default_value=axis; t.links.new(m.c.outputs['Object'],dot.inputs[0])
    n1=m.noise(1.3,5,.6); n2=m.noise(7,7,.72); n3=m.noise(46,5,.75); edge=m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),wob*3),m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),wob*1.6)); pos=m.math('ADD',dot.outputs['Value'],edge)
    v=t.nodes.new('ShaderNodeValue'); v.outputs[0].default_value=-99; mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; t.links.new(m.math('SUBTRACT',v.outputs[0],pos),mr.inputs['Value']); mr.inputs['From Min'].default_value=-.03; mr.inputs['From Max'].default_value=.03; clean=mr.outputs[0]
    lum=t.nodes.new('ShaderNodeRGBToBW'); t.links.new(col,lum.inputs[0]); base=m.mix(.72,col,srgb(light)); base=m.mix(m.math('MULTIPLY',n3,.30),base,srgb('#a8977a')); base=m.mix(m.math('MULTIPLY',m.ramp(n1,[(.42,(0,0,0)),(.7,(1,1,1))]),.35),base,srgb('#efe6d3'))
    dirt=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.55),m.math('MULTIPLY',n2,.45)),[(.34,srgb('#15160f')),(.50,srgb(crust)),(.60,srgb('#3c3d31')),(.70,srgb('#6f6a57'))]); m.set(Base_Color=m.mix(clean,dirt,base),Roughness=.86,Metallic=0.0); m.b.inputs['Specular IOR Level'].default_value=.25
    m.bump(m.math('ADD',m.math('MULTIPLY',n3,.6),m.math('ADD',m.math('MULTIPLY',n2,mixf(m,clean,.9,.25)),dis)),.8,depth); return (m.m,[v.outputs[0]],pos)
