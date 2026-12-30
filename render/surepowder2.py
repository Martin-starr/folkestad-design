"""Sure Powder, closer and closer. PIC=fin   the cut end of one facade blade.   PIC=micro   the coat itself: aluminium, 60 microns of colour, and a hair for scale (1 unit = 1 micron / 100).
   WHAT=white,black,id   PORTRAIT=1"""
from ukit import *
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); PIC=E('PIC','fin'); out=E('OUT','out/sp'); RES=E('RES','2k'); W,H=((1240,2100) if por else (2400,1500))
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=3; s.cycles.sample_clamp_indirect=5; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','0')))
V=lambda k,d:[float(x) for x in E(k,d).split(',')]; CO=[]
def coat(v,kind):
    m=Mat('coat'); m.set(Base_Color=(v,v,v),Roughness=.50 if kind=='fin' else .34); m.b.inputs['Specular IOR Level'].default_value=.32 if kind=='fin' else .5
    if kind=='fin': m.bump(m.math('ADD',m.noise(420,2,.45),m.math('MULTIPLY',m.noise(1500,3,.7),.4)),.12,.0006)
    else: # flowed powder: soft orange peel on top, flakes of pigment and a few closed pores where it is cut
        m.bump(m.math('ADD',m.math('MULTIPLY',m.noise(3.2,2,.4),1.0),m.math('MULTIPLY',m.noise(26,3,.6),.10)),.42,.07); ge=m.t.nodes.new('ShaderNodeNewGeometry'); sp=m.t.nodes.new('ShaderNodeSeparateXYZ'); m.t.links.new(ge.outputs['True Normal'],sp.inputs[0]); cutf=m.math('GREATER_THAN',m.math('MULTIPLY',sp.outputs[1],-1.0),.7)
        vo=m.t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=9; m.t.links.new(m.c.outputs['Object'],vo.inputs['Vector']); pore=m.math('LESS_THAN',vo.outputs[0],.10); fl=m.ramp(m.noise(34,3,.7),[(.36,(.86,.86,.86)),(.62,(1.0,1.0,1.0))]); mx=m.t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[6].default_value=(v,v,v,1); m.t.links.new(cutf,mx.inputs[0]); m.t.links.new(m.mix(m.math('MULTIPLY',pore,.75),fl,(.25,.25,.25)),mx.inputs[7]); m.t.links.new(mx.outputs[2],m.b.inputs['Base Color']); m.t.links.new(m.math('ADD',.34,m.math('MULTIPLY',cutf,.42)),m.b.inputs['Roughness'])
    return m.m
