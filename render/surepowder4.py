"""Sure Powder, three more photographs in one style.  PIC=heaps   eight heaps of real powder on slate.   PIC=rail   one length of 8 metres and two pairs of boots (WHAT=white,black).   PIC=baths   five open tanks, PIC=load   what goes through them (alpha)."""
from ukit import *
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); PIC=E('PIC','heaps'); out=E('OUT','out/sp4'); RES=E('RES','2k')
W,H=dict(heaps=(2400,1100),rail=(2400,1350),baths=(2400,980),load=(480,560))[PIC] if not por else dict(heaps=(1240,1500),rail=(1240,1700),baths=(2400,980),load=(480,560))[PIC]
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=PIC=='load'; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=4; s.cycles.transmission_bounces=8; s.cycles.sample_clamp_indirect=5; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','0')))
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=D.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
rng=np.random.default_rng(int(E('SEED','6'))); R=random.Random(6)
def vnoise(nx,ny,cx,cy,seed):
    q=np.random.default_rng(seed).uniform(-1,1,(cy+3,cx+3)); gx=np.linspace(0,cx,nx); gy=np.linspace(0,cy,ny); ix=gx.astype(int); iy=gy.astype(int); fx=gx-ix; fy=gy-iy; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); A=q[iy][:,ix]; B=q[iy][:,ix+1]; C=q[iy+1][:,ix]; F_=q[iy+1][:,ix+1]; return (A*(1-fx)+B*fx)*(1-fy[:,None])+(C*(1-fx)+F_*fx)*fy[:,None]
def field(Z,X,Y,name,m,keep=None):
    ny,nx=Z.shape; v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(ny-1)[:,None]; j=np.arange(nx-1)[None,:]; F=np.stack(np.broadcast_arrays(i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j),-1).reshape(-1,4)
    if keep is not None: kk=(keep[:-1,:-1]|keep[1:,1:]|keep[:-1,1:]|keep[1:,:-1]).reshape(-1); F=F[kk]
    me=D.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f4').ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i4')); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(); o=D.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
