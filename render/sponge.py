import sys,time; sys.path.insert(0,'.'); from objects2 import *
def smooth(a,b,x): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
class Sponge:
    def __init__(s):
        random.seed(7); rnd=random.random
        # sample plate with rounded corners and four holes
        a,r=2.35,.3; pts=[]
        for cx,cy,t0 in((a-r,a-r,0),(-a+r,a-r,90),(-a+r,-a+r,180),(a-r,-a+r,270)): pts+=[(cx+r*math.cos(math.radians(t0+k*11.25)),cy+r*math.sin(math.radians(t0+k*11.25))) for k in range(9)]
        pl=prism('plate',pts,.2,None,'z',-.2); tools=[]
        for x in(-1,1):
            for y in(-1,1): c=cyl((x*1.98,y*1.98,-.1),.11,.6,None,(0,0,0),40,0); cut(pl,c); tools.append(c)
        bevel(pl,.022,3,.8); m=Mat('plate'); sep=m.t.nodes.new('ShaderNodeSeparateXYZ'); m.t.links.new(m.c.outputs['Object'],sep.inputs[0]); X,Y,Z=sep.outputs
        d=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',X,X),m.math('MULTIPLY',Y,Y))); n=m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',m.noise(2.6,5,.6),.5),1.0),m.math('MULTIPLY',m.math('SUBTRACT',m.noise(11,5,.7),.5),.42))
        v=m.t.nodes.new('ShaderNodeValue'); s.R=v.outputs[0]; s.R.default_value=0; mr=m.t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; m.t.links.new(m.math('SUBTRACT',s.R,m.math('ADD',d,n)),mr.inputs['Value']); mr.inputs['From Min'].default_value=-.02; mr.inputs['From Max'].default_value=.02; clean=mr.outputs[0]; inv=m.math('SUBTRACT',1.0,clean)
        big=m.noise(1.1,7,.62,.3); mid=m.noise(6,8,.7,.5); fine=m.noise(40,7,.7); f=m.math('ADD',m.math('MULTIPLY',mid,.6),m.math('MULTIPLY',fine,.4)); rs=m.ramp(f,[(.34,srgb('#3a1c12')),(.48,srgb('#7a3a1c')),(.6,srgb('#b5642d')),(.72,srgb('#d08a4a'))]); pk=m.ramp(m.math('ADD',m.math('MULTIPLY',big,.72),m.math('MULTIPLY',mid,.33)),[(.455,(0,0,0)),(.47,(1,1,1))])
        old=m.mix(pk,rs,srgb('#2d6f8c')); st=m.ramp(m.noise(3,4,.5),[(.3,srgb('#c3c8ca')),(.7,srgb('#e0e3e4'))]); m.set(Base_Color=m.mix(clean,old,st),Metallic=m.math('MULTIPLY',clean,.6),Roughness=m.math('ADD',m.math('MULTIPLY',clean,.46),m.math('MULTIPLY',inv,.62)))
        m.bump(m.math('ADD',m.math('MULTIPLY',inv,m.math('ADD',1.0,m.math('MULTIPLY',mid,.5))),m.math('MULTIPLY',clean,m.math('MULTIPLY',m.noise(120,4,.75),.10))),.8,.03); pl.data.materials.append(m.m); s.plate=pl
        # the sponge
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7,radius=1); o=bpy.context.object; import numpy as np
        from mathutils import noise as N
        me=o.data; me.materials.clear()
        for vtx in me.vertices:
            p=vtx.co.normalized(); q=p*1.0; big_=N.noise(q*1.35+Vector((3.1,0,0)))*.23+N.noise(q*3.1)*.09
            ds,_=N.voronoi(q*6.2+Vector((9,2,4))); w=min(1,ds[0]/.40); pore=-(1-w*w)*.115; ds2,_=N.voronoi(q*15+Vector((1,7,3))); w2=min(1,ds2[0]/.42); pore2=-(1-w2*w2)*.035
            vtx.co=p*(1+big_+pore+pore2)
        for p in me.polygons: p.use_smooth=True
        sm=Mat('sponge'); cav=sm.voro(6.2); sm.set(Base_Color=sm.ramp(sm.noise(5,5,.6),[(.3,srgb('#b9ad97')),(.7,srgb('#ddd3bf'))]),Roughness=.95,Subsurface_Weight=.25,Subsurface_Scale=.12); sm.b.inputs['Subsurface Radius'].default_value=(1,.8,.55); sm.bump(sm.noise(38,5,.75),.5,.02); me.materials.append(sm.m); s.sp=o
        # abrasive grains, sunk into the surface
        g=Mat('grain'); g.set(Base_Color=g.ramp(g.noise(3,2,.5),[(.35,srgb('#5a2413')),(.65,srgb('#b4491d'))]),Roughness=.35,Coat_Weight=.3); s.gr=[]
        for i in range(150):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); k=bpy.context.object; k.data.materials.append(g.m)
            for vt in k.data.vertices: vt.co*=.72+rnd()*.5
            u=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(); big_=N.noise(u*1.35+Vector((3.1,0,0)))*.23+N.noise(u*3.1)*.09; s.gr.append((k,u*(1+big_-.045),.038+.034*rnd(),Vector((rnd()*6,rnd()*6,rnd()*6))))
        # paint chips and rust dust
        cm=[matte('#2d6f8c',.6),matte('#a8582a',.9),matte('#6b341b',.95)]; s.ch=[]
        for i in range(170):
            z=.004+.008*rnd(); vs=[(math.cos(a)*(.6+rnd()*.6),math.sin(a)*(.6+rnd()*.6),0) for a in [k*2*math.pi/5 for k in range(5)]]; vs+=[(x,y,.22) for x,y,_ in vs]; k=mesh('chip',vs,[(4,3,2,1,0),(5,6,7,8,9)]+[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)],cm[0 if rnd()<.42 else (1 if rnd()<.6 else 2)])
            an=rnd()*2*math.pi; r0=.35+1.0*rnd(); u=Vector((math.cos(an+random.gauss(0,.4)),math.sin(an+random.gauss(0,.4)),random.uniform(-.75,.35))).normalized(); big_=N.noise(u*1.35+Vector((3.1,0,0)))*.23+N.noise(u*3.1)*.09
            s.ch.append((k,an,r0,.018+.05*rnd()**2,Vector((rnd()*6,rnd()*6,rnd()*6)),rnd(),u*(1+big_-.02),.55+.9*rnd()))
        for t_ in tools: pass
    def at(s,t):
        z0=1.04
        fall=smooth(0,.27,t)**1.5; sq=smooth(.25,.42,t)*(1-smooth(.52,.74,t)); up=smooth(.70,1.0,t); over=math.sin(max(0,min(1,(t-.62)/.2))*math.pi)*.08
        sz=(1-.60*sq)*(1+over)*(1+.07*math.sin(math.pi*smooth(.03,.24,t))); sxy=(1+.36*sq)*(1-over*.4); z=lerp(2.85,z0,fall)
        if t>.25: z=z0*sz+.0
        z+=up*1.55; rot=Vector((.25*(1-fall)+.35*up,-.15*(1-fall)-.2*up,.9*(1-fall)+.5*up)); s.sp.scale=(1.0*sxy,.97*sxy,.88*sz/ .88*.9); s.sp.location=(0,0,z); s.sp.rotation_euler=rot if sq<.02 else (0,0,0) if False else tuple(rot*(1-sq))
        s.R.default_value=lerp(-.6,1.42,smooth(.33,.60,t)); M=Matrix.Translation(s.sp.location)@s.sp.rotation_euler.to_matrix().to_4x4()@Matrix.Diagonal((*s.sp.scale,1))
        for k,p,r,e in s.gr:
            k.location=M@p; k.location.z=max(k.location.z,r*.5); q=r*(1+.35*sq); k.scale=(q,q,q); k.rotation_euler=e
        for k,an,r0,r,e,h,u,hh in s.ch:
            # born under the sponge, thrown out low, then drawn in
            b=smooth(.34+.06*h,.42+.06*h,t); out=smooth(.36,.52,t); pull=smooth(.53+.10*h,.72+.08*h,t); rr=r0+out*(.95+.75*h); zz=.03+math.sin(min(1,out)*math.pi*.62)*.42*hh*out; P=Vector((math.cos(an)*rr,math.sin(an)*rr,zz)); Q=M@u; P=P.lerp(Q,pull); k.location=P; q=r*b*(1-.15*pull); k.scale=(max(q,1e-5),)*3; k.rotation_euler=e+Vector((3*out,2*out,4*pull))
def setup(w,h,spp):
    reset(w,h,spp,exposure=-.3); world(.42,(1,1,1),(.32,.36,.37)); s=Sponge(); light((4.5,-4.5,6.5),(0,0,.8),4,620); light((-6,-2.2,3.4),(0,0,.8),2.2,230,(.92,.97,1)); light((2.5,6,4.5),(0,0,1),3.6,420); camera((4.3,-7.6,3.55),(0,0,.92),56,2.6,(Vector((4.3,-7.6,3.55))-Vector((.2,-.6,.9))).length); return s
if __name__=='__main__':
    s=setup(560,480,14); 
    for i,t in enumerate((.05,.26,.42,.52,.66,.97)): s.at(t); a=time.time(); render(f'q_{i}.png'); print(t,round(time.time()-a,1))
    from PIL import Image
    S=Image.new('RGB',(1700,980),'#e3e9e6')
    for i in range(6): im=Image.open(f'q_{i}.png'); S.paste(im,((i%3)*567,(i//3)*490),im)
    S.save('looks3.png')
