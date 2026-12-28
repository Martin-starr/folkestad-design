"""The wall: bare steel, the same wall painted (one line of the story is left bare in every stroke), and the roller by itself with its shadow. S=1 is 2400x1500, phone 1240x2480.
   The picture is 1920x1200 stage pixels (phone 480x960), 40,100 (phone 30,100) of it outside the corner."""
import sys,os,math,time; E=os.environ.get; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy
from studio import *
import photo, coat, roller
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
S=float(E('S','.3')); SPP=int(E('SPP','24')); POR=int(E('PORTRAIT','0')); OUT=E('OUT','/tmp/flat'); COL=E('COL','#2439d6')
W,H=(1240,2480) if POR else (2400,1500); W,H=int(W*S),int(H*S)
VW=float(E('VW','.23' if POR else '2.083')); VH=VW*H/W          # metres across the picture
sc=reset(W,H,SPP,'AgX',0.0); sc.render.film_transparent=False; photo.look(E('VIEW','AgX'),E('LOOK','AgX - Medium High Contrast'),float(E('EXP','0')))
if E('VIEW'): sc.view_settings.view_transform=E('VIEW')
# --- height and cover maps
tw,th=int(E('TEX','0')) or max(1600,int(W*1.1)),0; th=int(tw*H/W); ppm=tw/(VW*1000)     # pixels per millimetre
yy,xx=np.mgrid[0:th,0:tw].astype(np.float32); X=xx/ppm; Y=yy/ppm      # millimetres from the top left
cov=np.zeros((th,tw),np.float32); hgt=np.zeros((th,tw),np.float32); N=coat.nap(th,tw,ppm,1); lowf=coat.fbm(th,tw,70*ppm,3,7); fine=coat.fbm(th,tw,9*ppm,3,21)
STR=coat.band(th,tw,3.0*ppm,41,2.3,1.0)*.62+coat.band(th,tw,1.3*ppm,43,1.7,1.0)*.38; STV=(coat.band(tw,th,3.0*ppm,41,2.3,1.0)*.62+coat.band(tw,th,1.3*ppm,43,1.7,1.0)*.38).T if '"v"' in E('PASS','') else STR
wetn=np.zeros((th,tw),np.float32); alpm=np.zeros((th,tw),np.float32); dbl=np.zeros((th,tw),np.float32); GR=[coat.streaks(th,tw,ppm,200,True),coat.streaks(th,tw,ppm,300,False) if '"v"' in E('PASS','') else None]
def pas(x0,x1,yc,hw,seed,dry=.62,end='dry',load=1.0,v=0,rope=1.0,wet=(.25,.4)):
    """one pass of the roller: from x0 to x1 (millimetres) along the way it rolls, centre yc. v=1: up and down instead of across.
       Its sides are straight, with a low rope of paint. Where it runs dry, only the tips of the fleece still print, in streaks the way it rolled"""
    global cov,hgt,wetn,alpm,dbl
    A,B,na=(Y,X,th) if v else (X,Y,tw); d=1 if x1>x0 else -1; L=abs(x1-x0); u=(A-x0)*d; wob=lambda s:(coat.noise(1,na,150*ppm,s)[0]-.5)*1.3+(coat.noise(1,na,7*ppm,s+1)[0]-.5)*.9; sh=(lambda a:a[:,None]) if v else (lambda a:a[None,:]); S_=STV if v else STR
    top=yc-hw+sh(wob(seed)); bot=yc+hw+sh(wob(seed+9)); e=np.minimum(B-top,bot-B); inside=coat.smooth(-.35,.45,e+N*.30)
    lane=(coat.noise(1,na,1,seed+3)*0+1); prof=sh(np.zeros(na)); across=coat.noise(1,(tw if v else th),26*ppm,seed+70)[0]; across=across[None,:] if v else across[:,None]      # the fleece is never equally full along its length
    pr_,ac_=GR[1 if v else 0]; pr_=np.roll(pr_,seed*137,1 if v else 0); ac_=np.roll(ac_,seed*211,1 if v else 0)
    dr=np.clip((u/L-dry)/(1-dry)-(ac_-.5)*.46,0,1)*(u/L>dry*.6) if end=='dry' else np.zeros_like(u)
    df=pr_-(-2.6+4.0*dr**.95 if end=='dry' else -9.0); body=coat.smooth(-.10,.14,df); film=coat.smooth(-.05,1.0,df)
    s0=coat.smooth(-.5,.7,u+N*.5+(coat.noise(1,(tw if v else th),30*ppm,seed+80)[0][None,:] if v else coat.noise(1,th,30*ppm,seed+80)[0][:,None])*2.2-1.1); s1=coat.smooth(-.6,.8,(L-u)+N*.5); c=inside*body*s0*s1; dbl=np.maximum(dbl,np.minimum(cov,c)*coat.smooth(0,2.5,e)) if E('OVER','1')=='1' else dbl; alpm=1-(1-alpm)*(1-c*(.62+.38*film))
    al=coat.noise(1,na,46*ppm,seed+31)[0]; rp=np.exp(-((e-1.3)/.95)**2)*(.10+.26*sh(al))+np.exp(-((e-4.4)/1.7)**2)*.07; start=np.exp(-((u-2.6)/2.2)**2)*.30; bead=np.exp(-((L-u-3)/2.6)**2)*.8*(end=='roll')
    h=c*(.42*(.45+.55*film)+.14*(lowf-.3)+(N*.75+S_*.25)*float(E('NAP','.115'))*(1+.5*dr+float(E('NAPW','0'))*np.clip((wet[0]+(wet[1]-wet[0])*np.clip(u/L,0,1)**float(E('WPOW','3'))-.45)/.5,0,1))+rp*rope*(1-dr*.7)+(start+bead)*(e>0)); q_=np.clip(u/L,0,1); wetn=wetn*(1-c)+c*(wet[0]+(wet[1]-wet[0])*q_**float(E('WPOW','3'))); hgt=np.where(c>.02,np.maximum(hgt*(1-c)+h,h*c),hgt); cov=np.maximum(cov,c)
