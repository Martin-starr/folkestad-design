"""A real paint roller, 23 cm, loaded with wet paint. Axis along Y, lies on z=0, handle points to +X. Metres."""
import os,bpy, math, numpy as np
from studio import *
import coat
def grid_mesh(name,P,mat,closed_u=False,smooth=True):
    r,c=P.shape[:2]; idx=np.arange(r*c).reshape(r,c)
    if closed_u: a=idx[:-1,:]; b=idx[1:,:]; f=np.stack([a,np.roll(a,-1,1),np.roll(b,-1,1),b],-1).reshape(-1,4)
    else: f=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); v=P.reshape(-1,3).astype(np.float32); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4)); me.polygons.foreach_set('loop_total',np.full(len(f),4)); me.polygons.foreach_set('use_smooth',np.full(len(f),smooth)); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); return o
def tube(pts,r,mat,res=24):
    cu=bpy.data.curves.new('rod','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=8; cu.resolution_u=res; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts): q.co=(*p,1)
    o=bpy.data.objects.new('rod',cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); return o
def bend(P,r,n=14):
    """round the corners of a polyline"""
    out=[P[0]]
    for a,b,c in zip(P[:-2],P[1:-1],P[2:]):
        a,b,c=map(np.array,(a,b,c)); u=(a-b)/np.linalg.norm(a-b); w=(c-b)/np.linalg.norm(c-b); p0=b+u*r; p1=b+w*r
        for i in range(n+1): t=i/n; out.append(tuple((1-t)**2*p0+2*t*(1-t)*b+t*t*p1))
    return out+[P[-1]]
def make(color='#2439d6',L=.23,R=.030,q=1.0,seed=3,handle='#26241f',wet=True,stamp=None,flip=False,phase=0.0):
    nz,nt=int(900*q),int(760*q); z=np.linspace(-L/2,L/2,nz); th=np.linspace(0,2*np.pi,nt,endpoint=False); ppm=nz/(L*1000); ppt=nt/(2*np.pi*R*1000)
    w=nt; big=np.concatenate([coat.band(nz,w+80,3.6*ppm,seed),],1); blend=np.linspace(0,1,80)[None,:]; b=big[:,:w].copy(); b[:,:80]=big[:,:80]*blend+big[:,w:w+80]*(1-blend)
    f2=coat.band(nz,w+80,1.7*ppm,seed+2); g=f2[:,:w].copy(); g[:,:80]=f2[:,:80]*blend+f2[:,w:w+80]*(1-blend)
    soak=coat.fbm(nz,w+80,26*ppm,3,seed+60); sk=soak[:,:w].copy(); sk[:,:80]=soak[:,:80]*blend+soak[:,w:w+80]*(1-blend); sk=coat.smooth(.46,.66,sk); lump=coat.band(nz,w+80,8.5*ppm,seed+7); lp=lump[:,:w].copy(); lp[:,:80]=lump[:,:80]*blend+lump[:,w:w+80]*(1-blend); n=(.62*b+.38*g)*(1-.40*sk)+lp*.30*sk; n=np.roll(n,int(round(phase*nt)),1); edge=np.minimum(1,(L/2-np.abs(z))/.006)[:,None]**.5
    r=R-.0035*(1-edge)+n*.0019*(.4+.6*edge); T,Zg=np.meshgrid(th,z); x=np.cos(T)*r; r=r+(np.exp(-((L/2-np.abs(z)-.0045)/.0028)**2)*.0016*(.6+.5*np.sin(z*9000)))[:,None]; x=np.cos(T)*r; h=np.sin(T)*r+R*.965; h=np.maximum(h,.0006+.0004*n)
    m=Mat('nap'); no=m.noise(420,3,.7); m.set(Base_Color=srgb(color),Roughness=.62 if wet else .8,Coat_Weight=.22 if wet else 0,Coat_Roughness=.24); m.b.inputs['Specular IOR Level'].default_value=.28; m.b.inputs['Subsurface Weight'].default_value=.0; m.bump(no,.25,.0008)
    o=grid_mesh('nap',np.stack([x,np.broadcast_to(Zg,x.shape),h],-1),m.m,True)
    cap=Mat('cap'); cap.set(Base_Color=srgb('#d9d6cf'),Roughness=.45); st=Mat('rod'); st.set(Base_Color=srgb('#c4c6c6'),Metallic=1.0,Roughness=st.math('ADD',.27,st.math('MULTIPLY',st.noise(60,4,.6),.22))); st.bump(st.noise(300,2,.5),.05,.0005)
    parts=[o]
    for s in(-1,1): parts.append(cyl((0,s*(L/2-.004),R*.965),R*.80,.012,cap.m,(math.pi/2,0,0),64,.002)); parts.append(cyl((0,s*(L/2+.003),R*.965),R*.34,.010,cap.m,(math.pi/2,0,0),48,.002))
    zc=R*.965; y1=L/2+.026; P=[(0,L/2,zc),(0,y1,zc),(.078,y1,zc+.006),(.135,0,zc+.020),(.215,0,zc+.030)]
    P=[(0,L/2-.01,zc),(0,y1,zc),(.085,y1,zc+.008),(.085,.0,zc+.018),(.20,.0,zc+.030)]
    parts.append(tube(bend(P,.020),.0042,st.m))
    hm=Mat('handle'); u=np.linspace(0,1,220)
    if handle=='wood':      # turned beech, varnished, with a little paint near the ferrule
        import photo; t_=hm.t; sx=t_.nodes.new('ShaderNodeSeparateXYZ'); t_.links.new(hm.c.outputs['Object'],sx.inputs[0]); an=hm.math('ARCTAN2',hm.math('SUBTRACT',sx.outputs[2],zc+.036),sx.outputs[1]); cb=t_.nodes.new('ShaderNodeCombineXYZ'); t_.links.new(hm.math('MULTIPLY',an,.0145*5.2),cb.inputs[0]); t_.links.new(hm.math('ADD',hm.math('MULTIPLY',sx.outputs[0],1.5),.13),cb.inputs[1])
        def wood(p,col): i=t_.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{photo.MATS}/ph_oak_veneer_01/oak_veneer_01_{p}.jpg',check_existing=True); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; t_.links.new(cb.outputs[0],i.inputs[0]); return i.outputs[0]
        hv=t_.nodes.new('ShaderNodeHueSaturation'); hv.inputs['Saturation'].default_value=.95; hv.inputs['Value'].default_value=1.12; t_.links.new(wood('Color',True),hv.inputs['Color'])
        lg=t_.nodes.new('ShaderNodeCombineXYZ'); t_.links.new(hm.math('MULTIPLY',sx.outputs[0],.16),lg.inputs[0]); t_.links.new(sx.outputs[1],lg.inputs[1]); t_.links.new(sx.outputs[2],lg.inputs[2]); gr_=hm.noise(210,4,.6,0,lg.outputs[0])      # noise drawn out along the grain: how paint sits on a handle that has been held
        dip=hm.math('ADD',hm.math('ADD',hm.math('SUBTRACT',.2075,sx.outputs[0]),hm.math('MULTIPLY',hm.math('SUBTRACT',gr_,.5),.060)),hm.math('MULTIPLY',hm.math('SUBTRACT',hm.noise(62,1,.4),.5),.018)); smg=hm.math('SUBTRACT',hm.math('MULTIPLY',hm.math('SUBTRACT',gr_,.640),.05),hm.math('MULTIPLY',hm.math('ABSOLUTE',hm.math('SUBTRACT',sx.outputs[0],.345)),.45)); k_=hm.ramp(hm.math('ADD',hm.math('MULTIPLY',hm.math('MAXIMUM',dip,smg),900),.5),[(.0,(0,0,0)),(1.0,(1,1,1))]); wear=hm.ramp(hm.noise(28,5,.62),[(.42,(0,0,0)),(.62,(1,1,1))]); dirt=t_.nodes.new('ShaderNodeMix'); dirt.data_type='RGBA'; dirt.blend_type='MULTIPLY'; t_.links.new(hm.math('MULTIPLY',wear,.35),dirt.inputs[0]); t_.links.new(hv.outputs[0],dirt.inputs[6]); dirt.inputs[7].default_value=(.55,.47,.40,1)
        wood_=dirt.outputs[2]
        if stamp:      # burnt into the wood, reading along the handle
            from PIL import Image,ImageDraw,ImageFont
            im=Image.new('L',(2400,400),255); d_=ImageDraw.Draw(im); LOW=stamp.islower(); f_=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex','Manrope-800.ttf'),400) if LOW else ImageFont.truetype(os.path.expanduser('~/fonts/sw/Switzer_Complete/Fonts/OTF/Switzer-Semibold.otf'),300); STAMPF=-34 if LOW else 26; wd=sum(f_.getlength(ch)+STAMPF for ch in stamp); x_=1200-wd/2
            for ch in stamp: d_.text((x_,310),ch,0,font=f_,anchor='ls'); x_+=f_.getlength(ch)+STAMPF
            fn=os.path.join(os.environ.get('TMPDIR','/tmp'),'stamp_%s.png'%stamp); im.save(fn); cs=t_.nodes.new('ShaderNodeCombineXYZ'); t_.links.new(hm.math('DIVIDE',hm.math('SUBTRACT',sx.outputs[0],float(os.environ.get('STAMPX','.234'))),float(os.environ.get('STAMPW','.080'))),cs.inputs[0]); sh_=float(os.environ.get('STAMPW','.080'))/6; vv=hm.math('DIVIDE',hm.math('ADD',sx.outputs[1],sh_/2),sh_); t_.links.new(hm.math('SUBTRACT',1.0,vv) if flip else vv,cs.inputs[1]); si=t_.nodes.new('ShaderNodeTexImage'); si.image=bpy.data.images.load(fn); si.image.colorspace_settings.name='Non-Color'; si.extension='EXTEND'; t_.links.new(cs.outputs[0],si.inputs[0]); top_=hm.ramp(hm.math('MULTIPLY',hm.math('SUBTRACT',sx.outputs[2],zc+.034),200),[(.0,(0,0,0)),(.5,(1,1,1))]); burn=hm.math('MULTIPLY',hm.math('MULTIPLY',hm.math('SUBTRACT',1.0,si.outputs[0]),top_),.86); wood_=hm.mix(burn,wood_,(.045,.028,.018))
        hm.set(Base_Color=hm.mix(k_,wood_,srgb(color)),Roughness=hm.math('ADD',.42,hm.math('MULTIPLY',wear,.16)),Coat_Weight=hm.math('MULTIPLY',k_,.35),Coat_Roughness=.22); hm.bump(hm.math('ADD',hm.math('MULTIPLY',wood('Displacement',False),.25),hm.math('MULTIPLY',k_,.45)),.6,.0009)
        prof=np.interp(u,[0,.03,.10,.20,.42,.66,.84,.93,.975,1],[.0095,.0118,.0122,.0118,.0150,.0158,.0134,.0150,.0128,.0002]); k=np.ones(9)/9; prof=np.convolve(np.pad(prof,4,'edge'),k,'valid'); HL=.150
    else:
        hm.set(Base_Color=srgb(handle),Roughness=.38,Coat_Weight=.2); prof=.0135+.0035*np.sin(np.pi*np.clip(u*1.15,0,1))-.0022*np.exp(-((u-.16)/.05)**2)+.0010*np.maximum(0,np.sin(u*64))*(u>.28)*(u<.86); prof=prof*np.clip(u/.03,0,1)**.35*np.clip((1-u)/.03,0,1)**.35; HL=.150
    a=np.linspace(0,2*np.pi,96,endpoint=False); A,U=np.meshgrid(a,u); rr=np.broadcast_to(prof[:,None],A.shape); X=.19+U*HL; Y=np.cos(A)*rr; Z=np.sin(A)*rr*.90+zc+.030+U*.012
    parts.append(grid_mesh('handle',np.stack([X,Y,Z],-1),hm.m,True))
    fr=Mat('ferrule'); fr.set(Base_Color=srgb('#b9b3a5'),Metallic=.9,Roughness=.35); parts.append(cyl((.192,0,zc+.030),.0085,.022,fr.m,(0,math.pi/2,0),40,.001))
    e=parent(parts,'roller'); return e
