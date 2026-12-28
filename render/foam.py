"""A real open-cell sponge grain, built from its cells: every strut is an edge between three bubbles. Saves foam.npz."""
import numpy as np, sys, time
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
def seat(f,v,n,L,N,form):
    r=np.random.default_rng(70+form); h=2*L/(N-1); G=np.stack(np.gradient(f,h),-1); take=[]; tree=None
    cand=v[r.permutation(len(v))[:n*14]]; ij=np.clip(np.round((cand+L)/h).astype(int),0,N-1); g=G[ij[:,0],ij[:,1],ij[:,2]]; g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9; del G
    size=.027+.041*r.beta(1.5,2.3,len(cand)); cell={}; q=.09
    for i,c in enumerate(cand):      # no two grains in the same spot
        k=tuple((c//q).astype(int)); near=[j for a in(-1,0,1) for b in(-1,0,1) for d in(-1,0,1) for j in cell.get((k[0]+a,k[1]+b,k[2]+d),())]
        if all(np.linalg.norm(cand[j]-c)>.95*(size[i]+size[j])+.012 for j in near): cell.setdefault(k,[]).append(i); take.append(i)
        if len(take)>=n: break
    c=cand[take]-g[take]*size[take][:,None]*.12; s=size[take]; f=f.copy(); K=.026
    for p,q_,z in zip(c,g[take],s):
        cc=p-q_*z*.30; R=z*.66; w=R+.05; lo=np.maximum(0,np.floor((cc-w+L)/h).astype(int)); hi=np.minimum(N,np.ceil((cc+w+L)/h).astype(int)+1); ax=[np.arange(lo[i],hi[i])*h-L-cc[i] for i in range(3)]
        d=np.sqrt(ax[0][:,None,None]**2+ax[1][None,:,None]**2+ax[2][None,None,:]**2)-R; S=np.s_[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]]; o=f[S]; t=np.clip(.5+.5*(o-d)/K,0,1); f[S]=o*(1-t)+d*t-K*t*(1-t)
    print(len(take),'grains seated'); return f,c,s
def make(N=215,cell=.212,R=1.0,seed=4,out='foam.npz',form=1,grit=0):
    rng=np.random.default_rng(seed); t0=time.time(); L=1.28
    g=np.arange(-L-cell,L+cell*1.5,cell); P=np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3); P=P+rng.uniform(-.46,.46,P.shape)*cell; T=cKDTree(P)
    ax=np.linspace(-L,L,N,dtype=np.float32); X,Y,Z=np.meshgrid(ax,ax,ax,indexing='ij'); Q=np.stack([X,Y,Z],-1).reshape(-1,3)
    # chunk: a rounded, torn block
    rng=np.random.default_rng(100+form); waves=[(rng.normal(size=3)*2.1,rng.uniform(0,6.28),.075) for _ in range(6)]+[(rng.normal(size=3)*5.0,rng.uniform(0,6.28),.026) for _ in range(9)]
    nz=np.zeros(len(Q),np.float32)
    for k,p,a in waves: nz+=a*np.sin(Q@k.astype(np.float32)+p)
    q=np.abs(Q/np.array([1.02,.92,.86],np.float32)); shape=(q**2.7).sum(1)**(1/2.7)-R*.93-nz
    ok=shape<.06; f=np.full(len(Q),.2,np.float32); d,i=T.query(Q[ok],k=3,workers=-1)
    edge=d[:,2]-d[:,0]; face=d[:,1]-d[:,0]; thick=.0225+.015*np.clip(1-edge*9,0,1)
    a=np.minimum(i[:,0],i[:,1]).astype(np.int64); b=np.maximum(i[:,0],i[:,1]).astype(np.int64); closed=((a*7919+b*104729)%997)/997.
    skin=np.where(closed<.20,face-.010,1.0)          # one cell wall in five still has its skin, like real foam
    f[ok]=np.minimum(edge-thick,skin); f=np.maximum(f,shape); f=gaussian_filter(f.reshape(N,N,N),.75*N/215)
    v,fc,_,_=marching_cubes(f,0.0); v=v/(N-1)*2*L-L
    if grit:
        # the abrasive sits IN the foam: each grain is sunk into a strut and the foam closes round its waist like a setting round a stone
        f,gc,gs=seat(f,v,grit,L,N,form); v,fc,_,_=marching_cubes(f,0.0); v=v/(N-1)*2*L-L
    # keep the one big piece
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e=np.concatenate([fc[:,[0,1]],fc[:,[1,2]]]); n,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),False); big=np.bincount(lab).argmax(); keep=lab==big; mp=np.cumsum(keep)-1; fc=mp[fc[keep[fc[:,0]]]]; v=v[keep]
    np.savez(out,**(dict(gc=gc.astype(np.float32),gs=gs.astype(np.float32)) if grit else {}),v=v.astype(np.float32),f=fc[:,::-1].astype(np.int32)); print('foam',len(v),'points',len(fc),'faces',round(time.time()-t0),'s')
if __name__=='__main__': make(form=int(sys.argv[1]) if len(sys.argv)>1 else 1,N=int(sys.argv[2]) if len(sys.argv)>2 else 215,grit=int(sys.argv[3]) if len(sys.argv)>3 else 0)
