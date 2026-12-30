"""Metres painted on the floor beside the rail, in the camera's own perspective. ruler('d') -> svg paths and texts for a picture of W x H"""
import numpy as np
CAM=dict(d=((-.56,-.78,.60),(.12,1.5,.10),24,(2880,1620),'H'),p=((-.42,-1.75,1.05),(.16,1.5,.10),27,(1550,2125),'V'))
def proj(t):
    a,b,l,(W,H),fit=CAM[t]; a=np.array(a,float); f=np.array(b,float)-a; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); k=l/36*W if fit=='H' else l/24*H
    def P(x,y,z=0.): v=np.array((x,y,z))-a; d=v@f; return np.array((W/2+k*(v@r)/d,H/2-k*(v@u)/d))
    return P,W,H
def ruler(t,x0=-.27,x1=-.40,tx=-.47,size=.20):
    P,W,H=proj(t); o=[]; line=[P(x0,y) for y in np.linspace(.35 if t=='d' else .0,8,2)]; o.append('<path d="M%.1f %.1fL%.1f %.1f"/>'%(*line[0],*line[1]))
    for m in range(1,9):
        a,b=P(x0,m),P(x1,m); w=max(.7,min(5,np.linalg.norm(P(0,m+.012)-P(0,m)))); o.append('<path d="M%.1f %.1fL%.1f %.1f" stroke-width="%.2f"/>'%(*a,*b,w))
        c=P(tx,m); ux=(P(tx+.01,m)-c)/.01*size/100; uy=(P(tx,m+.01)-c)/.01*size/100*2.5; o.append('<text transform="matrix(%.4f %.4f %.4f %.4f %.1f %.1f)" text-anchor="end" y="%d">%d</text>'%(ux[0],ux[1],-uy[0],-uy[1],*c,33,m))
    return f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'+''.join(o)+'</svg>'
if __name__=='__main__':
    for t in 'dp': P,W,H=proj(t); print(t,[[round(c[0]/W,4),round(1-c[1]/H,4)] for c in (P(-.03,y,.075) for y in range(9))]); print([(m,P(-.47,m).round()) for m in(1,2,4,8)]); print(ruler(t)[:400])
