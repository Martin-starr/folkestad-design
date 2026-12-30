"""The tin of paint is the full stop of the headline. Seen from straight above, on a painter's cloth. LID=1: the job is done, the lid is on, the floor is painted.
   S=1 is 2400x1500 (phone 1240x2480). The picture is 1920x1200 stage pixels (phone 480x960) and starts BL,BLY outside the headline's corner."""
import sys,os,math,time,json; E=os.environ.get; sys.path.insert(0,os.path.expanduser('~/studio/render')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy, coat
from studio import *
import photo, roller
from mathutils import Vector
S=float(E('S','.3')); SPP=int(E('SPP','24')); POR=int(E('PORTRAIT','0')); OUT=E('OUT','/tmp/can'); COL=E('COL','#2f45e0'); CSS=float(E('CSS','0')) or (480 if POR else 1920); BL,BLY=[float(v) for v in E('ORG').split(',')] if E('ORG') else (30,100) if POR else (40,100)
W,H=[float(v) for v in E('SIZE').split(',')] if E('SIZE') else (1240,2480) if POR else (2400,1500); W,H=int(W*S),int(H*S); VW=float(E('VW','.42' if POR else '1.10')); VH=VW*H/W; K=VW/CSS
sc=reset(W,H,SPP,'AgX',0.0); sc.render.film_transparent=E('CUT')=='1'; sc.view_settings.view_transform=E('VIEW','Khronos PBR Neutral'); sc.view_settings.exposure=float(E('EXP','0')); sc.cycles.max_bounces=10; sc.cycles.glossy_bounces=6
V=lambda k,d:[float(v) for v in E(k,d).split(',')]
pos=lambda x,y:((x+BL-CSS/2)*K,(CSS*H/W/2-y-BLY)*K)      # stage pixels in, metres out
HERE=os.path.dirname(os.path.abspath(__file__))
# the table: a painted board
tw=min(int(E('TWMAX','99999')),max(1500,int(W*1.06))); th=int(tw*H/W); ppm=tw/(VW*1060); hb=coat.nap(th,tw,max(ppm,.6)*1.4,77)*.5+(coat.fbm(th,tw,60*ppm,4,5)-.5)*2.2+(coat.fbm(th,tw,2.2*ppm,2,8)-.5)*.6; 
if E('GROUND','canvas')=='canvas':      # a painter's dust sheet: plain weave, soft folds
    yy,xx=np.mgrid[0:th,0:tw].astype(np.float32); X_=xx/ppm; Y_=yy/ppm; p_=float(E('WEAVE','.9')); jx=(coat.fbm(th,tw,9*ppm,3,15)-.5)*1.1; jy=(coat.fbm(th,tw,9*ppm,3,16)-.5)*1.1; a_=np.sin((X_+jx)*np.pi/p_); b_=np.sin((Y_+jy)*np.pi/p_); wv_=np.maximum(np.abs(a_)*(a_*b_>0),np.abs(b_)*(a_*b_<=0)); wv_=wv_ if E('WTYPE','1')=='1' else np.where(a_*b_>0,np.abs(a_)**.6*(.50+.50*np.abs(b_)),np.abs(b_)**.6*(.50+.50*np.abs(a_)))*(.80+.40*coat.fbm(th,tw,3.2*ppm,2,19)); fd=np.zeros_like(wv_)
    for i,(an,px_,py_,ln_,am) in enumerate(json.loads(E('FOLDS','[[62,0.30,0.55,0.9,1.0],[71,0.52,0.18,0.7,0.8],[28,0.12,0.86,0.6,0.7],[118,0.44,0.80,0.5,0.6],[84,0.02,0.40,0.7,0.7]]'))):
        ca_,sa_=math.cos(math.radians(an)),math.sin(math.radians(an)); u=(X_-px_*VW*1000)*ca_+(Y_-py_*VH*1000)*sa_; v_=-(X_-px_*VW*1000)*sa_+(Y_-py_*VH*1000)*ca_+(coat.fbm(th,tw,120*ppm,3,30+i)-.5)*46; L_=ln_*VH*1000*.5; fd+=am*np.exp(-(v_/(9+6*np.abs(u)/L_))**2)*np.exp(-(u/L_)**2*1.6)*np.sign(np.sin(i*2.4+1))
    hb=wv_*float(E('WVA','.35'))+fd*float(E('FDA','5.0'))+(coat.fbm(th,tw,70*ppm,4,5)-.5)*float(E('SOFTA','4.0'))
if E('GROUND')=='steel':      # a deck plate: scanned, painted light grey, a weld through it
    DK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'old','steel-deck'+('-p' if POR else '')); hb=cv2.resize(cv2.imread(DK+'-h.png',-1).astype(np.float32)/65535*3.0,(tw,th),interpolation=cv2.INTER_AREA if tw<4000 else cv2.INTER_CUBIC)

