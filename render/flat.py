"""Straight down on a surface: roller passes over the old website (MODE=over). S=1 is 2400x1500."""
import sys,os,math,time; E=os.environ.get; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy
from studio import *
import photo, coat, roller
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
S=float(E('S','.3')); SPP=int(E('SPP','24')); POR=int(E('PORTRAIT','0')); OUT=E('OUT','/tmp/flat'); COL=E('COL','#2439d6')
W,H=(1240,2688) if POR else (2400,1500); W,H=int(W*S),int(H*S)
VW=float(E('VW','.50' if POR else '1.2')); VH=VW*H/W          # metres across the picture
sc=reset(W,H,SPP,'AgX',0.0); sc.render.film_transparent=False; photo.look(E('VIEW','AgX'),E('LOOK','AgX - Medium High Contrast'),float(E('EXP','0')))
if E('VIEW'): sc.view_settings.view_transform=E('VIEW')
# --- height and cover maps
tw,th=int(E('TEX','0')) or max(1600,int(W*1.1)),0; th=int(tw*H/W); ppm=tw/(VW*1000)     # pixels per millimetre
yy,xx=np.mgrid[0:th,0:tw].astype(np.float32); X=xx/ppm; Y=yy/ppm      # millimetres from the top left
cov=np.zeros((th,tw),np.float32); hgt=np.zeros((th,tw),np.float32); N=coat.nap(th,tw,ppm,1); lowf=coat.fbm(th,tw,70*ppm,3,7); fine=coat.fbm(th,tw,9*ppm,3,21)
def pas(x0,x1,yc,hw,seed,dry=.72,end='dry',load=1.0,v=0):
    """one pass of the roller: from x0 to x1 (millimetres) along the way it rolls, centre yc. v=1: up and down instead of across"""
    global cov,hgt
    A,B,na,nb=(Y,X,th,tw) if v else (X,Y,tw,th); d=1 if x1>x0 else -1; L=abs(x1-x0); u=(A-x0)*d; wob=lambda s:(coat.noise(1,na,60*ppm,s)[0]-.5)*3.0+(coat.noise(1,na,14*ppm,s+1)[0]-.5)*1.1; sh=(lambda a:a[:,None]) if v else (lambda a:a[None,:])
    top=yc-hw+sh(wob(seed)); bot=yc+hw+sh(wob(seed+9)); e=np.minimum(B-top,bot-B); rough=(fine-.5)*3.2+N*.5; inside=coat.smooth(-.5,.6,e+rough*.35)
    dr=np.clip((u/L-dry)/(1-dry),0,1) if end=='dry' else np.zeros_like(u); thr=-1.75+2.9*dr**1.35+(lowf-.5)*1.6*dr+(1-load); press=N*.95+(fine-.5)*1.3; body=coat.smooth(-.16,.16,press-thr); s0=coat.smooth(-.6,.8,u+rough*.5); s1=coat.smooth(-.6,.8,(L-u)+rough*.6); c=inside*body*s0*s1
    ridge=np.exp(-((e-1.7)/1.25)**2)*(.30+.55*coat.noise(th,tw,34*ppm,seed+31))*(1-dr*.8); start=np.exp(-((u-2.4)/2.0)**2)*.55; bead=np.exp(-((L-u-3)/2.6)**2)*.9*(end=='roll'); chat=.05*np.sin(u*2*np.pi/47+seed)*(coat.noise(th,tw,80*ppm,seed+61)-.2)
    h=c*(.42+.18*(lowf-.3)+N*float(E('NAP','.125'))*(1+.7*dr)+ridge+(start+bead)*(e>0)+chat); hgt=np.where(c>.02,np.maximum(hgt*(1-c)+h,h*c),hgt); cov=np.maximum(cov,c)
