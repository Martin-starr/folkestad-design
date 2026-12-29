"""The roller, again, but with a real fleece: a hundred thousand wet fibres that stand in tufts, a zinc-plated frame with real bends, a turned beech handle with the name burnt into it.
   Axis along Y, lies on z=0, handle towards +X (mirror with side=-1). Metres. L = length of the fleece, R = outer radius."""
import os,math,numpy as np,bpy
from studio import *
import coat,roller
def tufts(L,R,seed,n_t):
    """where the tufts stand on the unrolled fleece (u = round, v = along), each with its own lean, height and size"""
    r=np.random.default_rng(seed); return r.random((n_t,2)),r.normal(0,1,(n_t,2)),r.random(n_t)
def fleece(L=.23,R=.026,pile=.0085,phase=0.0,seed=3,count=150000,color='#2f45e0',tuft=.0024,rad=.00013,core=True,vis=1.15,press=.0,ro=.5,coat_w=.25,root=.30,lean_k=.24,sag=.16,spec=.35,varh=.30,lump=.42,tipk=.80,flat=False,corei=.001):
    """fibres as hair curves. Only the half that can be seen is made. phase = how far it has rolled (0..1 of a turn)"""
    C=2*math.pi*(R-pile*.35); rg=np.random.default_rng(seed)
    # tufts on a jittered grid that closes round the roller
    nu,nv=max(8,int(C/tuft)),max(8,int(L/tuft)); iu,iv=np.meshgrid(np.arange(nu),np.arange(nv)); iu=iu.ravel(); iv=iv.ravel(); jit=rg.random((len(iu),2)); tu=(iu+.5+(jit[:,0]-.5)*.9+.5*(iv%2))/nu; tv=(iv+.5+(jit[:,1]-.5)*.9)/nv; lean=rg.normal(0,1,(len(iu),2)); th=1-varh+varh*rg.random(len(iu))
    # soft clumps: the paint pulls groups of tufts together, and lumps of wet fleece lie lower
    lo=coat.fbm(nv,nu*2,7,3,seed+11)[:,:nu]; wrap=np.linspace(0,1,8)[None,:]; lo[:,:8]=lo[:,:8]*wrap+lo[:,-8:][:,::-1]*(1-wrap); th=th*(1-lump*.5+lump*lo.ravel()[np.clip(iv*nu+iu,0,nu*nv-1)])
    per=max(6,count//len(iu)); N=len(iu)*per; k=np.repeat(np.arange(len(iu)),per); a=rg.random(N)*2*math.pi; q=np.sqrt(rg.random(N))
    du=np.cos(a)*q*tuft*.78; dv=np.sin(a)*q*tuft*.78      # root offsets in metres
    U=tu[k]*C+du; V=(tv[k]-.5)*L+dv; ang=2*math.pi*(U/C+phase); 
    keep=(np.sin(ang)>-.38*vis)&(np.abs(V)<L/2+.0008) if not flat else (np.abs(V)<L/2+.0008)
    if flat:      # copies on both sides, so the edge of the picture has neighbours
        tu_=tu[k]; ex=np.concatenate([np.where(keep)[0],np.where(keep&(tu_>.86))[0],np.where(keep&(tu_<.14))[0]]); sh_=np.concatenate([np.zeros(keep.sum()),-np.ones((keep&(tu_>.86)).sum()),np.ones((keep&(tu_<.14)).sum())])
    else: ex=np.where(keep)[0]; sh_=np.zeros(len(ex))
    k,du,dv,V,ang,q=k[ex],du[ex],dv[ex],V[ex],ang[ex]+2*math.pi*sh_,q[ex]; M=len(k)
    P=5; s=np.linspace(0,1,P)[None,:]; Lh=pile*th[k][:,None]*(.86+.22*rg.random((M,1)))
    end=np.clip((L/2-np.abs(V))/.006,0,1); Lh=Lh*(.80+.20*end[:,None]**.6)
    clump=tipk*s**1.5      # wet tips meet
    off_u=(du[:,None]*(1-clump)+(lean[k,0][:,None]*lean_k+sag)*pile*s**2*.55+rg.normal(0,.00011,(M,P))*s); off_v=(dv[:,None]*(1-clump)+lean[k,1][:,None]*pile*lean_k*.55*s**2+rg.normal(0,.00011,(M,P))*s); off_v=off_v+np.sign(V)[:,None]*(1-end[:,None])*pile*.34*s**1.6      # the ends flare a little
    r0=R-pile; off_v=np.clip(V[:,None]+off_v,-L/2-.0011,L/2+.0011)-V[:,None]; rr=r0+Lh*s; base=ang-du/(R-pile*.35); A=base[:,None]+off_u/(R-pile*.35); X=np.cos(A)*rr; Z=np.sin(A)*rr+R*.985; Y=(V-dv)[:,None]+off_v
    if flat: X=-(A-2*math.pi*phase-math.pi)*R; Z=rr-r0+.0002
    if press>0: Z=np.maximum(Z,.0004+.0006*rg.random((M,1)))
    pts=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32); hc=bpy.data.hair_curves.new('fleece'); hc.add_curves([P]*M); hc.points.foreach_set('position',pts.ravel()); w=rad*(1.15-.55*s**2)*(.8+.4*rg.random((M,1))); hc.points.foreach_set('radius',np.broadcast_to(w,(M,P)).astype(np.float32).ravel()); o=bpy.data.objects.new('fleece',hc); bpy.context.collection.objects.link(o)
    m=Mat('fibre'); t=m.t; hi=t.nodes.new('ShaderNodeHairInfo'); g=m.ramp(hi.outputs['Intercept'],[(.0,(root*.55,root*.55,root*.75)),(.45,(.5+root*.5,.5+root*.5,.6+root*.4)),(1.0,(1,1,1))]); mul=t.nodes.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=1.0; mul.inputs[6].default_value=(*srgb(color),1); t.links.new(g,mul.inputs[7]); m.set(Base_Color=mul.outputs[2],Roughness=ro,Coat_Weight=coat_w,Coat_Roughness=.16); m.b.inputs['Specular IOR Level'].default_value=spec; hc.materials.append(m.m)
    obs=[o]
    if core:      # what is under and between the fibres: wet paint
        nz,nt=int(L/.00045),420; z=np.linspace(-L/2+corei,L/2-corei,nz); th_=np.linspace(0,2*np.pi,nt,endpoint=False); b=coat.band(nz,nt+60,5,seed+5); bw=np.linspace(0,1,60)[None,:]; g_=b[:,:nt].copy(); g_[:,:60]=b[:,:60]*bw+b[:,nt:nt+60]*(1-bw); g_=np.roll(g_,int(round(phase*nt)),1); rr_=R-pile*.42+g_*.0007; T,Zg=np.meshgrid(th_ if not flat else np.linspace(-.9,2*np.pi+.9,nt),z); pm=Mat('wetcore'); pm.set(Base_Color=tuple(c*.62 for c in srgb(color)),Roughness=.34,Coat_Weight=.6,Coat_Roughness=.08); obs.append(roller.grid_mesh('wetcore',np.stack([np.cos(T)*rr_,Zg,np.sin(T)*rr_+R*.985],-1) if not flat else np.stack([-(T-math.pi)*R,Zg,rr_-(R-pile)+.0002],-1)[:,::-1],pm.m,not flat))
    return obs
