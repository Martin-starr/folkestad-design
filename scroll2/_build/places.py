"""The places behind the phone in the work section: the first picture of each site, in the two shapes the panel has.
   SITE=/path/to/site python3 places.py [name ...]        writes SITE/assets/scroll2/w-<name>-d-1600|2880 and -p-780|1240, .avif and .webp
   Verminord's picture is the photograph on the front page of verminord.no (Martin's own company). Fetch it first and say where it is: SACK=sekk.jpg
   curl -o sekk.jpg https://www.verminord.no/img/opt/hero-sekk-apen-2880.jpg"""
import os,sys
from PIL import Image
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
def night():
    """the oven glows out of the dark: wide, the picture starts in the middle and fades in from the left"""
    b=op('scroll2/nightbake/bay2-3840.webp'); H=b.height; W=round(H*AD); x=round(W*.37); c=Image.new('RGB',(W,H),(12,14,17)); c.paste(b,(x,0)); return shade(c,lambda u,v:np.maximum(1-ss(u,.37,.66),.55*(1-ss(v,.10,.5))))
def sky(im,cut,add):
    """more air above, for the words: the top part (cut, in parts of the height) is drawn out by add"""
    w,h=im.size; a,b=round(h*cut),round(h*(cut+add)); c=Image.new('RGB',(w,h+b-a)); c.paste(im.crop((0,0,w,a)).resize((w,b),Image.BICUBIC),(0,0)); c.paste(im.crop((0,a,w,h)),(0,b)); return c.crop((0,0,w,h))
def hall():
    """the hall without the door behind the words: the wall beside it is laid over it"""
    im=op('ese/d-old.webp'); a=np.asarray(im).astype(float); w=126; k=np.minimum(1,np.minimum(np.arange(w),np.arange(w)[::-1])/10)[None,:,None]; y0,y1=764,919; a[y0:y1,497:497+w]=a[y0:y1,497:497+w]*(1-k)+a[y0:y1,352:352+w]*k; return Image.fromarray(a.astype('uint8'))
def sack(portrait):
    """the open sack comes out of the navy of their site"""
    b=Image.open(os.environ['SACK']).convert('RGB'); N=np.array([27,43,74.])
    if portrait: W,H=1240,2160; q=b.crop((330,640,2560,3158)).resize((1240,1400),Image.LANCZOS); at=(0,H-1400); f=lambda u,v:1-ss(v,.36,.62)
    else: W,H=2880,1565; q=b.crop((0,640,2880,3158)).resize((1790,1565),Image.LANCZOS); at=(W-1790,0); f=lambda u,v:1-ss(u,.38,.66)
    c=Image.new('RGB',(W,H),(27,43,74)); c.paste(q,at); a=np.asarray(c).astype(float); y,x=np.mgrid[0:H,0:W]; k=f(x/W,y/H)[...,None]; return Image.fromarray((a*(1-k)+N*k).clip(0,255).astype('uint8'))
P=dict(
 ese=(lambda:crop(hall(),AD,y=.35),lambda:crop(sky(op('ese/p-old.webp'),.30,.05),AP)),
 pinkyard=(lambda:crop(op('scroll2/pinkyard/d-old-3840.webp'),AD,y=.45),lambda:crop(sky(op('scroll2/pinkyard/p-old-1550.webp'),.30,.08),AP,x=.5)),
 ebbmark=(lambda:crop(op('scroll2/ebbmark/d-pier-coat-3840.webp'),AD,y=.5),lambda:crop(sky(op('scroll2/ebbmark/p-pier-coat-1550.webp'),.16,.17),AP,x=.9)),
 verminord=(lambda:sack(0),lambda:sack(1)),
 nightbake=(night,lambda:shade(sky(crop(op('scroll2/nightbake/bay2-3840.webp').crop((700,0,2500,2400)),AP,x=.5),.20,.08),lambda u,v:.92*(1-ss(v,.24,.56)))),
 sixtymicron=(lambda:crop(op('scroll2/sixtymicron/d-first-2880.webp'),AD,y=.5),lambda:crop(sky(op('scroll2/sixtymicron/p-first-1550.webp'),.20,.20),AP)))
for n,(d,p) in P.items():
    if (sys.argv[1:] and n not in sys.argv[1:]) or (n=='verminord' and 'SACK' not in os.environ): continue
    for v,im,ws in (('d',d(),(1600,2880)),('p',p(),(780,1240))):
        for w in ws:
            q=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); f=f'{O}/w-{n}-{v}-{w}'; q.save(f+'.webp',quality=80,method=6); q.save(f+'.avif',quality=58,speed=4)
    print(n,*(f"{k} {os.path.getsize(f'{O}/w-{n}-{k}.avif')//1024}/{os.path.getsize(f'{O}/w-{n}-{k}.webp')//1024} KB" for k in ('d-1600','d-2880','p-780','p-1240')))
