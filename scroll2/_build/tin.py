"""The tin, seen from where you stand when you paint: an open tin of blue paint, its name on the side.
   S=.25 SPP=24 python tin.py out.png      size factor, samples. TILT= degrees, CAT=1 shadow on transparent ground"""
import bpy,math,os,sys,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from studio import *
from photo import hdri
E=lambda k,d:float(os.environ.get(k,d))
S,SPP,TILT=E('S',.25),int(E('SPP',24)),E('TILT',0)
W,H=int(E('W',3200)*S),int(E('H',3200)*S)
s=reset(W,H,SPP,'Standard'); s.cycles.max_bounces=10; s.cycles.glossy_bounces=7; s.cycles.diffuse_bounces=4
rng=np.random.default_rng(7)
# ---------- smooth value noise on a torus in theta
def noise2(u,v,nu,nv,seed):
    r=np.random.default_rng(seed); g=r.random((nv+2,nu)); x=(u%1)*nu; y=np.clip(v,0,1)*nv; i=np.floor(x).astype(int); j=np.floor(y).astype(int); fx=x-i; fy=y-j; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
    a=g[j,i%nu]; b=g[j,(i+1)%nu]; c=g[np.minimum(j+1,nv+1),i%nu]; d=g[np.minimum(j+1,nv+1),(i+1)%nu]
    return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy
def fbm(u,v,nu,nv,seed,o=4):
    t=0;a=.5;k=0
    for q in range(o): t=t+a*noise2(u,v,int(nu*2**q),int(nv*2**q),seed+q); k+=a; a*=.5
    return t/k
def smooth(pts,n):
    """Catmull-Rom through the profile points, evenly spaced along its length"""
    p=np.array(pts,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,24,endpoint=False)[:,None]; a,b,c,d=q[i-1],q[i],q[i+1],q[i+2]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    out=np.vstack(out+[p[-1:]]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(out,axis=0).T))]; x=np.linspace(0,L[-1],n); return np.c_[np.interp(x,L,out[:,0]),np.interp(x,L,out[:,1])]
def grid(name,X,Y,Z,mat,wrap=True,keep=None):
    n,m=X.shape; v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(n-1)[:,None]; j=np.arange(m if wrap else m-1)[None]; k=(j+1)%m
    f=np.stack([i*m+j,i*m+k,(i+1)*m+k,(i+1)*m+j],-1).reshape(-1,4)
    if keep is not None: kk=keep.reshape(-1); f=f[kk[f].any(1)]
    me=D.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); me.update(); o=D.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
def lathe(name,prof,mat,n=720,off=None,keep=None):
    th=np.linspace(0,2*np.pi,n,endpoint=False); r=prof[:,0][:,None]; z=prof[:,1][:,None]
    if off is not None:
        d=np.gradient(prof,axis=0); d/=np.hypot(d[:,0],d[:,1])[:,None]+1e-9; nr,nz=d[:,1][:,None],-d[:,0][:,None]; r=r+nr*off; z=z+nz*off
    return grid(name,r*np.cos(th)[None],r*np.sin(th)[None],np.broadcast_to(z,(len(prof),n)),mat,True,keep)
# ---------- materials
def tinplate():
    m=Mat('tin'); t=m.t; sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(m.c.outputs['Object'],sx.inputs[0]); r=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',sx.outputs[0],sx.outputs[0]),m.math('MULTIPLY',sx.outputs[1],sx.outputs[1])))
    cb=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(m.math('MULTIPLY',r,90.0),cb.inputs[0]); t.links.new(m.math('MULTIPLY',sx.outputs[2],90.0),cb.inputs[1]); l=m.noise(1.0,3,.7,0,cb.outputs[0]); c=m.noise(5.0,4,.55)
    m.set(Base_Color=m.ramp(c,[(.3,(.78,.785,.79)),(.7,(.90,.90,.89))]),Metallic=1.0,Roughness=m.math('ADD',E('RGH',.16),m.math('MULTIPLY',l,.03)),Anisotropic=.35); m.bump(m.math('ADD',m.math('MULTIPLY',l,.3),m.math('MULTIPLY',m.noise(60,3,.6),.06)),.010,.004); return m.m
