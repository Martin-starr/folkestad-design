"""Blasted steel as a height map in micrometres, with an exact depth from the deepest valley to the highest peak along the cut (row 0).
   field(Rz,width_um,depth_um,step,seed) -> float32 rows x columns. Big hits, small teeth on them, long waves taken out the way a stylus instrument does it."""
import math,numpy as np,subprocess,os,tempfile
from scipy.ndimage import gaussian_filter as G
H=os.path.dirname(os.path.abspath(__file__))
def raw(rz,w,d,st,seed,sc,cov=6.5):
    m=int(math.ceil(rz*sc*1.6/st)); w+=2*m*st; d+=2*m*st      # hits need neighbours: the rim, where they are fewer, is cut away
    nx,ny=int(round(w/st)),int(round(d/st)); f=tempfile.mktemp(); subprocess.run([H+'/tooth',f,str(st),'0',str(nx),str(ny),'1','0',str(w),str(rz),str(seed)],check=True,capture_output=True,env={**os.environ,'SC':str(sc),'COV':str(cov)}); h=np.fromfile(f,np.float32).reshape(ny,nx); os.remove(f); h=h[m:ny-m,m:nx-m]; return h/h.std()
def field(rz,w,d,st,seed,see=None,sc=2.2):
    """see = the stretch of the cut that shows (um). The whole surface is set to the wanted depth first, then the cut is laid where the depth is right, not stretched to fit."""
    s=max(rz,4.5); D=d+max(260,3*s); h=raw(s,w,D,st,seed,sc)+raw(s,w,D,st,seed+50,sc*.42)*.34+raw(s,w,D,st,seed+90,max(sc*.18,2.2*st/s))*.13
    if s>20: h+=raw(s,w,D,st,seed+120,max(sc*.075,2.4*st/s))*.05
    h=G(h,max(.45,s*.011/st)); h-=G(h,s*1.7/st,mode='reflect'); h/=h.std(); h=np.where(h<0,-1.9*np.tanh(-h/1.9),2.3*np.tanh(h/2.3));      # no caves, no towers
    a,b=see or (0,w); q=h[:,int(a/st):int(b/st)]; pv=q.max(1)-q.min(1); k=rz/np.median(pv); n=h.shape[0]-int(d/st); m=q.mean(1,keepdims=True); cr=np.count_nonzero(np.diff(np.sign(q-m),axis=1),axis=1); mid=1-np.abs(q.argmin(1)/q.shape[1]-.5)*1.2
    ok=np.abs(pv[:n]*k/rz-1)<.03; score=np.where(ok,mid[:n]*.6+cr[:n]/cr[:n].max(),-1); r=int(score.argmax()); h=h[r:r+int(d/st)]*k; c=h[0,int(a/st):int(b/st)]; h*=rz/(c.max()-c.min()); return (h-c.mean()).astype(np.float32),2*len(c)*st/max(1,cr[r])