def brushed(name,c,rough,sc,ax=(1,60,60),metal=.95,bump=.25,depth=.0004):
    m=Mat(name); mp=m.t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=ax; m.t.links.new(m.c.outputs['Object'],mp.inputs[0]); n=m.noise(sc,5,.7,vec=mp.outputs[0]); m.set(Base_Color=m.ramp(n,[(.3,tuple(v*.78 for v in srgb(c))),(.7,srgb(c))]),Metallic=metal,Roughness=rough); m.bump(n,bump,depth); return m.m
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=D.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
if PIC=='fin':      # metres. The blades hang down, we stand under them and look at the sawn end of the nearest
    def lens(hw,hd,p=.31,M=6000):      # a long lens shape with round noses, even steps along the edge so the nose is really round
        u=-np.cos(np.linspace(0,math.pi,M)); X=hw*np.clip(1-u*u,0,1)**p; Y=hd*u; X=np.r_[X,-X[-2:0:-1]]; Y=np.r_[Y,Y[-2:0:-1]]; return X,Y
    def outline(hw,hd,off=0.0,n=260):
        X,Y=lens(hw,hd); X2=np.r_[X,X[0]]; Y2=np.r_[Y,Y[0]]; s=np.r_[0,np.cumsum(np.hypot(np.diff(X2),np.diff(Y2)))]; q=np.linspace(0,s[-1],n,endpoint=False); x_=np.interp(q,s,X2); y_=np.interp(q,s,Y2)
        if off: dx=np.roll(x_,-1)-np.roll(x_,1); dy=np.roll(y_,-1)-np.roll(y_,1); L=np.hypot(dx,dy); x_=x_-dy/L*off; y_=y_+dx/L*off
        return list(zip(x_.tolist(),y_.tolist()))
    def blade(x,y,rot,L=1.6,near=False):
        o=outline(.030,.24); i=outline(.030,.24,.0034); N=len(o); v=[(a,b,0) for a,b in o]+[(a,b,0) for a,b in i]+[(a,b,L) for a,b in o]; f=[(q,(q+1)%N,(q+1)%N+2*N,q+2*N) for q in range(N)]; sk=mesh('skin',v,f); CO.append(sk); [setattr(p,'use_smooth',True) for p in sk.data.polygons]
        c=.00035; oc=outline(.030,.24,c); vv=[(a,b,-.0002) for a,b in oc]+[(a,b,-.0002) for a,b in i]; rim=mesh('rim',vv,[(q,q+N,(q+1)%N+N,(q+1)%N) for q in range(N)],AL); ci=mesh('coatring',[(a,b,-.0001) for a,b in o]+[(a,b,-.0001) for a,b in oc],[(q,q+N,(q+1)%N+N,(q+1)%N) for q in range(N)]); CO.append(ci)
        ins=mesh('inner',[(a,b,-.0002) for a,b in i]+[(a,b,L) for a,b in i],[(q,q+N,(q+1)%N+N,(q+1)%N) for q in range(N)],IN); [setattr(p,'use_smooth',True) for p in ins.data.polygons]; parts=[sk,rim,ci,ins]
        for yy in(-.12,0,.12): w=max(a for a,b in i if abs(b-yy)<.004); b=box(-w,yy-.0016,-.0002,2*w,.0032,L,AL,0,'web'); parts.append(b)
        for yy in(-.062,.062): parts.append(cyl((0,yy,.3),.0062,.6,AL,(0,0,0),40,0,'port')); t=cyl((0,yy,.0),.0036,.05,DK,(0,0,0),32,0,'bore'); t.location.z=.0247; parts.append(t)
        e=D.objects.new('b',None); bpy.context.collection.objects.link(e)
        for p in parts: p.parent=e
        e.location=(x,y,0); e.rotation_euler=(0,0,math.radians(rot)); return e
    AL=brushed('alu','#eceeee',.36,40,(60,60,1),bump=.12); IN=brushed('in','#d5d9da',.50,14,(1,1,30),bump=.1); DK=Mat('dk'); DK.set(Base_Color=srgb('#15181a'),Roughness=.6); DK=DK.m
    for k in range(-3,9 if not por else 7): blade(k*.42+.0,.0+k*.10,float(E('RT','26'))+k*7)
    wall=box(-4,.95,-.35,9,.1,5,None,0,'band'); CO.append(wall); gl=Mat('g'); gl.set(Base_Color=srgb('#2a3436'),Roughness=.05); box(-4,.90,.62,9,.05,5,gl.m,0,'glass')
    photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','1.0')),float(E('ROT','200'))); sun(V('SUND','.72,.52,-.42'),4.6,(1,.93,.84),.8); light((-.6,-1.4,-1.6),(0,0,0),1.6,float(E('F1','22')),(1,.97,.92)); light((1.5,2.3,-1.5),(0,.1,0),2.6,float(E('F2','60')),(1,.98,.95)); [light((k_*.42+math.cos(math.radians(26+k_*7+90))*0,k_*.10,-.55),(k_*.42,k_*.10,.3),.34,float(E('F3','2.2')),(1,.98,.95)) for k_ in range(-1,4)]
    a,b,l=(V('FROM','-.62,-1.02,-.60'),V('TO','.10,.02,.10'),44) if not por else (V('FROM','-.46,-1.10,-.72'),V('TO','.02,.0,.13'),58); cam=camera(a,b,float(E('LENS',l)),float(E('FST','9')),(Vector((0,-.05,0))-Vector(a)).length); cam.data.sensor_width=36; cam.data.clip_start=.01; cam.data.sensor_fit='VERTICAL' if por else 'HORIZONTAL'; cam.data.shift_x,cam.data.shift_y=V('SH','-.12,.02' if not por else '0,.10')