BL=os.environ.get('BLUE','#2439d6')
def wet(rough=.035,b=.0):
    m=Mat('wet'); m.set(Base_Color=srgb(BL),Roughness=rough,Coat_Weight=.0); m.b.inputs['IOR'].default_value=1.52; m.b.inputs['Specular IOR Level'].default_value=E('SPEC',.5)
    if b: m.bump(m.noise(2.6,2,.45,.4),b,.05)
    return m.m
TIN,WET=tinplate(),wet()
# ---------- the ring of the tin: seam, channel, inner bead
RIM=smooth([(.900,-.30),(.901,-.10),(.914,-.088),(.925,-.055),(.925,-.020),(.912,.004),(.894,.002),(.884,-.022),(.880,-.070),(.874,-.116),(.858,-.130),(.832,-.130),(.818,-.116),(.812,-.072),(.806,-.030),(.794,-.014),(.780,-.016),(.770,-.030),(.760,-.030),(.752,-.014),(.742,-.018),(.737,-.05),(.735,-.10),(.734,-.17),(.740,-.19)],300)
rim=lathe('rim',RIM,TIN,1080)
body=lathe('body',smooth([(.90,-.28),(.899,-1.0),(.899,-1.88),(.91,-1.90)],30),matte('#efe7d8',.45),360)
under=lathe('under',smooth([(.740,-.19),(.80,-.16),(.88,-.14),(.899,-.2)],20),TIN,360); inner=lathe('inner',smooth([(.896,-.12),(.896,-.9)],8),matte('#c9ccd2',.4),360)
# ---------- wet paint on the ring: a skin that lies on the metal where the field is above zero
n=1440; m_=len(RIM); th=np.linspace(0,1,n,endpoint=False)[None]; sv=np.linspace(0,1,m_)[:,None]; U,V=np.broadcast_to(th,(m_,n)),np.broadcast_to(sv,(m_,n))
wob=.0075*np.sin(V*23+.6)+.0055*np.sin(V*51+2.1)+.0035*np.sin(V*97)      # no edge runs straight across the ring
def dab(a,sa,v,sv_,k): d=(U+wob-a/360+.5)%1-.5; return k*np.exp(-(d/(sa/360))**2-((V-v)/sv_)**2)
F=dab(238,15,.70,.20,1.7)+dab(236,13,.46,.20,1.75)+dab(238,13,.22,.20,1.8)+dab(252,6,.20,.12,1.35)+dab(224,5,.24,.12,1.3)+dab(262,3,.86,.06,1.2)+dab(212,3.5,.84,.06,1.2)
F=F+.62*(fbm(U+.03*fbm(U,V,20,8,51),V,58,8,3,3)-.5)-.50
F=np.where(np.abs(U*360-237)<33,F,-1.)
E_=np.clip(F,0,None); hgt=np.where(F>0,.0125*np.sqrt(1-np.exp(-E_/.30))+.004*np.clip(F,0,1),-.004*np.clip(-F/.04,0,1))
skin=lathe('skin',RIM,WET,n,hgt,F>-.04)
# ---------- and where it ran down the side
def runs():
    """paint that ran over the edge: a thin sheet with a soft lower edge, and a few runs. Each is a fine thread that ends in a drop, and it is as thick as it is wide"""
    n2,m2=1500,560; a=np.linspace(214,266,n2)[None]; z=np.linspace(-.02,-1.25,m2)[:,None]; A=np.broadcast_to(a,(m2,n2)); Z2=np.broadcast_to(z,(m2,n2)); D2=(A-240)*math.radians(1)*.9; h=np.zeros((m2,n2)); ss=lambda v,p,q:(lambda t:t*t*(3-2*t))(np.clip((v-p)/(q-p),0,1)); k=420.
    def add(p,q): return np.logaddexp(p*k,q*k)/k-math.log(2)/k*np.exp(-(p+q)*k*.5)
    for c,L,nk,bu in ((225.2,.27,.0105,.019),(230.6,.80,.0125,.0270),(236.4,.40,.0095,.0185),(241.8,.57,.0115,.0235),(248.6,.235,.0095,.0175)):
        x0=(c-240)*math.radians(1)*.9+.004*np.sin(Z2*9+c); cap=bu*1.15; y=-Z2; e=L-cap; b=nk*(1-.18*ss(y,.1,e))+(bu-nk)*ss(y,e-bu*4.2,e)+.030*np.exp(-np.clip(y-.085,0,None)/.030); b=np.where(y>e,b*np.sqrt(np.clip(1-((y-e)/cap)**2,0,1)),b); d=np.abs(D2-x0)
        h=add(h,np.where(d<b,.74*np.minimum(b,bu*1.1)*np.sqrt(np.clip(1-(d/np.maximum(b,1e-5))**2,0,1)),0))
    lo=.088+.016*np.cos(D2*21+.9)+.010*np.cos(D2*47+.2); lo=lo*ss(.262-np.abs(D2+.01),0,.07); h=add(h,.0135*np.sqrt(np.clip((lo+Z2)/.034,0,1)))
    r=.9032+np.where(h>.0006,h,-.004); t=np.radians(A); return grid('runs',r*np.cos(t),r*np.sin(t),Z2.copy(),WET,False,h>.0003)
