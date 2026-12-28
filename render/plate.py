"""Maps for the steel plate: fresh paint from the left in upright passes, the tired website still there on the right. python plate.py OUT [EN|NO] [P]"""
import sys,os,json,math,numpy as np,cv2,coat
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; LG=sys.argv[2] if len(sys.argv)>2 else 'EN'; POR='P' in sys.argv[3:]; Q=float(os.environ.get('Q','1'))
PW,PH=(2.05,3.14) if POR else (5.6,3.35); ppm=(6000/5600 if not POR else 3000/2050)*Q; w,h=int(PW*1000*ppm),int(PH*1000*ppm); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=xx/ppm; Y=yy/ppm      # millimetres
low=coat.fbm(h,w,420*ppm,4,3); mid=coat.fbm(h,w,60*ppm,4,11); fin=coat.fbm(h,w,9*ppm,3,29); mic=coat.fbm(h,w,3*ppm,2,37)
# old site, sun-bleached
o=cv2.imread(HERE+('/old/old-tall.png' if POR else '/old/old-plate.png')); o=cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA if o.shape[1]>w else cv2.INTER_CUBIC).astype(np.float32)/255
g=o.mean(2,keepdims=True); o=g+(o-g)*.86; ch=np.clip(.16+(low-.5)*.9+(mid-.5)*.5,0,.6)[...,None]; o=o*(1-ch)+np.array([.80,.87,.89],np.float32)*ch; o*=(1+(fin[...,None]-.5)*.10)
# flakes: the paint has let go in places, primer first, then rust
r=coat.rng(8); cs=26; n=int(PW*PH*1e6/(cs*cs)); sd=np.ones((h,w),np.uint8); sd[r.integers(0,h,n),r.integers(0,w,n)]=0; wx=(coat.fbm(h,w,22*ppm,3,61)-.5)*26*ppm; wy=(coat.fbm(h,w,22*ppm,3,71)-.5)*26*ppm
_,lab=cv2.distanceTransformWithLabels(sd,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); lab=cv2.remap(lab.astype(np.float32),(xx+wx).astype(np.float32),(yy+wy).astype(np.float32),cv2.INTER_NEAREST).astype(np.int32); cell=r.random(lab.max()+2).astype(np.float32)[lab]
edge=np.minimum.reduce([X,PW*1000-X,Y,PH*1000-Y]); wear=(low-.5)*1.5+(coat.fbm(h,w,170*ppm,4,91)-.5)*1.5-.52+.55*np.exp(-edge/130)+.25*np.exp(-(PH*1000-Y)/420); gone=coat.smooth(-.03,.03,wear-cell*.55); core=coat.smooth(.06,.16,wear-cell*.55-.03+(fin-.5)*.2)
prim=np.array([.60,.66,.70],np.float32); rust=np.array([.13,.24,.46],np.float32)*(.55+mid[...,None]*1.0)+np.array([.02,.05,.10],np.float32)*(fin[...,None]-.5)
o=o*(1-gone[...,None])+prim*gone[...,None]; o=o*(1-core[...,None])+rust*core[...,None]
st=coat.fbm(h,w,26*ppm,3,140,sx=.55,sy=14); run=np.clip((st-.56)*4.2,0,1)*np.clip((low-.30)*2,0,1)*.34; o=o*(1-run[...,None])+np.array([.24,.36,.55],np.float32)*run[...,None]; ho=(1-gone)*.35+(1-core)*.12+(mic-.5)*.12
# fresh paint in upright passes
px=lambda v:v; cov=np.zeros((h,w),np.float32); hp=np.zeros((h,w),np.float32); N=coat.nap(h,w,max(ppm,.5)*1.6,4,False); BW=230 if not POR else 230; P=json.loads(os.environ.get('PASS','null'))
if P is None: P=([[i*205+80,-50,PH*1000+60] for i in range(19)]+[[19*205+80,-50,2470],[20*205+70,PH*1000+60,1380]]) if not POR else [[80,-50,2560],[285,-50,2440],[490,-50,2530],[695,-50,2400],[900,-50,2480],[1105,-50,2430],[1310,-50,2540],[1515,-50,2470],[1720,-50,2230],[1925,-50,2500]]
for i,(xc,y0,y1) in enumerate(P):
    d=1 if y1>y0 else -1; L=abs(y1-y0); u=(Y-y0)*d; full=y1>PH*1000 or y1<0; wb=((coat.noise(h,1,420*ppm,i+5)-.5)*9+(coat.noise(h,1,60*ppm,i+55)-.5)*3); e=np.minimum(X-(xc-BW/2+wb),(xc+BW/2+wb)-X); ins=coat.smooth(-2.0,2.0,e+(fin-.5)*7); dr=np.zeros_like(u) if full else np.clip((u-(L-420))/420,0,1); thr=-1.8+2.9*dr**1.3+(low-.5)*1.2*dr; body=coat.smooth(-.2,.2,N*.8+(fin-.5)*2.4-thr); c=ins*body*coat.smooth(0,4,L-u+(fin-.5)*14)
    hh=c*(.5+N*.09+.30*np.exp(-((e-4)/3.4)**2)*coat.noise(h,w,160*ppm,i+300)+(coat.noise(1,1,1,i)[0,0]-.5)*.10); hp=np.where(c>.02,np.maximum(hp*(1-c)+hh,hh),hp); cov=np.maximum(cov,c); tone=(coat.rng(i+77).random()-.5)*.05
