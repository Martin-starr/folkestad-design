"""The words are the paint. "Fresh paint" is wet, the rest is old and flaking. Makes maps, then renders the wall. S=1 is 2400x1500."""
import sys,os,math,time,json; E=os.environ.get; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, coat
from PIL import Image,ImageDraw,ImageFont
S=float(E('S','.3')); SPP=int(E('SPP','24')); POR=int(E('PORTRAIT','0')); OUT=E('OUT','/tmp/words'); LANG=E('LG','en')
W,H=(1240,2688) if POR else (2400,1500); W,H=int(W*S),int(H*S)
VW=float(E('VW','.72' if POR else '2.0')); VH=VW*H/W; tw=int(E('TEX','0')) or max(1500,int(W*1.08)); th=int(tw*H/W); ppm=tw/(VW*1000); CSS=(393 if POR else 1440)
F=os.path.expanduser('~/fonts/sw/Switzer_Complete/Fonts/OTF/Switzer-%s.otf'%E('WG','Medium'))
def text(lines,size,track,lh,x0,y0):
    """lines -> mask per line. Kerning by raqm if there, tracking by hand. css pixels in, texture pixels out."""
    k=tw/CSS; f=ImageFont.truetype(F,int(round(size*k))); out=[]
    for i,s in enumerate(lines):
        im=Image.new('L',(tw,th)); d=ImageDraw.Draw(im); x=x0*k; y=(y0+lh*i)*k
        for a,b in zip(s,s[1:]+' '):
            d.text((x,y),a,255,font=f,anchor='ls'); x+=f.getlength(a+b)-f.getlength(b)+track*size*k
        out.append(np.asarray(im,np.float32)/255)
    return out
T=json.loads(E('LINES','["Fresh paint","for tired","websites."]')); SZ=float(E('SIZE','244')); LH=float(E('LH','214')); X0=float(E('X0','18')); Y0=float(E('Y0','262')); L=text(T,SZ,float(E('TRACK','-.047')),LH,X0,Y0); NW=int(E('NW','1'))      # the first NW lines are wet
wetm=np.maximum.reduce(L[:NW]); oldm=np.maximum.reduce(L[NW:]) if len(L)>NW else np.zeros_like(wetm)
yy,xx=np.mgrid[0:th,0:tw].astype(np.float32); low=coat.fbm(th,tw,90*ppm,4,3); mid=coat.fbm(th,tw,16*ppm,4,11); fin=coat.fbm(th,tw,3.2*ppm,3,29); N=coat.nap(th,tw,ppm*float(E('NAP','1')),4,False)
# --- wet paint: a film with a lip along the edge, nap texture, a few runs
def film(m,rough=.5):
    e=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)/ppm-cv2.distanceTransform((m<=.5).astype(np.uint8),cv2.DIST_L2,5)/ppm; e=e+(fin-.5)*rough*1.6+(mid-.5)*rough; return e
runs=np.zeros((th,tw),np.float32); rh=np.zeros((th,tw),np.float32)
for (x,y,l,wd) in json.loads(E('RUNS','[]')):      # css px: where a run starts, how long, how wide
    k=tw/CSS; cx=(x+ (coat.noise(th,1,40*ppm,int(x))[:,0]-.5)*1.2)[:,None]*k; a=(yy-y*k)/(l*k); w=wd*k*(.62+.38*np.clip(1-a,0,1))*.5; bulb=np.exp(-((a-.985)/.02)**2)*wd*k*.38; w=w+bulb; dd=np.abs(xx-cx)/np.maximum(w,.01); inr=(a>-.0)&(a<1.0+.6*wd/l); cap=np.where(a>1,((a-1)*l/(wd*.62))**2,0); q=np.clip(1-dd**2-cap,0,1)*inr; runs=np.maximum(runs,coat.smooth(.0,.10,q)); rh=np.maximum(rh,np.sqrt(q)*(.50+.75*np.exp(-((a-.97)/.05)**2)))
