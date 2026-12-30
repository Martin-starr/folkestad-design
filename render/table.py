"""The table in the second scene: the tired page as a pale print-out, and the coat the roller leaves on it, new page and all. python table.py   writes old/land-<k>.png (paper), tex/coat-<k>-<d|p>.png (paint), -a (outline of the stroke), -s (where the paper lies).
   Stage pixels: the paper is 610 x 431 (phone 262 x 370) with its corner at 655,384 (phone 109,240) in a picture of 1920 x 1200 (phone 480 x 960)."""
import os,sys,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import coat
H=os.path.dirname(os.path.abspath(__file__)); F=H+'/tex/Fraunces-drip.ttf'
GEOM=dict(d=dict(W=1920,H=1200,x=655,y=384,w=610,h=431,z=3.0),p=dict(W=480,H=960,x=109,y=240,w=262,h=370,z=5.0))
WORDS=dict(en=('Dripwell & Sons','Warm by','Friday.'),no=('Drypp & Sønner','Varmt før','helga.')); WORDS['xx']=WORDS['en']
def paper(k,land=True):
    """a browser print-out: white margins, a line at the top and the address at the bottom, colours that have seen the sun"""
    pg=Image.open(f'{H}/old/page-{"en" if k=="xx" else k}.png').convert('RGB'); W,Hh=(4400,3109) if land else (3109,4400); im=Image.new('RGB',(W,Hh),(253,252,249)); d=ImageDraw.Draw(im)
    if land: s=5.6; m=pg.resize((int(720*s),int(450*s)),Image.NEAREST); x,y=(W-m.size[0])//2,(Hh-m.size[1])//2+6
    else: c=pg.crop((178,0,720,450)); s=5.0; m=c.resize((int(542*s),int(450*s)),Image.NEAREST); x,y=(W-m.size[0])//2,330
    im.paste(m,(x,y)); return im
def text(d,s,f,x,y,tr,fill=255,an='l',S=1):
    adv=[f.getlength(c)+tr*f.size for c in s]; w=sum(adv)-tr*f.size; x=x-w/2 if an=='m' else x-w if an=='r' else x
    # kerning by pairs, as a browser does it
    for i,c in enumerate(s):
        d.text((x,y),c,fill,font=f,anchor='ls'); x+=adv[i]+((f.getlength(s[i:i+2])-f.getlength(c)-f.getlength(s[i+1])) if i<len(s)-1 else 0)
