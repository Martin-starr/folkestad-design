"""Render set -> the files the pages read.  python3 pack.py excel ~/ren/full"""
import sys,os,numpy as np,cv2
from PIL import Image
SRC=os.path.expanduser(sys.argv[2])+'/'; T=0
def rd(n): return Image.open(SRC+n+'.png').convert('RGB')
def wr(im,out,w=None,q=84,lossless=False,near=False):
    global T
    if w and (w<im.width): im=im.resize((w,round(im.height*w/im.width)),Image.NEAREST if near else Image.LANCZOS)
    out=os.path.expanduser('~/site/'+out); im.save(out,quality=q,method=6,lossless=lossless,**({} if lossless else dict(sharp_yuv=True))); k=os.path.getsize(out)//1024; T+=k; print(f'{out[len(os.path.expanduser("~/site/")):]:34} {im.width}x{im.height} {k} KB',flush=True)
def only(im,mask,fill):      # keep a picture only where it is needed: the rest becomes one calm colour, which weighs nothing
    a=np.asarray(im).astype(np.float32); m=cv2.GaussianBlur(mask.astype(np.float32),(0,0),3)[...,None].clip(0,1); return Image.fromarray((a*m+np.array(fill,np.float32)*(1-m)).round().astype('uint8'))
def ids(n):
    a=np.asarray(rd(n))[...,0]; return (np.round(a/20)*20).astype('uint8')
def sizes(im,name,ws,q=84,**k):
    for w in ws: wr(im,f'{name}-{w}.webp',w,q,**k)
DUSK={1:'#1f4a3a',2:'#1f4a3a',3:'#f1ece1',4:'#bb1e10',5:'#f5c21b',6:'#0b5394',7:'#e9e6df',8:'#e9e6df',9:'#3b93cf'}
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
def oxide(a,m):      # aluminium does not rust brown: it goes chalky and grey
    a=np.asarray(a).astype(np.float32); g=np.clip((a[...,0]-a[...,2]-5)/26,0,1)*m; g=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.1)[...,None]; l=a@np.array((.36,.44,.20),np.float32); l=(l*1.10+14)[...,None]*np.array((1.,1.004,.992),np.float32); return a*(1-g)+np.minimum(l,236)*g
