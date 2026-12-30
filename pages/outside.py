"""What you see through the works' two doors: a real moor at dusk, real hills at dawn (Poly Haven, CC0)."""
import numpy as np,cv2,os
from PIL import Image
U=os.path.expanduser
VIEW={0:dict(f='belfast_sunset',x=.615,hz=.505,deg=52,sky=.68,gain=(1.02,.95,.94),gam=.92,door=(.32,.64)),3:dict(f='bell_park_dawn',x=.345,hz=.489,deg=50,sky=.56,gain=(1.05,.99,.90),gam=.84,door=(.28,.66))}
LORRY={0:dict(f='dusk',nose=.46,h=.40,g=(92,82,82),lit=1),3:dict(f='dawn',nose=.275,h=.385,g=(176,166,148),lit=0)}      # nose: how far across the door the lorry reaches. h: its height, in doors
def yard(w,bay,box,hz,q):      # a gravel yard with the firm's lorry in it, seen by somebody 1.6 m tall
    v=LORRY[bay]; x0,y0,x1,y1=box; H,W=w.shape[:2]; rg=np.random.default_rng(bay+3); lh=v['h']*(y1-y0); foot=hz+lh*1.6/3.45; far=hz+(foot-hz)*.56; Y=np.arange(H,dtype=np.float32)[:,None]; X=np.arange(W,dtype=np.float32)[None]
    t=np.clip((Y-hz)/(y1-hz),0,None); wob=cv2.GaussianBlur(rg.normal(0,1,(1,W)).astype(np.float32),(0,0),60*q)*26*q*8; edge=np.clip((Y-far-wob*.5)/(10*q),0,1); n=np.zeros((H,W),np.float32)
    for s_,a_ in((.8,1.0),(1.8,.8),(5,.38)): z=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=s_*q*2.2,sigmaY=s_*q*.9); n+=a_*z/z.std()
    lum=w.mean(-1); lum=cv2.GaussianBlur(lum,(0,0),140*q); g=np.array(v['g'],np.float32)*(1+.040*n[...,None]*np.clip(t[...,None]*1.6,.2,1))*(.86+.22*np.clip(t,0,1))[...,None]; g=np.broadcast_to(g,w.shape); w=w*(1-edge[...,None])+g*edge[...,None]
    im=Image.open(U(f"~/ren/local/gb-lorry-{v['f']}.png")).convert('RGBA'); a=np.asarray(im).astype(np.float32)/255; ys,xs=np.nonzero(a[...,3]>.5); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; al=a[...,3:]; c=a[...,:3]; hh,ww=c.shape[:2]
    pane=(np.mgrid[0:hh,0:ww][1]>ww*.79)&(np.mgrid[0:hh,0:ww][0]<hh*.52)&(c.min(-1)>.52)&(np.abs(c.max(-1)-c.min(-1))<.10)&(np.mgrid[0:hh,0:ww][0]>hh*.27); pane=cv2.GaussianBlur(cv2.morphologyEx(pane.astype(np.float32),cv2.MORPH_OPEN,np.ones((3,3))),(0,0),.8)[...,None]; al=al*(1-.82*pane)      # you see the moor through the cab
    s=lh/hh; lw=round(ww*s); lh_=round(hh*s); pm=cv2.resize(np.concatenate([c*al,al],-1),(lw,lh_),interpolation=cv2.INTER_AREA); X0=round(x0+v['nose']*(x1-x0))-lw; Y0=round(foot)-lh_
    sh=np.exp(-(((X-(X0+lw*.52))/(lw*.50))**4+((Y-foot-2*q)/(lh*.040))**2))*.72+np.exp(-(((X-(X0+lw*.52))/(lw*.56))**4+((Y-foot-6*q)/(lh*.12))**2))*.28; w=w*(1-.80*sh[...,None])
    a0,b0=max(0,X0),min(W,X0+lw); S=pm[:,a0-X0:b0-X0]; R=w[Y0:Y0+lh_,a0:b0]; w[Y0:Y0+lh_,a0:b0]=R*(1-S[...,3:])+S[...,:3]*255*(np.array((.88,.82,.82),np.float32) if v['lit'] else .97)+S[...,3:]*np.array((6,5,6) if v['lit'] else (14,13,11),np.float32)*.9
    if v['lit']:      # its lamps are on
        hx,hy=X0+lw*.985,Y0+lh_*.835; d=np.hypot(X-hx,(Y-hy)*1.15)/q; w=w+(np.array([255,226,170],np.float32)*(1.0*np.exp(-(d/11)**2)+.42*np.exp(-d/34)+.13*np.exp(-d/120))[...,None]); pool=np.exp(-(((X-hx-150*q)/(190*q))**2+((Y-foot-8*q)/(20*q))**2))*np.clip((X-hx)/(40*q),0,1); w=w+np.array([255,220,165],np.float32)*(.30*pool)[...,None]
        tx,ty=X0+lw*.008,Y0+lh_*.80; d=np.hypot(X-tx,Y-ty)/q; w=w+np.array([255,40,24],np.float32)*(.55*np.exp(-d/12)+.10*np.exp(-d/60))[...,None]
    return np.clip(w,0,255)
def outside(img,bay):
    v=VIEW[bay]; a=np.asarray(img).astype(np.float32); H,W=a.shape[:2]; m=np.asarray(Image.open(U(f'~/uk/out/nm-mask-bay{bay}.png')).convert('L').resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    s=slice(int(v['door'][0]*W),int(v['door'][1]*W)); k=np.zeros_like(m); k[:,s]=m[:,s]; n,l,st,_=cv2.connectedComponentsWithStats((k>.5).astype('uint8')); big=st[1:][st[1:,4]>W*H*.002]; x0,y0=big[:,0].min(),big[:,1].min(); x1,y1=(big[:,0]+big[:,2]).max(),(big[:,1]+big[:,3]).max(); k[:y0-3]=0
    P=np.asarray(Image.open(U(f"~/hd/{v['f']}.jpg"))).astype(np.float32); ph,pw=P.shape[:2]; cw=v['deg']/360*pw; q=(x1-x0)/cw; ch=(y1-y0)/q; cx=v['x']*pw; ty=v['hz']*ph-v['sky']*ch
    M=np.float32([[1/q,0,cx-cw/2-x0/q],[0,1/q,ty-y0/q]]); w=cv2.warpAffine(P,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT); w=cv2.GaussianBlur(w,(0,0),W/3840*1.0); w=255*(np.clip(w/255,0,1)**v['gam'])*np.array(v['gain'],np.float32); g_=w.mean(-1,keepdims=True); w=w*.86+g_*.14 if bay==0 else w*.84+np.array([238,216,190],np.float32)*.16
    w=yard(w,bay,(x0,y0,x1,y1),y0+v['sky']*(y1-y0),W/3840)
    k=k[...,None]; glow=cv2.GaussianBlur(k[...,0],(0,0),W/3840*26)[...,None]*(1-k); o=a*(1-k)+w*k+glow*np.array([9,8,8],np.float32)*(1 if bay else .6); print('door',bay,(x0,y0,x1,y1),'scale',round(q,2)); return Image.fromarray(np.clip(o,0,255).round().astype('uint8'))
if __name__=='__main__':
    L=[outside(Image.open(U(f'~/ren/full/r2ni-bay{b}.png')).convert('RGB'),b) for b in(0,3)]; S=Image.new('RGB',(1930*2,1200)); [S.paste(m.resize((1920,1200),Image.LANCZOS),(i*1940,0)) for i,m in enumerate(L)]; S.save('/tmp/o.png')