def spatter(x,y,r0,n,seed):
    """what a loaded roller throws: fine dots around the point where it is working"""
    global cov,hgt
    r=coat.rng(seed); m=np.zeros((th,tw),np.float32)
    for _ in range(n):
        a=r.random()*6.283; q=r0*(.25+abs(r.normal(0,.55))); s=max(.16,r.lognormal(-1.05,.55)); cv2.ellipse(m,(int((x+q*math.cos(a))*ppm*16),int((y+q*math.sin(a))*ppm*16)),(max(8,int(s*ppm*16)),max(8,int(s*ppm*16*(.75+.25*r.random())))),r.random()*180,0,360,1.0,-1,cv2.LINE_AA,4)
    new=(m>cov); hgt=np.where(new&(m>.3),.45*m,hgt); cov=np.maximum(cov,m)
def run(x,y,l,w,seed):
    global cov,hgt,wetn
    cx=x+(coat.noise(th,1,60*ppm,seed)[:,0][:,None]-.5)*1.4; a=(Y-y)/l; ww=w*(.50+.50*np.clip(1-a*1.6,0,1)**1.5)*.5+np.exp(-((a-.95)/.055)**2)*w*.24; dd=(X-cx)/np.maximum(ww,.01); cap=np.where(a>.95,((a-.95)*l/(w*.52))**2,0); q=np.clip(1-dd**2-cap,0,1)*(a>-.05); m=coat.smooth(0,.12,q); hh=np.sqrt(q)*(.55+.85*np.exp(-((a-.93)/.07)**2)); cov=np.maximum(cov,m); hgt=np.maximum(hgt,hh); wetn=np.maximum(wetn,m*1.0)