def excel():
    for t,ws in(('d',(3840,2880)),('p',(1550,))):
        if os.environ.get('ONLY',t)!=t: continue
        i=ids(f'r2ex-{t}-id'); m=cv2.dilate((i>0).astype('uint8'),np.ones((15,15))); idm=Image.fromarray(np.repeat(i[...,None],3,2))
        for w in ws: wr(idm,f'excel/{t}-id-{w}.webp',w,lossless=True,near=True)
        old=Image.fromarray(oxide(rd(f'r2ex-{t}-old'),cv2.dilate(((i==140)|(i==160)).astype('u1'),np.ones((3,3))).astype(np.float32)).round().clip(0,255).astype('uint8')); sizes(old,f'excel/{t}-old',ws+((1600,) if t=='d' else ()),85); mean=np.asarray(rd(f'r2ex-{t}-white')).reshape(-1,3).mean(0)
        for k in('white','black'): sizes(only(rd(f'r2ex-{t}-{k}'),m,mean),f'excel/{t}-{k}',ws,84)
        # the same yard in the evening: the black coat is the whole picture, the white one is only needed on the things themselves
        k,w_=[np.asarray(rd(f'r2ee-{t}-{q}')).astype(np.float32)/255 for q in('black','white')]; sizes(rd(f'r2ee-{t}-black'),f'excel/{t}-eve',ws,86); sizes(only(rd(f'r2ee-{t}-white'),m,k.reshape(-1,3).mean(0)*255),f'excel/{t}-evew',ws,84)
        c=np.zeros(i.shape+(3,),np.float32); near=i.copy()
        for _ in range(3): q=cv2.dilate(near,np.ones((3,3))); near=np.where(near==0,q,near)
        for a,b in DUSK.items(): c[near==a*20]=hx(b)
        im=Image.fromarray(((k+np.clip(w_-k,0,1)*c).clip(0,1)*255).round().astype('uint8')); sizes(im,f'excel/{t}-dusk',(1600,) if t=='d' else (1000,),84)
        for q in('one','many','bar'): sizes(rd(f'r2e2-{t}-{q}'),f'excel/{t}-{q}',(2880,) if t=='d' else (1400,),85)
        o,b,w_=[rd(f'r2eh-{t}-one-{q}') for q in('old','black','white')]; d=np.abs(np.asarray(w_).astype(int)-np.asarray(b).astype(int)).max(-1); m=cv2.dilate((d>14).astype('uint8'),np.ones((13,13))); mean=np.asarray(o).reshape(-1,3).mean(0); W=2560 if t=='d' else 1400
        wr(o,f'excel/{t}-chair-old.webp',W,85); [wr(only(v,m,mean),f'excel/{t}-chair-{q}.webp',W,85) for q,v in(('black',b),('white',w_))]
    f=rd('r2e4-four'); a=np.asarray(f).astype(np.float32); H,W=a.shape[:2]; m=np.zeros((H,W),np.float32); m[:int(H*.568),int(W*.785):int(W*.955)]=1; m[a.max(-1)>205]=0; a=oxide(a,m); e=np.array(FOUR,np.float32); bg=np.median(a[:,int(W*.01):int(W*.06)],axis=1); bg=np.stack([np.convolve(np.pad(bg[:,c],60,'edge'),np.ones(121)/121,'valid') for c in range(3)],1)[:,None]; f_=(e[2]/bg[...,2:]).clip(.9,1.1); a=np.clip(a*f_,0,255); a=a+(e-bg*f_)*np.clip(1-np.abs(a-bg*f_).max(-1,keepdims=True)/26,0,1); X=np.minimum(np.arange(W),W-1-np.arange(W))/W; Y=np.arange(H)/H      # the edges of the picture melt into the colour of the section
    m=np.minimum(np.clip(Y/.16,0,1),np.clip((1-Y)/.20,0,1))[:,None]*np.clip(X/.03,0,1)[None]; m=(m*m*(3-2*m))[...,None]; f=Image.fromarray((a*m+e*(1-m)).round().astype('uint8')); [wr(f,f'excel/four-{w}.webp',w,86) for w in(3840,2400)]
    for n,(cx,cy,s,lf) in enumerate(((.133,.53,.80,.10),(.378,.52,.80,.26),(.623,.53,.80,.26),(.870,.53,.80,.26))):      # one by one, for the phone
        r=round(H*s/2); x0,y0=round(cx*W)-r,round(cy*H)-r; q=a[max(0,y0):y0+2*r,max(0,x0):x0+2*r]; q=np.pad(q,((max(0,-y0),2*r-q.shape[0]-max(0,-y0)),(max(0,-x0),2*r-q.shape[1]-max(0,-x0)),(0,0)),'edge'); g=np.minimum(np.arange(2*r),2*r-1-np.arange(2*r))/(2*r); g=np.clip(g/.10,0,1); g=g*g*(3-2*g); l=np.clip((np.arange(2*r)/(2*r)-(lf-.10)*.8)/(lf-(lf-.10)*.8),0,1); l=np.clip((np.arange(2*r)/(2*r)-.284)/.02,0,1) if n==1 else l; l=l*l*(3-2*l); m=(g[:,None]*np.minimum(g,l)[None])[...,None]; wr(Image.fromarray((q*m+e*(1-m)).round().astype('uint8')),f'excel/four-{n}.webp',760,86)
FOUR=(15,97,151)
SQ=dict(d=[(2180,304,19,28,1),(2420,305,22,27,-1),(1184,1387,23,27,1),(1434,1387,17,27,-1)],p=[(674,670,21,26,1),(908,670,22,26,-1)])
def patch(im,t,gone):      # the corners of the door frames came out black: the board beside them goes on into the corner
    if im.width<1500: return im
    a=np.asarray(im).copy(); g=np.asarray(gone)
    for x,y,w,h,d in SQ[t]:
        x-=2;y-=2;w+=4;h+=4; r=a[y:y+h,x:x+w]; s=a[y:y+h,x+w:x+2*w][:,::-1] if d>0 else a[y:y+h,x-w:x][:,::-1]; k=cv2.dilate(((g[y:y+h,x:x+w].max(-1)<40)&(r.max(-1)<46)).astype('u1'),np.ones((3,3)))>0; r[k]=s[k]
    return Image.fromarray(a)
