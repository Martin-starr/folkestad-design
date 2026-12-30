"""vista.py out.png [size] | vista.py into pic.png cx cy r ... | vista.py door pic.png "x,y x,y x,y x,y" cx horizon unit [data.png] | vista.py behind pic.png horizon unit    A misty fjord for whatever is seen through an opening. Painted, not rendered: ridges from fractal lines, fog in every valley, water that mirrors them. No library but numpy and opencv.
   Film studios call it a matte painting. Flat 3D hills look cheap the moment they fill the screen. `into` lays it inside a circle (centre and radius in pixels) of a finished picture and leaves the light around the opening alone. `door` lays it inside a four-cornered opening: cx and horizon say where its middle goes (the horizon is the camera's eye level, print it from the camera), unit is half its width in pixels, and the depth map keeps things that stand in front. `behind` puts the hills behind something that stands against a pale sky (a bridge, a building): only pixels that are pale and without colour change, down to the horizon row. THR=208,1344,192: brighter than 208 is sky, below row 1344 brighter than 192 (old hills there), so that bright steel is left alone. PALE=.62 = how much of its contrast is left: seen from indoors, daylight is almost white. SEED=7 WATER=.10 (where the water starts, 0 = eye level)"""
import sys,os,numpy as np,cv2
R=np.random.default_rng(int(os.environ.get('SEED','7'))); W0=float(os.environ.get('WATER','.10'))
def line(n,f0,oct,fall,sharp=0):          # one fractal line, -1 to 1
    x=np.linspace(0,1,n); y=np.zeros(n); a=1.; f=f0
    for k in range(oct):
        g=R.uniform(-1,1,int(f)+4); t=x*f+R.uniform(0,1); i=t.astype(int); u=t-i; u=u*u*(3-2*u); v=g[i]*(1-u)+g[i+1]*u; y+=a*(np.abs(v)*2-1 if k<sharp else v); a*=fall; f*=2.03
    return y/np.abs(y).max()
def cloud(n,fx,fy,oct=5,w=None):          # soft two-dimensional noise, wide and flat when fx<fy
    w=w or n; fx=fx*w/n; y=np.zeros((n,w),np.float32); a=1.; s=0
    for k in range(oct): g=R.uniform(-1,1,(int(fy*2**k)+3,int(fx*2**k)+3)).astype(np.float32); y+=a*cv2.resize(g,(w,n),interpolation=cv2.INTER_CUBIC); s+=a; a*=.55
    return y/s
