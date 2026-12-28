"""An open paint can seen from straight above: the full stop. S=1 is 2400x1500. CSS pixels place the can."""
import sys,os,math,time,json; E=os.environ.get; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy, coat
from studio import *
import photo, roller
from mathutils import Vector
S=float(E('S','.3')); SPP=int(E('SPP','24')); POR=int(E('PORTRAIT','0')); OUT=E('OUT','/tmp/can'); COL=E('COL','#2f45e0'); CSS=393 if POR else 1440
W,H=(1240,2688) if POR else (2400,1500); W,H=int(W*S),int(H*S); VW=float(E('VW','.42' if POR else '1.10')); VH=VW*H/W; K=VW/CSS
sc=reset(W,H,SPP,'AgX',0.0); sc.render.film_transparent=False; sc.view_settings.view_transform=E('VIEW','Khronos PBR Neutral'); sc.view_settings.exposure=float(E('EXP','0')); sc.cycles.max_bounces=10; sc.cycles.glossy_bounces=6
V=lambda k,d:[float(v) for v in E(k,d).split(',')]
pos=lambda x,y:((x-CSS/2)*K,(CSS*H/W/2-y)*K)
# the table: a painted board
tw=max(1500,int(W*1.0)); th=int(tw*H/W); ppm=tw/(VW*1000); hb=coat.nap(th,tw,max(ppm,.6)*1.4,77)*.5+(coat.fbm(th,tw,60*ppm,4,5)-.5)*2.2+(coat.fbm(th,tw,2.2*ppm,2,8)-.5)*.6; hb=(hb-hb.min())/(hb.max()-hb.min()); cv2.imwrite(OUT+'_h.png',(hb*65535).astype(np.uint16))
bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.scale=(VW*1.6,VH*1.6,1); m=Mat('board'); i=m.t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(OUT+'_h.png'); i.image.colorspace_settings.name='Non-Color'; i.interpolation='Cubic'; mp=m.t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,1); mp.inputs['Location'].default_value=(-.3,-.3,0); m.t.links.new(m.c.outputs['UV'],mp.inputs[0]); m.t.links.new(mp.outputs[0],i.inputs[0])
m.set(Base_Color=srgb(E('WALL','#f4efe6')),Roughness=.55); m.bump(i.outputs[0],float(E('BUMP','.5')),.0016); pl.data.materials.append(m.m)
# the can: a turned profile, millimetres (r, z)
def lathe(prof,mat,n=360,name='can'):
    p=np.array(prof,np.float64)/1000; a=np.linspace(0,2*np.pi,n,endpoint=False); P=np.stack([p[:,0][:,None]*np.cos(a)[None],p[:,0][:,None]*np.sin(a)[None],np.repeat(p[:,1][:,None],n,1)],-1); return roller.grid_mesh(name,P,mat,True)