TXT=np.zeros((th,tw),np.float32)
if E('LINE'):
    m_=cv2.imread(os.path.join(HERE,'tex',E('LINE')+'.png'),0); iw_,ih_=int(round(tw/1.06)),int(round(th/1.06)); m_=cv2.resize(m_,(iw_,ih_),interpolation=cv2.INTER_AREA if m_.shape[1]>iw_ else cv2.INTER_CUBIC); im=np.zeros((th,tw),np.uint8); oy_,ox_=(th-ih_)//2,(tw-iw_)//2; im[oy_:oy_+ih_,ox_:ox_+iw_]=m_
    t_=np.asarray(im,np.float32)/255; hd=(t_>.5).astype(np.uint8); e_=(cv2.distanceTransform(hd,cv2.DIST_L2,5)-cv2.distanceTransform(1-hd,cv2.DIST_L2,5))/ppm; e_=e_+(coat.fbm(th,tw,2.2*ppm,2,122)-.5)*.22; TXT=coat.smooth(-.10,.12,e_); bead=1-np.exp(-np.maximum(e_,0)/float(E('TEDGE','.75'))); lay=bead*float(E('TTHICK','1.1'))+(coat.fbm(th,tw,26*ppm,3,131)-.5)*float(E('TWAVE','.55'))*bead+(coat.fbm(th,tw,7*ppm,2,133)-.5)*float(E('TPEEL','.10'))*bead; lay=lay+(coat.nap(th,tw,ppm*float(E('NAPS','1.0')),91,E('NAPDIR','h')=='h')*float(E('NAPT','0'))+(coat.streaks(th,tw,ppm,93,E('NAPDIR','h')=='h')[0]*float(E('STRK','0')) if float(E('STRK','0')) else 0))*bead; PAP=np.zeros_like(TXT)
    if E('PAPER'): q_=cv2.imread(os.path.join(HERE,'tex',E('PAPER')+'.png'),0); q_=cv2.resize(q_,(iw_,ih_),interpolation=cv2.INTER_AREA).astype(np.float32)/255; PAP[oy_:oy_+ih_,ox_:ox_+iw_]=q_; hb=hb*(1-.95*PAP)+PAP*(float(E('PAPT','.30'))+hb.mean()*.95+(coat.fbm(th,tw,60*ppm,3,95)-.5)*.5); cv2.imwrite(OUT+'_p.png',(PAP*65535).astype(np.uint16))
    def onto(n_):      # a map in stage pixels, laid on the board
        q_=cv2.imread(os.path.join(HERE,'tex',n_+'.png'),0); q_=cv2.resize(q_,(iw_,ih_),interpolation=cv2.INTER_AREA if q_.shape[1]>iw_ else cv2.INTER_CUBIC).astype(np.float32)/255; o_=np.zeros((th,tw),np.float32); o_[oy_:oy_+ih_,ox_:ox_+iw_]=q_; return o_
    if E('RIDGE'): lay=lay+onto(E('RIDGE'))*float(E('RIDGEH','.6'))      # what the ends of the roller push up
    if E('THIN'): TXT=TXT*(1-onto(E('THIN'))*float(E('THINK','.97')))      # a picture in the paint: where it is light, the paint is thin
    hb=(hb+lay*TXT) if E('GROUND')=='steel' else hb*(1-float(E('TCOVER','.86'))*TXT)+lay*TXT
if E('GROUND')=='paint':
    TXT[:]=1.0; hb=coat.nap(th,tw,ppm*1.0,77)*float(E('NAPA','.10'))+(coat.fbm(th,tw,70*ppm,4,5)-.5)*float(E('SOFTA','1.6'))+(coat.fbm(th,tw,9*ppm,3,6)-.5)*float(E('PEELA','.10'))
if E('RIPPLE'):      # liquid: long slow waves, and the rings where something has just gone in. x, y in stage pixels; millimetres for the rest
    yy,xx=np.mgrid[0:th,0:tw].astype(np.float32); X_=(xx-tw/2)/ppm; Y_=(yy-th/2)/ppm; cx_r,cy_r,lm_,am_,rd_,sw_r=[float(v) for v in E('RIPPLE').split(',')]; rx_=(cx_r-CSS/2)*K*1000; ry_=(cy_r-CSS*H/W/2)*K*1000; r_=np.hypot(X_-rx_,Y_-ry_); hb=am_*np.sin(2*np.pi*r_/lm_*(1-.10*np.minimum(r_/400,1)))*np.exp(-r_/rd_)*(1-np.exp(-(r_/(lm_*.35))**2)); q=[(.0061,.0032,.4,1.0),(-.0043,.0074,2.1,.8),(.0098,-.0021,4.0,.42),(.0035,.0121,1.2,.30)]
    for a_,b_,c_,d_ in q: hb=hb+sw_r*d_*np.sin(6.2832*(a_*X_+b_*Y_)*float(E('SWELLK','.55'))+c_)
