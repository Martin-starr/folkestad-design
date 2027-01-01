"""The places behind the phone in the work section: the first picture of each site, in the two shapes the panel has, and each in two states: before, and with its coat on.
   SITE=/path/to/site python3 places.py [name ...]        writes SITE/assets/scroll2/w-<name>-d-1600|2880 and -p-780|1240 (the coat is on), w-<name>-bd-1600 and -bp-780 (before), .avif and .webp
   Ebbmark and Nightbake are turned round on wide screens, because there the phone stands on the left.
   Verminord's picture is cut out of the photograph on the front page of verminord.no (Martin's own company). Fetch it first and say where it is: SACK=sekk.jpg
   curl -o sekk.jpg https://www.verminord.no/img/opt/hero-sekk-apen-2880.jpg"""
import os,sys
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
S=os.environ['SITE']; O=f'{S}/assets/scroll2'; AD,AP=1.84,.574
def crop(im,a,x=.5,y=.5):
    w,h=im.size
    if w/h>a: n=round(h*a); o=round((w-n)*x); return im.crop((o,0,o+n,h))
    n=round(w/a); o=round((h-n)*y); return im.crop((0,o,w,o+n))
def shade(im,f):
    a=np.asarray(im).astype(float); h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]; k=f(x/w,y/h)[...,None]; return Image.fromarray(np.clip(a*(1-k)+np.array([12,14,17.])*k,0,255).astype('uint8'))
ss=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
op=lambda f:Image.open(f'{S}/{f}').convert('RGB')
flip=lambda im:im.transpose(Image.FLIP_LEFT_RIGHT)
def sky(im,cut,add):
    """more air above, for the words: the top part (cut, in parts of the height) is drawn out by add"""
    w,h=im.size; a,b=round(h*cut),round(h*(cut+add)); c=Image.new('RGB',(w,h+b-a)); c.paste(im.crop((0,0,w,a)).resize((w,b),Image.BICUBIC),(0,0)); c.paste(im.crop((0,a,w,h)),(0,b)); return c.crop((0,0,w,h))
def veil(im,c,k,y0,y1):
    """light falls in from above: the top is calm, and the words on it are easy to read"""
    a=np.asarray(im).astype(float); h=a.shape[0]; m=(k*(1-ss(np.arange(h)/h,y0,y1)))[:,None,None]; return Image.fromarray((a*(1-m)+np.array(c,float)*m).clip(0,255).astype('uint8'))
def part(im,x0,x1):
    w,h=im.size; return im.crop((round(w*x0),0,round(w*x1),h))
# ---- ese: the hall. The rust goes, and the steel is there. The door behind the words is painted over
def hall(k):
    im=op(f'ese/x-{k}.webp'); a=np.asarray(im).astype(float); q=3840/2240; w=round(126*q); m=np.minimum(1,np.minimum(np.arange(w),np.arange(w)[::-1])/17)[None,:,None]; y0,y1,x,z=round(764*q),round(919*q),round(497*q),round(352*q); a[y0:y1,x:x+w]=a[y0:y1,x:x+w]*(1-m)+a[y0:y1,z:z+w]*m
    return crop(part(Image.fromarray(a.astype('uint8')),0,.93),AD,y=.98)
# ---- pinkyard: everything that was rusty gets a colour of its own. Their page knows which pixel belongs to which thing
COL={20:'#2f6f5b',40:'#2f6f5b',60:'#f3eee4',80:'#c9331f',100:'#f2b61d',120:'#2352ad',140:'#efece6',160:'#efece6',180:'#4aa0d6'}
def yard(v,w,coat):
    o,b,h,d=(np.asarray(op(f'scroll2/pinkyard/{v}-{n}-{w}.webp')).astype(float) for n in ('old','black','white','id'))
    if not coat: return Image.fromarray(o.astype('uint8'))
    D=h-b; m=ss(D.max(-1),5,18)[...,None]; n=np.round(np.asarray(Image.fromarray(d[...,0].astype('uint8')).filter(ImageFilter.MaxFilter(9))).astype(float)/20)*20; c=np.ones(o.shape)
    for k,x in COL.items(): c[n==k]=[int(x[i:i+2],16)/255 for i in (1,3,5)]
    return Image.fromarray((o*(1-m)+(b+D*c)*m).clip(0,255).astype('uint8'))
# ---- ebbmark: the pier. The marks on the nearest pile are painted out, since the picture is turned round
def pier(k):
    a=np.asarray(op(f'scroll2/ebbmark/d-pier-{k}-3840.webp')).astype(float).copy(); y0,y1=1120,1790
    for y in range(y0,y1):
        x0=round(3274-(y-1120)*.0275); r=a[y,x0-4:x0+26]; s=a[y,x0+30:x0+60]; a[y,x0-4:x0+26]=s[::-1]*np.linspace(.90,1,30)[:,None]
    return Image.fromarray(a.astype('uint8'))
