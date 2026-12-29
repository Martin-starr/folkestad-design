"""Letters cut from plate steel, blasted and ready, on the painter's cloth. With PAINT=1 the roller has been over them: a wet coat on the faces that wraps a little over the edges."""
import json,os,math,numpy as np,bpy
from studio import *
import roller,photo
HERE=os.path.dirname(os.path.abspath(__file__))
def plate(js,pos,mat,t,bev,name='keep-letters'):
    """one curve object per piece: outline and holes, thickness t and rounding bev in metres"""
    obs=[]
    for n,rings in enumerate(js['pieces']):
        cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=t/2-bev; cu.bevel_depth=bev; cu.bevel_resolution=3; cu.offset=-bev
        A=np.array([pos(x,y) for ring in rings for x,y in ring]); cx,cy=(A.min(0)+A.max(0))/2      # each letter turns about its own middle
        for ring in rings:
            s=cu.splines.new('POLY'); s.points.add(len(ring)-1); s.use_cyclic_u=True
            for q,(x,y) in zip(s.points,ring): X,Y=pos(x,y); q.co=(X-cx,Y-cy,0,1)
        o=bpy.data.objects.new(f'{name}-{n}',cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.location=(cx,cy,t/2); obs.append(o)
    return obs
def letters(E,pos,K,paint,COL,blob):
    js=json.load(open(f'{HERE}/type/{E("LETTERS")}.json')); T=float(E('LT','9'))/1000; bev=float(E('LBEV','.45'))/1000; wet=E('PAINT')=='1'; r=np.random.default_rng(7)
    m=Mat('steel'); t=m.t; geo=t.nodes.new('ShaderNodeNewGeometry'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['Position'],sx.inputs[0]); sn=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['Normal'],sn.inputs[0]); P=geo.outputs['Position']
    mm=lambda s:s*1000      # noise scale in features per metre
    def noi(scale,det=3,rough=.55,vec=None): return m.noise(scale,det,rough,0,vec or P)
    top=m.ramp(sn.outputs[2],[(.55,(0,0,0)),(.85,(1,1,1))])      # 1 on the faces
    # old steel, blasted clean: a scanned plate with its pits and scratches, a fine even grit over it
    SC=E('STEELSCAN','Metal052C'); d_=f'{photo.MATS}/{SC}'; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/float(E('STILE','.36')),)*3; mp.inputs['Rotation'].default_value=(0,0,math.radians(float(E('SROT','24')))); mp.inputs['Location'].default_value=(.31,.17,.05); t.links.new(P,mp.inputs[0])
    def scan(kind,col=False):
        f=[x for x in os.listdir(d_) if x.endswith(f'_{kind}.jpg')][0]; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{d_}/{f}',check_existing=True); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; i.projection='BOX'; i.projection_blend=.1; i.interpolation='Cubic'; t.links.new(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    cloud=noi(14,4,.55); grit=noi(2600,2,.6); grit2=noi(900,3,.6)
    hv=t.nodes.new('ShaderNodeHueSaturation'); hv.inputs['Saturation'].default_value=float(E('SSAT','.75')); hv.inputs['Value'].default_value=float(E('SVAL','.86')); t.links.new(scan('Color',True),hv.inputs['Color']); c=hv.outputs[0]
    mul=t.nodes.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=1.0; t.links.new(c,mul.inputs[6]); t.links.new(m.ramp(cloud,[(.28,(.70,.71,.73)),(.74,(1.0,1.0,1.0))]),mul.inputs[7]); c=mul.outputs[2]
    # the cut edge: drag lines from the torch, a little darker
    dz=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(m.math('ADD',sx.outputs[0],m.math('MULTIPLY',sx.outputs[2],.12)),dz.inputs[0]); t.links.new(sx.outputs[1],dz.inputs[1]); drag=noi(1300,1,.5,dz.outputs[0])
    side=m.mix(drag,srgb('#5d5f61'),srgb('#94979a')); c=m.mix(top,side,c)
    ro=m.math('ADD',float(E('SRO','.24')),m.math('MULTIPLY',scan('Roughness'),float(E('SRK','.62')))); ds=scan('Displacement')
    h=m.math('ADD',m.math('MULTIPLY',ds,float(E('SDH','2.2'))),m.math('ADD',m.math('MULTIPLY',grit,.55),m.math('MULTIPLY',grit2,.45)))
    if wet:
        # how far the coat reaches over the edge: ragged, with a few sags
        z_=m.math('MULTIPLY',m.math('SUBTRACT',T,sx.outputs[2]),1000); lim=m.math('ADD',m.math('MULTIPLY',m.ramp(noi(70,2,.5),[(.50,(0,0,0)),(.80,(1,1,1))]),float(E('SAG','4.2'))),m.math('ADD',.55,m.math('MULTIPLY',noi(420,2,.5),1.1)))
        k=m.ramp(m.math('ADD',.5,m.math('MULTIPLY',m.math('SUBTRACT',lim,z_),2.2)),[(.35,(0,0,0)),(.65,(1,1,1))])
        # what the fleece leaves behind: soft pimples, longer the way it rolled
        st=t.nodes.new('ShaderNodeMapping'); st.inputs['Scale'].default_value=(.72,1.0,1.0); t.links.new(P,st.inputs[0]); peel=m.math('ADD',m.math('MULTIPLY',noi(float(E('PEEL','420')),2,.45,st.outputs[0]),.62),m.math('MULTIPLY',noi(float(E('PEEL','420'))*.38,2,.5,st.outputs[0]),.38))
        m.set(Base_Color=m.mix(k,c,srgb(COL)),Metallic=m.math('SUBTRACT',float(E('SMET','.92')),m.math('MULTIPLY',k,float(E('SMET','.92')))),Roughness=photo.mixf(m,k,ro,float(E('PRG','.32'))),Coat_Weight=m.math('MULTIPLY',k,float(E('PCT','1.0'))),Coat_Roughness=float(E('PCR','.05'))); t.links.new(photo.mixf(m,k,.5,.12),m.b.inputs['Specular IOR Level'])
        hh=m.math('ADD',m.math('ADD',m.math('MULTIPLY',m.math('MULTIPLY',h,m.math('SUBTRACT',1.0,k)),float(E('GRIT','.10'))),m.math('MULTIPLY',m.math('MULTIPLY',ds,k),float(E('SHOW','.10')))),m.math('MULTIPLY',k,m.math('ADD',.22,m.math('MULTIPLY',peel,float(E('PEELH','.16')))))); m.bump(hh,1.0,.001)
        cb_=t.nodes.new('ShaderNodeBump'); cb_.inputs['Strength'].default_value=1.0; cb_.inputs['Distance'].default_value=.001*float(E('CPEEL','.5')); t.links.new(hh,cb_.inputs['Height']); t.links.new(cb_.outputs[0],m.b.inputs['Coat Normal'])      # the gloss follows the pimples too, or it looks like glass on plastic
    else:
        m.set(Base_Color=c,Metallic=float(E('SMET','.92')),Roughness=ro); m.bump(h,1.0,.001*float(E('GRIT','.10')))
    if E('STEEL')=='brushed':      # belt-ground plate: long fine lines one way, a few handling marks, bright cut edges. The sheen follows the lines
        an=math.radians(float(E('BANG','8'))); wob=m.math('MULTIPLY',m.math('SUBTRACT',noi(9,2,.5),.5),float(E('BWOB','.10'))); tn=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(m.math('COSINE',m.math('ADD',an,wob)),tn.inputs[0]); t.links.new(m.math('SINE',m.math('ADD',an,wob)),tn.inputs[1])
        def lines(sx_,sy_,det=2):
            q=t.nodes.new('ShaderNodeVectorRotate'); q.rotation_type='Z_AXIS'; q.inputs['Angle'].default_value=-an; t.links.new(P,q.inputs['Vector']); g=t.nodes.new('ShaderNodeMapping'); g.inputs['Scale'].default_value=(sx_,sy_,1); t.links.new(q.outputs[0],g.inputs[0]); return noi(1.0,det,.6,g.outputs[0])
        fine=lines(14,float(E('BFINE','2600'))); mid=lines(9,520); wide=lines(3.0,70,3); ln_=m.math('ADD',m.math('ADD',m.math('MULTIPLY',fine,.50),m.math('MULTIPLY',mid,.30)),m.math('MULTIPLY',wide,.20))
        base=m.ramp(ln_,[(.32,srgb(E('BC1','#8f8f8d'))),(.50,srgb(E('BC2','#c2c1bd'))),(.68,srgb(E('BC3','#e6e5e0')))]); mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=float(E('BMARK','.45')); t.links.new(base,mu.inputs[6]); hb=t.nodes.new('ShaderNodeBrightContrast'); hb.inputs['Bright'].default_value=.18; hb.inputs['Contrast'].default_value=.2; t.links.new(scan('Color',True),hb.inputs['Color']); t.links.new(hb.outputs[0],mu.inputs[7]); gc=m.mix(top,m.mix(drag,srgb('#77787a'),srgb('#c4c6c8')),mu.outputs[2])
        gr=m.math('ADD',float(E('BRO','.25')),m.math('MULTIPLY',m.math('SUBTRACT',scan('Roughness'),.4),float(E('BRK','.25')))); gh=m.math('ADD',m.math('MULTIPLY',fine,.6),m.math('MULTIPLY',mid,.5)); GB=float(E('BBUMP','.020'))
        if not wet: m.set(Base_Color=gc,Metallic=1.0,Roughness=gr); m.b.inputs['Anisotropic'].default_value=float(E('GAN','.85')); t.links.new(tn.outputs[0],m.b.inputs['Tangent']); m.bump(gh,1.0,.001*GB)
        else:
            m.set(Base_Color=m.mix(k,gc,srgb(COL)),Metallic=m.math('SUBTRACT',1.0,k),Roughness=photo.mixf(m,k,gr,float(E('PRG','.32')))); t.links.new(m.math('MULTIPLY',m.math('SUBTRACT',1.0,k),float(E('GAN','.85'))),m.b.inputs['Anisotropic']); t.links.new(tn.outputs[0],m.b.inputs['Tangent'])
            hh=m.math('ADD',m.math('MULTIPLY',m.math('MULTIPLY',gh,m.math('SUBTRACT',1.0,k)),GB),m.math('MULTIPLY',k,m.math('ADD',.22,m.math('MULTIPLY',peel,float(E('PEELH','.16')))))); m.bump(hh,1.0,.001); cb_=t.nodes.new('ShaderNodeBump'); cb_.inputs['Strength'].default_value=1.0; cb_.inputs['Distance'].default_value=.001*float(E('CPEEL','.5')); t.links.new(hh,cb_.inputs['Height']); t.links.new(cb_.outputs[0],m.b.inputs['Coat Normal'])
    if E('STEEL')=='ground':      # bare metal under the grinder: the light fans out across the scratches. tex/grind-*.png from grind.py
        def gimg(f): i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{HERE}/tex/{f}.png',check_existing=True); i.image.colorspace_settings.name='Non-Color'; i.interpolation='Closest' if 'dir' in f else 'Cubic'; q=t.nodes.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=(1/float(E('GTILE','.36')),)*3; q.inputs['Location'].default_value=(.13,.29,0); t.links.new(P,q.inputs[0]); t.links.new(q.outputs[0],i.inputs[0]); z=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(i.outputs[0],z.inputs[0]); return z.outputs
        gd,gl=gimg('grind-dir'),gimg('grind-line'); tn=t.nodes.new('ShaderNodeCombineXYZ'); [t.links.new(m.math('SUBTRACT',m.math('MULTIPLY',gd[q],2.0),1.0),tn.inputs[q]) for q in(0,1)]
        ln_=m.ramp(gl[0],[(.10,(.70,.70,.70)),(.50,(.94,.94,.94)),(.95,(1.10,1.09,1.07))]); base=m.mix(m.ramp(gl[1],[(0,(0,0,0)),(1,(1,1,1))]),srgb(E('GCOL1','#a5a4a1')),srgb(E('GCOL2','#d2d0cb')))
        mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=float(E('GLINE','.8')); t.links.new(base,mu.inputs[6]); t.links.new(ln_,mu.inputs[7]); pit=m.math('MULTIPLY',gl[2],float(E('GPIT','.9'))); gc=m.mix(pit,mu.outputs[2],srgb('#3a322c')); gc=m.mix(top,m.mix(drag,srgb('#77787a'),srgb('#b4b6b8')),gc)
        gr=m.math('ADD',float(E('GRO','.26')),m.math('MULTIPLY',m.math('SUBTRACT',1.0,gl[1]),float(E('GRK','.16')))); gr=m.math('ADD',gr,m.math('MULTIPLY',pit,.4)); gm=m.math('SUBTRACT',1.0,m.math('MULTIPLY',pit,.8)); gh=m.math('SUBTRACT',gl[0],m.math('MULTIPLY',pit,1.2))
        if not wet: m.set(Base_Color=gc,Metallic=gm,Roughness=gr); m.b.inputs['Anisotropic'].default_value=float(E('GAN','.82')); t.links.new(tn.outputs[0],m.b.inputs['Tangent']); m.bump(gh,1.0,.001*float(E('GBUMP','.030')))
        else:
            m.set(Base_Color=m.mix(k,gc,srgb(COL)),Metallic=m.math('MULTIPLY',gm,m.math('SUBTRACT',1.0,k)),Roughness=photo.mixf(m,k,gr,float(E('PRG','.32')))); t.links.new(m.math('MULTIPLY',m.math('SUBTRACT',1.0,k),float(E('GAN','.82'))),m.b.inputs['Anisotropic']); t.links.new(tn.outputs[0],m.b.inputs['Tangent'])
            hh=m.math('ADD',m.math('MULTIPLY',m.math('MULTIPLY',gh,m.math('SUBTRACT',1.0,k)),float(E('GBUMP','.030'))),m.math('MULTIPLY',k,m.math('ADD',.22,m.math('MULTIPLY',peel,float(E('PEELH','.16')))))); m.bump(hh,1.0,.001); cb_=t.nodes.new('ShaderNodeBump'); cb_.inputs['Strength'].default_value=1.0; cb_.inputs['Distance'].default_value=.001*float(E('CPEEL','.5')); t.links.new(hh,cb_.inputs['Height']); t.links.new(cb_.outputs[0],m.b.inputs['Coat Normal'])
    obs=plate(js,pos,m.m,T,bev)
    for x,y,rad,kind in js['dots']:
        X,Y=pos(x,y); R=rad*K
        if kind=='steel': o=cyl((X,Y,T/2),R,T,m.m,(0,0,0),160,bev); o.name='keep-dot'; obs.append(o)
        elif wet or E('DROPDOT','0')=='1': o=blob(X,Y,0,R,R,R*float(E('DOTH','.30')),paint); o.name='keep-drop'
    for o in obs:      # laid out by hand: hardly off, but off
        q_=float(E('LTILT','.0016')); o.rotation_euler=(float(r.normal(0,q_*.6)),float(r.normal(0,q_)),0)