else:      # 100 microns = 1 unit: a block of aluminium, blasted top, .60 of coat, and a hair .70 across
    n=520; x=np.linspace(-9,9,n); y=np.linspace(0,9,260); r=np.random.default_rng(2)
    def noise2(nx,ny,f,o=5,g=.55):
        import cv2_ as c
    def smooth(nx,ny,cx,cy,seed):
        q=np.random.default_rng(seed).uniform(-1,1,(cy+3,cx+3)); gx=np.linspace(0,cx,nx); gy=np.linspace(0,cy,ny); ix=gx.astype(int); iy=gy.astype(int); fx=gx-ix; fy=gy-iy; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); A=q[iy][:,ix]; B=q[iy][:,ix+1]; C=q[iy+1][:,ix]; Dq=q[iy+1][:,ix+1]; return (A*(1-fx)+B*fx)*(1-fy[:,None])+(C*(1-fx)+Dq*fx)*fy[:,None]
    rough=sum(a*smooth(n,260,int(18*f),int(9*f),k) for k,(a,f) in enumerate(((.030,2),(.030,5),(.022,11),(.012,20)))); peel=sum(a*smooth(n,260,int(18*f),int(9*f),k+9) for k,(a,f) in enumerate(((.045,.55),(.018,1.3))))
    def grid(Z,z_front,name,m,z_low=None):      # a surface and its cut face towards us
        ny,nx=Z.shape; X,Y=np.meshgrid(x,y); v=[tuple(q) for q in np.stack([X,Y,Z],-1).reshape(-1,3)]; f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]; k=len(v); lo=z_low if z_low is not None else np.full(nx,z_front); v+=[(x[i],0,float(lo[i])) for i in range(nx)]; f+=[(k+i,k+i+1,i+1,i) for i in range(nx-1)]; o=mesh(name,v,f,m); return o
    al=Mat('al'); mp=al.t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,1,3.2); al.t.links.new(al.c.outputs['Object'],mp.inputs[0]); n1=al.noise(2.0,6,.68,vec=mp.outputs[0]); n2=al.noise(11,4,.7,vec=mp.outputs[0]); al.set(Base_Color=al.ramp(al.math('ADD',al.math('MULTIPLY',n1,.6),al.math('MULTIPLY',n2,.4)),[(.34,srgb('#8b9194')),(.66,srgb('#c9cdce'))]),Metallic=.9,Roughness=.42); al.bump(n2,.35,.03)
    grid(rough-.0,-9,'alu',al.m); top=.60+peel; co=grid(top,None,'coat',None,rough[0]); CO.append(co)
    # the grip layer from the bath, thin as a line
    li=Mat('li'); li.set(Base_Color=srgb('#5b5237'),Roughness=.6); bb=[(float(a_),-.004,float(b_)) for a_,b_ in zip(x,rough[0]-.012)]+[(float(a_),-.004,float(b_)) for a_,b_ in zip(x,rough[0]+.012)]; mesh('pre',bb,[(i,i+1,i+1+n,i+n) for i in range(n-1)],li.m)
    # one human hair, 70 microns, lying on the finished surface, with its scales
    path=[Vector(p) for p in((-11,3.6,.985),(-6.5,2.7,.985),(-2.6,1.75,.985),(1.2,1.55,.985),(4.6,2.3,.985),(7.4,3.8,.985),(11,6.2,.985))]; from mathutils.geometry import interpolate_bezier
    pts=[]; 
    for i in range(len(path)-1): p0,p1=path[i],path[i+1]; t0=(path[i+1]-path[max(0,i-1)])/6*(1 if i else 1.0); t1=(path[min(len(path)-1,i+2)]-path[i])/6; pts+=interpolate_bezier(p0,p0+t0,p1-t1,p1,480)[:-1]
    m_=240; v=[];f=[]; L=0; rs=.35; prev=None; sw_=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); up=Vector((0,0,1)); sx=d.cross(up).normalized(); uz=sx.cross(d); L+=(p-prev).length if prev is not None else 0; prev=p
        for k in range(m_): a=k/m_*2*math.pi; t_=(L/.21+.42*math.sin(a*2+.6)+.26*math.sin(a*5+L*1.1)+.15*math.sin(a*11-L*2.3)+.07*math.sin(a*23+L*3))%1; sw_.append(t_); sc=.0095*t_; q=p+(sx*math.cos(a)+uz*math.sin(a))*(rs-sc); v.append(tuple(q))
    for i in range(len(pts)-1):
        for k in range(m_): f.append((i*m_+k,i*m_+(k+1)%m_,(i+1)*m_+(k+1)%m_,(i+1)*m_+k))
    f.append(tuple(range(m_))[::-1]); ha=mesh('hair',v,f); hm=Mat('hair'); at_=ha.data.attributes.new('sw','FLOAT','POINT'); at_.data.foreach_set('value',np.array(sw_,dtype='f4')); an=hm.t.nodes.new('ShaderNodeAttribute'); an.attribute_name='sw'; sv=an.outputs['Fac']; mp_=hm.t.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value=(.35,2.2,5.5); hm.t.links.new(hm.c.outputs['Object'],mp_.inputs[0]); st_=hm.noise(3.2,5,.6,vec=mp_.outputs[0]); base_=hm.ramp(st_,[(.32,srgb('#4a2f1d')),(.68,srgb('#7f5535'))]); eg=hm.ramp(sv,[(0.0,(.22,.22,.22)),(.10,(.80,.80,.80)),(.80,(1,1,1)),(.93,(1.0,1.0,1.0)),(1.0,(.45,.45,.45))]); mu=hm.t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; hm.t.links.new(base_,mu.inputs[6]); hm.t.links.new(eg,mu.inputs[7]); hm.set(Base_Color=mu.outputs[2],Roughness=.36); ha.data.materials.append(hm.m); [setattr(p,'use_smooth',True) for p in ha.data.polygons]
    w_=s.world.node_tree.nodes['Background']; w_.inputs[0].default_value=(.80,.84,.88,1); w_.inputs[1].default_value=float(E('SKY','.75')); light((-6,-5,9),(0,1,0),4.5,float(E('KEY','2300')),(1,.95,.88)); light((8,-6,2.5),(1,0,0),5,620,(.86,.92,1)); light((2,12,6),(0,2,0),5,1500,(1,.98,.95))
    bg=box(-60,26,-30,120,.1,80,None,0,'bg'); bm=Mat('bg'); bm.set(Base_Color=srgb('#cfd6da'),Roughness=1); bg.data.materials.append(bm.m)
    a,b,l=(V('FROM','-1.2,-9.2,3.1'),V('TO','-.2,0,.40'),52) if not por else (V('FROM','-.6,-9.2,3.3'),V('TO','0,0,.70'),70); cam=camera(a,b,float(E('LENS',l)),float(E('FST','3.0')),9.9); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.shift_x,cam.data.shift_y=V('SH','0,0')
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
if PIC=='micro':
    from bpy_extras.object_utils import world_to_camera_view as wv
    print('MARK',[[round(c,4) for c in wv(s,cam,Vector((xx,0,zz)))[:2]] for xx,zz in((-2.5,0),(-2.5,.6),(-1.4,0),(-1.4,.6),(0,0),(0,.6),(1.4,0),(1.4,.6),(2.5,0),(2.5,.6))])