run=runs()
# ---------- the name on the side
def mark():
    im=D.images.load(os.path.abspath('mark.png')); k=im.size[0]/im.size[1]; hh=.40; wd=hh*k; c=math.radians(E('MA',291)); z0=-.98; n2=120; u=np.linspace(0,1,n2)[None]; v=np.linspace(0,1,12)[:,None]; t=c+(u-.5)*wd/.9; X=np.broadcast_to(.9022*np.cos(t),(12,n2)); Y=np.broadcast_to(.9022*np.sin(t),(12,n2)); Z=np.broadcast_to(z0+v*hh,(12,n2))
    m=D.materials.new('mark'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.5; x=nt.nodes.new('ShaderNodeTexImage'); x.image=im; nt.links.new(x.outputs[0],b.inputs['Base Color']); nt.links.new(x.outputs[1],b.inputs['Alpha'])
    o=grid('mark',X,Y,Z,m,False); uv=o.data.uv_layers.new(name='uv'); co=[(i,j) for j in range(12) for i in range(n2)]
    for l in o.data.loops: i,j=co[l.vertex_index]; uv.data[l.index].uv=(i/(n2-1),j/11)
    return o
mark()
# ---------- the paint itself
Rn,Tn=260,720; rr=np.linspace(0,.893,Rn)[:,None]; tt=np.linspace(0,2*np.pi,Tn,endpoint=False)[None]; X=rr*np.cos(tt); Y=rr*np.sin(tt); lvl=E('LEVEL',-.30)
wv=.0026*np.sin(X*5.2+1.1+.9*np.sin(Y*3.1))+.0022*np.sin(Y*6.1-X*2.4+.6)+.0010*np.sin(X*11-Y*7)
Z=lvl+E('WAVE',1)*wv+.012*np.exp(-(.896-rr)/.014)
pool=grid('pool',X,Y,Z,wet(.022),True)
# ---------- ears and the wire
def tube(name,P,r,mat,k=20):
    P=np.array(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; up=np.array([.13,.21,.97]); N=np.cross(T,up); N/=np.linalg.norm(N,axis=1)[:,None]; B=np.cross(T,N); a=np.linspace(0,2*np.pi,k,endpoint=False); V3=P[:,None]+r*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None]); return grid(name,V3[...,0],V3[...,1],V3[...,2],mat)
A0=math.radians(E('EAR',14)); steel_=Mat('wire').set(Base_Color=(.80,.81,.82),Metallic=1.0,Roughness=.20).m
for q in (0,1):
    a=A0+q*math.pi; c=Vector((math.cos(a)*.915,math.sin(a)*.915,-.42)); e=cyl(c,.085,.05,TIN,(0,math.pi/2,a),48,.012); k=cyl((math.cos(a)*.95,math.sin(a)*.95,-.42),.035,.05,TIN,(0,math.pi/2,a),32,.01)
lay=math.radians(E('LAY',78)); al=np.linspace(0,math.pi,160); R0=.975; P=[]      # the wire hangs from the ears and leans out from the tin
for a in al:
    x=R0*math.cos(a); d=E('WIRE',1.22)*math.sin(a)**.86; lx,ly,lz=x,-d*math.sin(lay)-.0,-.42-d*math.cos(lay); P.append((lx*math.cos(A0)-ly*math.sin(A0),lx*math.sin(A0)+ly*math.cos(A0),lz))