if PIC=='heaps':      # decimetres: each heap about 1.6 across
    C=['#d05d29','#005b8c','#f9a900','#89ac76','#5e2028','#6093ac','#383e42','#f1ece1']
    G=Mat('slate'); a=G.noise(1.3,6,.62); b=G.noise(22,5,.7); G.set(Base_Color=G.mix(a,srgb('#101416'),srgb('#1b2124')),Roughness=G.math('ADD',.62,G.math('MULTIPLY',b,.25))); G.bump(G.math('ADD',G.math('MULTIPLY',a,1.0),G.math('MULTIPLY',b,.22)),.35,.03); box(-40,-40,-1,80,80,1,G.m,0,'slate')
    pos=[(-3.45+i*2.3+(.35 if j else -.15)+R.uniform(-.10,.10),1.15-j*2.1+R.uniform(-.08,.08)) for j in range(2) for i in range(4)] if not por else [(-1.12+i*2.2+R.uniform(-.1,.1),3.15-j*2.0+R.uniform(-.08,.08)) for j in range(4) for i in range(2)]
    order=[0,6,2,1,7,3,5,4] if not por else [0,6,2,1,7,3,5,4]
    for q,(cx,cy) in enumerate(pos):
        c=C[order[q]]; n=520; w=1.55; xs=np.linspace(-w,w,n); X,Y=np.meshgrid(xs,xs); an=np.arctan2(Y,X); r=np.hypot(X,Y); sd=100+q*13; rad=.86*(1+.06*np.sin(an*2+q)+.05*np.sin(an*3+q*2.1)+.025*np.sin(an*7+q)); h0=rad*.62; z=h0-r*.62; z=np.where(r<.10,h0-.062*(1-0)-.031+(.10-r)*0+.0,z)            # an even slope, the way powder lies
        z=h0-.62*np.sqrt(r*r+.034); lump=vnoise(n,n,7,7,sd)*.045+vnoise(n,n,16,16,sd+1)*.022+vnoise(n,n,46,46,sd+2)*.009+vnoise(n,n,130,130,sd+3)*.0045+vnoise(n,n,250,250,sd+4)*.0025
        gul=np.abs(np.sin(an*R.randint(9,13)+vnoise(n,n,9,9,sd+5)*2.2))**3*.010*np.clip(r/.5,0,1); foot=1/(1+np.exp((r-rad*1.02)*26)); z=(z+lump*np.clip(1.15-r*.3,.4,1)-gul); z=np.where(z>.05,z,.05*np.exp((z-.05)/.05))-.012-.02*(1-foot)+rng.normal(0,.0016,(n,n))
        m=Mat('pw'); g=m.noise(75,4,.75); g2=m.noise(260,3,.8); bs=np.array(srgb(c)); lo,hi=tuple((bs*.80).tolist()),tuple(np.clip(bs*1.08+.012,0,1).tolist()); m.set(Base_Color=m.mix(m.math('ADD',m.math('MULTIPLY',g,.5),m.math('MULTIPLY',g2,.5)),lo,hi),Roughness=.95); m.b.inputs['Specular IOR Level'].default_value=.12; m.b.inputs['Sheen Weight'].default_value=.18; m.b.inputs['Sheen Roughness'].default_value=.5; m.bump(m.math('ADD',m.math('MULTIPLY',g,.6),m.math('MULTIPLY',g2,.5)),.5,.010)
        o=field(z,X,Y,'heap',m.m,z>-.004); o.location=(cx,cy,0)
        V=[];F=[]      # crumbs around the foot, as they rolled
        for k in range(1500):
            t=R.uniform(0,6.283); d=.80+abs(R.gauss(0,.17))+ (R.random()**6)*.7; u=R.uniform(.003,.011)*(1.9 if R.random()<.06 else 1); px,py=d*math.cos(t),d*math.sin(t); n0=len(V)
            for (ax,ay,az) in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-.4)): V.append((px+ax*u*R.uniform(.6,1.2),py+ay*u*R.uniform(.6,1.2),u*.4+az*u*R.uniform(.6,1.1)))
            F+=[(n0,n0+2,n0+4),(n0+2,n0+1,n0+4),(n0+1,n0+3,n0+4),(n0+3,n0,n0+4)]
        cr=mesh('crumbs',V,F,m.m); cr.location=(cx,cy,0)
    photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','.30')),120); sun((.78,-.10,-.50),float(E('SUN','4.6')),(1,.95,.88),1.0); light((6,7,5),(0,0,0),3,float(E('RIM','420')),(.86,.93,1))
    el=math.radians(float(E('EL','34' if not por else '42'))); d=24; cam=camera((0,-d*math.cos(el),d*math.sin(el)),(0,float(E('TY','.05' if not por else '-.22')),.25),float(E('LENS','86' if not por else '96')),float(E('FST','.5')),d); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL' if not por else 'VERTICAL'