def arc(cx,cz,r,a0,a1,n=16): return [(cx+r*math.cos(math.radians(a)),cz+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
R=85; Zt=float(E('CANH','95')); tin=Mat('tin'); tin.set(Base_Color=srgb('#d8dadb'),Metallic=1.0,Roughness=.16); tin.bump(tin.noise(120,3,.6),.04,.0006)
prof=[(0,1),(R-1,1),(R,2),(R,Zt-6)]+arc(R-.2,Zt-2.6,3.0,-60,200)+[(R-5.2,Zt-7.5)]+arc(R-8.2,Zt-8.0,3.0,0,-180)[::1]+arc(R-13.2,Zt-3.0,2.2,0,180)+[(R-15.4,Zt-7),(R-14,Zt-14),(R-3,Zt-19),(R-2,Zt-22),(R-2,3),(0,3)]
can=lathe(prof,tin.m); rin=R-15.4
lab=Mat('label'); lab.set(Base_Color=srgb('#2d2a23'),Roughness=.4); lathe([(R+.4,8),(R+.4,Zt-14)],lab.m,name='label')
# the paint: level, glossy, climbing a little at the wall, a slow fold where it was poured
pm=Mat('paint'); pm.set(Base_Color=srgb(COL),Roughness=.10,Coat_Weight=float(E('PCOAT','.6')),Coat_Roughness=.015); lv=Zt-float(E('LEVEL','17')); n=700; g=np.linspace(-1,1,n); gx,gy=np.meshgrid(g,g); rr=np.hypot(gx,gy); q=np.minimum(1,1/np.maximum(rr,1e-6)*np.maximum(np.abs(gx),np.abs(gy))); X=gx*q*(R-3)/1000; Y=gy*q*(R-3)/1000; r_=np.hypot(X,Y)*1000; th_=np.arctan2(Y,X)
wv=(coat.fbm(n,n,330,2,5)-.5)*1.1+.30*np.sin(r_*.085+th_*1.0+coat.fbm(n,n,300,2,9)*4)*np.exp(-((r_-30)/26)**2); Z=(lv+2.2*np.exp(-(R-3-r_)/2.6)+wv*float(E('FOLD','.16')))/1000; roller.grid_mesh('paint',np.stack([X,Y,Z],-1),pm.m)
# paint on the rim, runs down the outside, and a few drops on the board
def blob(x,y,z,rx,ry,hz,mat=pm.m,s=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=(x,y,z)); o=bpy.context.object; o.scale=(rx,ry,hz); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.materials.append(mat); return o
r=np.random.default_rng(4); parts=[]
for a,w in((-62,24),(-28,10),(140,14)):
    A=np.radians(np.linspace(a-w,a+w,60)); prof_=arc(R-.2,Zt-2.6,3.5,-70,200,20); P=[]
    for t,aa in enumerate(A):
        k=math.sin(math.pi*t/59)**.5; P.append([((R-.2+(p[0]-(R-.2))*(1+.0*k)*(.86+.18*k))/1000*math.cos(aa),(R-.2+(p[0]-(R-.2))*(.86+.18*k))/1000*math.sin(aa),(Zt-2.6+(p[1]-(Zt-2.6))*(.86+.18*k))/1000) for p in prof_])
    parts.append(roller.grid_mesh('lip',np.array(P),pm.m))
x0,y0=pos(*V('AT','980,640')[:2]); rot=math.radians(float(E('TURN','20')))
e=parent([o for o in bpy.data.objects if o.type=='MESH' and o!=pl],'canrig'); e.location=(x0,y0,0); e.rotation_euler=(0,0,rot)
for dx,dy,rad in json.loads(E('DROPS','[[128,86,7],[150,60,3.2],[118,112,2.4]]')): blob(x0+dx/1000,y0-dy/1000,.0,rad/1000,rad/1000*.96,rad/1000*.32)
photo.hdri(E('SKY','monochrome_studio_02'),float(E('SKYE','.45')),float(E('ROT','0')))
# the room only shows in shiny things; everything matte gets an even light, so there is one shadow and not three
_n=sc.world.node_tree; _bg=[q for q in _n.nodes if q.type=='BACKGROUND'][0]; _o=[q for q in _n.nodes if q.type=='OUTPUT_WORLD'][0]; _b2=_n.nodes.new('ShaderNodeBackground'); _b2.inputs[0].default_value=(1,.985,.955,1); _b2.inputs[1].default_value=float(E('FILL','.62')); _lp=_n.nodes.new('ShaderNodeLightPath'); _mx=_n.nodes.new('ShaderNodeMixShader'); _n.links.new(_lp.outputs['Is Glossy Ray'],_mx.inputs[0]); _n.links.new(_b2.outputs[0],_mx.inputs[1]); _b3=_n.nodes.new('ShaderNodeBackground'); _b3.inputs[0].default_value=(1,.99,.97,1); _b3.inputs[1].default_value=float(E('GLOSS','.16')); _ad=_n.nodes.new('ShaderNodeAddShader'); _n.links.new(_bg.outputs[0],_ad.inputs[0]); _n.links.new(_b3.outputs[0],_ad.inputs[1]); _n.links.new(_ad.outputs[0],_mx.inputs[2]); _n.links.new(_mx.outputs[0],_o.inputs[0])
def soft(cx,cy,z,w,h,e,col=(1,.96,.90),tgt=(0,0,0)): return light((cx,cy,z),tgt,w,e*w*h,col,h)
w=V('KEY','-3.0,2.0,1.6,1.4,1.4,60'); soft(*w)
# a window straight above, only to be seen in the paint: exactly where the mirror looks
def win(cx,cy,z,w,h,e,nx,ny,gap,col=(1,.97,.92)):
    for i in range(nx):
        for j in range(ny): pw,ph=w/nx-gap,h/ny-gap; o=light((cx+(i-(nx-1)/2)*w/nx,cy+(j-(ny-1)/2)*h/ny,z),(cx+(i-(nx-1)/2)*w/nx,cy+(j-(ny-1)/2)*h/ny,0),pw,e*pw*ph,col,ph); o.visible_diffuse=False
w=V('REF','-.055,.075,.17,.23,60'); win(2*x0+w[0],2*y0+w[1],float(E('CAMZ','3.2')),w[2],w[3],w[4],2,3,.014)
if float(E('SUN','2.4'))>0:
    l=bpy.data.lights.new('sun','SUN'); l.energy=float(E('SUN','2.4')); l.angle=math.radians(float(E('SOFT','1.0'))); l.color=(1,.95,.87); o=bpy.data.objects.new('sun',l); d=Vector(V('DIR','-1.5,.95,1.15')); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    z=1.2; k=z/d.z; gx,gy,gw,gh=V('WINDOW','.1,-.02,.95,.62'); cx,cy=d.x*k+gx,d.y*k+gy; g=Mat('bar'); g.set(Base_Color=(.8,.8,.8),Roughness=1.0); B=4.0
    def bar(*a): b=box(a[0],a[1],z,a[2],a[3],.02,g.m,0); b.visible_camera=False; b.visible_glossy=False; b.visible_diffuse=False
    for a in((cx-B,cy+gh/2,2*B,B),(cx-B,cy-gh/2-B,2*B,B),(cx-gw/2-B,cy-gh/2,B,gh),(cx+gw/2,cy-gh/2,B,gh)): bar(*a)
    for i in range(1,int(E('NX','2'))): bar(cx-gw/2+gw*i/int(E('NX','2'))-.012,cy-gh/2,.024,gh)
    if E('NY','1')=='1': bar(cx-gw/2,cy-.012,gw,.024)
D=float(E('CAMZ','3.2')); cam=camera((0,0,D),(0,0,0),50); cam.rotation_euler=(0,0,0); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.lens=36*D/VW
if E('TILE'):
    a=[float(v) for v in E('TILE').split(',')]; sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x=a[0],a[2]; sc.render.border_min_y,sc.render.border_max_y=1-a[3],1-a[1]
t0=time.time(); render(OUT+'.png'); print(OUT,W,H,round(time.time()-t0),'s')