E2=lambda k,d:[float(v) for v in E(k,d).split(',')]
import json
for p in json.loads(E('PASS','[]')): pas(*p[:5],**(p[5] if len(p)>5 else {}))
for p in json.loads(E('SPAT','[]')): spatter(*p)
for p in json.loads(E('RUNS','[]')): run(*p)
np.save('/tmp/cov.npy',cov) if E('KEEP') else None
txt=np.zeros((th,tw),np.float32)
if E('LINE'):
    m_=cv2.imread(os.path.join(HERE,'tex',E('LINE')+'.png'),0); im=cv2.resize(m_,(tw,th),interpolation=cv2.INTER_AREA if m_.shape[1]>tw else cv2.INTER_CUBIC)
    t_=np.asarray(im,np.float32)/255; e_=(cv2.distanceTransform((t_>.5).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((t_<=.5).astype(np.uint8),cv2.DIST_L2,5))/ppm; bleed=np.maximum(0,coat.band(th,tw,5*ppm,121)-.92)*float(E('BLEED','1.5')); 
    if E('MASKED','0')=='1':      # letters that were taped off: the bare old wall, a low lip of paint along the tape, a little creep under it
        e_=e_+(coat.fbm(th,tw,1.6*ppm,2,122)-.5)*.30-bleed; txt=coat.smooth(-.12,.16,e_); lip=np.exp(-((e_+.55)/.42)**2)*.26*(.35+.65*coat.noise(th,tw,18*ppm,125)); hgt=hgt*(1-txt)+lip; cov=cov*(1-txt); alpm=alpm*(1-txt); wetn=wetn*(1-txt); dbl=dbl*(1-txt)
    else: e_=e_+(coat.fbm(th,tw,1.6*ppm,2,122)-.5)*.35+bleed; txt=coat.smooth(-.22,.22,e_); rim=np.exp(-((e_-.75)/.6)**2)*.16*coat.noise(th,tw,22*ppm,125); hgt=hgt+txt*(.16+N*.03+rim)
cv2.imwrite(OUT+'_o.png',(cv2.GaussianBlur(dbl,(0,0),.6*ppm)*65535).astype(np.uint16)); cv2.imwrite(OUT+'_t.png',(txt*65535).astype(np.uint16)); cv2.imwrite(OUT+'_w.png',(np.clip(wetn*(1-txt*.75),0,1)*65535).astype(np.uint16)); alpha=alpm; hn=np.clip(hgt/1.6,0,1); cv2.imwrite(OUT+'_h.png',(hn*65535).astype(np.uint16)); cv2.imwrite(OUT+'_m.png',(cov*65535).astype(np.uint16)); cv2.imwrite(OUT+'_a.png',(np.maximum(alpha,np.where(alpha>0,0,cov))*(1-(txt if E('MASKED','0')=='1' else 0))*65535).astype(np.uint16))
# --- the surface
bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.scale=(VW*1.004,VH*1.004,1); m=Mat('page'); t=m.t; mpg=t.nodes.new('ShaderNodeMapping'); mpg.inputs['Scale'].default_value=(1.004,1.004,1); mpg.inputs['Location'].default_value=(-.002,-.002,0); t.links.new(m.c.outputs['UV'],mpg.inputs[0]); uv=mpg.outputs[0]
def im(f,col,inter='Cubic'):
    i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f); i.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; i.interpolation=inter; i.extension='EXTEND'; t.links.new(uv,i.inputs[0]); return i.outputs[0]
old=im(E('OLD',HERE+'/old/old-d.png'),1); M=im(OUT+'_m.png',0); Hh=im(OUT+'_h.png',0)
paintc=m.mix(m.ramp(Hh,[(.10,(0,0,0)),(.34,(1,1,1))]),srgb(E('THIN','#3a4fe0')),srgb(COL)); Ma=im(OUT+'_a.png',0); Tx=im(OUT+'_t.png',0); Wn=im(OUT+'_w.png',0); Ov=im(OUT+'_o.png',0); ov_=m.t.nodes.new('ShaderNodeMix'); ov_.data_type='RGBA'; ov_.blend_type='MULTIPLY'; m.t.links.new(m.math('MULTIPLY',Ov,float(E('OVERK','.55'))),ov_.inputs[0]); m.t.links.new(paintc,ov_.inputs[6]); ov_.inputs[7].default_value=(.62,.66,.80,1); paintc=ov_.outputs[2]; deep=m.t.nodes.new('ShaderNodeMix'); deep.data_type='RGBA'; deep.blend_type='MULTIPLY'; m.t.links.new(m.math('MULTIPLY',Wn,m.math('MULTIPLY',M,float(E('DEEP','.8')))),deep.inputs[0]); m.t.links.new(paintc,deep.inputs[6]); deep.inputs[7].default_value=(.62,.66,.78,1); paintc=deep.outputs[2]; m.t.links.new(m.math('SUBTRACT',.5,m.math('MULTIPLY',M,float(E('SPECCUT','.34')))),m.b.inputs['Specular IOR Level']); m.set(Base_Color=m.mix(Ma,old,paintc) if E('STEELH') else m.mix(Tx,m.mix(Ma,old,paintc),srgb(E('TCOL','#f6f2ea'))),Roughness=photo.mixf(m,M,.55,photo.mixf(m,Wn,.46,.10)),Coat_Weight=m.math('MULTIPLY',M,photo.mixf(m,Wn,.10,1.0)),Coat_Roughness=photo.mixf(m,Wn,.28,.02)); sn_=None
if E('STEELH'):      # the plate under it all: weld, dents, blisters. The fresh coat follows it
    sn_=t.nodes.new('ShaderNodeBump'); sn_.inputs['Strength'].default_value=1.0; sn_.inputs['Distance'].default_value=.003*float(E('SREL','1.0')); t.links.new(im(E('STEELH'),0),sn_.inputs['Height']); sn_=sn_.outputs[0]
