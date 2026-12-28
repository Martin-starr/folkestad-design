"""A real open-cell sponge grain, built from its cells: every strut is an edge between three bubbles. Saves foam.npz."""
import numpy as np, sys, time
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
def make(N=215,cell=.212,R=1.0,seed=4,out='foam.npz',form=1):
    rng=np.random.default_rng(seed); t0=time.time(); L=1.28
    g=np.arange(-L-cell,L+cell*1.5,cell); P=np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3); P=P+rng.uniform(-.46,.46,P.shape)*cell; T=cKDTree(P)
    ax=np.linspace(-L,L,N,dtype=np.float32); X,Y,Z=np.meshgrid(ax,ax,ax,indexing='ij'); Q=np.stack([X,Y,Z],-1).reshape(-1,3)
    # chunk: a rounded, torn block
    rng=np.random.default_rng(100+form); waves=[(rng.normal(size=3)*2.1,rng.uniform(0,6.28),.075) for _ in range(6)]+[(rng.normal(size=3)*5.0,rng.uniform(0,6.28),.026) for _ in range(9)]
    nz=np.zeros(len(Q),np.float32)
    for k,p,a in waves: nz+=a*np.sin(Q@k.astype(np.float32)+p)
    q=np.abs(Q/np.array([1.02,.92,.86],np.float32)); shape=(q**2.7).sum(1)**(1/2.7)-R*.93-nz
    ok=shape<.06; f=np.full(len(Q),.2,np.float32); d,i=T.query(Q[ok],k=3,workers=1)
    edge=d[:,2]-d[:,0]; face=d[:,1]-d[:,0]; thick=.0225+.015*np.clip(1-edge*9,0,1)
    a=np.minimum(i[:,0],i[:,1]).astype(np.int64); b=np.maximum(i[:,0],i[:,1]).astype(np.int64); closed=((a*7919+b*104729)%997)/997.
    skin=np.where(closed<.20,face-.010,1.0)          # one cell wall in five still has its skin, like real foam
    f[ok]=np.minimum(edge-thick,skin); f=np.maximum(f,shape); f=gaussian_filter(f.reshape(N,N,N),.75)
    v,fc,_,_=marching_cubes(f,0.0); v=v/(N-1)*2*L-L
    # keep the one big piece
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e=np.concatenate([fc[:,[0,1]],fc[:,[1,2]]]); n,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),False); big=np.bincount(lab).argmax(); keep=lab==big; mp=np.cumsum(keep)-1; fc=mp[fc[keep[fc[:,0]]]]; v=v[keep]
    np.savez(out,v=v.astype(np.float32),f=fc[:,::-1].astype(np.int32)); print('foam',len(v),'points',len(fc),'faces',round(time.time()-t0),'s')
if __name__=='__main__': make(form=int(sys.argv[1]) if len(sys.argv)>1 else 1,N=int(sys.argv[2]) if len(sys.argv)>2 else 215)