def vista(n,wide=1.):                    # wide=3 is three times as broad as it is high, with the same size of mountains
    nx=int(n*wide)
    v=np.linspace(-1,1,n)[:,None].astype(np.float32); u=np.linspace(-1,1,nx).astype(np.float32); px=2/n
    top,low=np.array([222,226,229.]),np.array([243,243,239.]); t=np.clip((v+1)/(1+W0),0,1)**1.4; im=(top*(1-t[...,None])+low*t[...,None]).astype(np.float32).repeat(nx,1)
    im+=(cloud(n,1.4,5,w=nx)*5.5*(1-t*.6))[...,None]
    # far to near: height of the ridge, how rough, colour, how much fog lies at its foot
    L=[(.46,.17,3,.50,1,(213,219,222),.95),(.33,.13,4,.52,1,(200,208,212),.90),(.22,.10,4,.55,1,(184,194,199),.82),(.125,.075,5,.56,0,(163,175,179),.70),(.050,.045,5,.58,0,(134,148,150),.45)]
    for k,(h,a,f,fall,sh,c,fog) in enumerate(L):
        y=line(nx,f*wide,9,fall,sh); tilt=(u*(.10 if k%2 else -.12)*(1.2-k*.2)); H=W0-h-a*y+tilt
        if k>=3: trees=np.abs(line(nx,(190+60*k)*wide,4,.7))*(.007 if k==3 else .011); H=H-trees*(1+.6*line(nx,14*wide,3,.6))     # the tops of the spruce
        if k==4: H=H+np.clip((-u-.02)*.55,0,.5)                                   # the nearest headland only comes in from the right
        m=np.clip((v-H[None,:])/px*.7+.5,0,1); d=np.clip((v-H[None,:])/np.maximum(W0-H[None,:],1e-3),0,1); g=(d**1.7)*fog; tex=cloud(n,9+6*k,16+9*k,5,w=nx)*(3+3.2*k)*(1-g)
        col=np.array(c,np.float32)[None,None]*(1-g[...,None])+np.array([240,241,238],np.float32)*g[...,None]+tex[...,None]; m=m*(v<W0+.002); im=im*(1-m[...,None])+col*m[...,None]
    # water: the same picture upside down, smeared, a little darker, broken up by ripples that grow towards you
    y0=int((W0+1)/2*n); hh=n-y0; src=np.clip(y0-1-(np.arange(hh)*.92).astype(int),0,n-1); ref=im[src]; ref=cv2.GaussianBlur(ref,(0,0),sigmaX=n*.004,sigmaY=n*.010)
    w=np.linspace(0,1,hh,dtype=np.float32)[:,None]; q=np.zeros((hh,nx),np.float32)
    for k,(fx,fy,lo,hi) in enumerate(((26,420,0,.18),(15,230,.06,.42),(9,120,.2,.8),(5,64,.45,1.4))):
        z=np.clip((w-lo)/.08,0,1)*np.clip((hi-w)/.18,0,1); q+=cloud(n,fx,fy,4,w=nx)[:hh]*z*(3.5+2.6*k)
    sheen=np.exp(-((u[None,:]+.12)/.42)**2)*(1-w)*7; ref=ref*(.965-.05*w[...,None])+q[...,None]*np.array([1,1.02,1.04],np.float32)+sheen[...,None]; k=np.clip(w*28,0,1)[...,None]; im[y0:]=im[y0:]*(1-k)*0+ref*k+np.array([240,241,238],np.float32)*(1-k)
    fogband=np.exp(-((v-W0)/.055)**2)*.34; im=im*(1-fogband[...,None])+np.array([243,244,241],np.float32)*fogband[...,None]
    im+=R.normal(0,1.1,(n,nx,1)).astype(np.float32); return np.clip(im,0,250)
def into(f,cx,cy,r,P):
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED); al=a[:,:,3:] if a.shape[2]==4 else None; b=a[:,:,:3].astype(np.float32); s=int(2*r+8)|1; p=cv2.resize(P,(s,s),interpolation=cv2.INTER_AREA); x0=int(round(cx-s/2)); y0=int(round(cy-s/2)); H,W=b.shape[:2]
    yy,xx=np.mgrid[0:s,0:s].astype(np.float32); d=np.hypot(xx+x0-cx,yy+y0-cy); m=np.clip(r-1.5-d+.5,0,1)[...,None]; glow=np.exp(-np.clip(r-d,0,None)/(r*.030))[...,None]*.55; p=p*(1-glow)+np.array([238,239,237],np.float32)*glow      # light creeps in over the edge
    ys,ye,xs,xe=max(0,y0),min(H,y0+s),max(0,x0),min(W,x0+s); c=(slice(ys-y0,ye-y0),slice(xs-x0,xe-x0)); b[ys:ye,xs:xe]=b[ys:ye,xs:xe]*(1-m[c])+p[c][...,::-1]*m[c]; o=np.clip(b,0,255).astype(np.uint8); cv2.imwrite(f,o if al is None else np.dstack([o,al]),[cv2.IMWRITE_PNG_COMPRESSION,3])
