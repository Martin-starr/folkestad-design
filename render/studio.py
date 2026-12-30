"""Small product-photo studio for Blender (bpy). Everything is drawn from scratch: no stock models or textures."""
import bpy, math, random, os
from mathutils import Vector, Matrix
D=bpy.data
def reset(w=1200,h=900,spp=64,view='Khronos PBR Neutral',exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get('ADAPT','.03')); c.filter_width=float(os.environ.get('FW','1.5'))      # FW=1.05 ADAPT=.015 for the final, sharp pictures
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=8
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6
    s.render.film_transparent=True; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.use_persistent_data=True; s.render.threads_mode='AUTO'
    try: s.view_settings.view_transform=view
    except Exception as e: print('view',e)
    s.view_settings.exposure=exposure
    w_=D.worlds.new('w'); s.world=w_; w_.use_nodes=True; return s
def world(strength=.55,top=(1,1,1),low=(.62,.65,.68)):
    n=bpy.context.scene.world.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputWorld'); b=n.nodes.new('ShaderNodeBackground'); r=n.nodes.new('ShaderNodeValToRGB'); g=n.nodes.new('ShaderNodeSeparateXYZ'); t=n.nodes.new('ShaderNodeTexCoord'); m=n.nodes.new('ShaderNodeMapRange')
    m.inputs['From Min'].default_value=-1; r.color_ramp.elements[0].color=(*low,1); r.color_ramp.elements[1].color=(*top,1); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.8
    n.links.new(t.outputs['Generated'],g.inputs[0]); n.links.new(g.outputs['Z'],m.inputs['Value']); n.links.new(m.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],b.inputs[0]); b.inputs[1].default_value=strength; n.links.new(b.outputs[0],o.inputs[0])
def light(loc,target=(0,0,0),size=4,power=400,color=(1,1,1),size_y=None):
    l=D.lights.new('l','AREA'); l.energy=power; l.size=size; l.color=color
    if size_y: l.shape='RECTANGLE'; l.size_y=size_y
    o=D.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return o
def camera(loc,target=(0,0,0),lens=70,fstop=None,focus=None,ortho=None):
    c=D.cameras.new('c'); c.lens=lens; o=D.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(target)-Vector(loc)).length
    return o
def floor(z=0,size=60):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); o=bpy.context.object; o.is_shadow_catcher=True
    m=D.materials.new('floor'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.8,.8,.8,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; o.data.materials.append(m); return o
def srgb(h):
    h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<=.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(0,2,4))
class Mat:
    """Tiny node helper."""
    def __init__(s,name):
        s.m=D.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']; s.c=s.t.nodes.new('ShaderNodeTexCoord')
    def set(s,**k):
        for a,v in k.items():
            i=s.b.inputs[a.replace('_',' ')]
            if hasattr(v,'is_output'): s.t.links.new(v,i)
            else: i.default_value=v if not isinstance(v,tuple) or len(v)!=3 else (*v,1)
        return s
    def noise(s,scale,detail=6,rough=.6,dist=0,vec=None,out=0):
        n=s.t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; s.t.links.new(vec or s.c.outputs['Object'],n.inputs['Vector']); return n.outputs[out]
    def voro(s,scale,feature='F1'):
        n=s.t.nodes.new('ShaderNodeTexVoronoi'); n.feature=feature; n.inputs['Scale'].default_value=scale; s.t.links.new(s.c.outputs['Object'],n.inputs['Vector']); return n.outputs[0]
    def ramp(s,f,stops):
        n=s.t.nodes.new('ShaderNodeValToRGB'); e=n.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for i,(p,c) in enumerate(stops): e[i].position=p; e[i].color=(*c,1) if len(c)==3 else c
        s.t.links.new(f,n.inputs[0]); return n.outputs[0]
    def mix(s,f,a,b):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'
        for v,i in((f,0),(a,6),(b,7)):
            if hasattr(v,'is_output'): s.t.links.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v if i==0 else (*v,1)
        return n.outputs[2]
    def math(s,op,a,b=0.0,c=0.0):
        n=s.t.nodes.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b,c)):
            if hasattr(v,'is_output'): s.t.links.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    def bump(s,h,strength=.3,dist=.02,normal=None):
        n=s.t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value=strength; n.inputs['Distance'].default_value=dist; s.t.links.new(h,n.inputs['Height'])
        if normal: s.t.links.new(normal,n.inputs['Normal'])
        s.t.links.new(n.outputs[0],s.b.inputs['Normal']); return n.outputs[0]