e=film(wetm,.55); cw=coat.smooth(-.35,.35,e); lip=np.exp(-((e-1.5)/1.3)**2)*(.22+.30*coat.noise(th,tw,40*ppm,50)); hw=cw*(.55*(1-np.exp(-np.maximum(e,0)/1.1))+N*.10+(low-.5)*.25+lip); cw=np.maximum(cw,runs); hw=np.maximum(hw,rh*1.15)
# --- old paint: cracked into cells, some gone, some lifting
r=coat.rng(8); cs=float(E('CELL','13')); n=int(VW*1e6*VH/(cs*cs)); sd=np.ones((th,tw),np.uint8); sd[r.integers(0,th,n),r.integers(0,tw,n)]=0
wx=((coat.fbm(th,tw,9*ppm,3,61)-.5)*7*ppm).astype(np.float32); wy=((coat.fbm(th,tw,9*ppm,3,71)-.5)*7*ppm).astype(np.float32); _,lab=cv2.distanceTransformWithLabels(sd,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); lab=cv2.remap(lab.astype(np.float32),xx+wx,yy+wy,cv2.INTER_NEAREST).astype(np.int32)
ed=np.zeros((th,tw),np.uint8); ed[:,1:]|=lab[:,1:]!=lab[:,:-1]; ed[1:]|=lab[1:]!=lab[:-1]; de=cv2.distanceTransform(1-ed,cv2.DIST_L2,5)/ppm
rv=r.random(lab.max()+2).astype(np.float32); cell=rv[lab]; wear=float(E('WEAR','.36'))+(low-.5)*1.5+(coat.fbm(th,tw,34*ppm,3,91)-.5)*1.3; gone=coat.smooth(-.02,.02,wear-cell); cr=coat.smooth(.55,.15,de)*coat.smooth(.25,.6,wear+.25)
eo=film(oldm,.5); co=coat.smooth(-.3,.3,eo)*(1-gone)*(1-cr*.85); chalk=np.clip(.25+(mid-.5)*1.1+(low-.5)*.9,0,1); lift=np.clip(1-de/3.2,0,1)*(cell>.6)*.5; ho=co*(.24+lift*.5+fin*.05)
# --- maps
def lin(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)
wall=lin(E('WALL','#f3eee5'))[None,None]*(1+(low[...,None]-.5)*.05+(mid[...,None]-.5)*.03); ghost=coat.smooth(-.3,.3,eo)[...,None]; c=wall*(1-ghost*.10)
oc=lin(E('OLDC','#57524a'))[None,None]*(1-chalk[...,None]*.0)+(lin('#aaa294')[None,None]-lin(E('OLDC','#57524a'))[None,None])*(chalk[...,None]**1.4)*.8; c=c*(1-co[...,None])+oc*co[...,None]
bl=lin(E('COL','#2f45e0'))[None,None]*(1+(low[...,None]-.5)*.10); c=c*(1-cw[...,None])+bl*cw[...,None]
Hm=np.where(cw>.02,hw,ho)+(coat.nap(th,tw,ppm*1.5,77)*.045+(mid-.5)*.10)*(1-cw); Hm=(Hm-Hm.min()); hs=Hm.max(); cv2.imwrite(OUT+'_h.png',(Hm/hs*65535).astype(np.uint16)); cv2.imwrite(OUT+'_c.png',(np.clip(c[...,::-1],0,1)*255+.5).astype(np.uint8)); cv2.imwrite(OUT+'_m.png',(cw*65535).astype(np.uint16))
import bpy
from studio import *
import photo
from mathutils import Vector
sc=reset(W,H,SPP,'AgX',0.0); sc.render.film_transparent=False; sc.view_settings.view_transform=E('VIEW','Khronos PBR Neutral'); sc.view_settings.exposure=float(E('EXP','0'))
bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.scale=(VW,VH,1); m=Mat('wall'); t=m.t
def im(f,col):
    i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; i.interpolation='Cubic'; i.extension='EXTEND'; t.links.new(m.c.outputs['UV'],i.inputs[0]); return i.outputs[0]
M=im(OUT+'_m.png',0); m.set(Base_Color=im(OUT+'_c.png',1),Roughness=photo.mixf(m,M,.62,.15),Coat_Weight=M,Coat_Roughness=.03); m.bump(im(OUT+'_h.png',0),1.0,hs*.001*float(E('RELIEF','1.5'))); pl.data.materials.append(m.m)
photo.hdri(E('SKY','monochrome_studio_02'),float(E('SKYE','.5')),float(E('ROT','0')))
def soft(cx,cy,z,w,h,e,col=(1,.96,.90),tgt=(0,0,0)): return light((cx,cy,z),tgt,w,e*w*h,col,h)
V=lambda k,d:[float(v) for v in E(k,d).split(',')]
w=V('KEY','-3.4,2.2,1.5,1.2,1.2,150'); soft(*w)
w=V('REF','-.7,1.0,3.4,1.6,1.0,4'); soft(*w) if w[5]>0 else 0
# a low sun through a window that is not in the picture: bars of light on the wall
if float(E('SUN','2.2'))>0:
    l=bpy.data.lights.new('sun','SUN'); l.energy=float(E('SUN','2.2')); l.angle=math.radians(float(E('SOFT','1.2'))); l.color=(1,.93,.82); o=bpy.data.objects.new('sun',l); d=Vector(V('DIR','-1.9,1.15,1.2')); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    k=1.6/d.z; cx,cy=d.x*k,d.y*k; g=Mat('bar'); g.set(Base_Color=(.8,.8,.8),Roughness=1.0); gx,gy,gw,gh=V('WINDOW','0,0,1.5,1.05'); cx+=gx; cy+=gy; z=1.6; B=4.0
    for a in((cx-B,cy+gh/2,2*B,B),(cx-B,cy-gh/2-B,2*B,B),(cx-gw/2-B,cy-gh/2,B,gh),(cx+gw/2,cy-gh/2,B,gh)): b=box(a[0],a[1],z,a[2],a[3],.02,g.m,0); b.visible_camera=False; b.visible_glossy=False; b.visible_diffuse=False
    for i in(1,2): b=box(cx-gw/2+gw*i/3-.02,cy-gh/2,z,.04,gh,.02,g.m,0); b.visible_camera=False; b.visible_glossy=False; b.visible_diffuse=False
    b=box(cx-gw/2,cy-.02,z,gw,.04,.02,g.m,0); b.visible_camera=False; b.visible_glossy=False; b.visible_diffuse=False
cam=camera((0,0,4.0),(0,0,0),50); cam.rotation_euler=(0,0,0); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.lens=36*4.0/VW
t0=time.time(); render(OUT+'.png'); print(OUT,W,H,round(time.time()-t0),'s')