MW,MK=coat(.86,PIC),coat(0.0,PIC)
def dress(m):
    for o in CO: o.data.materials.clear(); o.data.materials.append(m)
for k in E('WHAT','white').split(','):
    t0=time.time()
    if k=='id':
        s.cycles.use_denoising=False; s.cycles.samples=1; s.cycles.use_adaptive_sampling=False; s.cycles.filter_width=.01; s.render.dither_intensity=0; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; cam.data.dof.use_dof=False; o_=[n for n in s.world.node_tree.nodes if n.type=='OUTPUT_WORLD'][0]; s.world.node_tree.links.remove(o_.inputs[0].links[0])
        def flat(v): m=D.materials.new('f'); m.use_nodes=True; q=m.node_tree; e=q.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(v,v,v,1); q.links.new(e.outputs[0],[n for n in q.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m
        z=flat(0); [paint_all([o],z) for o in D.objects if o.type=='MESH' and o not in CO]; dress(flat(1)); [setattr(l,'hide_render',True) for l in D.objects if l.type=='LIGHT']
    elif k in('white','black'): dress(dict(white=MW,black=MK)[k])
    else: m=Mat('c'); m.set(Base_Color=srgb(k),Roughness=.36); dress(coat(.5,PIC)) if 0 else dress(m.m)
    render(f"{out}-{PIC}-{k.lstrip('#')}.png"); print(PIC,k,'seconds',round(time.time()-t0),flush=True)