def pale(P,k): return 252-(252-P)*k
def door(f,quad,cx,hy,unit,data,P):
    raw=cv2.imread(f,cv2.IMREAD_UNCHANGED); a=raw[:,:,:3].astype(np.float32); H,W=a.shape[:2]; q=np.array([[float(v) for v in c.split(',')] for c in quad.split()]); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(np.float32)/255
    if data: d=cv2.resize(cv2.imread(data)[:,:,2],(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32); m*=np.clip((d-246)/6,0,1)
    m*=np.clip((a.min(2)-188)/14,0,1); s=int(2*unit); p=cv2.resize(P,(s,s),interpolation=cv2.INTER_AREA); x0=int(cx-unit); y0=int(hy-(W0+1)*unit); L=np.full((H,W,3),252,np.float32); ys,ye,xs,xe=max(0,y0),min(H,y0+s),max(0,x0),min(W,x0+s); L[ys:ye,xs:xe]=p[ys-y0:ye-y0,xs-x0:xe-x0]
    if y0>0: L[:y0,xs:xe]=p[0:1,xs-x0:xe-x0]
    a=a*(1-m[...,None])+L[...,::-1]*m[...,None]; raw[:,:,:3]=np.clip(a,0,255).astype(np.uint8); cv2.imwrite(f,raw,[cv2.IMWRITE_PNG_COMPRESSION,3])
def behind(f,hy,unit,k):
    raw=cv2.imread(f,cv2.IMREAD_UNCHANGED); a=raw[:,:,:3].astype(np.float32); H,W=a.shape[:2]; hy=int(hy); n=int(2*unit); P=vista(n,W/n+.02)[:,:W,::-1]; top=int(hy-1.3*unit); L=a.mean(2); t1,rw,t2=[float(v) for v in os.environ.get('THR','205,99999,205').split(',')]; T=np.where(np.arange(H)<rw,t1,t2)[:,None]; m=((L>T)&(a.max(2)-a.min(2)<13)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.7); m[hy:]=0
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); s=(m>.99)&(yy<max(top,H*.12)); idx=np.flatnonzero(s.ravel())[::97]; X=np.c_[np.ones(len(idx)),xx.ravel()[idx]/W,yy.ravel()[idx]/H]; c=np.linalg.lstsq(X,a.reshape(-1,3)[idx],rcond=None)[0]; sky=c[0]+c[1]*(xx/W)[...,None]+c[2]*(yy/H)[...,None]      # what the sky would be without the old hills
    r=np.ones((H,W,1),np.float32); y0=hy-int((W0+1)*unit); ys=max(0,y0); t=np.clip((np.linspace(-1,1,n)+1)/(1+W0),0,1)**1.4; g=(225.7*(1-t)+241.7*t)[ys-y0:hy-y0,None,None]; r[ys:hy]=1-k*(g-P[ys-y0:hy-y0].mean(2,keepdims=True))/g; w=np.clip((yy-top)/(.3*unit),0,1)*m; new=sky*r+R.normal(0,.7,(H,W,1)); a=a*(1-w[...,None])+new*w[...,None]; raw[:,:,:3]=np.clip(a,0,255).astype(np.uint8); cv2.imwrite(f,raw,[cv2.IMWRITE_PNG_COMPRESSION,3])
if __name__=='__main__':
    A=sys.argv[1:]
    if not A: sys.exit(__doc__)
    if A[0]=='into':
        P=pale(vista(int(os.environ.get('N','2600'))),float(os.environ.get('PALE','.8'))); [into(A[i],float(A[i+1]),float(A[i+2]),float(A[i+3]),P) for i in range(1,len(A),4)]
    elif A[0]=='behind': behind(A[1],float(A[2]),float(A[3]),float(os.environ.get('PALE','.62')))
    elif A[0]=='door': door(A[1],A[2],float(A[3]),float(A[4]),float(A[5]),A[6] if len(A)>6 else None,pale(vista(int(2*float(A[5]))),float(os.environ.get('PALE','.62'))))
    else: cv2.imwrite(A[0],vista(int(A[1]) if len(A)>1 else 1400)[...,::-1])