bl=np.array([int(os.environ.get('COL','2f45e0')[i:i+2],16)/255 for i in(4,2,0)],np.float32); 
c=o*(1-cov[...,None])+bl*(1+(low[...,None]-.5)*.08+(N[...,None])*.012)*cov[...,None]; H=np.where(cov>.02,hp+.2,ho); rough=np.where(cov>.5,.20,.62+(mid-.5)*.2); coatm=cov
# the words, painted
if os.environ.get('WORDS','1')=='1':
    F=os.path.expanduser('~/fonts/sw/Switzer_Complete/Fonts/OTF/Switzer-Medium.otf'); L=json.loads(os.environ.get('LINES') or ('["Fresh paint","for tired","websites."]' if LG=='EN' else '["Nytt str\\u00f8k","p\\u00e5 slitne","nettsider."]')); size,lh,x0,y0=[float(v) for v in (os.environ.get('TYPE') or ('752,690,306,1130' if not POR else '346,316,108,660')).split(',')]
    f=ImageFont.truetype(F,int(round(size*ppm))); im=Image.new('L',(w,h)); d=ImageDraw.Draw(im)
    AIR=dict(F=.058,N=.058,f=.004,w=.008,p=.052,n=.052,t=.006)
    for i,s in enumerate(L):
        x=(x0-AIR.get(s[0],0)*size)*ppm
        for a,b in zip(s,s[1:]+' '): d.text((x,(y0+lh*i)*ppm),a,255,font=f,anchor='ls'); x+=f.getlength(a+b)-f.getlength(b)-.045*size*ppm+(.055*size*ppm if a==' ' else 0)
    t=np.asarray(im,np.float32)/255; c=c*(1-t[...,None])+np.array([.93,.965,.98],np.float32)*(1+(N[...,None])*.01)*t[...,None]; H=H+cv2.GaussianBlur(t,(0,0),1.2*ppm)*.25; rough=rough*(1-t)+.26*t
# grime and sand low down, and round the holes
low_=np.clip(1-(PH*1000-Y)/520,0,1)**2*(.35+mid*.6)*.55*(1-cov*.92); c=c*(1-low_[...,None])+np.array([.50,.60,.68],np.float32)*low_[...,None]; rough=np.clip(rough+low_*.5,0,1); coatm=coatm*(1-low_*1.4).clip(0,1)
Hn=np.clip(H/1.6,0,1); cv2.imwrite(OUT+'_c.png',(np.clip(c,0,1)*255+.5).astype(np.uint8)); cv2.imwrite(OUT+'_d.png',np.dstack([Hn*65535,coatm*65535,rough*65535]).astype(np.uint16)); print(OUT,w,h)