hb=hb-hb.min(); HMM=float(hb.max()); hb=hb/HMM; cv2.imwrite(OUT+'_h.png',(hb*65535).astype(np.uint16)); cv2.imwrite(OUT+'_t.png',(TXT*65535).astype(np.uint16))
bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.scale=(VW*1.6,VH*1.6,1); m=Mat('board'); i=m.t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(OUT+'_h.png'); i.image.colorspace_settings.name='Non-Color'; i.interpolation='Cubic'; mp=m.t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6/1.06,1.6/1.06,1); mp.inputs['Location'].default_value=(-(1.6/1.06-1)/2,-(1.6/1.06-1)/2,0); m.t.links.new(m.c.outputs['UV'],mp.inputs[0]); m.t.links.new(mp.outputs[0],i.inputs[0])
i2=m.t.nodes.new('ShaderNodeTexImage'); i2.image=bpy.data.images.load(OUT+'_t.png'); i2.image.colorspace_settings.name='Non-Color'; i2.interpolation='Cubic'; m.t.links.new(mp.outputs[0],i2.inputs[0]); TX=i2.outputs[0]
gc_=srgb(E('WALL','#f4efe6'))
if E('PAPER'): i4=m.t.nodes.new('ShaderNodeTexImage'); i4.image=bpy.data.images.load(OUT+'_p.png'); i4.image.colorspace_settings.name='Non-Color'; i4.interpolation='Cubic'; m.t.links.new(mp.outputs[0],i4.inputs[0]); gc_=m.mix(i4.outputs[0],gc_,srgb('#fdfcf8'))
if E('GROUND')=='steel': i3=m.t.nodes.new('ShaderNodeTexImage'); i3.image=bpy.data.images.load(DK+'.jpg'); i3.interpolation='Cubic'; m.t.links.new(mp.outputs[0],i3.inputs[0]); gc_=i3.outputs[0]
m.set(Base_Color=m.mix(TX,gc_,srgb(COL)),Roughness=photo.mixf(m,TX,.60,float(E('TROUGH','.30'))),Coat_Weight=m.math('MULTIPLY',TX,float(E('TCOAT','1.0'))),Coat_Roughness=.03); m.t.links.new(photo.mixf(m,TX,.35,.10),m.b.inputs['Specular IOR Level']); m.bump(i.outputs[0],float(E('BUMP','.5')),HMM/1000*float(E('BREAL','1.0')))
if E('CPEELT'): cb_=m.t.nodes.new('ShaderNodeBump'); cb_.inputs['Strength'].default_value=1.0; cb_.inputs['Distance'].default_value=HMM/1000*float(E('CPEELT')); m.t.links.new(i.outputs[0],cb_.inputs['Height']); m.t.links.new(cb_.outputs[0],m.b.inputs['Coat Normal'])
pl.data.materials.append(m.m)
if E('CUT')=='1': fl_=Mat('flat'); fl_.set(Base_Color=srgb(E('WALL','#fbf8f3')),Roughness=1.0); fl_.b.inputs['Specular IOR Level'].default_value=0; pl.data.materials.clear(); pl.data.materials.append(fl_.m); pl.is_shadow_catcher=True
ZS=.0
if E('SHEET'):
    cx_,cy_,sw_,rt_=V('SHEET',''); im=cv2.imread(os.path.join(HERE,'old',E('SHEETIMG','old-sheet.png'))).astype(np.float32)/255; ih,iw=im.shape[:2]; g_=im.mean(2,keepdims=True); im=g_+(im-g_)*float(E('SHSAT','.92')); im=1-(1-im)*float(E('SHINK','1')); pap=np.array(srgb('#fbf9f3')[::-1])**(1/2.2); mott=1+(coat.fbm(ih,iw,iw/600,2,3)[...,None]-.5)*.05; fl=(coat.fbm(ih,iw,iw/260,3,6)[...,None]-.5)*.035; im=np.clip((.10+.90*im)*pap*mott+fl,0,1); wsh=np.exp(-((np.abs(np.linspace(-1,1,iw))-0)/.012)**2)[None,:,None]*.12+np.exp(-((np.linspace(-1,1,ih)-.0)/.010)**2)[:,None,None]*.12; im=im*(1-wsh)+pap*wsh
    # the ring from where the can stood before
    ry,rx=np.mgrid[0:ih,0:iw].astype(np.float32); 
    for kx,ky,a0,a1,al in json.loads(E('RINGS','[[0.80,0.86,150,330,0.9]]')):
        d_=np.hypot(rx-kx*iw,ry-ky*ih)/(iw/(sw_*K*1000)); an_=np.degrees(np.arctan2(ry-ky*ih,rx-kx*iw))%360; n_=coat.fbm(ih,iw,iw/40,4,12); n2_=coat.fbm(ih,iw,iw/220,3,13); w_=1.0+2.6*n_; rg=1/(1+np.exp(np.clip((np.abs(d_-84.5)-w_*.55)/.16,-40,40)))*np.clip((n2_+.35*n_-.36)*9,0,1)*(((an_-a0)%360)<((a1-a0)%360))*(np.clip(np.minimum((an_-a0)%360,(a1-an_)%360)/16,0,1)>.10+.95*coat.fbm(ih,iw,iw/130,3,14)); im=im*(1-rg[...,None]*al)+np.array([int(COL[i:i+2],16)/255 for i in(5,3,1)],np.float32)*rg[...,None]*al
    cv2.imwrite(OUT+'_s.png',(np.clip(im,0,1)*255).astype(np.uint8)); w_m=sw_*K; h_m=w_m*ih/iw; n=420; u_=np.linspace(-.5,.5,n); U,V_=np.meshgrid(u_,u_); xs,ys=U*w_m,V_*h_m; ax,ay=pos(*V('AT','980,640')[:2]); sx,sy=pos(cx_,cy_); ra=math.radians(-rt_); lx=(ax-sx)*math.cos(-ra)-(ay-sy)*math.sin(-ra); ly=(ax-sx)*math.sin(-ra)+(ay-sy)*math.cos(-ra); rc=np.hypot(xs-lx,ys-ly); flat=np.clip((rc-.088)/.07,0,1); flat=flat*flat*(3-2*flat)
    z=.0006+flat*(.0016*np.exp(-(xs/.006)**2)*1.0+.0014*np.exp(-(ys/.006)**2)+.0022*(coat.fbm(n,n,150,3,21)-.3)); cu_=float(E('CURL','.022'))
    for qx,qy,am in json.loads(E('CURLS','[[-1,1,1.0],[1,1,0.4],[-1,-1,0.6],[1,-1,0.4]]')): dd=np.maximum(0,(qx*xs/w_m+qy*ys/h_m)-.70)/.30; z+=cu_*am*dd**2.1
    o=roller.grid_mesh('sheet',np.stack([xs,ys,z],-1),None,False); sm=Mat('print'); uv=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',vi); co_=np.stack([U+.5,V_+.5],-1).reshape(-1,2)[vi%(n*n)]; uv.data.foreach_set('uv',co_.astype(np.float32).ravel()); i2=sm.t.nodes.new('ShaderNodeTexImage'); i2.image=bpy.data.images.load(OUT+'_s.png'); i2.interpolation='Cubic'; sm.t.links.new(sm.c.outputs['UV'],i2.inputs[0]); sm.set(Base_Color=i2.outputs[0],Roughness=.72); sm.b.inputs['Specular IOR Level'].default_value=.3; o.data.materials.clear(); o.data.materials.append(sm.m); so_=o.modifiers.new('s','SOLIDIFY'); so_.thickness=.00012; o.location=(sx,sy,0); o.rotation_euler=(0,0,ra); ZS=.0008; pl_sheet=o
# the can: a turned profile, millimetres (r, z)
def lathe(prof,mat,n=360,name='can'):
    p=np.array(prof,np.float64)/1000; a=np.linspace(0,2*np.pi,n,endpoint=False); P=np.stack([p[:,0][:,None]*np.cos(a)[None],p[:,0][:,None]*np.sin(a)[None],np.repeat(p[:,1][:,None],n,1)],-1); return roller.grid_mesh(name,P,mat,True)