tube('wire',P,.0165,steel_)
# ---------- ground and light
g=floor(-1.9,80)
if not os.environ.get('CAT'): g.is_shadow_catcher=False; g.data.materials.clear(); g.data.materials.append(matte('#ece4d6',.95))
if os.environ.get('ONLY')=='tin': g.is_shadow_catcher=False; g.visible_camera=False; g.data.materials.clear(); g.data.materials.append(matte('#ece4d6',.95))
if os.environ.get('ONLY')=='shadow':
    for o in D.objects:
        if o.type=='MESH' and o is not g: o.visible_camera=False
hdri(os.environ.get('SKY','monochrome_studio_02'),E('AMB',.55),E('ROT',0))
sun=D.lights.new('sun','SUN'); sun.energy=E('SUN',3.0); sun.angle=math.radians(E('SOFT',7)); sun.color=(1,.965,.90); so=D.objects.new('sun',sun); so.rotation_euler=(Vector((0,0,0))-Vector((-1.25,1.0,E('SZ',1.75)))).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(so)
# the window, seen only as a reflection in what is wet or bright
def window(loc,target,w,h,nx,ny,power,bar=.05):
    m=D.materials.new('win'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=power; e.inputs[0].default_value=(1,.985,.96,1); t.links.new(e.outputs[0],o.inputs[0]); obs=[]
    for i in range(nx):
        for j in range(ny):
            a=w/nx; b=h/ny; q=mesh('pane',[(-w/2+i*a+bar/2,-h/2+j*b+bar/2,0),(-w/2+(i+1)*a-bar/2,-h/2+j*b+bar/2,0),(-w/2+(i+1)*a-bar/2,-h/2+(j+1)*b-bar/2,0),(-w/2+i*a+bar/2,-h/2+(j+1)*b-bar/2,0)],[(0,1,2,3)],m); obs.append(q)
    e_=parent(obs,'win'); e_.location=loc; e_.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    for q in obs: q.visible_camera=False; q.visible_diffuse=False; q.visible_shadow=False
    return e_
window((E('WX',-2.1),E('WY',2.3),E('WZ',9)),(0,0,0),E('WW',3.1),E('WH',3.7),2,3,E('WP',1.5),.16)
# ---------- camera
d=E('DIST',15); t=math.radians(TILT); FR=os.environ.get('FR'); aim=Vector((E('AX',.18),E('AY',-.16),-.2)); camera(aim+Vector((0,-d*math.sin(t),d*math.cos(t))),aim,E('LENS',150)); s.camera.data.sensor_width=36
if not TILT: s.camera.rotation_euler=(0,0,0)
if FR:
    x0,x1,y0,y1=map(float,FR.split(',')); PX=E('PX',500); s.render.resolution_x=round((x1-x0)*PX); s.render.resolution_y=round((y1-y0)*PX); c=s.camera.data; s.camera.location=(0,-d*math.sin(t),d*math.cos(t)); s.camera.rotation_euler=(t,0,0); big=max(x1-x0,y1-y0); c.lens=36*d/big; c.shift_x=(x0+x1)/2/big; c.shift_y=(y0+y1)/2/big; W,H=s.render.resolution_x,s.render.resolution_y
if not os.environ.get('CAT'): s.render.film_transparent=False
s.view_settings.exposure=E('EXP',0)
render(sys.argv[1] if len(sys.argv)>1 else 'out/tin.png'); print('done',W,H)
# How the tin on the page was made (studio.py and photo.py are in the site-studio skill, the sky is artist_workshop from Poly Haven, CC0):
#   TILT=24 SKY=artist_workshop AMB=.9 SUN=2.2 WP=1.25 WW=2.6 WH=3.0 WX=-1.4 WY=4.6 CAT=1
#   ONLY=tin    FR=-1.2,1.2,-1.65,.95 PX=800 SPP=100 ADAPT=.015 FW=1.15  python tin.py tin.png      -> tin-640|960|1400|1920
#   ONLY=shadow FR=-1.6,3.0,-3.4,1.2  PX=170 SPP=48                      python tin.py shadow.png   -> tin-shade
#   mark.png is the word mark in Manrope 800, 2718 x 900, on a see-through ground. The dark line at the foot of the tin was taken off afterwards.
