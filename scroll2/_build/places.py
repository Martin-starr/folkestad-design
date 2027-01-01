"""The places behind the phone in the work section: the first picture of each site, in the two shapes the panel has, and each in two states: before, and with its coat on.
   SITE=/path/to/site python3 places.py [name ...]        writes SITE/assets/scroll2/w-<name>-d-1600|2880 and -p-780|1240 (the coat is on), w-<name>-bd-1600 and -bp-780 (before), .avif and .webp
   Nightbake is turned round on wide screens, because there the phone stands on the left. Ebbmark and Sixty Micron have no phone: their pictures come from scenes.py
   Verminord's picture is a part of the photograph on the front page of verminord.no (Martin's own company). Fetch it first and say where it is: SACK=sekk.jpg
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
# ---- nightbake: the oven glows out of the dark. Before that it is cold
def night(hot,wide=1):
    b=op('scroll2/nightbake/bay2-3840.webp')
    if wide: H=b.height; W=round(H*AD); x=round(W*.37); c=Image.new('RGB',(W,H),(12,14,17)); c.paste(b,(x,0)); c=shade(c,lambda u,v:np.maximum(1-ss(u,.50,.73),.55*(1-ss(v,.10,.5))))
    else: c=shade(sky(crop(b.crop((700,0,2500,2400)),AP,x=.5),.20,.08),lambda u,v:.96*(1-ss(v,.33,.58)))
    if hot: return c
    a=np.asarray(c).astype(float); g=a@np.array([.3,.5,.2]); return Image.fromarray((np.stack([g*.20+7,g*.23+9,g*.30+13],-1)).clip(0,255).astype('uint8'))
# ---- verminord: the open sack, where it stands. Wide, you look right down into it
def sack(portrait):
    b=Image.open(os.environ['SACK']).convert('RGB')
    if portrait: return b.crop((230,500,2070,2830)).resize((1240,1570),Image.LANCZOS)
    im=crop(b.crop((352,1480,2880,2900)),AD,y=.1); return shade(im,lambda u,v:.64*(1-ss(u,.26,.66)))
P=dict(
 ese=(lambda:(hall('old'),hall('clean')),lambda:tuple(veil(crop(sky(op(f'ese/p-{k}.webp'),.30,.05),AP),(223,228,225),.62,.20,.44) for k in ('old','clean'))),
 verminord=(lambda:(None,sack(0)),lambda:(None,sack(1))),
 pinkyard=(lambda:tuple(crop(part(yard('d',3840,k),0,.93),AD,y=.5) for k in (0,1)),lambda:tuple(crop(sky(yard('p',1550,k),.30,.08),AP,x=.5) for k in (0,1))),
 nightbake=(lambda:(flip(night(0)),flip(night(1))),lambda:(night(0,0),night(1,0))))
# ---- the stirred paint behind the offer, from paint.py: PAINT=folder with paint-d.png and paint-p.png. Where the line of the offer stands, the glints are toned down
def paint(v):
    a=np.asarray(Image.open(f"{os.environ['PAINT']}/paint-{v}.png").convert('RGB')).astype(float); h,w=a.shape[:2]; y=np.arange(h)/h; y0,y1=(.37,.63) if v=='d' else (.33,.66); m=(ss(y,y0-.07,y0+.03)*(1-ss(y,y1-.03,y1+.07)))[:,None,None]; b=np.median(a.reshape(-1,3),0); d=a-b; return Image.fromarray((b+d*(1-m*.62*(d.max(-1,keepdims=True)>0))).clip(0,255).astype('uint8'))
def put(im,f,q=(80,58)): im.save(f+'.webp',quality=q[0],method=6); im.save(f+'.avif',quality=q[1],speed=4)
if 'PAINT' in os.environ:
    for v,ws in (('d',(1600,2880)),('p',(780,1240))):
        im=paint(v)
        for w in ws: put(im.resize((w,round(im.height*w/im.width)),Image.LANCZOS),f'{O}/paint-{v}-{w}',(86,64)); print('paint',v,w,os.path.getsize(f'{O}/paint-{v}-{w}.avif')//1024,'KB')
for n,(d,p) in P.items():
    if (sys.argv[1:] and n not in sys.argv[1:]) or (n=='verminord' and 'SACK' not in os.environ): continue
    for v,(a,b),ws in (('d',d(),(1600,2880)),('p',p(),(780,1240))):
        for w in ws: put(b.resize((w,round(b.height*w/b.width)),Image.LANCZOS),f'{O}/w-{n}-{v}-{w}')
        if a: w=ws[0]; put(a.resize((w,round(a.height*w/a.width)),Image.LANCZOS),f'{O}/w-{n}-b{v}-{w}',(76,52))
    print(n,*(f"{k} {os.path.getsize(f'{O}/w-{n}-{k}.avif')//1024}" for k in ('d-1600','d-2880','p-780','p-1240','bd-1600','bp-780') if os.path.exists(f'{O}/w-{n}-{k}.avif')),'KB')
