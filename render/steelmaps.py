"""The tired website on real steel: a scanned, painted ship's plate (Poly Haven, CC0) takes the colours of the old page. A weld runs through it, rust starts where it really starts.
   python steelmaps.py wall|wall-p|deck|deck-p     writes old/steel-<name>.jpg (colour) and old/steel-<name>-h.png (relief, 3 mm = full)"""
import os,sys,numpy as np,cv2
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import coat
M=os.environ.get('MATS',os.path.expanduser('~/mats')); sm=coat.smooth
def scan(n,p,flag=1): return cv2.imread(f'{M}/ph_{n}/{n}_{p}.jpg',flag).astype(np.float32)/255
def samp(a,X,Y,size,ox=0,oy=0,rot=0,flip=False):
    """a tiling scan laid over millimetres"""
    c,s=np.cos(np.radians(rot)),np.sin(np.radians(rot)); u=((X*c+Y*s)*(-1 if flip else 1)/size+ox)%1.0; v=((-X*s+Y*c)/size+oy)%1.0; n=a.shape[0]
    b=cv2.copyMakeBorder(a,2,2,2,2,cv2.BORDER_WRAP); return cv2.remap(b,(u*n+1.5).astype(np.float32),(v*n+1.5).astype(np.float32),cv2.INTER_CUBIC)
def plate(X,Y,size,**k):
    """ship's plate: how the light sits in the old paint (1 = plain), where it rusts (0..1), the rust itself, relief"""
    g=samp(scan('green_metal_rust','Color'),X,Y,size,**k); L=g@np.array([.114,.587,.299],np.float32); r=sm(-.005,.075,g[...,2]-g[...,1]); r=np.maximum(r,sm(.10,.03,L)*.8); d=samp(scan('green_metal_rust','Displacement',0),X,Y,size,**k); ref=float(np.median(L)); return np.clip(L/ref,.2,1.5),r,g,d
def bloom(X,Y,size,**k):
    """rust that has come through the paint in spots"""
    g=samp(scan('rusty_metal_02','Color'),X,Y,size,**k); r=sm(.12,.42,(g[...,2]-g[...,0])/(g[...,2]+.05)); return r,g
def weld(X,Y,x0,w=13.0,hh=2.0,seed=5):
    """a welded seam, top to bottom at x0: a low dome with fine ripples, never quite straight. A painter has ground the spatter off long ago"""
    h_=X.shape[0]; ys=Y[:,0]; pp=1/(ys[1]-ys[0]); wob=(coat.noise(h_,1,90*pp,seed)[:,0]-.5)*2.6; wd=w*(.93+.14*coat.noise(h_,1,40*pp,seed+1)[:,0]); d=(X-x0-wob[:,None])/(wd[:,None]/2); s=np.cumsum(1/(3.1*(.86+.28*coat.noise(h_,1,9*pp,seed+2)[:,0])))/pp; ph=s[:,None]+.62*d*d; f=ph%1.0; rip=np.where(f<.72,f/.72,(1-f)/.28)
    dome=np.sqrt(np.clip(1-d*d,0,1)); edge=sm(1.35,1.0,np.abs(d))-sm(1.06,.94,np.abs(d)); return dome*hh*(.88+.16*rip)-edge*.10, d