elif PIC=='rail':      # metres. Close to one end, and a friend far away at the other
    CO=[]; G=Mat('floor'); q=Scan(G,tex('concrete_floor_worn_001',RES),.32); bw=G.t.nodes.new('ShaderNodeRGBToBW'); G.t.links.new(q.map('Color',True),bw.inputs[0]); G.set(Base_Color=G.mix(G.math('MULTIPLY',G.math('DIVIDE',bw.outputs[0],.55),.55),srgb('#c9cdcf'),srgb('#eceeee')),Roughness=G.math('ADD',.45,G.math('MULTIPLY',q.map('Roughness'),.35))); G.bump(q.map('Displacement'),.25,.004); P2=[(-30.0,0.0)]+[(9+9*math.sin(t),9-9*math.cos(t)) for t in np.linspace(0,math.pi/2,40)]+[(18.0,60.0)]; V=[];
    for xx in(-70,70): V+=[(xx,yy,zz) for yy,zz in P2]
    kk=len(P2); fl=mesh('floor',V,[(i,i+1,kk+i+1,kk+i) for i in range(kk-1)]); [setattr(p,'use_smooth',True) for p in fl.data.polygons]; fl.data.materials.append(G.m); [(setattr(p,'use_smooth',True)) for p in fl.data.polygons]
    # the length: a box section 120 x 60, 3 mm walls, open at the end
    L=8.0; w,h,t=.060,.120,.004; z0=.075
    for (x,y,z,a,b,c) in((-w/2,0,z0,w,L,t),(-w/2,0,z0+h-t,w,L,t),(-w/2,0,z0,t,L,h),(w/2-t,0,z0,t,L,h)): CO.append(box(x,y,z,a,b,c,None,.0012,'rail'))
    al=Mat('alu'); al.set(Base_Color=srgb('#e4e7e8'),Metallic=1,Roughness=.3); 
    for (x,z,a,c) in((-w/2,z0,w,t),(-w/2,z0+h-t,w,t),(-w/2,z0,t,h),(w/2-t,z0,t,h)): box(x+.0006,-.0006,z+.0006,a-.0012,.001,c-.0012,al.m,0,'cut')
    wd=Mat('wood'); k=Scan(wd,tex('wood_table_001' if 0 else 'rough_wood',RES),.9); wd.set(Base_Color=k.map('Color',True),Roughness=.8); wd.bump(k.map('Displacement'),.5,.004)
    for y in(.55,3.95,7.4): box(-.21,y,0,.42,.075,z0,wd.m,.003,'block')
    def boots(x,y,rot,gap=.17):
        bt=bring('rubber_boots',RES,only=['boots_r_LOD0','boots_l_LOD0'] if y<4 else ['dirt_r_LOD0','dirty_l_LOD0']); e=put_(bt,(x,y,0),rot); return e
    def put_(objs,loc,rot):
        a,b=bounds(objs); c=(a+b)/2; e=D.objects.new('b',None); bpy.context.collection.objects.link(e); e.location=(c.x,c.y,a.z); refresh()
        for o in objs: M=o.matrix_world.copy(); o.parent=e; o.matrix_parent_inverse=e.matrix_world.inverted(); o.matrix_world=M
        refresh(); e.location=loc; e.rotation_euler=(0,0,math.radians(rot)); refresh(); return e
    boots(float(E('B1X','.46')),float(E('B1Y','.62')),float(E('B1R','8'))); boots(float(E('B2X','.44')),7.25,float(E('B2R','-6')))
    def coat(v): m=Mat('c'); m.set(Base_Color=(v,v,v),Roughness=.42); m.b.inputs['Specular IOR Level'].default_value=.35; m.bump(m.noise(420,2,.45),.10,.0006); return m.m
    photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','.80')),120); sun((.74,.30,-.46),float(E('SUN','3.9')),(1,.94,.86),1.0)
    a,b=([float(v) for v in E('FROM','-.56,-.78,.60').split(',')],[float(v) for v in E('TO','.12,1.5,.10').split(',')]) if not por else ([float(v) for v in E('FROM','-.42,-1.75,1.05').split(',')],[float(v) for v in E('TO','.16,1.5,.10').split(',')]); cam=camera(a,b,float(E('LENS','24' if not por else '27')),float(E('FST','5.6')),2.4); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL' if not por else 'VERTICAL'; cam.data.shift_x,cam.data.shift_y=[float(v) for v in E('SH','0,0').split(',')]; cam.data.clip_start=.02
    from bpy_extras.object_utils import world_to_camera_view as wv
    refresh(); print('MARK',[[round(c,4) for c in wv(s,cam,Vector((-w/2,y,z0)))[:2]] for y in(0,1,2,3,4,5,6,7,8)],[[round(c,4) for c in wv(s,cam,Vector((w/2,y,z0+h)))[:2]] for y in(0,8)])