def frame(L,R,reach=.085,drop=.0,wire=.0034,H0=.185,color='#2f45e0'):
    """caps, rod and handle"""
    zc=R*.985; st=Mat('zinc'); st.set(Base_Color=srgb('#cfd2d3'),Metallic=1.0,Roughness=st.math('ADD',.16,st.math('MULTIPLY',st.noise(90,4,.6),.20))); st.bump(st.noise(700,2,.5),.10,.0002)
    cap=Mat('cap'); cap.set(Base_Color=srgb('#e9e6de'),Roughness=.42); dk=Mat('capdark'); dk.set(Base_Color=srgb('#26272a'),Roughness=.5); obs=[]
    for s in(-1,1): obs.append(cyl((0,s*(L/2-.0045),zc),R*.62,.009,cap.m,(math.pi/2,0,0),96,.0012)); obs.append(cyl((0,s*(L/2+.0015),zc),R*.26,.006,cap.m,(math.pi/2,0,0),64,.0010))
    y1=L/2+.020; P=[(0,L/2-.01,zc),(0,y1,zc),(reach,y1,zc+.004),(reach,.0,zc+.012),(H0+.012,.0,zc+.020)]; obs.append(roller.tube(roller.bend(P,.017,22),wire,st.m))
    return obs
def handle(H0,zc,HL=.128,stamp='folkestad',color='#2f45e0',side=1,res=(5200,900),name_at=.565,name_w=.92,dot=True):
    """turned beech, oiled. The name is burnt in, the full stop is a drop of paint"""
    import photo
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    here=os.path.dirname(os.path.abspath(__file__)); u=np.linspace(0,1,420); prof=np.interp(u,[0,.02,.07,.12,.20,.42,.66,.84,.93,.972,.992,1],[.0088,.0100,.0112,.0110,.0104,.0136,.0146,.0128,.0136,.0126,.0082,.0004]); k=np.hanning(23); k/=k.sum(); prof=np.convolve(np.pad(prof,11,'edge'),k,'valid'); prof[-1]=.0003; nA=200; a=np.linspace(0,2*np.pi,nA,endpoint=False); A,Ug=np.meshgrid(a,u); rr=np.broadcast_to(prof[:,None],A.shape)
    zt=zc+.020; X=H0+Ug*HL; Y=np.cos(A)*rr; Z=np.sin(A)*rr*.90+zt+Ug*.010; W=Mat('beech'); o=roller.grid_mesh('handle',np.stack([X,Y,Z],-1),W.m,True); uv=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',vi); uu=(vi%nA)/nA; lp=np.arange(len(vi))//4; mx=np.zeros(lp.max()+1); np.maximum.at(mx,lp,uu); uu=np.where((mx[lp]>.9)&(uu<.1),uu+1,uu); uv.data.foreach_set('uv',np.stack([(vi//nA)/(len(u)-1),uu],-1).astype(np.float32).ravel())
    t=W.t; U_=t.nodes.new('ShaderNodeUVMap'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(U_.outputs[0],sp.inputs[0])
    def tex(f,col,vec): i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f,check_existing=True); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; i.interpolation='Cubic'; i.extension='EXTEND' if 'stamp' in f else 'REPEAT'; t.links.new(vec,i.inputs[0]); return i.outputs[0]
    cb=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(W.math('ADD',W.math('MULTIPLY',sp.outputs[1],.32),.21),cb.inputs[0]); t.links.new(W.math('ADD',W.math('MULTIPLY',sp.outputs[0],.46),.13),cb.inputs[1]); wd=lambda p,c:tex(f'{photo.MATS}/ph_oak_veneer_01/oak_veneer_01_{p}.jpg',c,cb.outputs[0])
    hv=t.nodes.new('ShaderNodeHueSaturation'); hv.inputs['Saturation'].default_value=.88; hv.inputs['Value'].default_value=1.16; t.links.new(wd('Color',True),hv.inputs['Color']); wood=W.mix(.30,hv.outputs[0],srgb('#d9b184'))
    # the name: letters 14 % of the way round, on top. Drawn with its own burnt edge
    w_,h_=res; im=Image.new('L',(w_,h_),0); d=ImageDraw.Draw(im); f=ImageFont.truetype(here+'/tex/Manrope-800.ttf',600); tr=-.078*600; adv=[f.getlength(c)+tr for c in stamp]; tw=sum(adv)-tr; x=(w_-tw)/2-(.0 if not dot else 60)
    for c,q in zip(stamp,adv): d.text((x,h_*.70),c,255,font=f,anchor='ls'); x+=q
    st=im.filter(ImageFilter.GaussianBlur(2.2)); halo=im.filter(ImageFilter.GaussianBlur(26)); fn=os.path.join(os.environ.get('TMPDIR','/tmp'),f'stamp2_{stamp}.png'); bl=Image.new('L',(w_,h_),0); db=ImageDraw.Draw(bl); rd=.1175*600; cx=x-tr*.0+.062*600+rd; db.ellipse((cx-rd,h_*.70-2*rd,cx+rd,h_*.70),fill=255) if dot else 0; Image.merge('RGB',(st,halo,bl.filter(ImageFilter.GaussianBlur(1.6)))).save(fn)
    arc=2*math.pi*.0138; ww=name_w*HL; hh=ww*h_/w_; cu=t.nodes.new('ShaderNodeCombineXYZ'); a0=W.math('SUBTRACT',sp.outputs[1],.25); vx=W.math('ADD',W.math('DIVIDE',W.math('MULTIPLY',W.math('SUBTRACT',sp.outputs[0],name_at),HL),ww),.5); vy=W.math('ADD',W.math('DIVIDE',W.math('MULTIPLY',a0,-arc),hh),.5)
    if side<0: vx=W.math('SUBTRACT',1.0,vx); vy=W.math('SUBTRACT',1.0,vy)
    t.links.new(vx,cu.inputs[0]); t.links.new(vy,cu.inputs[1]); sm=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tex(fn,False,cu.outputs[0]),sm.inputs[0]); wood=W.mix(W.math('MULTIPLY',sm.outputs[1],.34),wood,srgb('#7a4a22')); wood=W.mix(W.math('MULTIPLY',sm.outputs[0],.93),wood,srgb('#24140b'))
    # paint near the frame: it has been dipped and wiped more than once
    gx=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(W.math('MULTIPLY',sp.outputs[0],2.2),gx.inputs[0]); t.links.new(W.math('MULTIPLY',W.math('SINE',W.math('MULTIPLY',sp.outputs[1],6.2832)),3.0),gx.inputs[1]); t.links.new(W.math('MULTIPLY',W.math('COSINE',W.math('MULTIPLY',sp.outputs[1],6.2832)),3.0),gx.inputs[2]); g1=W.noise(2.4,4,.62,0,gx.outputs[0]); g2=W.noise(9,3,.6,0,gx.outputs[0]); edge=W.math('SUBTRACT',W.math('ADD',.085,W.math('ADD',W.math('MULTIPLY',W.math('SUBTRACT',g1,.5),.26),W.math('MULTIPLY',W.math('SUBTRACT',g2,.5),.06))),sp.outputs[0]); kk=W.ramp(W.math('ADD',.5,W.math('MULTIPLY',edge,160)),[(.0,(0,0,0)),(1.0,(1,1,1))]); kk=W.math('MAXIMUM',kk,sm.outputs[2])
    wear=W.ramp(W.noise(3.2,5,.62,0,gx.outputs[0]),[(.42,(0,0,0)),(.66,(1,1,1))]); wood=W.mix(W.math('MULTIPLY',wear,.16),wood,srgb('#8d6239'))
    W.set(Base_Color=W.mix(kk,wood,srgb(color)),Roughness=W.math('ADD',.34,W.math('MULTIPLY',wear,.12)),Coat_Weight=W.math('ADD',.22,W.math('MULTIPLY',kk,.6)),Coat_Roughness=.16); W.bump(W.math('ADD',W.math('MULTIPLY',wd('Displacement',False),.35),W.math('SUBTRACT',W.math('MULTIPLY',kk,.5),W.math('MULTIPLY',sm.outputs[0],.55))),.8,.0005)
    fr=Mat('ferrule'); fr.set(Base_Color=srgb('#c9ccce'),Metallic=1.0,Roughness=.24); obs=[o,cyl((H0-.002,0,zt),.0074,.020,fr.m,(0,math.pi/2,0),64,.0008)]
    return obs
def make(L=.23,R=.026,color='#2f45e0',stamp='folkestad',phase=0.0,count=150000,side=1,nap_only=False,HL=.128,H0=.150,reach=.078,ghost=False,**kw):
    obs=fleece(L,R,phase=phase,color=color,count=count,**kw)
    if ghost: [setattr(o,'visible_camera',False) for o in obs]      # the fleece throws its shadow, but is drawn by the page
    if not nap_only: obs+=frame(L,R,reach=reach,H0=H0,color=color)+handle(H0,R*.985,HL,stamp,color,side)
    e=bpy.data.objects.new('roller2',None); bpy.context.collection.objects.link(e)
    for o in obs: o.parent=e; o.name='keep-'+o.name
    if side<0: e.rotation_euler=(0,0,math.pi)
    return e