def weep(b,mm,X,Y,length,seed=140):
    """rust that has run down from where it broke through"""
    h,w=b.shape; f=max(1,int(round(1.2/mm))); n=int(length/mm/f); ker=np.exp(-np.arange(n)/(n*.38)).astype(np.float32); ker/=ker.sum(); s=cv2.resize(cv2.GaussianBlur(b,(0,0),1.2/mm),(w//f,h//f),interpolation=cv2.INTER_AREA); s=cv2.filter2D(s,-1,np.r_[ker[::-1],np.zeros(n-1,np.float32)][:,None],borderType=cv2.BORDER_REPLICATE); return cv2.resize(s,(w,h),interpolation=cv2.INTER_LINEAR)
def make(name):
    P=name.endswith('-p'); DECK=name.startswith('deck')
    if not DECK:
        page=cv2.imread(f'{H}/old/old-wall{"-p" if P else ""}.png').astype(np.float32)/255; w,h=(4320,2700) if not P else (2025,4383); page=cv2.resize(page,(w,h),interpolation=cv2.INTER_NEAREST); VW=1562.3 if not P else 451.95
    else: w,h=(4080,2550) if not P else (1680,3642); VW=612*1.06 if not P else 352*1.06
    mm=VW/w; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=xx*mm; Y=yy*mm; css=VW/(1.06 if DECK else 1)/(393 if P else 1440)
    if not DECK:
        L,r,g,d=plate(X,Y,1000,ox=.30 if not P else .70,oy=.306 if not P else .30); xw=(951 if not P else 213)*css; wh,wd=weld(X,Y,xw+(1.0 if not P else 0),14.5 if not P else 12.0,2.6 if not P else 2.2); rb,gb=bloom(X,Y,620,ox=.15,oy=.1); low=coat.fbm(h,w,170/mm,4,3)
        brk=coat.fbm(h,w,46/mm,4,77); near=np.exp(-((np.abs(wd)-1.0)/(.5+2.6*np.clip(brk-.42,0,1)*2))**2)*np.clip((brk-.40)*5,0,1)*.95+np.exp(-((VW*h/w-Y)/(60 if not P else 26))**2)*(.70 if not P else .45)+np.exp(-((VW-X)/46)**2)*(.58 if not P else .3); txt=cv2.GaussianBlur((np.abs(page-page[5,5]).max(2)>.12).astype(np.float32),(0,0),9/mm)
        k=np.clip(near*1.05+(low-.52)*1.9-.42-.35*np.minimum(1,txt*1.6),0,1); k=k*sm(480,610,Y/css) if P else k; b=np.clip(rb*sm(.06,.40,k)*1.15,0,1)      # on the phone the letters are small: keep the rust out of them
        # runs: rust that has wept down from the seam and the worst spots
        src=cv2.GaussianBlur(b,(0,0),1.2/mm); n=int(150/mm); ker=np.exp(-np.arange(n)/(n*.38)).astype(np.float32); ker/=ker.sum(); run=cv2.filter2D(src,-1,np.r_[np.zeros(n-1,np.float32),ker][::-1][:,None] if False else np.r_[ker[::-1],np.zeros(n-1,np.float32)][:,None],borderType=cv2.BORDER_REPLICATE); st=coat.fbm(h,w,7/mm,3,140,sx=.5,sy=16); run=np.clip(run*2.0*sm(.40,.72,st),0,.55)
        chalk=np.clip(.10+(low-.5)*.5,0,.32)[...,None]; o=page*(1-chalk)+np.array([.80,.88,.93],np.float32)*chalk; o=o*(np.clip(L,.4,1.25)[...,None]**.75); o=o*(1-run[...,None])+np.array([.20,.40,.62],np.float32)*run[...,None]*L[...,None]
        gs=np.clip(g*2.0,0,1); o=o*(1-(r*.9)[...,None])+np.clip(gs*np.array([.72,.92,1.06],np.float32),0,1)*(r*.9)[...,None]; o=o*(1-b[...,None])+gb*np.array([.80,.86,.92],np.float32)*b[...,None]
        rel=wh+(d-cv2.GaussianBlur(d,(0,0),60/mm))*1.5+(cv2.GaussianBlur(d,(0,0),60/mm)-.4)*.9+b*.16*(.5+gb[...,2])+(low-.5)*.8
    else:
        L,r,g,d=plate(X,Y,640,ox=.10 if not P else .62,oy=.05 if not P else .37,rot=90); low=coat.fbm(h,w,120/mm,4,8); pale=np.array([.835,.862,.848],np.float32)      # RAL 7035, the light grey every deck and bulkhead offshore gets
        rb,gb=bloom(X,Y,300,ox=.35,oy=.4)
        if P or os.environ.get('DECKWELD','0')!='1': wh,wd=0*X,0*X+99      # a weld this close looks like a hose to anyone who has not made one
        else: yw=608*css+VW*h/w*.03/1.06; wh,wd=weld(Y.T.copy(),X.T.copy(),yw,12.5,2.1); wh,wd=wh.T,wd.T      # across, between the headline and the words: the line under a heading, in steel
        brk=np.where(wd>0,coat.fbm(h,w,34/mm,4,81),coat.fbm(h,w,28/mm,4,97)-.05); k=np.clip(np.exp(-((np.abs(wd)-1.0)/(.25+1.1*np.clip(brk-.5,0,1)*2))**2)*np.clip((brk-.56)*7,0,1),0,1); b=np.clip(rb*sm(.25,.6,k),0,1)*.9
        o=pale*(np.clip(L,.55,1.05)[...,None]**.60)*(1+(low[...,None]-.5)*.06); gs=np.clip(g*2.0,0,1); rr_=(r*.8*sm(1.25,.95,L)*(1-.92*(sm(640,650,Y/css)*sm(880,860,Y/css)*sm(640,600,X/css) if not P else sm(285,295,Y/css)*sm(400,390,Y/css))))[...,None]; o=o*(1-rr_)+np.clip(gs*np.array([.62,.80,.95],np.float32),0,1)*rr_; o=o*(1-b[...,None])+gb*np.array([.80,.86,.92],np.float32)*b[...,None]; rel=wh+(d-cv2.GaussianBlur(d,(0,0),30/mm))*.62+(low-.5)*.22
    rel=rel-np.percentile(rel,1)+.25; cv2.imwrite(f'{H}/old/steel-{name}.jpg',(np.clip(o,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95]); cv2.imwrite(f'{H}/old/steel-{name}-h.png',(np.clip(rel/3.0,0,1)*65535).astype(np.uint16)); print(name,w,h,'relief mm',rel.min().round(2),rel.max().round(2))
if __name__=='__main__': [make(n) for n in sys.argv[1:] or ('wall','wall-p','deck','deck-p')]
