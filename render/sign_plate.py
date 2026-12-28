"""Maps for the sign: fresh paint from the left in upright passes 45 cm wide, the tired website still there on the right. python sign_plate.py OUT [EN|NO] [P]"""
import sys,os,json,math,numpy as np,cv2,coat
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; LG=sys.argv[2] if len(sys.argv)>2 else 'EN'; POR='P' in sys.argv[3:]; Q=float(os.environ.get('Q','1'))
PW,PH=(2.05,2.95) if POR else (5.6,2.9); ppm=(6000/5600 if not POR else 3000/2050)*Q; w,h=int(PW*1000*ppm),int(PH*1000*ppm); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=xx/ppm; Y=yy/ppm      # millimetres
low=coat.fbm(h,w,420*ppm,4,3); mid=coat.fbm(h,w,60*ppm,4,11); fin=coat.fbm(h,w,9*ppm,3,29); mic=coat.fbm(h,w,3*ppm,2,37)
# old site, sun-bleached
o=cv2.imread(HERE+('/old/old-sign-p.png' if POR else '/old/old-sign.png')); o=cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA if o.shape[1]>w else cv2.INTER_CUBIC).astype(np.float32)/255
g=o.mean(2,keepdims=True); o=g+(o-g)*.86; ch=np.clip(.16+(low-.5)*.9+(mid-.5)*.5,0,.6)[...,None]; o=o*(1-ch)+np.array([.80,.87,.89],np.float32)*ch; o*=(1+(fin[...,None]-.5)*.10)
# flakes: the paint has let go in places, primer first, then rust
r=coat.rng(8); cs=float(os.environ.get('CELL','15')); n=int(PW*PH*1e6/(cs*cs)); sd=np.ones((h,w),np.uint8); sd[r.integers(0,h,n),r.integers(0,w,n)]=0; wx=(coat.fbm(h,w,22*ppm,3,61)-.5)*26*ppm; wy=(coat.fbm(h,w,22*ppm,3,71)-.5)*26*ppm
_,lab=cv2.distanceTransformWithLabels(sd,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); lab=cv2.remap(lab.astype(np.float32),(xx+wx).astype(np.float32),(yy+wy).astype(np.float32),cv2.INTER_NEAREST).astype(np.int32); cell=r.random(lab.max()+2).astype(np.float32)[lab]
BOLT=[(x,y) for x in((90,PW*1000-90) if POR else (90,1890,3700,PW*1000-90)) for y in(90,PH*1000-90)]
edge=np.minimum.reduce([X,PW*1000-X,Y,PH*1000-Y]); nb=np.full((h,w),9e3,np.float32); fall=np.zeros((h,w),np.float32)
for bx,by in BOLT:
    dd=np.hypot(X-bx,Y-by); nb=np.minimum(nb,dd); r_=coat.rng(int(bx+by)); ln=260+r_.random()*520; sp=np.exp(-((X-bx-(coat.noise(h,1,260*ppm,int(bx))-.5)*7)/(9+Y*0+np.clip((Y-by)/ln,0,1)*16))**2)*np.clip(1-(Y-by)/ln,0,1)*(Y>by); fall=np.maximum(fall,sp*(.40+1.2*np.clip(fin-.35,0,1))*(.45 if bx>PW*1000-200 else 1))