def pane(im):      # you see straight through the cab: the wall or the sky behind it, and a little shine on the glass
    a=np.asarray(im).copy(); H,W=a.shape[:2]; y0,y1,x0,x1=round(H*.285),round(H*.50),round(W*.802),round(W*.932); s=a[y0:y1,x0:x1]; c=s[...,:3].astype(int); m=((c.min(-1)>176)&(c.max(-1)-c.min(-1)<34)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))); n,l,st,_=cv2.connectedComponentsWithStats(m); keep=np.isin(l,[i for i in range(1,n) if st[i,4]>W*H*.0004]).astype(np.float32); keep=cv2.GaussianBlur(cv2.dilate(keep,np.ones((3,3))),(0,0),1.0); g=np.linspace(.30,.12,keep.shape[0])[:,None]; s[...,3]=(s[...,3]*(1-keep*(1-g))).round().astype(np.uint8); a[y0:y1,x0:x1]=s; print('panes',int(keep.sum())); return Image.fromarray(a)
def sureline():
    U=os.path.expanduser('~/uk/out/'); a=np.load(U+'shadow.npy').astype(np.float32); a=cv2.GaussianBlur(a,(0,0),2.6); a=cv2.resize(a,(1080,1530),interpolation=cv2.INTER_AREA); wr(Image.fromarray(a.round().clip(0,255).astype('u1')).convert('RGB'),'sureline/shadow.webp',None,90)
    s_,g_=[np.asarray(Image.open(U+f's6-{k}.png').convert('RGB')).astype(np.float32)/255 for k in('sshade','sgone')]; q=np.clip((s_+.008)/(cv2.GaussianBlur(g_,(0,0),6)+.008),0,1); q=np.where(q>.975,1,q); q=cv2.GaussianBlur(q,(0,0),.7); m=np.zeros(q.shape[:2],np.float32); m[8:-8,8:-8]=1; m=cv2.GaussianBlur(m,(0,0),5)[...,None]; q=q*m+(1-m); wr(Image.fromarray((q*255).round().astype('u1')),'sureline/lorry-shade.webp',None,92)
    o,k,w_=[Image.open(SRC+f'r2sl-lorry-{q}.png').convert('RGBA') for q in('old','black','white')]
    o,k,w_=[pane(q) for q in(o,k,w_)]; wra(o,'sureline/lorry-old.webp',2480,87); wra(k,'sureline/lorry-black.webp',2480,87); D=(np.asarray(w_).astype(int)-np.asarray(k).astype(int)).max(-1); mk=cv2.dilate((D>3).astype('u1'),np.ones((9,9))); wra(only(w_.convert('RGB'),mk,(0,0,0)),'sureline/lorry-white.webp',2480,87)
    K_,W_=[np.asarray(z).astype(np.float32)/255 for z in(k,w_)]
    for n,c in enumerate(('#bb1e10','#f3c32c','#0f5a94','#f1f0ea','#1d4a3a','#121214')):
        z=K_.copy(); z[...,:3]=(K_[...,:3]+np.clip(W_[...,:3]-K_[...,:3],0,1)*hx(c)).clip(0,1); wra(Image.fromarray((z*255).round().astype('u1')),f'sureline/lorry-{n}.webp',760,84)
    for t,ws in(('d',(3840,2880)),('p',(1550,))):
        m=np.asarray(Image.open(SRC+f'r2su-{t}-id.png').convert('L')).astype(np.float32)/255; H,W=m.shape; g0=rd(f'r2su-{t}-gone'); old,gone,wh,bk=[patch(rd(f'r2su-{t}-{k}'),t,g0) for k in('old','gone','white','black')]
        for w in ws+((1600,) if t=='d' else ()): wr(old,f'sureline/{t}-old-{w}.webp',w,86)
        sizes(gone,f'sureline/{t}-gone',ws,86)
        cv=cv2.GaussianBlur(m,(0,0),.55); im=Image.fromarray((cv*255).round().astype('u1'))      # the stair, with soft edges
        for w in ws: wr(im.convert('RGB'),f'sureline/{t}-stair-{w}.webp',w,lossless=True)
        # its shadow: what the stair takes from the light, colour by colour, also where the stair itself is in the way
        O,G=[np.asarray(v).astype(np.float32)/255 for v in(old,gone)]; ra=np.clip((O+.012)/(G+.012),0,1); sh=(np.asarray(Image.open(SRC+f'r2su-{t}-shade.png').convert('L'))>0).astype(np.float32); sh=cv2.GaussianBlur(cv2.resize(sh,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),W/1600).clip(0,1); near=cv2.dilate((m>.02).astype('u1'),np.ones((max(3,W//600),)*2))>0
        ok=(~near)&(sh>.97); S=np.median(ra[ok],0); print('shadow',t,S.round(3)); far=cv2.GaussianBlur(sh,(0,0),W/300); ra=np.where(near[...,None],1+(S-1)*sh[...,None],ra); lit=far<.01; ra=np.where(lit[...,None]&~near[...,None],1.0,ra); wr(Image.fromarray((ra*255).round().astype('u1')),f'sureline/{t}-shade.webp',1920 if t=='d' else 1240,93)
        mean=np.asarray(gone).reshape(-1,3).mean(0); k_=cv2.dilate((m>.02).astype('u1'),np.ones((9,9)))
        for k,i in(('white',wh),('black',bk)): sizes(only(i,k_,mean),f'sureline/{t}-{k}',ws,84)
        for k in('old','steel','white','black'):
            im=rd(f'kn-{t}-{k}')
            if k=='white':      # the floor itself is never painted: only a breath of the colour is left on it, also inside the rings
                P_=(np.asarray(rd(f'kn-{t}-id'))[...,0]>40).astype(np.float32); P_=cv2.GaussianBlur(cv2.dilate(P_,np.ones((5,5))),(0,0),1.6)[...,None]; W_,K_=[np.asarray(rd(f'kn-{t}-{q}')).astype(np.float32) for q in('white','black')]; im=Image.fromarray((K_+(W_-K_)*(P_+(1-P_)*.20)).round().clip(0,255).astype('uint8'))
            sizes(im,f'sureline/{t}-floor-{k}',(2880,) if t=='d' else (1550,),85)
def rda(n): return Image.open(SRC+n+'.png').convert('RGBA')
def wra(im,out,w=None,q=84):
    global T
    if w and w<im.width: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    out=os.path.expanduser('~/site/'+out); im.save(out,quality=q,method=6,alpha_quality=92); k=os.path.getsize(out)//1024; T+=k; print(f'{out[len(os.path.expanduser("~/site/")):]:34} {im.width}x{im.height} {k} KB',flush=True)
def plain(im):      # the extinguisher came with foreign lettering on its foot: painted over with the red around it
    a=np.asarray(im).copy(); x,y,w,h=3708,1876,72,36; r=a[y:y+h,x:x+w]; m=cv2.dilate(((r[...,1]>46)&(r[...,0]>70)).astype('u1'),np.ones((3,3))); m[:3]=0; a[y:y+h,x:x+w]=cv2.inpaint(r,m,4,cv2.INPAINT_TELEA); return Image.fromarray(a)
def over(bg,sp,x,y): bg=bg.convert('RGBA'); t=Image.new('RGBA',bg.size,(0,0,0,0)); t.paste(sp,(round(x),round(y))); bg.alpha_composite(t); return bg.convert('RGB')
def gariebevan():
    from outside import outside
    for b in range(4) if not os.environ.get('ITEMS') else ():
        im=rd(f'r2ni-bay{b}'); im=outside(im,b) if b in(0,3) else plain(im) if b==1 else im; n_=np.random.default_rng(b).normal(0,1.1,(im.height,im.width,1)); im=Image.fromarray(np.clip(np.asarray(im).astype(np.float32)+n_,0,255).round().astype('uint8'))
        for w in(3840,2400): wr(im,f'gariebevan/bay{b}-{w}.webp',w,90)
        if b==3:      # the last picture of the page: morning, the door open, the unicorn wrapped and ready to go
            a=np.asarray(im).astype(np.float32); yy,xx=np.mgrid[0:im.height,0:im.width].astype(np.float32); s_=.15*np.exp(-(((xx-1750)/360)**2+((yy-2120)/120)**2)); a=a*(1-s_[...,None]*np.clip((yy[...,None]-1880)/60,0,1)); m=Image.fromarray(a.round().clip(0,255).astype('uint8')); u=rda('r2li-wrap0').crop((round(9.75*240),0,round(12.5*240),1108)); m=over(m,u,1750-(11.1-9.75)*240,.3997*2400); [wr(m,f'gariebevan/d-morning-{w}.webp',w,86) for w in(3840,2400)]; wr(m.crop((860,90,2560,2330)),'gariebevan/p-morning-1550.webp',1550,86)
    f=rda('r2ni-front2'); W,H=f.size; f=f.crop((round(W*1.4/16),round(H*.42),round(W*12.6/16),round(H*.90)))      # 1.4 to 12.6 m of bay 2, 42 to 90 % down
    wra(f,'gariebevan/front-2688.webp',2688); wra(f,'gariebevan/front-1680.webp',1680)
    for s in('old','steel','coat','hot','wrap'):
        for p in((0,1) if s!='wrap' else (0,)) if not os.environ.get('ITEMS') else (): i=rda(f'r2li-{s}{p}'); wra(i,f'gariebevan/{s}{p}-3360.webp',3360); wra(i,f'gariebevan/{s}{p}-2100.webp',2100)
    import json; WI={}
    for k,h_ in(('unicorn',1400),('aitch',1400),('arrow',900),('slide',1400),('gee',1400),('wing',900),('beam',900),('dog',900)):
        if not os.path.exists(SRC+f'r2it-coat{k}.png'): print('not here yet',k); continue
        i=rda(f'r2it-coat{k}'); i=i.transpose(Image.FLIP_LEFT_RIGHT) if k=='wing' else i      # the wing's round tip towards the words, its root out of the picture
        a=np.asarray(i.split()[-1]); y,x_=np.nonzero(a>10); i=i.crop((max(0,x_.min()-6),y.min(),min(i.width,x_.max()+7),min(i.height,y.max()+7))); print(k,i.size)
        t_=np.nonzero((np.asarray(i.split()[-1])[2:10]>128).all(0))[0]; g=np.split(t_,np.nonzero(np.diff(t_)>3)[0]+1); WI[k]=[round((q.mean()+.5)/i.width*100,2) for q in g if len(q)]; print('   wires',WI[k],[len(q) for q in g])
        wra(i.resize((round(i.width*h_/i.height),h_),Image.LANCZOS) if i.height>h_ else i,f'gariebevan/it-{k}.webp',None,86)
    json.dump(WI,open(os.path.expanduser('~/build/wires.json'),'w'))
    for t,ws in(('d',(3840,2400)),('p',(1550,))): sizes(rd(f'r2br-{t}-broom'),f'gariebevan/{t}-broom',ws,84)
    sizes(rd('r2-fit'),'gariebevan/fit',(2600,1400),85)
GREY=np.array([230,232,234],np.float32)
def lift(im,own,e=GREY): return np.clip(np.asarray(im).astype(np.float32)*(e/np.array(own,np.float32)),0,255)      # the floor of the picture becomes the colour of the page
def fade(a,e,l=0,r=0,t=0,b=0):      # the edges of a picture melt into the page
    H,W=a.shape[:2]; f=lambda n,z:np.ones(n,np.float32) if z<=0 else (lambda q:q*q*(3-2*q))(np.clip(np.arange(n)/(n*z),0,1)); m=(f(H,t)*f(H,b)[::-1])[:,None]*(f(W,l)*f(W,r)[::-1])[None]; return Image.fromarray((a*m[...,None]+np.array(e,np.float32)*(1-m[...,None])).round().astype('uint8'))
def nolabel(a,x0,x1,y0,y1):      # the boots came with a maker's badge: gone
    t=np.linspace(0,1,y1-y0+1)[:,None,None]; a[y0:y1+1,x0:x1]=a[y0-1:y0,x0:x1]*(1-t)+a[y1+1:y1+2,x0:x1]*t; return a
def tests(t):      # each test panel close up: the white coat above, the black one below, in one grey picture
    for n in('cut','bend','hit','drill','scratch'):
        w,k=[rd(f'r3tc-{t}-{n}-{q}').convert('L') for q in('white','black')]
        if t=='p': h_=round(w.width*2280/1240); y=round((w.height-h_)*.56); w,k=[i.crop((0,y,i.width,y+h_)) for i in(w,k)]
        if t=='p' and w.width>1240: w,k=[i.resize((1240,2280),Image.LANCZOS) for i in(w,k)]
        im=Image.new('L',(w.width,w.height*2)); im.paste(w,(0,0)); im.paste(k,(0,w.height)); wr(im,f'surepowder/{t}-t-{n}.webp',None,86)
def poly(wh,P,s=4):      # a soft-edged mask of a few corners
    from PIL import ImageDraw
    x0,y0=[int(min(q[i] for q in P))-3 for i in(0,1)]; x1,y1=[int(max(q[i] for q in P))+4 for i in(0,1)]; m=Image.new('L',((x1-x0)*s,(y1-y0)*s)); ImageDraw.Draw(m).polygon([((a-x0)*s,(b-y0)*s) for a,b in P],fill=255); o=np.zeros((wh[1],wh[0]),np.float32); o[y0:y1,x0:x1]=np.asarray(m.resize((x1-x0,y1-y0),Image.BOX),np.float32)/255; return o
def plug(im):      # two small gaps at the edge of the far facade looked like white stubs beside the lamp post
    a=np.asarray(im).astype(np.float32)
    for P,(x0,x1,y0,y1) in(([(1535.4,1206),(1544,1206),(1542.5,1226),(1524.6,1226)],(1528,1536,1229,1236)),([(1401.4,1719),(1418,1719),(1415.5,1736),(1400.6,1736)],(1403,1411,1738,1745))): m=poly(im.size,P)[...,None]; a=a*(1-m)+a[y0:y1,x0:x1].reshape(-1,3).mean(0)*m
    return Image.fromarray(a.round().clip(0,255).astype('uint8'))
BEAM=dict(d=[(2690.5,1649),(2806.5,1628.5),(2789,1905),(2671.5,1923)],p=[(873.8,1465.5),(937,1459.6),(934.6,1584),(872.3,1589.6)])
def rail(t):      # boots in black rubber, and inside the beam there is only metal
    w,k=[np.asarray(rd(f'r2ra-{t}-rail-{q}')).astype(np.float32) for q in('white','black')]; m=poly((w.shape[1],w.shape[0]),BEAM[t])[...,None]; al=(k+(w-k)*.62)*np.array((.985,1.,1.012),np.float32); w,k=[q*(1-m)+al*m for q in(w,k)]
    r_,g_,b_=[w[...,i] for i in range(3)]; g=np.clip((g_-np.maximum(r_,b_))/14,0,1); g=cv2.GaussianBlur(cv2.dilate(g,np.ones((3,3))),(0,0),.7)[...,None]; out=[]
    for q in(w,k): l=q@np.array((.30,.45,.25),np.float32); l=(l[...,None]*.62)*np.array((1.,1.02,1.06),np.float32); q=q*(1-g)+np.minimum(l,q.max(-1,keepdims=True))*g; out.append(Image.fromarray(q.round().clip(0,255).astype('uint8')))
    return out
def surepowder():
    for t,ws in(('d',(3840,2880)),('p',(1550,))):
        for k in('white','black'):
            for a,b in((f'r2hu-{t}-{k}','hull'),(f'r2fi-{t}-fin-{k}','fin'),(f'r2mi-{t}-micro-{k}','micro')):
                im=rd(a)
                if b=='hull' and t=='d': im=plug(im)
                if b=='hull' and k=='black': W_=np.asarray(rd(f'r2hu-{t}-white')).astype(np.float32); K_=np.asarray(im).astype(np.float32); d_=np.clip((W_-K_)/30,0,1); im=Image.fromarray((K_*(1-.40*d_)).round().astype('uint8'))      # a coat this matt does not mirror the sky so much
                sizes(im,f'surepowder/{t}-{b}-{k}',ws,85)
            if k=='white': w5,k5=[lift(rd(f'r2te-{t}-{q}'),(202,204,206.5))/255 for q in('white','black')]; d5=np.clip(w5-k5,0,1); wr(fade(np.where(d5.max(-1,keepdims=True)>.06,k5+d5*hx(ORANGE),k5).clip(0,1)*255,GREY,t=.05,b=.05),f'surepowder/{t}-test.webp',2400 if t=='d' else 1400,86)      # all five in one picture, for those who have turned motion off
            if k=='white': tests(t)
            a=lift(rail(t)[k=='black'],(206.5,208.5,209.5)); a=nolabel(a,2538,2602,971,1016) if t=='d' else nolabel(a,1032,1060,1059,1092); wr(fade(a,GREY,t=.04),f'surepowder/{t}-rail-{k}.webp',2880 if t=='d' else 1550,88)
        w,k=[np.asarray((plug if t=='d' else (lambda z:z))(rd(f'r2hu-{t}-{q}'))).astype(np.float32)/255 for q in('white','black')]; d=np.clip((w-k)/.12,0,1); im=k*(1-d*.1)+(w-k)*hx(ORANGE)*1.05; im=Image.fromarray((im.clip(0,1)*255).round().astype('uint8'))      # one ready-made colour, seen until the live one is there
        for q in((1600,2880) if t=='d' else (1550,)): wr(im,f'surepowder/{t}-first-{q}.webp',q,85)
        a=np.asarray(rd(f'r2he-{t}-heaps')).astype(np.float32); e=np.array((44,47,50),np.float32); m=((a.max(-1)<98)&(a.max(-1)-a.min(-1)<22)).astype(np.float32); m=cv2.erode(m,np.ones((5,5))); k=(0,0),a.shape[1]/26; q=cv2.GaussianBlur(a*m[...,None],*k)/np.maximum(cv2.GaussianBlur(m,*k),1e-3)[...,None]; z=np.clip(1-(np.abs(a-q).max(-1)-6)/16,0,1)[...,None]; a=np.clip(a+(e-q)*z,0,255); wr(fade(a,e,.02,.02,.10,.06),f'surepowder/{t}-heaps.webp',2880 if t=='d' else 1550,87)
    b=np.asarray(rd('r2ba-baths')).copy(); m=cv2.dilate((b.max(-1)<34).astype('u1'),np.ones((5,5))); b=cv2.inpaint(b,m,5,cv2.INPAINT_TELEA); wr(fade(lift(Image.fromarray(b),(222,222.5,222.5)),GREY,.02,.02,.10,.10),'surepowder/baths.webp',2880,90)
    l=rda('r2ba-load'); wra(l,'surepowder/load.webp',768,88)
ORANGE='#de5307'
def morayblast():
    for t,ws in(('d',(3840,2880)),('p',(1550,))):
        d=np.load(SRC+f'r2mo-{t}-data.npy'); Y=d[...,1]; k=(np.round(d[...,2])>.5).astype(np.float32)      # sea air between us and the far end of the pier
        k=cv2.GaussianBlur(cv2.dilate(k,np.ones((3,3))),(0,0),.8); Yf=np.where((np.round(d[...,2])>.5)&(Y>0),Y,0).astype(np.float32); Yf=np.maximum(Yf,cv2.dilate(Yf,np.ones((3,3)))); hz=.66*(1-np.exp(-np.clip(Yf-26,0,None)/105))*k
        for q in('old','coat'):
            a=np.asarray(rd(f'r2mo-{t}-{q}')).astype(np.float32); H,W=a.shape[:2]; h_=cv2.resize(hz,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; row=cv2.GaussianBlur(np.median(a[:,int(W*.012):int(W*.05)],1).reshape(H,1,3).astype(np.float32),(1,0) if False else (0,0),9).reshape(H,1,3); im=Image.fromarray((a*(1-h_)+row*h_).round().clip(0,255).astype('uint8'))
            sizes(im,f'morayblast/{t}-pier-{q}',ws+((1600,) if (t,q)==('d','old') else ()),86)
        for q in('old','steel','coat'): sizes(rd(f'r2mc-{t}-{q}'),f'morayblast/{t}-pile-{q}',(2880,) if t=='d' else (1550,),85)
        for q in('dirty','clean'): wr(rd(f'r2pl-{t}-{q}'),f'morayblast/{t}-{q}.webp',2880 if t=='d' else 1400,82)
if __name__=='__main__': globals()[sys.argv[1]](); print('total',T,'KB')
