"""Steel that has been under the grinder: every pass of the disc leaves a patch of arcs, and the light fans out across them. Writes tex/grind-dir.png (which way the scratches run, as a vector), tex/grind-line.png (R the scratches themselves, G how polished the patch is, B what is left of the old scale). One tile is 360 mm"""
import numpy as np,cv2,os
H=os.path.dirname(os.path.abspath(__file__)); N=4096; MM=360.0; p=N/MM; r=np.random.default_rng(11)
TH=np.zeros((N,N),np.float32); LN=np.full((N,N),.5,np.float32); PO=np.full((N,N),.5,np.float32)
def oned(n,cells,sd):      # noise along the radius: many fine lines, a few deep ones
    q=np.random.default_rng(sd); a=q.random(int(n)).astype(np.float32); b=cv2.GaussianBlur(a[None,:],(0,0),1.1)[0]; c=cv2.GaussianBlur(q.random(int(n)).astype(np.float32)[None,:],(0,0),4.0)[0]; b=(b-b.mean())/b.std(); c=(c-c.mean())/c.std(); return b*.7+c*.5
edge=cv2.GaussianBlur(r.random((N,N)).astype(np.float32),(0,0),1.1*p); edge=(edge-edge.mean())/edge.std()
rag=cv2.GaussianBlur(r.random((N,N)).astype(np.float32),(0,0),.35*p); rag=(rag-rag.mean())/rag.std()
for k in range(620):
    cx,cy=r.random(2)*N; a=r.normal(.6,.75); L=r.uniform(26,58)*p; Wd=r.uniform(9,20)*p; Rk=r.uniform(46,62)*p*(1 if r.random()<.8 else -1)      # the patch: half length, half width; how round the arcs are
    R_=int(L*1.25); ys=np.arange(int(cy)-R_,int(cy)+R_); xs=np.arange(int(cx)-R_,int(cx)+R_); X,Y=np.meshgrid(xs-cx,ys-cy); u=X*np.cos(a)+Y*np.sin(a); v=-X*np.sin(a)+Y*np.cos(a)
    iy=ys%N; ix=xs%N; e=edge[np.ix_(iy,ix)]; g=rag[np.ix_(iy,ix)]; d=1-np.sqrt((u/L)**2+(v/Wd)**2)+e*.10+g*.05; m=d>.0
    ox,oy=-np.sin(a)*Rk,np.cos(a)*Rk; dx,dy=X-ox,Y-oy; rad=np.hypot(dx,dy); th=np.arctan2(dy,dx)+np.pi/2; tab=oned(8000,0,1000+k); ln=np.interp(rad-abs(Rk)+4000*.5,np.arange(8000),tab)
    q=np.ix_(iy,ix); T_=TH[q]; T_[m]=th[m]; TH[q]=T_; l_=LN[q]; mm=np.clip(d/.10,0,1); l_[m]=(l_*(1-mm)+(.5+ln*.16)*mm)[m]; LN[q]=l_; po=r.uniform(.15,.95); P_=PO[q]; P_[m]=(P_*(1-mm)+po*mm)[m]; PO[q]=P_
sc=cv2.GaussianBlur(r.random((N,N)).astype(np.float32),(0,0),.55*p); sc=(sc-sc.mean())/sc.std(); big=cv2.GaussianBlur(r.random((N,N)).astype(np.float32),(0,0),16*p); big=(big-big.mean())/big.std(); pit=np.clip((sc+big*.55-1.95)/.5,0,1)
cv2.imwrite(H+'/tex/grind-dir.png',np.dstack([np.full_like(TH,.5),np.sin(TH)*.5+.5,np.cos(TH)*.5+.5])[::-1].__mul__(65535).clip(0,65535).astype(np.uint16)); cv2.imwrite(H+'/tex/grind-line.png',np.dstack([pit,PO,np.clip(LN,0,1)])[::-1].__mul__(65535).clip(0,65535).astype(np.uint16)); print('grind',N,'px',MM,'mm')