import steelmaps as SM
Lm,rm_,gm,dm=SM.plate(X,Y,2300 if not POR else 1500,ox=.27,oy=.18); rb,gb=SM.bloom(X,Y,1500 if not POR else 800,ox=.2,oy=.6)
wear=(low-.5)*1.5+.80*np.exp(-edge/34)+.22*np.exp(-(PH*1000-Y)/90)+.95*np.exp(-nb/44)+.34*np.exp(-(((X-PW*1000)/460)**2+((Y-PH*1000)/330)**2))-.38; b_=np.clip(rb*coat.smooth(.02,.42,wear)*1.2,0,1); st=coat.fbm(h,w,24*ppm,3,140,sx=.5,sy=15)
run=np.clip(SM.weep(b_,1/ppm,X,Y,620 if not POR else 300)*2.1*coat.smooth(.40,.72,st)+fall*.30,0,.6); o=o*(np.clip(Lm,.4,1.2)[...,None]**.7); o=o*(1-run[...,None])+np.array([.20,.40,.62],np.float32)*run[...,None]*np.clip(Lm,.6,1.1)[...,None]
rr_=(rm_*.85)[...,None]; o=o*(1-rr_)+np.clip(np.clip(gm*2,0,1)*np.array([.72,.92,1.06],np.float32),0,1)*rr_; o=o*(1-b_[...,None])+gb*np.array([.80,.86,.92],np.float32)*b_[...,None]; ho=.45+(dm-cv2.GaussianBlur(dm,(0,0),90*ppm))*.9+b_*.12+(mic-.5)*.08
# fresh paint in upright passes
cov=np.zeros((h,w),np.float32); hp=np.zeros((h,w),np.float32); N=coat.nap(h,w,max(ppm,.5)*1.6,4,False); SV=coat.band(w,h,7*ppm,41,2.6,1.0).T; BW=450; DRY=430 if not POR else 290; WET=np.zeros((h,w),np.float32); TONE=np.zeros((h,w),np.float32); PS=coat.streaks(h,w,ppm*2.3,400,False); ALP=np.zeros((h,w),np.float32); P=json.loads(os.environ.get('PASS','null'))
if P is None: P=([[215+420*i,-50,PH*1000+60] for i in range(8)]+[[215+420*8,-50,1500]]) if not POR else [[215,-50,2215],[635,-50,2290],[1055,-50,2180],[1475,-50,2270],[1895,-50,2250]]
for i,(xc,y0,y1) in enumerate(P):
    d=1 if y1>y0 else -1; L=abs(y1-y0); u=(Y-y0)*d; full=y1>PH*1000 or y1<0; wb=((coat.noise(h,1,520*ppm,i+5)-.5)*46+(coat.noise(h,1,90*ppm,i+55)-.5)*10); acr=(coat.noise(1,w,70*ppm,i+500)-.5); e=np.minimum(X-(xc-BW/2+wb*.25),(xc+BW/2+wb*.25)-X); ins=coat.smooth(-1.6,1.6,e+(fin-.5)*9); ps,ac=PS; ps=np.roll(ps,i*97,0); ac=np.roll(ac,i*151,1); dr=np.zeros_like(u) if full else np.clip((u-(L-DRY))/DRY-(ac-.5)*.50,0,1); df=ps-(-9 if full else -2.6+4.0*dr**.95); body=coat.smooth(-.10,.14,df); film=coat.smooth(-.05,1.0,df); c=ins*body*coat.smooth(0,4,L+60-u+(fin-.5)*14); ALP=1-(1-ALP)*(1-c*(.62+.38*film))
    hh=c*(.5+N*.09+.30*np.exp(-((e-4)/3.4)**2)*coat.noise(h,w,160*ppm,i+300)+(coat.noise(1,1,1,i)[0,0]-.5)*.10); hp=np.where(c>.02,np.maximum(hp*(1-c)+hh,hh),hp); cov=np.maximum(cov,c); WET=WET*(1-c)+c*([.0,.0,.0,.05,.05,.10,.18,.55,1.0][i] if not POR else [.25,.35,.45,.7,1.0][i]); TONE=TONE*(1-c)+c*(coat.rng(i+77).random()-.5)*2
bl=np.array([int(os.environ.get('COL','2034cc')[i:i+2],16)/255 for i in(4,2,0)],np.float32); 
cva=ALP[...,None]; c=o*(1-cva)+bl*(1+(low[...,None]-.5)*.06+TONE[...,None]*.035-WET[...,None]*.10+(N[...,None])*.016)*cva; H=np.where(cov>.02,hp+.2,ho); rough=np.where(cov>.5,.42-.32*WET,.62+(mid-.5)*.2); coatm=cov*(.10+.90*WET)
# the words, painted
if os.environ.get('WORDS','1')=='1':
    F=os.path.expanduser('~/fonts/sw/Switzer_Complete/Fonts/OTF/Switzer-Medium.otf'); L=json.loads(os.environ.get('LINES') or ('["Fresh paint","for tired","websites."]' if LG=='EN' else '["Nytt str\\u00f8k","p\\u00e5 slitne","nettsider."]')); size,lh,x0,y0=[float(v) for v in (os.environ.get('TYPE') or ('640,570,300,726' if not POR else '352,310,112,446')).split(',')]
    f=ImageFont.truetype(F,int(round(size*ppm))); im=Image.new('L',(w,h)); d=ImageDraw.Draw(im)
    AIR=dict(F=.058,N=.058,f=.004,w=.008,p=.052,n=.052,t=.006)
    for i,s in enumerate(L):
        x=(x0-AIR.get(s[0],0)*size)*ppm
        for a,b in zip(s,s[1:]+' '): d.text((x,(y0+lh*i)*ppm),a,255,font=f,anchor='ls'); x+=f.getlength(a+b)-f.getlength(b)-.045*size*ppm+(.055*size*ppm if a==' ' else 0)
    t=np.asarray(im,np.float32)/255; board=np.array([.835,.925,.957],np.float32)*(np.clip(Lm,.45,1.12)[...,None]**.55); board=board*(1-rr_*.8)+np.clip(np.clip(gm*2,0,1)*np.array([.72,.92,1.06],np.float32),0,1)*rr_*.8; c=c*(1-t[...,None])+board*t[...,None]; H=H*(1-t)+.10*t; rough=rough*(1-t)+(.58+(mid-.5)*.2)*t; coatm=coatm*(1-t)