def spatter(x,y,r0,n,seed):
    """what a loaded roller throws: fine dots around the point where it is working"""
    global cov,hgt
    r=coat.rng(seed); m=np.zeros((th,tw),np.float32)
    for _ in range(n):
        a=r.random()*6.283; q=r0*(.25+abs(r.normal(0,.55))); s=max(.16,r.lognormal(-1.05,.55)); cv2.ellipse(m,(int((x+q*math.cos(a))*ppm*16),int((y+q*math.sin(a))*ppm*16)),(max(8,int(s*ppm*16)),max(8,int(s*ppm*16*(.75+.25*r.random())))),r.random()*180,0,360,1.0,-1,cv2.LINE_AA,4)
    new=(m>cov); hgt=np.where(new&(m>.3),.45*m,hgt); cov=np.maximum(cov,m)
E2=lambda k,d:[float(v) for v in E(k,d).split(',')]
import json
for p in json.loads(E('PASS','[]')): pas(*p[:5],**(p[5] if len(p)>5 else {}))
for p in json.loads(E('SPAT','[]')): spatter(*p)
np.save('/tmp/cov.npy',cov) if E('KEEP') else None
hn=np.clip(hgt/1.6,0,1); cv2.imwrite(OUT+'_h.png',(hn*65535).astype(np.uint16)); cv2.imwrite(OUT+'_m.png',(cov*65535).astype(np.uint16))
# --- the surface
bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.scale=(VW,VH,1); m=Mat('page'); t=m.t; uv=m.c.outputs['UV']
def im(f,col,inter='Cubic'):
    i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; i.interpolation=inter; i.extension='EXTEND'; t.links.new(uv,i.inputs[0]); return i.outputs[0]
old=im(E('OLD',HERE+'/old/old-d.png'),1); M=im(OUT+'_m.png',0); Hh=im(OUT+'_h.png',0)
paintc=m.mix(m.ramp(Hh,[(.10,(0,0,0)),(.34,(1,1,1))]),srgb(E('THIN','#3a4fe0')),srgb(COL)); m.set(Base_Color=m.mix(M,old,paintc),Roughness=photo.mixf(m,M,.42,float(E('PR','.16'))),Coat_Weight=m.math('MULTIPLY',M,float(E('COAT','1.0'))),Coat_Roughness=.03); m.bump(Hh,1.0,.0016*float(E('RELIEF','1.6'))); pl.data.materials.append(m.m)
# --- roller
if E('ROLL'):
    x,y,a=E2('ROLL','0,0,0'); r=roller.make(E('RCOL',COL),L=float(E('RL','.23')),q=min(1.6,max(.5,S*1.4)),handle=E('HANDLE','wood')); r.location=(x/1000-VW/2,VH/2-y/1000,.0004); r.rotation_euler=(0,0,math.radians(a)); r.scale=(1,float(E('FLIP','1')),1)
# --- light: a real room behind the camera, one window
photo.hdri(E('SKY','monochrome_studio_02'),float(E('SKYE','.55')),float(E('ROT','0')))
def win(cx,cy,z,w,h,e,nx=3,ny=2,gap=.10,tgt=(0,0,0),col=(1,.96,.90)):
    n=(Vector(tgt)-Vector((cx,cy,z))).normalized(); q=n.to_track_quat('-Z','Y'); 
    for i in range(nx):
        for j in range(ny):
            pw,ph=w/nx-gap,h/ny-gap; o=light((0,0,0),(0,0,-1),pw,e*pw*ph,col,ph); o.rotation_euler=q.to_euler(); o.location=Vector((cx,cy,z))+q@Vector(((i-(nx-1)/2)*w/nx,(j-(ny-1)/2)*h/ny,0))
w=E2('WIN','-2.6,1.9,2.2,2.2,1.8,70'); win(*w[:5],w[5])
w=E2('REF','-.55,.75,2.9,1.0,.9,9'); win(*w[:5],w[5],3,2,.05) if w[5]>0 else 0
cam=camera((0,0,3.0),(0,0,0),50); cam.rotation_euler=(0,0,0); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.lens=36*3.0/VW; cam.data.clip_end=100
if E('TILE'):
    a=[float(v) for v in E('TILE').split(',')]; sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x=a[0],a[2]; sc.render.border_min_y,sc.render.border_max_y=1-a[3],1-a[1]
t0=time.time(); render(OUT+'.png'); print(OUT,W,H,round(time.time()-t0),'s')