def rust():
    m=Mat('rust'); big=m.noise(1.6,8,.62,.4); mid=m.noise(7,9,.7,.6); fine=m.noise(46,8,.72); f=m.math('ADD',m.math('MULTIPLY',big,.45),m.math('ADD',m.math('MULTIPLY',mid,.35),m.math('MULTIPLY',fine,.2)))
    col=m.ramp(f,[(.33,srgb('#2c1610')),(.45,srgb('#5e2b17')),(.54,srgb('#8f4420')),(.63,srgb('#b9662f')),(.74,srgb('#d38f4e'))]); m.set(Base_Color=col,Roughness=.93,Metallic=0.0); m.bump(m.math('ADD',m.math('MULTIPLY',mid,.6),m.math('MULTIPLY',fine,.8)),.75,.035); return m.m
def steel(rough=.42):
    m=Mat('steel'); g=m.noise(150,4,.75); l=m.noise(3,4,.5); m.set(Base_Color=m.ramp(l,[(.3,srgb('#b9bec1')),(.7,srgb('#d6d9da'))]),Metallic=1.0,Roughness=rough); m.bump(g,.55,.006); return m.m
def primer(c='#9b4a3a'):
    m=Mat('primer'); m.set(Base_Color=srgb(c),Roughness=.78); m.bump(m.noise(90,4,.6),.12,.006); return m.m
def paint(c='#1f5f9e',rough=.28,coat=.5):
    m=Mat('paint'); m.set(Base_Color=srgb(c),Roughness=rough,Coat_Weight=coat,Coat_Roughness=.12); m.bump(m.noise(22,2,.4),.035,.01); return m.m
def matte(c,rough=.85,bump=0):
    m=Mat('matte'); m.set(Base_Color=srgb(c),Roughness=rough)
    if bump: m.bump(m.noise(60,5,.7),bump,.01)
    return m.m
def glass(c='#ffffff',rough=.06,ior=1.45):
    m=Mat('glass'); m.set(Base_Color=srgb(c),Roughness=rough,IOR=ior,Transmission_Weight=1.0); return m.m
def bevel(o,w=.02,seg=3,angle=.6):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=angle
    for p in o.data.polygons: p.use_smooth=True
    try: n=o.modifiers.new('n','WEIGHTED_NORMAL'); n.keep_sharp=True
    except Exception: pass
    return o
def mesh(name,verts,faces,mat=None):
    me=D.meshes.new(name); me.from_pydata(verts,[],faces); me.validate(); me.update(); o=D.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def prism(name,outline,depth,mat=None,axis='x',offset=0):
    """Extrude a 2D outline (list of (u,v)) along an axis."""
    n=len(outline); P=(lambda u,v,d:(d,u,v)) if axis=='x' else ((lambda u,v,d:(u,d,v)) if axis=='y' else (lambda u,v,d:(u,v,d)))
    v=[P(u,w,offset) for u,w in outline]+[P(u,w,offset+depth) for u,w in outline]
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]; o=mesh(name,v,f,mat)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False); return o
def box(x,y,z,a,d,h,mat=None,bv=.02,name='box'):
    o=prism(name,[(y,z),(y+d,z),(y+d,z+h),(y,z+h)],a,mat,'x',x); 
    if bv: bevel(o,bv)
    return o
def cyl(loc,r,h,mat=None,rot=(0,0,0),v=48,bv=.01,name='cyl'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=h,location=loc,rotation=rot); o=bpy.context.object; o.name=name
    if mat: o.data.materials.append(mat)
    if bv: bevel(o,bv,2)
    return o
def cut(o,tool):
    m=o.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.object=tool; m.solver='EXACT'; o.modifiers.move(len(o.modifiers)-1,0); tool.hide_render=True; tool.hide_viewport=True; return o
def parent(objs,name='rig'):
    e=D.objects.new(name,None); bpy.context.collection.objects.link(e)
    for o in objs: o.parent=e
    return e
def paint_all(objs,m):
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m)
def render(path):
    s=bpy.context.scene; B_=os.environ.get('BORDER')
    if B_: s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=[float(v) for v in B_.split(',')]
    s.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
