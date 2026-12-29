"""The story on a ship's plate that lies on the painter's cloth: blasted, primed dark grey, the words masked so the bare steel shows. PAINT=1: the roller has laid its topcoat over it, a stroke for every line, and the letters are still steel.
   Everything is drawn in the picture's own pixels and laid on the plate from where the camera stands, so it fits the page to the pixel."""
import json,os,math,numpy as np,cv2,bpy,coat
from studio import *
import photo
HERE=os.path.dirname(os.path.abspath(__file__)); sm=coat.smooth
def lin(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)
DOT=os.environ.get('DROPDOT','0')!='1'
def letters_mask(js,w,h,q,ox,oy,ss=2):
    m=np.zeros((h*ss,w*ss),np.uint8); f=lambda r:np.rint((np.asarray(r,np.float64)+[ox,oy])*q*ss*16).astype(np.int32).reshape(-1,1,2)
    for rings in js['pieces']: t=np.zeros_like(m); cv2.fillPoly(t,[f(r) for r in rings],255,cv2.LINE_AA,4); m=np.maximum(m,t)
    for x,y,R,k in js['dots']:
        if k=='steel' or DOT: cv2.circle(m,(int(round((x+ox)*q*ss*16)),int(round((y+oy)*q*ss*16))),int(round(R*q*ss*16)),255,-1,cv2.LINE_AA,4)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def make(E,pos,K,W,H,VW,VH,CSS,BL,BLY,D,CM,COL,blob,paint,OUT):
    js=json.load(open(f'{HERE}/type/{E("PLATE")}.json')); P=E('PORTRAIT','0')!='0'; wet=E('PAINT')=='1'; q=W/CSS; mm=K*1000; ppm=q/mm      # q: picture pixels per stage pixel, ppm: per millimetre
    h,w=H,W; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=xx/q-BL; Y=yy/q-BLY      # stage pixels, 0,0 is the corner of the words' stage
    x0,y0,x1,y1=[float(v) for v in E('PBOX','14,-24,1426,824').split(',')]; T=float(E('PT','10'))/1000
    L=letters_mask(js,w,h,q,BL,BLY); d=cv2.distanceTransform((L>.5).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((L<=.5).astype(np.uint8),cv2.DIST_L2,5); d=d/ppm      # mm, + inside the letters
    n=lambda c,o,s,**k:coat.fbm(h,w,c*ppm,o,s,**k)
    # bare steel, blasted: pale, dead even, a grain you see and hardly feel
    sc=cv2.imread(f'{photo.MATS}/Metal052C/Metal052C_4K-JPG_Color.jpg').astype(np.float32)/255; sz=360*ppm; u=((xx/sz+.13)%1*4096).astype(np.float32); v=((yy/sz+.41)%1*4096).astype(np.float32); st=cv2.remap(cv2.GaussianBlur(sc,(0,0),max(.1,4096/sz*.4)),u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[...,::-1]; g=st@np.array([.3,.6,.1],np.float32); g=g/np.median(g)
    grit=coat.band(h,w,max(1.3,.9*ppm),5); cl=n(70,4,21); ln_=coat.noise(h,w,max(1.2,.22*ppm),23,sx=170,sy=1.0)*.45+coat.noise(h,w,max(1.4,.7*ppm),24,sx=90,sy=1.0)*.35+coat.noise(h,w,3.2*ppm,25,sx=60,sy=1.0)*.20; ln_=(ln_-ln_.mean())/ln_.std(); steel=lin(E('STC','#d9dcde'))[None,None]*(1+(g-1)*float(E('STG','.22'))+(cl-.5)*.05+ln_*float(E('STL','.055')))[...,None]
    # primer: matt, sprayed in passes, a little dust in it
    pr=lin(E('PRC','#4c5053'))[None,None]*(1+(n(120,4,31)-.5)*.16+(coat.noise(h,1,60*ppm,33)-.5)*.05+coat.band(h,w,max(1.3,1.6*ppm),35)*.030)[...,None]
    if E('PTAG'):
        from PIL import Image,ImageDraw,ImageFont
        tx,ta,tb,tz=E('PTAG').split('|'); tx='\u200a'.join(tx); fz=int(float(tz)*q*2); f_=ImageFont.truetype(HERE+'/tex/Manrope-800.ttf',fz); im=Image.new('L',(int(f_.getlength(tx))+20,int(fz*1.5)),0); ImageDraw.Draw(im).text((10,fz*.15),tx,255,font=f_); im=im.rotate(-90,expand=True).resize((int(fz*1.5/2),int((f_.getlength(tx)+20)/2)),Image.LANCZOS); a_=np.asarray(im,np.float32)/255; ix,iy=int((float(ta)+BL)*q),int((float(tb)+BLY)*q); tg=np.zeros((h,w),np.float32); a_=a_[:max(0,h-iy),:max(0,w-ix)]; tg[iy:iy+a_.shape[0],ix:ix+a_.shape[1]]=a_; tg=tg*sm(.18,.42,n(.8,2,47)); pr=pr*(1-tg[...,None]*.62)+lin('#e4e2dc')[None,None]*tg[...,None]*.62
    kP=sm(.10,-.12,d+(n(1.6,2,41)-.5)*.10)                      # 1 where there is primer
    col=steel*(1-kP[...,None])+pr*kP[...,None]; met=float(E('STM','.85'))*(1-kP); rou=(float(E('STR','.34'))+ln_*.02)*(1-kP)+.58*kP+(cl-.5)*.05+grit*.015; bare=1-kP; cw=np.zeros_like(kP); hh=kP*.10+grit*.012+coat.band(h,w,max(1.3,2.0*ppm),36)*kP*.012+(1-kP)*ln_*.0016
    if wet:
        Yl=json.loads(E('LANES','[-60,207,400,609,870]')); A=np.full((h,w),-99,np.float32)      # inside of the strokes, mm
        # a roller lands in a straight, grainy line and lifts off dry: streaks along the way it goes. z: how much is covered, G: the grain that decides where
        st_=lambda a:(a-a.mean())/a.std(); s1=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1)); nz=lambda c,s:coat.noise(*((1,w) if P else (h,1)),c*ppm,s); al=dict(sx=1.0,sy=7.0) if P else dict(sx=7.0,sy=1.0); al2=dict(sx=1.0,sy=2.2) if P else dict(sx=2.2,sy=1.0)
        G=st_(st_(n(.95,3,33,**al))*.80+st_(n(1.8,3,34,**al2))*.62+st_(n(.5,2,35))*.34)
        def pro(c): c=np.clip(c,1e-4,1-1e-4); q_=np.sqrt(-2*np.log(np.minimum(c,1-c))); z=q_-(2.515517+.802853*q_+.010328*q_*q_)/(1+1.432788*q_+.189269*q_*q_+.001308*q_**3); return np.where(c>.5,z,-z)
        def rolled(U,s,L0,L1,c0,c1):
            U=U-((nz(26,s)-.5)*2.0+(nz(2.2,s+1)-.5)*.9); ld=np.clip((nz(16,s+2)*.62+nz(5,s+3)*.38-.36)/.30,0,1); LEN=L0+(L1-L0)*(1-ld)**1.7; cm=c0+(c1-c0)*ld; cv=s1(U/1.1)*(cm+(1-cm)*s1(U/LEN)**.8); return np.where(cv>.9998,99.,np.where(cv<3e-4,-9.,(pro(cv)-G)*.42)).astype(np.float32)
        if not P:
            for i in range(4):
                a,b=Yl[i],Yl[i+1]; a=max(a,y0+float(E('PMT','13'))) if i==0 else a-9; b=min(b,y1-float(E('PMB','13'))) if i==3 else b+9
                wa=(coat.noise(1,w,90*ppm,60+i)[0]-.5)*1.7+(coat.noise(1,w,9*ppm,70+i)[0]-.5)*.7; e1=np.minimum((Y-a)*mm-wa[None,:],(b-Y)*mm+wa[None,::-1]); r=np.random.default_rng(i+int(E('SEEDL','3'))); lf=x0+13+r.uniform(0,9); rt=x1-13-r.uniform(0,16)
                e=np.minimum(e1+(n(.8,2,11)-.5)*.5,np.minimum(rolled((X-lf)*mm,200+10*i,1.5,9,.72,.95),rolled((rt-X)*mm,300+10*i,3,42,.40,.90))); A=np.maximum(A,e)
            seam=sum(np.exp(-((Y-Yl[i]-(coat.noise(1,w,70*ppm,100+i)[0][None,:]-.5)*5)*mm/1.1)**2) for i in(1,2,3))
        else:
            a,b=y0+7,y1-6; lx,rx=x0+4,x1-4.5; wa=(coat.noise(h,1,60*ppm,60)-.5)*1.3+(coat.noise(h,1,7*ppm,70)-.5)*.7; e1=np.minimum((X-lx)*mm-wa,(rx-X)*mm+wa[::-1]); A=np.minimum(e1+(n(.8,2,11)-.5)*.5,np.minimum(rolled((Y-a)*mm,200,2,16,.62,.94),rolled((b-Y)*mm,300,3,20,.42,.90))); seam=0
        e=np.minimum(A,-d-.02+(n(1.1,2,43)-.5)*.16); kC=sm(-.09,.11,e); lip=np.exp(-np.maximum(e,0)/.55); film=(1-np.exp(-np.maximum(e,0)/.35)); pe=coat.nap(h,w,ppm*float(E('PNS','1.0')),91,not P)
        hc=kC*(float(E('PTH','.34'))*film*(1+lip*.55)+pe*float(E('PNAP','.050'))*film+(n(24,3,131)-.5)*.30*film+seam*.07)
        blue=lin(COL)[None,None]*(1+(n(60,3,51)-.5)*.05)[...,None]; col=col*(1-kC[...,None])+blue*kC[...,None]; met=met*(1-kC); bare=bare*(1-kC); rou=rou*(1-kC)+float(E('PRG','.34'))*kC; cw=kC; hh=hh*(1-kC)+hc+kC*.10
    save=lambda a,n_,b=8:cv2.imwrite(f'{OUT}_{n_}.png',(np.clip(a,0,1)*(255 if b==8 else 65535)+.5).astype(np.uint8 if b==8 else np.uint16)); hmin=float(hh.min()); hr=float(hh.max()-hmin); save(col[...,::-1],'pc',16); save(np.dstack([cw,rou,met]),'pm'); save(bare,'pb'); save((hh-hmin)/hr,'ph',16)
    m=Mat('plate'); t=m.t; geo=t.nodes.new('ShaderNodeNewGeometry'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['Position'],sx.inputs[0]); z_=m.math('DIVIDE',D,m.math('SUBTRACT',D,sx.outputs[2])); U=m.math('ADD',.5,m.math('DIVIDE',m.math('ADD',CM[0],m.math('MULTIPLY',m.math('SUBTRACT',sx.outputs[0],CM[0]),z_)),VW)); V=m.math('ADD',.5,m.math('DIVIDE',m.math('ADD',CM[1],m.math('MULTIPLY',m.math('SUBTRACT',sx.outputs[1],CM[1]),z_)),VH)); uv=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(U,uv.inputs[0]); t.links.new(V,uv.inputs[1])
    def img(n_,srgb_=False): i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{OUT}_{n_}.png'); i.image.colorspace_settings.name='sRGB' if srgb_ else 'Non-Color'; i.interpolation='Cubic'; i.extension='EXTEND'; t.links.new(uv.outputs[0],i.inputs[0]); return i.outputs[0]
    pc,pm,ph=img('pc',True),img('pm'),img('ph'); sp=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(pm,sp.inputs[0]); sn=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['Normal'],sn.inputs[0]); up=m.ramp(sn.outputs[2],[(.86,(0,0,0)),(.985,(1,1,1))])      # the ground edge of the plate is bare
    m.set(Base_Color=m.mix(up,srgb('#b9bcbe'),pc),Metallic=photo.mixf(m,up,.9,sp.outputs[0]),Roughness=photo.mixf(m,up,.34,sp.outputs[1]),Coat_Weight=m.math('MULTIPLY',up,sp.outputs[2]),Coat_Roughness=float(E('PCR','.05'))); t.links.new(photo.mixf(m,sp.outputs[2],.42,.10),m.b.inputs['Specular IOR Level']); m.bump(ph,1.0,hr/1000)
    t.links.new(m.math('MULTIPLY',img('pb'),float(E('GAN','.8'))),m.b.inputs['Anisotropic']); tn=t.nodes.new('ShaderNodeCombineXYZ'); tn.inputs[0].default_value=1.0; t.links.new(tn.outputs[0],m.b.inputs['Tangent']); cb=t.nodes.new('ShaderNodeBump'); cb.inputs['Strength'].default_value=1.0; cb.inputs['Distance'].default_value=hr/1000*float(E('CPEEL','.5')); t.links.new(ph,cb.inputs['Height']); t.links.new(cb.outputs[0],m.b.inputs['Coat Normal'])
    k=(D-T)/D; f=lambda x,y:(CM[0]+(pos(x,y)[0]-CM[0])*k,CM[1]+(pos(x,y)[1]-CM[1])*k); (ax,ay),(bx,by)=f(x0,y1),f(x1,y0); o=box(ax,ay,0,bx-ax,by-ay,T,m.m,float(E('PBEV','.8'))/1000); o.name='keep-plate'; print('plate',round((bx-ax)*1000),'x',round((by-ay)*1000),'mm')
    for x,y,rad,kind in js['dots']:
        if kind=='paint' and E('DROPDOT','0')=='1': X_,Y_=f(x,y); R=rad*K; b=blob(X_,Y_,T,R,R,R*float(E('DOTH','.30')),paint); b.name='keep-drop'