# ---- nightbake: the oven glows out of the dark. Before that it is cold
def night(hot,wide=1):
    b=op('scroll2/nightbake/bay2-3840.webp')
    if wide: H=b.height; W=round(H*AD); x=round(W*.37); c=Image.new('RGB',(W,H),(12,14,17)); c.paste(b,(x,0)); c=shade(c,lambda u,v:np.maximum(1-ss(u,.50,.73),.55*(1-ss(v,.10,.5))))
    else: c=shade(sky(crop(b.crop((700,0,2500,2400)),AP,x=.5),.20,.08),lambda u,v:.96*(1-ss(v,.33,.58)))
    if hot: return c
    a=np.asarray(c).astype(float); g=a@np.array([.3,.5,.2]); return Image.fromarray((np.stack([g*.20+7,g*.23+9,g*.30+13],-1)).clip(0,255).astype('uint8'))
# ---- verminord: the open sack, cut out, on the navy of their site
def sack(portrait):
    b=Image.open(os.environ['SACK']).convert('RGB'); N=(27,43,74)
    E=[(112,1302),(140,1281),(286,1151),(400,1136),(700,1069),(900,1012),(1060,991),(1120,952),(1146,947),(1180,955),(1300,971),(1500,989),(1700,1006),(1900,1016),(2000,1024),(2150,1026),(2330,1026),(2500,1023),(2700,1019),(2880,1013),(2880,3200),(600,3200),(560,3142),(470,3062),(400,3002),(330,2922),(262,2842),(203,2792),(168,2690),(137,2600),(104,2490),(66,2400),(30,2300),(14,2200),(28,2100),(36,1960),(48,1850),(62,1720),(85,1600),(95,1480),(112,1380)]
    m=Image.new('L',b.size,0); ImageDraw.Draw(m).polygon(E,fill=255); m=m.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v:max(0,min(255,round((v-96)*255/110))))
    if portrait: W,H,k,x,y=1240,2160,.66,-60,960
    else: W,H,k,x,y=2880,1565,.70,1330,590
    w,h=round(b.width*k),round(b.height*k); q,m=b.resize((w,h),Image.LANCZOS),m.resize((w,h),Image.LANCZOS); o=(x-round(14*k),y-round(947*k)); c=Image.new('RGB',(W,H),N)
    d=Image.new('L',(W,H),0); d.paste(m,(o[0]-50,o[1]+36)); d=d.filter(ImageFilter.GaussianBlur(60)).point(lambda v:round(v*.55)); c.paste(Image.new('RGB',(W,H),(8,13,26)),(0,0),d); c.paste(q,o,m); return c
P=dict(
 ese=(lambda:(hall('old'),hall('clean')),lambda:tuple(veil(crop(sky(op(f'ese/p-{k}.webp'),.30,.05),AP),(223,228,225),.62,.20,.44) for k in ('old','clean'))),
 verminord=(lambda:(None,sack(0)),lambda:(None,sack(1))),
 pinkyard=(lambda:tuple(crop(part(yard('d',3840,k),0,.93),AD,y=.5) for k in (0,1)),lambda:tuple(crop(sky(yard('p',1550,k),.30,.08),AP,x=.5) for k in (0,1))),
 ebbmark=(lambda:tuple(flip(crop(pier(k),AD,y=1)) for k in ('old','coat')),lambda:tuple(crop(sky(op(f'scroll2/ebbmark/p-pier-{k}-1550.webp'),.16,.17),AP,x=.9) for k in ('old','coat'))),
 nightbake=(lambda:(flip(night(0)),flip(night(1))),lambda:(night(0,0),night(1,0))),
 sixtymicron=(lambda:tuple(crop(part(op(f'scroll2/sixtymicron/d-{k}-2880.webp'),0,.85),AD,y=.36) for k in ('tower-white','first')),lambda:tuple(crop(sky(op(f'scroll2/sixtymicron/p-{k}-1550.webp'),.20,.20),AP) for k in ('tower-white','first'))))
def put(im,f,q=(80,58)): im.save(f+'.webp',quality=q[0],method=6); im.save(f+'.avif',quality=q[1],speed=4)
for n,(d,p) in P.items():
    if (sys.argv[1:] and n not in sys.argv[1:]) or (n=='verminord' and 'SACK' not in os.environ): continue
    for v,(a,b),ws in (('d',d(),(1600,2880)),('p',p(),(780,1240))):
        for w in ws: put(b.resize((w,round(b.height*w/b.width)),Image.LANCZOS),f'{O}/w-{n}-{v}-{w}')
        if a: w=ws[0]; put(a.resize((w,round(a.height*w/a.width)),Image.LANCZOS),f'{O}/w-{n}-b{v}-{w}',(76,52))
    print(n,*(f"{k} {os.path.getsize(f'{O}/w-{n}-{k}.avif')//1024}" for k in ('d-1600','d-2880','p-780','p-1240','bd-1600','bp-780') if os.path.exists(f'{O}/w-{n}-{k}.avif')),'KB')
