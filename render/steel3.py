"""The wall before the paint: old cream paint on ship's plate, a weld, rust where it really starts. No website on it. python steel3.py [d p]  writes old/steel3-d.jpg, old/steel3-d-h.png (3 mm = full)"""
import os,sys,numpy as np,cv2
from steelmaps import *
from steelmaps import H
def make3(P):
    w,h=(5000,3125) if not P else (2000,4000); VW=2083.0 if not P else 230.0; mm=VW/w; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=xx*mm; Y=yy*mm; z=1.0 if not P else .30      # z: how close we stand
    size=1000 if not P else 420; L,r,g,d=plate(X,Y,size,ox=.30,oy=.306); L2,r2,g2,d2=plate(X,Y,size,ox=.83,oy=.61,flip=True); bl=sm(.44,.56,coat.fbm(h,w,300*z/mm,3,61)); m3=bl[...,None]; L=L*(1-bl)+L2*bl; r=r*(1-bl)+r2*bl; g=g*(1-m3)+g2*m3; d=d*(1-bl)+d2*bl      # two pieces of the same plate, so nothing repeats
    xw=(1411+40)/1920*VW if not P else 3*VW; wh,wd=weld(X,Y,xw,15.0 if not P else 9.5,2.6 if not P else 1.5); rb,gb=bloom(X,Y,620 if not P else 150,ox=.15,oy=.1); rb2,gb2=bloom(X,Y,470 if not P else 120,ox=.6,oy=.45,flip=True); q=sm(.45,.55,coat.fbm(h,w,240*z/mm,2,66)); rb=rb*(1-q)+rb2*q; gb=gb*(1-q[...,None])+gb2*q[...,None]
    low=coat.fbm(h,w,(330 if not P else 42.0)/mm,4,int(os.environ.get('SEED','11' if P else '8'))); brk=coat.fbm(h,w,46*z/mm,4,77); near=np.exp(-((np.abs(wd)-1.0)/(.6+3.4*np.clip(brk-.40,0,1)*2))**2)*np.clip((brk-.38)*5,0,1)
    k=np.clip(near*1.0+(low-float(os.environ.get('CALMW','.485' if not P else '.498')))*3.1+(brk-.5)*.55,0,1); yu=yy*((1200 if not P else 960)/h)-100; q0,q1,q2,q3=(640,690,850,900) if not P else (478,512,690,730); jag=coat.fbm(h,w,(120 if not P else 22)/mm,4,91); keep=1-sm(q0,q1,yu+(jag-.12)*(190 if not P else 96)+(brk-.5)*30)*(1-sm(q2,q3,yu)); k=k*keep; r=r*(.10+.90*keep)      # where the last line will stand the old paint has held: old metal above, fresh work below
    b=np.clip(rb*sm(.05,.42,k)*1.2+sm(.55,.95,k)*.55,0,1)*np.clip(keep*1.5,0,1); b=np.clip(b,0,1)
    src=cv2.GaussianBlur(b*sm(.25,.7,k),(0,0),1.2*z/mm); st=coat.fbm(h,w,7*z/mm,3,140,sx=.5,sy=18); st2=coat.fbm(h,w,16*z/mm,2,150,sx=.5,sy=14); run=weep(src,mm*(1 if not P else 3.3),X,Y,230); run=np.clip(run*2.6*sm(.42,.72,.6*st+.4*st2),0,.72)*(.10+.90*keep)
    page=np.array([196,228,238],np.float32)/255; chalk=np.clip(.16+(coat.fbm(h,w,170*z/mm,4,3)-.5)*.6,0,.36)[...,None]; o=page*(1-chalk)+np.array([.80,.88,.93],np.float32)*chalk; o=o*(np.clip(L,.4,1.25)[...,None]**.8); o=o*(1-run[...,None])+np.array([.16,.31,.50],np.float32)*run[...,None]*np.clip(L,.6,1.2)[...,None]
    gs=np.clip(g*2.0,0,1); o=o*(1-(r*.92)[...,None])+np.clip(gs*np.array([.68,.88,1.06],np.float32),0,1)*(r*.92)[...,None]; o=o*(1-b[...,None])+np.clip(gb*np.array([.70,.76,.90],np.float32),0,1)*b[...,None]
    s60=60*z/mm; dl=cv2.GaussianBlur(cv2.resize(d,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),s60/4); dl=cv2.resize(dl,(w,h)); rel=wh+((d-dl)*1.5+(dl-.4)*.9+b*.22*(.5+gb[...,2]))*(1 if not P else .42)+(low-.5)*.8*z
    rel=rel-np.percentile(rel,1)+.25; n='p' if P else 'd'; cv2.imwrite(f'{H}/old/steel3-{n}.jpg',(np.clip(o,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94]); cv2.imwrite(f'{H}/old/steel3-{n}-h.png',(np.clip(rel/3.0,0,1)*65535).astype(np.uint16)); print(n,w,h,'relief mm',rel.min().round(2),rel.max().round(2),'rust',round(float((b>.5).mean()),3))
if __name__=='__main__':
    for n in sys.argv[1:] or ('d','p'): make3(n=='p')