m.bump(Hh,1.0,.0016*float(E('RELIEF','1.6')),sn_); pl.data.materials.append(m.m)
if E('SPRITE')=='1':
    sc.render.film_transparent=True; pl.is_shadow_catcher=True; [m.t.links.remove(l) for l in list(m.t.links) if l.to_socket==m.b.inputs['Normal']]
# --- roller
if E('ROLL'):
    x,y,a=E2('ROLL','0,0,0'); r=roller.make(E('RCOL',COL),phase=float(E('PHASE','0')),L=float(E('RL','.23')),q=min(1.6,max(.5,S*1.4)),handle=E('HANDLE','wood'),stamp=E('STAMP'),flip=float(E('FLIP','1'))<0); r.location=(x/1000-VW/2,VH/2-y/1000,.0004); r.rotation_euler=(0,0,math.radians(a)); r.scale=(1,float(E('FLIP','1')),1)
# --- light: a real room behind the camera, one window
photo.hdri(E('SKY','monochrome_studio_02'),float(E('SKYE','.55')),float(E('ROT','0')))
def win(cx,cy,z,w,h,e,nx=3,ny=2,gap=.10,tgt=(0,0,0),col=(1,.96,.90)):
    n=(Vector(tgt)-Vector((cx,cy,z))).normalized(); q=n.to_track_quat('-Z','Y'); 
    for i in range(nx):
        for j in range(ny):
            pw,ph=w/nx-gap,h/ny-gap; o=light((0,0,0),(0,0,-1),pw,e*pw*ph,col,ph); o.rotation_euler=q.to_euler(); o.location=Vector((cx,cy,z))+q@Vector(((i-(nx-1)/2)*w/nx,(j-(ny-1)/2)*h/ny,0))
w=E2('WIN','-2.6,1.9,2.2,2.2,1.8,70'); win(*w[:5],w[5])
w=E2('REF','-.55,.75,2.9,1.0,.9,9'); win(*w[:5],w[5],3,2,.05) if w[5]>0 else 0
if float(E('SUN','0'))>0:
    l=bpy.data.lights.new('sun','SUN'); l.energy=float(E('SUN')); l.angle=math.radians(float(E('SOFT','1.6'))); l.color=(1,.95,.87); o=bpy.data.objects.new('sun',l); d=Vector(E2('DIR','-1.5,.95,1.15')); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    z=1.4; k=z/d.z; gx,gy,gw,gh,rz=E2('WINDOW','.1,-.02,1.2,.8,0'); g=Mat('bar'); g.set(Base_Color=(.8,.8,.8),Roughness=1.0); B=5.0; rig=bpy.data.objects.new('win',None); bpy.context.collection.objects.link(rig); rig.location=(d.x*k+gx,d.y*k+gy,z); rig.rotation_euler=(0,0,math.radians(rz))
    def bar(x,y,w,h): b=box(x,y,0,w,h,.02,g.m,0); b.visible_camera=False; b.visible_glossy=False; b.visible_diffuse=False; b.parent=rig
    [bar(*q) for q in((-B,gh/2,2*B,B),(-B,-gh/2-B,2*B,B),(-gw/2-B,-gh/2,B,gh),(gw/2,-gh/2,B,gh))]
    for i in range(1,int(E('NX','3'))): bar(-gw/2+gw*i/int(E('NX','3'))-.016,-gh/2,.032,gh)
    for i in range(1,int(E('NY','2'))): bar(-gw/2,-gh/2+gh*i/int(E('NY','2'))-.016,gw,.032)
cam=camera((0,0,3.0),(0,0,0),50); cam.rotation_euler=(0,0,0); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.lens=36*3.0/VW; cam.data.clip_end=100
if E('TILE'):
    a=[float(v) for v in E('TILE').split(',')]; sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x=a[0],a[2]; sc.render.border_min_y,sc.render.border_max_y=1-a[3],1-a[1]
t0=time.time(); render(OUT+'.png'); print(OUT,W,H,round(time.time()-t0),'s')