if os.environ.get('CTA','1')=='1':
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); q=lambda *v:[int(a*ppm) for a in v]; f2=ImageFont.truetype(F,int(96*ppm)); f3=ImageFont.truetype(F,int(76*ppm)); cx,cy,cw,ch,cb=[float(v) for v in os.environ.get('CTABOX','300,2430,2760,276,1230').split(',')]
    P_=(251,248,243,255); K_=(45,42,35,255)
    def tr(x,y,s,f,fill,t_=-.018,an='l'):      # tracked text
        wd=sum(f.getlength(ch_)+t_*f.size+(.035*f.size if ch_==' ' else 0) for ch_ in s); x=x*ppm-(wd/2 if an=='m' else (wd if an=='r' else 0))
        for ch_ in s: d.text((x,y*ppm),ch_,fill,font=f,anchor='ls'); x+=f.getlength(ch_)+t_*f.size+(.035*f.size if ch_==' ' else 0)
    def arrow(xr,yb,em,fill):      # right end, baseline, size: a plain arrow in the weight of the letters
        w_=.092*em*ppm; y_=(yb-.345*em)*ppm; x1=xr*ppm; x0_=x1-.86*em*ppm; h_=.27*em*ppm; d.line([(x0_,y_),(x1-w_*.6,y_)],fill=fill,width=int(w_)); d.line([(x1-h_-w_*.2,y_-h_),(x1-w_*.35,y_),(x1-h_-w_*.2,y_+h_)],fill=fill,width=int(w_),joint='curve')
    if POR:
        f2=ImageFont.truetype(F,int(95*ppm)); f3=ImageFont.truetype(F,int(124*ppm)); [tr(114,1228+i*113,s_,f2,P_) for i,s_ in enumerate((*(os.environ['WHOP'].split('|') if 'WHOP' in os.environ else ('I painted steel offshore for close to','fifteen years. Now I paint websites.')),'The first coat is free. The whole','website is £1,500, paid once.'))]; d.rectangle(q(114,1646,1936,1932),fill=P_); tr(204,1832,'Get a free design',f3,K_); arrow(1850,1832,124,K_)
    else:
        f2=ImageFont.truetype(F,int(98*ppm)); f4=ImageFont.truetype(F,int(100*ppm)); f3=ImageFont.truetype(F,int(112*ppm)); f5=ImageFont.truetype(F,int(76*ppm)); [tr(300,2064+i*117,s_,f2,P_) for i,s_ in enumerate((os.environ.get('WHO','I painted steel offshore for close to fifteen years.'),'Now I paint websites. The first coat is free.','The whole website is £1,500, paid once.'))]; cx,cy,cw,ch,cb=300,2474,2760,272,1250; tr(cx,2440,'Your current website',f5,P_); d.rectangle(q(cx,cy,cx+cw,cy+ch),outline=P_,width=int(9*ppm)); d.rectangle(q(cx+cw-cb,cy,cx+cw,cy+ch),fill=P_); yb=cy+ch/2+38; tr(cx+84,yb,'yourcompany.com',f4,(251,248,243,190)); tr(cx+cw-cb+84,yb,'Get a free design',f3,K_); arrow(cx+cw-82,yb,112,K_)
    a_=np.asarray(im,np.float32)/255; c=c*(1-a_[...,3:])+a_[...,2::-1]*a_[...,3:]; rough=rough*(1-a_[...,3])+.3*a_[...,3]
# grime and sand low down, and round the holes
low_=np.clip(1-(PH*1000-Y)/520,0,1)**2*(.35+mid*.6)*.55*(1-cov*.92); c=c*(1-low_[...,None])+np.array([.50,.60,.68],np.float32)*low_[...,None]; rough=np.clip(rough+low_*.5,0,1); coatm=coatm*(1-low_*1.4).clip(0,1)
Hn=np.clip(H/1.6,0,1); cv2.imwrite(OUT+'_c.png',(np.clip(c,0,1)*255+.5).astype(np.uint8)); cv2.imwrite(OUT+'_d.png',np.dstack([Hn*65535,coatm*65535,rough*65535]).astype(np.uint16)); print(OUT,w,h)