def arc(cx,cz,r,a0,a1,n=16): return [(cx+r*math.cos(math.radians(a)),cz+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
R=85; Zt=float(E('CANH','95')); tin=Mat('tin')
prof=[(0,1),(R-1,1),(R,2),(R,Zt-6)]+arc(R-.2,Zt-2.6,3.0,-60,200)+[(R-5.2,Zt-7.5)]+arc(R-8.2,Zt-8.0,3.0,0,-180)[::1]+arc(R-13.2,Zt-3.0,2.2,0,180)+[(R-15.4,Zt-7),(R-14,Zt-14),(R-3,Zt-19),(R-2,Zt-22),(R-2,3),(0,3)]
can=lathe(prof,tin.m); rin=R-15.4
# paint on the rim: drawn once round (angle) by along the profile (millimetres), so it can be ragged, run, and have an edge
pn_=np.array(prof,float); sl_=np.r_[0,np.cumsum(np.hypot(*np.diff(pn_,axis=0).T))]; tot=sl_[-1]; top_=sl_[int(np.argmax(pn_[:,1]))]; mw=int(E('RIMW','4096')); mh=int(mw*tot/(2*math.pi*R)); aa=np.linspace(0,360,mw,endpoint=False)[None,:]; ss=(np.linspace(0,tot,mh)[:,None]).astype(np.float32); pw_=mw/(2*math.pi*R)      # px per mm
def wrapn(cell,oc,sd): n_=coat.fbm(mh,mw+512,cell*pw_,oc,sd); rw=np.clip(np.arange(512)/512,0,1)[None,:]; n_[:,:512]=n_[:,:512]*rw+n_[:,mw:]*(1-rw); return n_[:,:mw]
n1,n2,n3=wrapn(15,2,31),wrapn(7,1,41),0; mk=np.full((mh,mw),-9,np.float32)
for a0,wd,lo,hi in json.loads(E('SMEAR','[[232,46,-30,46],[178,8,-1.4,1.6],[58,17,-2.6,1.0],[306,5,-0.4,1.7]]')):      # where, half width in mm, from how far inside to how far down the outside
    da=((aa-a0+180)%360-180)*math.pi/180*R; dr=np.zeros((1,mw),np.float32); rg_=np.random.default_rng(int(a0))
    for i in range(int(wd/3.5)): x_=rg_.uniform(-wd*.85,wd*.85); l_=rg_.uniform(.15,1)**1.6*hi*1.5; dr=np.maximum(dr,l_*np.exp(-((da-x_)/(1.1+rg_.random()*1.3))**2))
    s_=top_-ss; q_=np.clip(1-(da/(wd*(1+(n2-.5)*.35)))**2,0,1)**.5; hi_=hi*q_+dr*(q_>.02)+(n1-.5)*min(float(E('RAG','5.0')),abs(hi)*.9)*q_; lo_=lo*q_-(n2-.5)*min(float(E('RAG','5.0'))*.7,abs(lo)*.8)*q_      # + = down the outside, - = inside: a puddle that has found its own shape
    e_=np.where(q_>0,np.minimum(hi_-s_,s_-lo_),-9); stk=(coat.noise(mh,1,1.5*pw_,int(a0)+7)*.62+coat.noise(mh,1,.6*pw_,int(a0)+9)*.38); stk=np.clip((stk-.28)/.44,0,1); lim=wd*(.42+.58*stk)+(coat.noise(mh,mw,2.6*pw_,int(a0)+11)-.5)*5; e_=np.minimum(e_,(lim-np.abs(da))*.34); mk=np.maximum(mk,e_)
mk=cv2.GaussianBlur(mk,(0,0),.55*pw_); cv_=1/(1+np.exp(-np.clip(mk/.07,-40,40))); th__=np.clip(1-np.exp(-np.maximum(mk,0)/float(E('ROUND','1.1'))),0,1); cv2.imwrite(OUT+'_r.png',np.dstack([np.zeros_like(cv_),th__,cv_])[::-1].__mul__(65535).astype(np.uint16)); 
t_=tin.t; sx_=t_.nodes.new('ShaderNodeUVMap'); im_=t_.nodes.new('ShaderNodeTexImage'); im_.image=bpy.data.images.load(OUT+'_r.png'); im_.image.colorspace_settings.name='Non-Color'; im_.interpolation='Cubic'; t_.links.new(sx_.outputs[0],im_.inputs[0]); sp_=t_.nodes.new('ShaderNodeSeparateColor'); t_.links.new(im_.outputs[0],sp_.inputs[0]); K_=sp_.outputs[0]
nr,nc=len(prof),360; uv=can.data.uv_layers.new(name='UVMap'); vi=np.empty(len(can.data.loops),np.int32); can.data.loops.foreach_get('vertex_index',vi); col_=vi%nc; row_=vi//nc; uu=col_/nc; lp_=np.arange(len(vi))//4; mx_=np.zeros(lp_.max()+1); np.maximum.at(mx_,lp_,uu); uu=np.where((mx_[lp_]>.9)&(uu<.1),uu+1,uu); uv.data.foreach_set('uv',np.stack([uu,sl_[row_]/tot],-1).astype(np.float32).ravel())
tin.set(Base_Color=tin.mix(K_,srgb('#d3d6d8'),srgb(COL)),Metallic=tin.math('SUBTRACT',1.0,K_),Roughness=tin.math('SUBTRACT',.20,tin.math('MULTIPLY',K_,.08)),Coat_Weight=tin.math('MULTIPLY',K_,.8),Coat_Roughness=.03); tin.bump(sp_.outputs[1],1.0,float(E('RIMT','.0022')))
lab=Mat('label'); from PIL import Image as _I,ImageDraw as _D,ImageFont as _F
lw_,lh_=9000,int(9000*Zt*.815/(2*math.pi*R)); im_l=_I.new('RGB',(lw_,lh_),(244,239,229)); wt=_I.open(os.path.join(HERE,'tex',E('LABELF','label')+'.png')).convert('RGB'); from PIL import ImageOps as _O
# seen from above, everything on the wall is squeezed: the letters are drawn tall so they read normal
bb_=_O.invert(wt.convert('L')).point(lambda v:255 if v>30 else 0).getbbox(); wt=wt.crop(bb_); arc_=float(E('NAMEARC','42')); tw_=int(lw_*arc_/360); wt=wt.resize((tw_,int(tw_*wt.size[1]/wt.size[0]*float(E('NAMETALL','2.9')))),_I.LANCZOS); cxn=int(lw_*(((float(E('NAMEAT','303'))-float(E('TURN','20')))%360)/360)); im_l.paste(_I.fromarray((np.asarray(wt,np.float32)/255*np.array([244,239,229],np.float32)).astype(np.uint8)),(cxn-tw_//2,int(lh_*float(E('NAMEY','.515')))-wt.size[1]//2)); im_l.save(OUT+'_l.png')
n_l=361; aal=np.linspace(0,2*np.pi,n_l); PL=np.stack([np.stack([(R+.45)*np.cos(aal),(R+.45)*np.sin(aal),np.full(n_l,q_)],-1) for q_ in np.linspace(Zt*.115,Zt*.93,6)])/1000; ol=roller.grid_mesh('label',PL,lab.m); uvl=ol.data.uv_layers.new(name='UVMap'); vil=np.empty(len(ol.data.loops),np.int32); ol.data.loops.foreach_get('vertex_index',vil); uvl.data.foreach_set('uv',np.stack([(vil%n_l)/(n_l-1),(vil//n_l)/5],-1).astype(np.float32).ravel()); il_=lab.t.nodes.new('ShaderNodeTexImage'); il_.image=bpy.data.images.load(OUT+'_l.png'); il_.interpolation='Cubic'; lab.t.links.new(lab.c.outputs['UV'],il_.inputs[0]); lab.set(Base_Color=il_.outputs[0],Roughness=.5)
# the paint: level, glossy, climbing a little at the wall, a slow fold where it was poured
pm=Mat('paint'); pm.set(Base_Color=srgb(COL),Roughness=.30,Coat_Weight=float(E('PCOAT','1.0')),Coat_Roughness=float(E('PROUGH','.0'))); pm.b.inputs['Specular IOR Level'].default_value=float(E('PSPEC','.10')); lv=Zt-float(E('LEVEL','17'))
# a smooth surface drawn round and out: every bend in it is a long one, so what it mirrors bends and never breaks
nr_,na_=520,1440; u_=np.linspace(0,1,nr_); r_=(R-3)*(1-(1-u_)**1.6); a_=np.linspace(0,2*np.pi,na_,endpoint=False); RR,AA=np.meshgrid(r_,a_,indexing='ij'); X=RR*np.cos(AA); Y=RR*np.sin(AA); q_=X/(R-3); w_=Y/(R-3); wv=1.10*np.sin(1.9*q_+1.1*w_+.6)+.80*np.sin(-1.3*q_+2.3*w_+2.1)+.45*np.sin(3.1*q_+.7*w_+4.0)+.30*np.sin(1.2*q_-3.6*w_+1.0)
Z=lv+2.2*np.exp(-(R-3-RR)/float(E('MENI','2.0')))+wv*float(E('FOLD','.16')); roller.grid_mesh('paint',np.stack([X,Y,Z],-1)[::-1]/1000,pm.m,True)
# paint that ran down the wall: thick strips with a round end, each its own length
def run3d(a0,w,ln,th=2.0):      # angle in degrees, half width and length in mm
    nu,nt=90,40; U=np.linspace(0,1,nu)[:,None]; T=np.linspace(-1,1,nt)[None,:]; s=U*ln; tip=np.clip((ln-s)/(w*1.25),0,1); wd=w*(1+.55*np.exp(-s/5)-.18*np.sin(np.pi*U)+.10*np.exp(-((ln-s-w)/w)**2))*np.sqrt(np.clip(1-(1-tip)**2,0,1)); hh=th*(.62+.38*np.exp(-((ln-s-w*1.1)/(w*1.2))**2))*np.sqrt(np.clip(1-(1-np.clip((ln-s)/(w*.9),0,1))**2,0,1)); an=math.radians(a0)+T*wd/R+.012*np.sin(s/11+a0); rr=R+.2+hh*np.sqrt(np.clip(1-T**2,0,1)); roller.grid_mesh('run',np.stack([rr*np.cos(an),rr*np.sin(an),np.broadcast_to(Zt-2.2-s,an.shape)],-1)[::-1]/1000,pm.m)
for q in json.loads(E('WALLRUNS','[]')): run3d(q[0]-float(E('TURN','20')),q[1],q[2],*(q[3:4]))
if E('LID')=='1':
    lt=Mat('lid'); RL=R-15.0
    lp_=[(0,Zt-4.6),(55.2,Zt-4.6),(55.8,Zt-4.35),(56.5,Zt-3.8),(57.9,Zt-3.8),(58.6,Zt-4.35),(59.2,Zt-4.6),(RL-8.6,Zt-4.6)]+arc(RL-8.6,Zt-6.2,1.6,90,0,8)+[(RL-7.0,Zt-7.6)]+arc(RL-5.6,Zt-7.8,1.4,180,360,12)+[(RL-4.1,Zt-3.2)]+arc(RL-1.4,Zt-2.6,2.7,180,-70,22)+[(RL-1.0,Zt-9.0)]
    lid=lathe(lp_,lt.m,720,'lid'); lt.t.nodes['Principled BSDF'] if 'Principled BSDF' in lt.t.nodes else None
    sx3=lt.t.nodes.new('ShaderNodeSeparateXYZ'); lt.t.links.new(lt.c.outputs['Object'],sx3.inputs[0]); rr_=lt.math('MULTIPLY',lt.math('SQRT',lt.math('ADD',lt.math('MULTIPLY',sx3.outputs[0],sx3.outputs[0]),lt.math('MULTIPLY',sx3.outputs[1],sx3.outputs[1]))),1000)
    n1_=lt.noise(21,3,.55); n2_=lt.noise(160,2,.5); wet=lt.math('ADD',lt.math('ADD',lt.math('MULTIPLY',lt.math('SUBTRACT',n1_,.60),40),lt.math('MULTIPLY',lt.math('SUBTRACT',n2_,.5),5)),lt.math('SUBTRACT',lt.math('MULTIPLY',rr_,.55),RL*.55-3.2))      # paint has squeezed up in the groove and been touched by a thumb
    kk=lt.ramp(lt.math('ADD',lt.math('MULTIPLY',wet,.9),.5),[(.0,(0,0,0)),(1.0,(1,1,1))]); br_=lt.math('MULTIPLY',lt.math('SUBTRACT',lt.noise(9,2,.5),.5),.10)
    lt.set(Base_Color=lt.mix(kk,srgb('#d6d9db'),srgb(COL)),Metallic=lt.math('SUBTRACT',1.0,kk),Roughness=lt.math('ADD',lt.math('SUBTRACT',.235,lt.math('MULTIPLY',kk,.10)),br_),Coat_Weight=lt.math('MULTIPLY',kk,.8),Coat_Roughness=.03); lt.bump(kk,.6,.0009)
    pl_=Mat('paper'); pl_.set(Base_Color=srgb('#f6f2ea'),Roughness=.55); pl_.b.inputs['Specular IOR Level'].default_value=.3; lathe([(0,Zt-4.35),(52.6,Zt-4.35),(52.9,Zt-4.42),(52.95,Zt-4.6)],pl_.m,360,'lidpaper')
if E('WIRE','0')=='1':
    st_=Mat('wire'); st_.set(Base_Color=srgb('#c4c6c6'),Metallic=1.0,Roughness=.28); ea=math.radians(float(E('EAR','8'))-float(E('TURN','20')))
    ca_,sa_=math.cos(ea),math.sin(ea); zp=(Zt-17)/1000; dk_=Mat('hole'); dk_.set(Base_Color=(.03,.03,.03),Roughness=.6)
    for s_ in(1,-1):      # a pressed boss with a hole in it, and a rolled rim round the boss
        for r0,r1_,rd in((R-1.5,R+3.2,.0125),(R+3.0,R+5.4,.0088)): cyl(((r0+r1_)/2000*ca_*s_,(r0+r1_)/2000*sa_*s_,zp),rd,(r1_-r0)/1000,st_.m,(math.pi/2,0,ea+math.pi/2),56,.0011)
        cyl(((R+5.45)/1000*ca_*s_,(R+5.45)/1000*sa_*s_,zp),.0031,.0004,dk_.m,(math.pi/2,0,ea+math.pi/2),32,.0001)
    P_=[]
    for t in np.linspace(0,math.pi,90): u=math.cos(t); b=math.sin(t); rx=(R+9.5)*u; ry=-(R+7.5+3*b)*b; P_.append(((rx*ca_-ry*sa_)/1000,(rx*sa_+ry*ca_)/1000,(Zt-17-(Zt-25)*b**1.5)/1000))
    hook=lambda q,s_:[((R+1)/1000*ca_*s_,(R+1)/1000*sa_*s_,zp),((R+9.5)/1000*ca_*s_,(R+9.5)/1000*sa_*s_,zp)]
    P_=roller.bend([hook(0,1)[0]]+P_[:1]+[P_[4]],.0030,8)[:-1]+P_[4:-4]+roller.bend([P_[-5]]+P_[-1:]+[hook(0,-1)[0]],.0030,8)[1:]
    roller.tube(P_,.0016,st_.m)
# paint on the rim, runs down the outside, and a few drops on the board
def blob(x,y,z,rx,ry,hz,mat=pm.m,s=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=(x,y,z)); o=bpy.context.object; o.scale=(rx,ry,hz); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.materials.append(mat); return o
r=np.random.default_rng(4)
x0,y0=pos(*V('AT','980,640')[:2]); CMX,CMY=(x0+V('CAMD','0,0')[0],y0+V('CAMD','0,0')[1]) if E('CAMD') else (0.0,0.0); CMX,CMY=V('CAM','') if E('CAM') else (CMX,CMY); rot=math.radians(float(E('TURN','20')))
e=parent([o for o in bpy.data.objects if o.type in('MESH','CURVE') and o!=pl and o.name!='sheet'],'canrig'); e.location=(x0,y0,ZS); e.rotation_euler=(0,0,rot)
for dx,dy,rad in json.loads(E('DROPS','[[128,86,7],[150,60,3.2],[118,112,2.4]]')): blob(x0+dx/1000,y0-dy/1000,.0,rad/1000,rad/1000*.96,rad/1000*.32)
def spill(name,shapes,z0,seed,hmax=1.5,res=float(E('SPR','.22'))):
    """shapes: circles [x,y,r] in millimetres from the can's centre, y down as in css. They melt together"""
    a_=np.array([[q[0],q[1],q[2]] for q in shapes],float); x0_,x1_=(a_[:,0]-a_[:,2]).min()-6,(a_[:,0]+a_[:,2]).max()+6; y0_,y1_=(a_[:,1]-a_[:,2]).min()-6,(a_[:,1]+a_[:,2]).max()+6; r_s=max(res,max(x1_-x0_,y1_-y0_)/900); xs_=np.arange(x0_,x1_,r_s); ys_=np.arange(y0_,y1_,r_s); GX,GY=np.meshgrid(xs_,ys_); f_=np.zeros_like(GX)
    for x_,y_,r_ in a_: f_+=np.exp(-((GX-x_)**2+(GY-y_)**2)/(r_*.78)**2*1.0)
    n_=coat.fbm(GX.shape[0],GX.shape[1],26/r_s,3,seed)-.5; m_=((f_+n_*.13)>.36).astype(np.uint8)
    if not m_.any(): return
    e_=cv2.distanceTransform(m_,cv2.DIST_L2,5)*r_s-cv2.distanceTransform(1-m_,cv2.DIST_L2,5)*r_s; e_=cv2.GaussianBlur(e_.astype(np.float32),(0,0),.5/r_s); h_=np.where(e_>0,hmax*(1-np.exp(-np.maximum(e_,0)/float(E('SPE','2.4')))),-1.2*np.minimum(1,-e_/.5)); roller.grid_mesh(name,np.stack([x0+GX/1000,y0-GY/1000,z0+h_/1000],-1)[::-1],pm.m)
for k_,q in enumerate(json.loads(E('SPILLS','[]'))): spill('spill%d'%k_,q[1],q[0]/1000,50+k_,q[2] if len(q)>2 else 1.5)
if E('LETTERS'):      # words cut from plate steel, lying on the cloth. PAINT=1: the roller has been over them
    from letters_scene import letters; letters(E,pos,K,pm.m,COL,blob)
if E('POOL'):      # wet paint from close by: slow folds, as when it has just been stirred. wave length, height and turn in millimetres and degrees; quiet where the words stand
    lm_,am_,tu_,seed_,qy_=[float(v) for v in E('POOL').split(',')]; nx_,ny_=(1300,820) if not POR else (820,1300); gx_=np.linspace(-.54,.54,nx_)*VW*1000; gy_=np.linspace(.54,-.54,ny_)*VH*1000; GX_,GY_=np.meshgrid(gx_,gy_); c_,s_=math.cos(math.radians(tu_)),math.sin(math.radians(tu_)); a_=GX_*c_+GY_*s_; b_=-GX_*s_+GY_*c_; L_=lm_
    w_=.42*L_*np.sin(b_/L_*2.1+seed_)+.30*L_*np.sin(b_/L_*3.7+a_/L_*.9+seed_*2.3)+.16*L_*np.sin(b_/L_*6.1-a_/L_*1.7+seed_*.7); q_=np.sin((a_+w_)/L_*2*np.pi)*.5+.5; f_=q_**1.35+.34*(np.sin((a_*1.7+w_*1.4+b_*.5)/L_*2*np.pi+1.3)*.5+.5)**2; am2=.35+.65*(.5+.5*np.sin(a_/L_*1.1+b_/L_*.8+seed_*1.9)); v_=(gy_[0]-GY_)/(gy_[0]-gy_[-1]); v_,qy_=(v_,qy_) if qy_>0 else (1-v_,-qy_); calm_=1-coat.smooth(qy_-.22,qy_+.12,v_)*.86
    roller.grid_mesh('keep-pool',np.stack([GX_,GY_,am_*f_*am2*calm_],-1)/1000,pm.m,False); pl.hide_render=True
if E('CALMP'):      # wet paint that has come to rest: a long slow swell and the rings of the last drop. Tenths of a millimetre, or it looks like cloth. stage x, y of the drop; ring length, height, reach, how far the first ring has come; swell height and length (mm)
    cx_c,cy_c,lr_,ar_,dr_,rm_,as_,ls_=[float(v) for v in E('CALMP').split(',')]; nx_,ny_=(2000,1260) if not POR else (1000,2000); gx_=np.linspace(-.54,.54,nx_)*VW*1000; gy_=np.linspace(.54,-.54,ny_)*VH*1000; GX_,GY_=np.meshgrid(gx_,gy_); px_,py_=pos(cx_c,cy_c); r_=np.hypot(GX_-px_*1000,GY_-py_*1000); sp_=(gx_[1]-gx_[0]); sw_=(coat.fbm(ny_,nx_,ls_/sp_,2,41)-.5)*2+(coat.fbm(ny_,nx_,ls_*.42/sp_,2,47)-.5)*.5
    rg_=np.cos(2*np.pi*(r_-rm_)/lr_*(1+.10*np.clip(1-r_/rm_,0,1)))*np.exp(-np.abs(r_-rm_*.62)/dr_)*coat.smooth(rm_+lr_*1.3,rm_-lr_*.4,r_)*np.clip(r_/lr_,.55,1); roller.grid_mesh('keep-pool',np.stack([GX_,GY_,as_*sw_+ar_*rg_],-1)/1000,pm.m,False); pl.hide_render=True
if E('PLATE'):      # the story painted on a ship's plate that lies on the cloth
    import plate_scene; plate_scene.make(E,pos,K,W,H,VW,VH,CSS,BL,BLY,float(E('CAMZ','3.2')),(CMX,CMY),COL,blob,pm.m,OUT)
if E('ROLL2'):      # the roller: css x, y of the middle of the fleece, its length in css pixels, turn in degrees, side (1: handle to the right)
    import roller2; rx,ry,rl,ra,rs_=V('ROLL2',''); RS=rl*K/.23; o=roller2.make(color=E('RCOL',COL),stamp=E('STAMP','folkestad'),phase=float(E('PHASE','0')),count=int(E('FIBRES','150000')),side=int(rs_),nap_only=E('NAPONLY')=='1',**json.loads(E('RKW','{}'))); X_r,Y_r=pos(rx,ry); o.location=(X_r,Y_r,float(E('RZ','0'))/1000); o.scale=(RS,)*3; o.rotation_euler=(0,0,o.rotation_euler[2]+math.radians(-ra))
photo.hdri(E('SKY','monochrome_studio_02'),float(E('SKYE','.45')),float(E('ROT','0')))
# the room only shows in shiny things; everything matte gets an even light, so there is one shadow and not three
_n=sc.world.node_tree; _bg=[q for q in _n.nodes if q.type=='BACKGROUND'][0]; _o=[q for q in _n.nodes if q.type=='OUTPUT_WORLD'][0]; _b2=_n.nodes.new('ShaderNodeBackground'); _b2.inputs[0].default_value=(1,.985,.955,1); _b2.inputs[1].default_value=float(E('FILL','.62')); _lp=_n.nodes.new('ShaderNodeLightPath'); _mx=_n.nodes.new('ShaderNodeMixShader'); _n.links.new(_lp.outputs['Is Glossy Ray'],_mx.inputs[0]); _n.links.new(_b2.outputs[0],_mx.inputs[1]); _b3=_n.nodes.new('ShaderNodeBackground'); _b3.inputs[0].default_value=(1,.99,.97,1); _b3.inputs[1].default_value=float(E('GLOSS','.16')); _ad=_n.nodes.new('ShaderNodeAddShader'); _n.links.new(_bg.outputs[0],_ad.inputs[0]); _n.links.new(_b3.outputs[0],_ad.inputs[1]); _n.links.new(_ad.outputs[0],_mx.inputs[2]); _n.links.new(_mx.outputs[0],_o.inputs[0])
def soft(cx,cy,z,w,h,e,col=(1,.96,.90),tgt=(0,0,0)): return light((cx,cy,z),tgt,w,e*w*h,col,h)
w=V('KEY','-3.0,2.0,1.6,1.4,1.4,60'); soft(*w)
for g_ in json.loads(E('GLINT','[]')): o=soft(*g_); o.visible_diffuse=False      # windows that only the metal sees
# a window straight above, only to be seen in the paint: exactly where the mirror looks
def win(cx,cy,z,w,h,e,nx,ny,gap,col=(1,.97,.92),rot=0.0):
    c_,s_=math.cos(rot),math.sin(rot)
    for i in range(nx):
        for j in range(ny): pw,ph=w/nx-gap,h/ny-gap; a_,b_=(i-(nx-1)/2)*w/nx,(j-(ny-1)/2)*h/ny; X_=cx+a_*c_-b_*s_; Y_=cy+a_*s_+b_*c_; o=light((X_,Y_,z),(X_,Y_,0),pw,e*pw*ph*(1-float(E('TGRAD','0'))*((ny-1-j)*.8+i*.35)/max(1,ny-1)),col,ph); o.rotation_euler=(0,0,rot); o.visible_diffuse=False
if E('MIRROR'):
    mx_,my_,mw_,mr_,me_=V('MIRROR',''); D_=float(E('CAMZ','3.2')); k_=2*D_/(D_-(Zt-17)/1000); iw_,ih_=(393,900) if POR else (1440,1260); bpy.ops.mesh.primitive_plane_add(size=1,location=(2*x0-CMX+mx_*K*k_,2*y0-CMY-my_*K*k_,D_)); q=bpy.context.object; q.name='mirror'; q.scale=(mw_*K*k_,mw_*K*k_*ih_/iw_,1); q.rotation_euler=(0,0,math.radians(-mr_)); fm=bpy.data.materials.new('fresh'); fm.use_nodes=True; t_=fm.node_tree; t_.nodes.clear(); o_=t_.nodes.new('ShaderNodeOutputMaterial'); em=t_.nodes.new('ShaderNodeEmission'); i_=t_.nodes.new('ShaderNodeTexImage'); i_.image=bpy.data.images.load(os.path.join(HERE,'tex',E('FRESH','new-en-d.png'))); i_.interpolation='Cubic'; t_.links.new(i_.outputs[0],em.inputs[0]); em.inputs[1].default_value=me_; t_.links.new(em.outputs[0],o_.inputs[0]); q.data.materials.append(fm); q.visible_camera=False; q.visible_diffuse=False; q.visible_shadow=False; q.visible_transmission=False
w=V('REF','-.055,.075,.17,.23,60'); w[4]>0 and win(2*x0-CMX+w[0],2*y0-CMY+w[1],float(E('CAMZ','3.2')),w[2],w[3],w[4],2,3,.014)
for q in json.loads(E('TREF','[]')):      # a window that only the wet letters see: css x, y, width, height, strength, panes across and down
    px_,py_=pos(q[0],q[1]); win(2*px_-CMX,2*py_-CMY,float(E('CAMZ','3.2')),2*q[2]*K,2*q[3]*K,q[4],q[5],q[6],float(E('TGAP','.02')),rot=math.radians(-q[7]) if len(q)>7 else 0.0)
if float(E('SUN','2.4'))>0:
    l=bpy.data.lights.new('sun','SUN'); l.energy=float(E('SUN','2.4')); l.angle=math.radians(float(E('SOFT','1.0'))); l.color=(1,.95,.87); o=bpy.data.objects.new('sun',l); d=Vector(V('DIR','-1.5,.95,1.15')); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    z=1.2; k=z/d.z; gx,gy,gw,gh=V('WINDOW','.1,-.02,.95,.62'); cx,cy=d.x*k+gx,d.y*k+gy; g=Mat('bar'); g.set(Base_Color=(.8,.8,.8),Roughness=1.0); B=4.0
    WR=math.radians(float(E('WROT','0')))
    def bar(*a):
        b=box(a[0],a[1],z,a[2],a[3],.02,g.m,0)
        if WR: v_=b.location-Vector((cx,cy,0)); b.location=(cx+v_.x*math.cos(WR)-v_.y*math.sin(WR),cy+v_.x*math.sin(WR)+v_.y*math.cos(WR),b.location.z); b.rotation_euler=(0,0,WR)
        b.visible_camera=False; b.visible_glossy=False; b.visible_diffuse=False
    for a in((cx-B,cy+gh/2,2*B,B),(cx-B,cy-gh/2-B,2*B,B),(cx-gw/2-B,cy-gh/2,B,gh),(cx+gw/2,cy-gh/2,B,gh)): bar(*a)
    for i in range(1,int(E('NX','2'))): bar(cx-gw/2+gw*i/int(E('NX','2'))-.012,cy-gh/2,.024,gh)
    if E('NY','1')=='1': bar(cx-gw/2,cy-.012,gw,.024)
D=float(E('CAMZ','3.2')); cam=camera((CMX,CMY,D),(CMX,CMY,0),50); cam.rotation_euler=(0,0,0); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.lens=36*D/VW; cam.data.shift_x=-CMX/VW; cam.data.shift_y=-CMY/VW
if E('TILE'):
    a=[float(v) for v in E('TILE').split(',')]; sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x=a[0],a[2]; sc.render.border_min_y,sc.render.border_max_y=1-a[3],1-a[1]
if E('PHONE'):      # a telephone on the table: a rounded slab, metal all round, black glass on top. The screen is cut out afterwards, so the page in it can move
    pw,ph,pz,pr=71.6,148.0,8.0,11.6; nA=26
    def ring(d,z):
        w,h,r=pw/2-d,ph/2-d,max(.4,pr-d); q=[]
        for cx,cy,a0 in((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)): q+=[(cx+r*math.cos(math.radians(a0+90*i/(nA-1))),cy+r*math.sin(math.radians(a0+90*i/(nA-1))),z) for i in range(nA)]
        out=[]      # more points on the straight sides, so the light runs evenly
        for i in range(len(q)):
            a,b=np.array(q[i]),np.array(q[(i+1)%len(q)]); n_=30 if (i+1)%nA==0 else 1; out+=[a+(b-a)*j/n_ for j in range(n_)]
        return np.array(out)/1000
    fm_=Mat('frame'); fm_.set(Base_Color=srgb(E('PHCOL','#3a3b40')),Metallic=1.0,Roughness=.26); gm_=Mat('glass'); gm_.set(Base_Color=(.004,.004,.005),Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.02); gm_.b.inputs['Specular IOR Level'].default_value=.35
    body=roller.grid_mesh('phone',np.stack([ring(*q) for q in((2.6,.05),(1.2,.35),(.35,1.2),(.02,2.4),(0,4.0),(.02,5.6),(.35,6.9),(.75,7.45),(1.15,7.72),(1.35,7.78),(1.45,7.60))]),fm_.m,True); gl_=roller.grid_mesh('phone-glass',np.stack([ring(*q) for q in((1.45,7.55),(1.5,7.80),(1.75,7.98),(2.3,8.06),(3.4,8.08),(12,8.08),(24,8.08),(35.4,8.08))]),gm_.m,True)
    for by,bl in((34,16),(12,9.5),(-1.5,9.5)): b_=box(pw/2000-.0009 if by==34 else -pw/2000-.0006,(by-bl/2)/1000,.0032,.0015,bl/1000,.0024,fm_.m,.0005); b_.name='phone-key'; b_.parent=body
    gl_.parent=body; body.location=(x0,y0,.0); PH_=[body,gl_]+[o for o in bpy.data.objects if o.name.startswith('phone-key')]
if E('HIDE')=='can': [setattr(o,'hide_render',True) for o in bpy.data.objects if o.type in('MESH','CURVE') and o not in(pl,) and o.name!='sheet' and o.name!='mirror' and not o.name.startswith('Cube') and not o.name.startswith('box') and not o.name.startswith('phone') and not o.name.startswith('keep')]
t0=time.time(); render(OUT+'.png'); print(OUT,W,H,round(time.time()-t0),'s')
