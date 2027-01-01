"""The paint in the tin, close up: thick, stirred once. S=.3 SPP=24 FMT=d|p python paint.py out.png"""
import bpy,math,os,sys,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from studio import *
from photo import hdri
E=lambda k,d:float(os.environ.get(k,d)); FMT=os.environ.get('FMT','d'); S=E('S',.3); SPP=int(E('SPP',24))
AW,AH=(3.2,2.0) if FMT=='d' else (1.25,2.18); W,H=(2880,1800) if FMT=='d' else (1240,2162); W,H=round(W*S),round(H*S)
s=reset(W,H,SPP,'Standard'); s.cycles.max_bounces=8; s.cycles.glossy_bounces=6; s.render.film_transparent=False
def noise(x,y,f,seed,o=3):
    r=np.random.default_rng(seed); t=0;a=1;k=0
    for q in range(o):
        n=64; g=r.random((n,n)); u=(x*f*2**q+7.3*q+50)%n; v=(y*f*2**q+3.1*q+50)%n; i=np.floor(u).astype(int); j=np.floor(v).astype(int); fu=u-i; fv=v-j; fu=fu**3*(fu*(fu*6-15)+10); fv=fv**3*(fv*(fv*6-15)+10)
        t=t+a*((g[j%n,i%n]*(1-fu)+g[j%n,(i+1)%n]*fu)*(1-fv)+(g[(j+1)%n,i%n]*(1-fu)+g[(j+1)%n,(i+1)%n]*fu)*fv); k+=a; a*=.45
    return t/k-.5
# ---- one turn of a stick: a spiral of folds that gets flatter the further out it runs
CX,CY=(E('CX',.78),E('CY',.30)) if FMT=='d' else (E('CX',.10),E('CY',.62))
n=int(E('GRID',1500)); m=round(n*AH/AW); x=np.linspace(-AW/2-.15,AW/2+.15,n)[None].repeat(m,0); y=np.linspace(-AH/2-.15,AH/2+.15,m)[:,None].repeat(n,1)
W1=E('WARP',.62); wx=noise(x,y,1.0,3)*W1+noise(x,y,2.3,37,2)*W1*.22; wy=noise(x,y,1.0,11)*W1+noise(x,y,2.3,41,2)*W1*.22; dx,dy=x-CX+wx,(y-CY+wy)*1.18; r=np.hypot(dx,dy); th=np.arctan2(dy,dx)
R0=E('R0',.86); lam=E('LAM',.215); ph=2*np.pi*(r**.86/lam)-th*1.0; c=.5+.5*np.cos(ph+.75*np.sin(ph+.4)); fold=c**1.7; amp=np.exp(-(r/R0)**2.4)*(1-np.exp(-(r/.07)**2))*(.62+.38*np.cos(th-E('DIR',2.3)))
big=noise(x,y,.75,23,2)*.10+noise(x,y,1.9,29,2)*.026
trail=np.exp(-((y-CY+.10*np.sin(x*2.4)+.16)/.10)**2)*np.exp(-((x-CX+.95)/.75)**2)*0
z=E('AMP',.085)*amp*fold*(1+.5*noise(x,y,2.2,5))+E('BIG',.55)*big-.02*np.exp(-(r/.09)**2)
v=np.stack([x,y,z],-1).reshape(-1,3); i=np.arange(m-1)[:,None]; j=np.arange(n-1)[None]; f=np.stack([i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j],-1).reshape(-1,4)
me=D.meshes.new('paint'); me.from_pydata(v.tolist(),[],f.tolist()); me.update(); o=D.objects.new('paint',me); bpy.context.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
mt=Mat('wet'); mt.set(Base_Color=srgb(os.environ.get('BLUE','#2439d6')),Roughness=E('RGH',.11)); mt.b.inputs['IOR'].default_value=1.5; mt.b.inputs['Specular IOR Level'].default_value=E('SPEC',.5); me.materials.append(mt.m)
if os.environ.get('SKY'): hdri(os.environ['SKY'],E('AMB',.5),E('ROT',0))
else: world(E('AMB',.9),(1,1,1),(.55,.6,.8))
light((-3.2,2.6,2.6),(0,0,0),E('LS',2.6),E('LP',150),(1,.985,.95)); light((2.6,3.0,3.4),(.4,.1,0),1.6,E('LP2',60),(.93,.96,1)); light((1.5,-4,1.6),(0,0,0),2.2,E('LP3',26),(.8,.86,1))
camera((0,0,9),(0,0,0),ortho=max(AW,AH)); s.camera.rotation_euler=(0,0,0); s.view_settings.exposure=E('EXP',0)
render(sys.argv[1]); print('done',W,H)
# How the paint on the page was made (studio.py and photo.py are in the site-studio skill, the sky is studio_small_09 from Poly Haven, CC0), then places.py with PAINT=folder:
#   SKY=studio_small_09 AMB=.75 LP=90 GRID=1700 SPP=44 S=1
#   FMT=d WARP=.46 CX=.98 CY=.56 R0=.84         python paint.py paint-d.png
#   FMT=p WARP=.40 CX=.12 CY=.72 R0=.62 LAM=.18 python paint.py paint-p.png
