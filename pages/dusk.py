"""dusk.py   the finished pier of Moray Blast in the evening, for the end of the page. Reads /tmp/pier-{d,p}.png (cap.py), writes {d,p}-dusk-*.webp and dusk.json with where the lamps hang"""
import numpy as np,cv2,json,os
from PIL import Image
OUT=os.path.expanduser('~/site/morayblast/'); SKY=np.array((0x1a,0x43,0x4f),np.float32)/255; FOOT=np.array((0x08,0x1a,0x20),np.float32)/255
C=dict(d=dict(y0=.150,y1=.735,hz=.482,L=[(1060,224,1.0),(738,304,.62),(597,340,.45),(518,359,.35),(466,372,.28)],fr=(1440,900)),p=dict(y0=.200,y1=.720,hz=.480,L=[(395,247,1.0),(226,321,.62),(151,353,.45),(111,371,.35),(83,383,.28)],fr=(415,900)))
J={}
for t,c in C.items():
    a=np.asarray(Image.open(f'/tmp/pier-{t}.png').convert('RGB')).astype(np.float32)/255; H,W=a.shape[:2]; y0,y1=round(c['y0']*H),round(c['y1']*H); a=a[y0:y1]; h=a.shape[0]; Y=(np.arange(h)+y0)[:,None]/H; X=np.arange(W)[None]/W; hz=c['hz']
    lum=a.mean(-1,keepdims=True); yel=np.clip((np.minimum(a[...,0],a[...,1]*1.35)-a[...,2])*3.2,0,1)[...,None]; yel=cv2.GaussianBlur(yel[...,0],(0,0),1.2)[...,None]
    sky=(Y<hz)[...,None].astype(np.float32); base=np.clip(a,0,1)**1.9
    d=base*np.array((.36,.66,.80),np.float32)*.92; d=d*(1-.25*yel)+yel*base*np.array((.93,.70,.13),np.float32)*1.08
    glow=np.exp(-((Y-hz)/.085)**2)*(1-.55*X); up=np.where(Y<hz,1,.42); d=d+(glow*up)[...,None]*np.array((.27,.155,.075),np.float32)*(1-.8*yel)*np.clip(lum*1.9-.55,0,1)
    m=np.clip((np.arange(h)/h-.13)/.34,0,1)[:,None,None]; m=m*m*(3-2*m); keep=np.clip((.60-lum)*6,0,1); keep=cv2.GaussianBlur(keep[...,0],(0,0),2.0)[...,None]; d=d*np.maximum(m,keep*.9)+SKY*(1-np.maximum(m,keep*.9))      # the sky melts into the colour of the section, posts and lamps stay
    b=np.clip((1-np.arange(h)/h)/.26,0,1)[:,None,None]; b=b*b*(3-2*b); d=d*b+FOOT*(1-b)
    d=d+np.random.default_rng(4).normal(0,.0045,(h,W,1)); im=Image.fromarray((d.clip(0,1)*255).round().astype('uint8'))
    J[t]=dict(w=W,h=h,L=[(round(x/c['fr'][0]*W),round(y/c['fr'][1]*H-y0),s,r) for (x,y,s),r in zip(c['L'],dict(d=(0,0,1032,956,899),p=(0,0,1276,1164,1091))[t])],hz=round(hz*H-y0))
    for w in((2880,1600) if t=='d' else (1290,)): i=im.resize((w,round(h*w/W)),Image.LANCZOS) if w!=W else im; f=f'{t}-dusk-{w}.webp'; i.save(OUT+f,quality=86,method=6,sharp_yuv=True); print(f,i.size,os.path.getsize(OUT+f)//1024,'KB')
json.dump(J,open(os.path.expanduser('~/build/dusk.json'),'w')); print(J)