def coatmask(k,v):
    """one stroke of a loaded roller. It leaves a straight edge where it lands, grainy, because the nap touches the tops of the threads first; where the nap was dry the first hand's breadth stays streaky. -a outline, -s paper, -r the ridges the ends of the roller push up"""
    g=GEOM[v]; S=g['z']; w,h=int(g['W']*S),int(g['H']*S); x0,y0,pw,ph=[g[q]*S for q in('x','y','w','h')]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); D=v=='d'; n=lambda c,o,s,**q:coat.fbm(h,w,c*S,o,s,**q)
    L_,R_,T_,B_=(x0-44*S,x0+pw+58*S,y0-20*S,y0+ph+20*S) if D else (x0-13*S,x0+pw+13*S,y0-38*S,y0+ph+26*S); N=h if D else w; ax=lambda a:a[:,None] if D else a[None,:]
    nz=lambda c,s:(coat.noise(N,1,c*S,s)[:,0]); al=lambda c,s:(coat.noise(1,w if D else h,c*S,s)[0]-.5)
    # the long sides: nearly straight
    k1=1.0 if D else .62; A=al(130,3)*2.4*k1*S+al(9,4)*1.1*k1*S; C=al(150,5)*2.4*k1*S+al(8,6)*1.1*k1*S; e1=np.minimum(yy-T_-A[None,:],B_+C[None,:]-yy) if D else np.minimum(xx-L_-A[:,None],R_+C[:,None]-xx)
    # the start: U runs in from the edge, V along the roller
    U=((R_-xx) if D else (yy-T_))/S; Vv=np.arange(N,dtype=np.float32)/S; v0,v1=((T_,B_) if D else (L_,R_)); ends=np.minimum(Vv-v0/S,v1/S-Vv); kk=1.0 if D else .62
    U=U-ax((nz(60*kk,21)-.5)*5*kk+(nz(5*kk,22)-.5)*2.2*kk)
    ld=np.clip((nz(38*kk,23)*.62+nz(12*kk,24)*.38-.36)/.30,0,1); ld=np.clip(ld+.8*np.exp(-np.maximum(ends,0)/(9*kk)),0,1); LEN=(5+118*(1-ld)**1.7)*kk; cm=.50+.42*ld      # how long the dry part is, and how thin it starts
    sm=lambda q:np.clip(q,0,1)**2*(3-2*np.clip(q,0,1)); base=sm(U/(2.6*kk)); cv=base*(ax(cm)+(1-ax(cm))*sm(U/ax(LEN))**.8); cv=np.minimum(cv,1-.026*np.exp(-np.maximum(U,0)/(95*kk))*base-.0002)
    # the grain: long along the way the roller goes, and the weave: tops of threads take the paint first
    mm=(.42837 if D else .70625)/S; X_=xx*mm; Y_=yy*mm; jx=(n(20*kk,3,31)-.5)*2.2; jy=(n(20*kk,3,32)-.5)*2.2; p_=1.2; a_=np.sin((X_+jx)*np.pi/p_); b_=np.sin((Y_+jy)*np.pi/p_); wv=np.maximum(np.abs(a_)*(a_*b_>0),np.abs(b_)*(a_*b_<=0))
    long_=n(2.3*kk,3,33,sx=7.0 if D else 1.0,sy=1.0 if D else 7.0); mid=n(4.2*kk,3,34,sx=2.2 if D else 1.0,sy=1.0 if D else 2.2); fin=n(1.0*kk+.25,2,35); st=lambda q:(q-q.mean())/q.std(); G=st(st(long_)*.80+st(mid)*.62+st(fin)*.30-st(wv)*.42)
    # painted where the grain is lower than the coverage says
    c=np.clip(cv,1e-4,1-1e-4); t_=np.sqrt(-2*np.log(np.minimum(c,1-c))); z=t_-(2.515517+.802853*t_+.010328*t_*t_)/(1+1.432788*t_+.189269*t_*t_+.001308*t_**3); z=np.where(c>.5,z,-z); out=np.clip((z-G)/.42+.5,0,1); out=np.where(cv<=2e-4,0,out)
    # the far end, under the roller
    UE=((xx-L_) if D else (B_-yy))/S-ax((nz(60*kk,41)-.5)*5*kk); out=np.minimum(out,np.clip((UE+G*1.5*kk)/.8+.5,0,1)); out=np.minimum(out,np.clip((e1+(n(1.4,2,11)-.5)*1.1*S)/(.55*S)+.5,0,1))
    # specks without company are not paint
    b=(out>.5).astype(np.uint8); m_=round((1.5 if D else 1.0)*S*S*.9)
    for inv in(0,1):
        cnt,lb,sts,_=cv2.connectedComponentsWithStats((b if not inv else 1-b),connectivity=4); small=sts[:,cv2.CC_STAT_AREA]<m_; small[0]=False; mk=small[lb]; out=np.where(mk,1.0 if inv else 0.0,out)
    # the ridges at the ends of the roller, broken here and there
    e_=e1/S; rb=al(46*kk,51)+.5; rb=(rb[None,:] if D else rb[:,None]); rdg=(np.exp(-((e_-2.6*kk)/(1.25*kk))**2)*(.35+.65*rb)+.35*np.exp(-((e_-8.5*kk)/(2.6*kk))**2)*(1-rb))*out
    # the new page, left bare in the paint
    t=cv2.imread(f'{H}/tex/art-{"en" if k=="xx" else k}-{v}.png',0).astype(np.float32)/255; ed=(cv2.distanceTransform((t>.5).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((t<=.5).astype(np.uint8),cv2.DIST_L2,5))/S+(n(1.5,2,21)-.5)*.30; t=np.clip(ed/.35+.5,0,1)
    pm=out*(1-t); sh=np.clip(np.minimum(np.minimum(xx-x0,x0+pw-xx),np.minimum(yy-y0,y0+ph-yy))/(.9*S)+.5,0,1)
    # where the page is white there is nothing to miss: a speck that touches the type or the picture is no hole
    th=cv2.imread(f'{H}/tex/thin-{v}.png',0).astype(np.float32)/255; ko=lambda r:np.ones((2*int(r)+1,)*2,np.uint8); near=cv2.dilate(((t>.2)|(th>.10)).astype(np.uint8),ko(2*S)); cnt,lb,_,_=cv2.connectedComponentsWithStats((out<.98).astype(np.uint8),connectivity=8); big=np.bincount(lb.ravel(),minlength=cnt); hit=np.zeros(cnt,bool); hit[np.unique(lb[near>0])]=True; hit[0]=False; hit&=big<(60*S)**2
    al_=np.maximum(out,np.maximum(cv2.dilate(hit[lb].astype(np.uint8),ko(2)).astype(np.float32),near*np.clip(th*4,0,1))); al_=np.maximum(al_,t)
    for q,s in((pm,''),(al_,'-a'),(sh,'-s'),(rdg,'-r')): cv2.imwrite(f'{H}/tex/coat-{k}-{v}{s}.png',(np.clip(q,0,1)*255+.5).astype(np.uint8))
    print(k,v,w,h)
if __name__=='__main__':
    for k in('en','no'): paper(k).save(f'{H}/old/land-{k}.png'); paper(k,False).save(f'{H}/old/port-{k}.png')
    for k in('en','no'): coatmask(k,'d'); coatmask(k,'p')
