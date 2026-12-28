"""Blender PNGs to light WebP. Skips what is already done.
   RENDER=/path/to/render SITE=/path/to/site python3 assets.py [object ...]      add --test for small stand-ins while films render
   A film: its own width, s/ at 75% for phones, and when it was rendered larger (render/relight.py) x/ for the frame it comes to rest on.
   Up to 1.76 times the width, x/ is the frames as rendered. Rendered larger than that (the render farm: 2.56 to 2.88 times, which fills a 5K screen), x/ is made from it
   at 1.76 times and xx/ keeps the frames as rendered, for the largest screens.
   A hero picture: as rendered. Rendered at BIG=2 (render/stills.py): its usual width, s/ at 60% for phones, m/ at 1.4 times for laptops
   and x/ as rendered for large screens. make.py offers them to the browser, which takes the smallest one that fills the screen."""
import os,glob,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
X=1.76     # the frame a laptop's screen rests on, in film widths: the widest of the seven films is shown 1.75 film widths across on a 1440 point screen at 2 pixels a point
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.environ.get('RENDER',os.path.join(HERE,'render')); S=os.environ.get('SITE',os.path.join(HERE,'out')); O=S+'/assets/3d'; only=[a for a in sys.argv[1:] if a[0]!='-']
LIFT={'profiles':1.0,'profiles-g':1.0}   # tinted live on the page, so its brightest metal must reach white or it looks darker than the ground
def lift(n):
    if n not in LIFT: return 1
    if os.environ.get('LIFT_K'): return float(os.environ['LIFT_K'])      # a film rendered in parts on several machines: one lift for all of it, measured once
    top=[]
    for f in sorted(glob.glob(f'{R}/frames/{n}/*.png'))[::6]:
        m=Image.open(f).convert('RGBA'); px=[max(p[:3]) for p in getattr(m.resize((160,120)),'get_flattened_data',m.resize((160,120)).getdata)() if p[3]>250]; px.sort(); top.append(px[int(len(px)*.97)] if px else 255)
    return LIFT[n]*255/max(top)
JOBS=[]
def conv(*a,**k): JOBS.append((a,k))
def conv_(p,o,w=None,q=78,k=1,a_=82):
    if os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(p): return
    m=Image.open(p).convert('RGBA')
    if k>1.01: a=m.getchannel('A'); m=m.convert('RGB').point(lambda v:min(255,round(v*k))).convert('RGBA'); m.putalpha(a)
    if w and m.width!=w: m=m.resize((w,round(m.height*w/m.width)),Image.LANCZOS)
    os.makedirs(os.path.dirname(o),exist_ok=True); m.save(o,quality=q,alpha_quality=a_,method=6)
for p in glob.glob(R+'/stills*/*.png'):      # stills-g/ holds the same pictures in the light of relight.py: they go to <object>-g
    a,b=os.path.basename(p)[:-4].split('-')[:2] if '-' in os.path.basename(p) else ('','')
    big=float(open(f'{os.path.dirname(p)}/{a}.x').read()) if a and os.path.exists(f'{os.path.dirname(p)}/{a}.x') else 1      # stills.py leaves it when BIG is set
    if '/stills-g/' in p: a+='-g'
    if not b or '.part' in p or (only and a not in only): continue
    if big>1.01: w=round(Image.open(p).width/big); conv(p,f'{O}/{a}/{b}.webp',w=w,q=82); conv(p,f'{O}/{a}/s/{b}.webp',w=round(w*.6),q=80); conv(p,f'{O}/{a}/m/{b}.webp',w=round(w*1.4),q=80); conv(p,f'{O}/{a}/x/{b}.webp',q=80)
    else: conv(p,f'{O}/{a}/{b}.webp',q=82)
for d in sorted(glob.glob(R+'/frames/*')):
    n=os.path.basename(d); fs=sorted(f for f in glob.glob(d+'/*.png') if '.part' not in f)
    if not fs or (only and n not in only): continue
    k=lift(n); x=float(open(d+'/x').read()) if os.path.exists(d+'/x') else 1      # relight.py renders larger than the film and leaves the factor here
    for f in fs:
        i=os.path.basename(f)[:3]; w=round(Image.open(f).width/x); conv(f,f'{O}/{n}/{i}.webp',w=w,q=56,k=k,a_=55); conv(f,f'{O}/{n}/s/{i}.webp',w=round(w*.75),q=58,k=k,a_=55)
        if x>X*1.05: conv(f,f'{O}/{n}/x/{i}.webp',w=round(w*X),q=60,k=k,a_=60); conv(f,f'{O}/{n}/xx/{i}.webp',q=60,k=k,a_=60)      # rendered for the largest screens: xx/ as rendered, x/ made from it
        elif x>1.01: conv(f,f'{O}/{n}/x/{i}.webp',q=60,k=k,a_=60)      # as rendered: the frame a film comes to rest on
if '--test' in sys.argv:
    for p in glob.glob(R+'/test/*_[0-3].png'): n,i=os.path.basename(p)[:-4].rsplit('_',1); conv(p,f'{S}/assets/t/{n}/{int(i):03d}.webp'); conv(p,f'{S}/assets/t/{n}/s/{int(i):03d}.webp')
with ThreadPoolExecutor(os.cpu_count() or 4) as ex: list(ex.map(lambda j:conv_(*j[0],**j[1]),JOBS))      # the encoder works outside Python's lock, so every core is used
if os.path.isdir(O):
    tot=sum(os.path.getsize(os.path.join(r,x)) for r,_,f in os.walk(O) for x in f); print('3d assets',round(tot/1e6,1),'MB',{n:len(glob.glob(f'{O}/{n}/[0-9]*.webp')) for n in sorted(os.listdir(O))})