else:      # five tanks with a glass front, 1.3 m apart; liquids clear to faintly coloured
    P=1.30; w,h,d=1.08,.86,.62; t=.022; st=Mat('steel'); n=st.noise(5,4,.6); f=st.noise(260,3,.7); st.set(Base_Color=st.mix(f,srgb('#a9afb1'),srgb('#cdd2d3')),Metallic=.9,Roughness=st.math('ADD',.30,st.math('MULTIPLY',n,.22))); st.bump(f,.08,.001)
    al=Mat('al'); al.set(Base_Color=srgb('#dfe3e4'),Metallic=1,Roughness=.34); al.bump(al.noise(300,2,.6),.06,.001)
    if PIC=='baths':
        G=Mat('g'); G.set(Base_Color=srgb(E('GC','#f0f1f1')),Roughness=.9); box(-40,-10,-1,80,50,1,G.m,0,'floor'); b=box(-40,3.4,-1,80,.2,40,G.m,0,'back')
        TI=E('TINT','#e6e9c4,#eef4f4,#cfe3e6,#eef4f4,#f4f9f9').split(',')
        for i in range(5):
            x=(i-2)*P-w/2
            for (a,b_,c,q,r,u) in((x,0,.10,w,d,t),(x,0,.10,t,d,h),(x+w-t,0,.10,t,d,h),(x,d-t,.10,w,t,h)): box(a,b_,c,q,r,u,st.m,.002,'tank')
            box(x-.025,-.012,.10+h-.03,w+.05,.03,.035,st.m,.003,'lip'); box(x-.025,-.012,.085,w+.05,.03,.035,st.m,.003,'lip'); box(x-.025,-.012,.10,.03,.03,h,st.m,.003,'lip'); box(x+w-.005,-.012,.10,.03,.03,h,st.m,.003,'lip')
            for lx in(x+.06,x+w-.12): box(lx,.05,0,.06,.06,.10,st.m,.002,'leg'); box(lx,d-.11,0,.06,.06,.10,st.m,.002,'leg')
            lq=Mat('liq'); lq.set(Base_Color=srgb(TI[i]),Roughness=.0,IOR=1.33); lq.b.inputs['Transmission Weight'].default_value=1; lq.bump(lq.noise(5,3,.5),.10,.01); box(x+t+.001,.012,.10+t+.001,w-2*t-.002,d-t-.014,h*.80,lq.m,0,'liquid')
    else:
        for k,(zz,hh,dd) in enumerate(((0,.10,.05),(-.15,.10,.05),(-.30,.10,.05))): box(-.40,.20,zz-.05,.80,dd,hh,al.m,.004,'length')
        wr=Mat('w'); wr.set(Base_Color=srgb('#3a4043'),Metallic=.8,Roughness=.4)
        for xx in(-.30,.30): cyl((xx,.215,.55),.004,1.9,wr.m,(0,0,0),16,0,'wire'); [box(xx-.012,.19,zz-.062,.024,.07,.012,wr.m,.002,'hook') for zz in(0,-.15,-.30)]
    photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','.75')),120); sun((.55,.62,-.60),float(E('SUN','3.0')),(1,.95,.88),1.4); light((0,-3.5,3.4),(0,.3,.5),5,float(E('KEY','60')),(1,.99,.97),1.6)
    d_=16; el=math.radians(float(E('EL','9'))); z_=float(E('Z0','.62')); 
    if PIC=='baths': cam=camera((0,-d_*math.cos(el),d_*math.sin(el)+z_),(0,0,z_),float(E('LENS','84')))
    else: cam=camera((0,-d_*math.cos(el),d_*math.sin(el)-.1),(0,0,-.1),float(E('LENS','84'))*2400/480); 
    cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
if E('BORDER'): b_=[float(v) for v in E('BORDER').split(',')]; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b_
for k in (E('WHAT','white').split(',') if PIC=='rail' else ['']):
    t0=time.time()
    if k: [(o.data.materials.clear(),o.data.materials.append(coat(.86 if k=='white' else 0.0))) for o in CO]
    render(f"{out}-{PIC}{'-'+k if k else ''}.png"); print(PIC,k,'seconds',round(time.time()-t0),flush=True)
