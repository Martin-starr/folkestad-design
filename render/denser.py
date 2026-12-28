"""Make a film denser, so it reads as movement and not as a slide show.
   Rule: a new picture about every 20 px of scroll. A 56-frame film over five screens gives one every 80 px, which looks like too few frames.
   A film of N frames becomes 4N-3: the frames it has, one rendered frame between each pair, and the rest made by following the motion.

   1. in the Blender venv, slow (45 s a frame on the two-core cloud machine, so start it first and build meanwhile):
        python denser.py render sponge
   2. anywhere, a minute or two:
        SITE=/path/to/site python3 denser.py build sponge sponge2
      Writes SITE/assets/3d/sponge2 (and s/ for phones). Run it before the render has finished to preview: missing frames are filled by motion.
      Give the film a NEW folder name. Browsers keep old frames for ten minutes, and old and new numbers do not mean the same moment.
   Then set "film":{"o":"sponge2","n":4N-3,...} in the cfg. kit.js skips frames by itself when the hand is fast."""
import sys,os,glob,shutil,time
HERE=os.path.dirname(os.path.abspath(__file__))
def render(o):
    sys.argv=sys.argv[:1]; from films import F,frame,render as shoot
    at,f,N=F[o](); frame(o); M=4*N-3; d=f'{HERE}/frames/{o}x'; os.makedirs(d,exist_ok=True); todo=list(range(2,M-1,4)); order=[]
    for s in (16,8,4,2,1):                      # spread out, so any stop leaves an even set
        for k in range(s//2 if s>1 else 0,len(todo),s):
            if todo[k] not in order: order.append(todo[k])
    a=time.time()
    for n,i in enumerate(order):
        p=f'{d}/{i:03d}.png'
        if os.path.exists(p): continue
        at(i/(M-1)); shoot(p+'.part.png'); os.rename(p+'.part.png',p); print(f'{n+1}/{len(order)} frame {i}  {round(time.time()-a)} s',flush=True)
    print('done',flush=True)
def build(o,out):
    import numpy as np,cv2
    from PIL import Image
    S=os.environ.get('SITE',os.path.join(HERE,'..','out')); OLD=f'{S}/assets/3d/{o}'; NEW=f'{HERE}/frames/{o}x'; OUT=f'{S}/assets/3d/{out}'; os.makedirs(OUT+'/s',exist_ok=True)
    N=len(glob.glob(OLD+'/[0-9]*.webp')); M=4*N-3; assert N>1,'no film at '+OLD; w0,h0=Image.open(f'{OLD}/000.webp').size; ws,hs=Image.open(f'{OLD}/s/000.webp').size
    BG=np.array([236,239,233],np.float32); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1)
    def pm(im): a=np.asarray(im.convert('RGBA')).astype(np.float32)[...,[2,1,0,3]].copy(); a[...,:3]*=a[...,3:]/255; return a          # premultiplied BGRA
    def unpm(m): al=np.clip(m[...,3:],0,255); rgb=np.where(al>0,m[...,:3]*255/np.maximum(al,1e-3),0).clip(0,255); return Image.fromarray(np.concatenate([rgb[...,::-1],al],2).astype(np.uint8),'RGBA')
    def gray(m): return cv2.cvtColor((m[...,:3]+BG*(1-m[...,3:]/255)).clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
    def mid(A,B,t):
        ga,gb=gray(A),gray(B); fab=dis.calc(ga,gb,None); fba=dis.calc(gb,ga,None); h,w=ga.shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
        wa=cv2.remap(A,X-t*fab[...,0],Y-t*fab[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); wb=cv2.remap(B,X-(1-t)*fba[...,0],Y-(1-t)*fba[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
        k=cv2.GaussianBlur(np.clip((np.abs(wa-wb).max(axis=2)-28)/40,0,1),(0,0),3)[...,None]      # where the two disagree the motion was misread: plain fade there
        return (wa*(1-t)+wb*t)*(1-k)+(A*(1-t)+B*t)*k
    def put(im,i): im.save(f'{OUT}/{i:03d}.webp',quality=56,alpha_quality=55,method=6); im.resize((ws,hs),Image.LANCZOS).save(f'{OUT}/s/{i:03d}.webp',quality=58,alpha_quality=55,method=6)
    real={4*k:('old',k) for k in range(N)}
    for p in glob.glob(NEW+'/*.png'):
        i=int(os.path.basename(p)[:3])
        if '.part' not in p and i%4==2 and i<M: real[i]=('new',p)
    keys=sorted(real); cache={}; made=dict(old=0,new=0,motion=0)
    def get(i):
        if i not in cache:
            k,v=real[i]; cache[i]=pm(Image.open(f'{OLD}/{v:03d}.webp') if k=='old' else Image.open(v))
            for j in [j for j in cache if j<i-8]: del cache[j]
        return cache[i]
    for i in range(M):
        if i in real:
            k,v=real[i]; made[k]+=1
            if k=='old': shutil.copyfile(f'{OLD}/{v:03d}.webp',f'{OUT}/{i:03d}.webp'); shutil.copyfile(f'{OLD}/s/{v:03d}.webp',f'{OUT}/s/{i:03d}.webp')
            else: put(Image.open(v).convert('RGBA'),i)
        else: a=max(k for k in keys if k<i); b=min(k for k in keys if k>i); put(unpm(mid(get(a),get(b),(i-a)/(b-a))),i); made['motion']+=1
    tot=lambda d:round(sum(os.path.getsize(f) for f in glob.glob(d+'/[0-9]*.webp'))/1e6,2)
    print(f'{out}: {M} frames {w0}x{h0}',made,f'full {tot(OUT)} MB, phone {tot(OUT+"/s")} MB')
if __name__=='__main__':
    if sys.argv[1:2]==['render']: render(sys.argv[2])
    elif sys.argv[1:2]==['build']: build(sys.argv[2],sys.argv[3])
    else: print(__doc__)
