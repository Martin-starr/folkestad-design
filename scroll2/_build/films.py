"""Films for the phone in the work section: each site as a short film of the real page being scrolled, in the size of the phone's screen.
   SITE=/path/to/site python3 films.py [pinkyard ebbmark nightbake sixtymicron] [--test]
   Writes SITE/assets/scroll2/f-<name>.mp4, .av1.mp4, .webp and .avif (the first picture).  --test: a few pictures only, as a sheet in /tmp.
   The films of ESE and Verminord are the ones round 2 made, in SITE/assets/scroll/ (scroll/_build/films.py)."""
import asyncio,os,sys,threading,http.server,functools,shutil,subprocess,glob
from playwright.async_api import async_playwright
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); SITE=os.environ.get('SITE',HERE+'/out'); OUT=f"{SITE}/assets/{'scroll2'}"; os.makedirs(OUT,exist_ok=True)
W,H,FPS=393,845,30
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE)); threading.Thread(target=s.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{s.server_address[1]}'
sm=lambda t:t*t*(3-2*t)
def path(keys):
    """keys: (seconds from the one before, where). Returns where for every frame, eased between the keys."""
    out=[]; p=keys[0][1]
    for d,v in keys:
        n=max(1,round(d*FPS)) if d else 0
        for i in range(n): out.append(p+(v-p)*sm((i+1)/n))
        p=v
    return out or [p]
# where: screens scrolled, per page. Each film tells the one thing its site does
PAGES={
 'pinkyard':('/scroll2/pinkyard/',[(0,0),(.8,0),(1.9,1.62),(.35,1.62),(1.5,2.2),(.25,2.2),(1.9,3.3),(.6,3.3),(1.1,3.95),(1.5,5.0),(1.5,5.75),(.8,5.75)]),
 'ebbmark':('/scroll2/ebbmark/',[(0,0),(.7,0),(2.1,2.15),(1.5,3.25),(.5,3.25),(1.6,4.35),(.2,4.35),(1.6,5.45),(.5,5.45),(1.6,6.55),(.9,6.55)]),
 'nightbake':('/scroll2/nightbake/',[(0,0),(.8,0),(1.5,1.04),(.3,1.04),(1.4,2.07),(.2,2.07),(1.4,3.11),(.2,3.11),(1.4,4.15),(.3,4.15),(1.4,5.18),(.5,5.18),(1.5,7.25),(.9,7.25)]),
 'sixtymicron':('/scroll2/sixtymicron/',[(0,0),(.8,0),(1.9,1.95),(.4,1.95),(2.3,4.62),(.6,4.62),(1.8,6.62),(.2,6.62),(1.2,7.55),(.2,7.55),(1.2,8.5),(.8,8.5)]),
}
CRF={'pinkyard':(28,44)}       # rust and gravel in motion weigh more: a little firmer here, and it does not show at the size of the phone
STILL={'ebbmark','sixtymicron'}       # these two fill the screen with a scene of their own (scenes.py). Of their films only the first picture is used, where motion is off
def enc(d,name,n):
    x,v=CRF.get(name,(24,36)); o=f'{OUT}/f-{name}'; a=['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{d}/%04d.png']
    if name not in STILL:
      subprocess.run(a+['-c:v','libx264','-preset','veryslow','-crf',str(x),'-pix_fmt','yuv420p','-profile:v','high','-movflags','+faststart','-an',o+'.mp4'],check=True)
      subprocess.run(a+['-c:v','libsvtav1','-preset','4','-crf',str(v),'-pix_fmt','yuv420p','-svtav1-params','tune=0','-movflags','+faststart','-an',o+'.av1.mp4'],check=True)
    im=Image.open(f'{d}/0000.png').convert('RGB'); im.save(o+'.webp',quality=84,method=6)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{d}/0000.png','-c:v','libaom-av1','-still-picture','1','-crf','30','-cpu-used','4','-pix_fmt','yuv420p',o+'.avif'],check=True)
    print(name,n,'frames',f'{n/FPS:.1f}s',*(f"{e} {os.path.getsize(o+e)//1024}KB" for e in('.mp4','.av1.mp4','.webp','.avif') if os.path.exists(o+e)),flush=True)
def sheet(d,name):
    fs=sorted(glob.glob(d+'/*.png')); ims=[Image.open(f).convert('RGB').resize((W//2*1,H//2*1)) for f in fs]; S=Image.new('RGB',((W//2+6)*len(ims),H//2),'#ff00aa')
    for i,m in enumerate(ims): S.paste(m,(i*(W//2+6),0))
    S.save(f'/tmp/film-{name}.png'); print(f'/tmp/film-{name}.png',len(ims))
async def main(names,test):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--force-color-profile=srgb','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for name in names:
            c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=2,is_mobile=True,has_touch=True,color_scheme='light'); g=await c.new_page(); d=f'/tmp/film/{name}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
            if name in PAGES:
                u,keys=PAGES[name]; ys=path(keys); await g.goto(U+u,wait_until='load'); await g.add_style_tag(content='.note{display:none!important}html{scrollbar-width:none}::-webkit-scrollbar{display:none}'); await g.evaluate('dispatchEvent(new Event("resize"))'); await g.wait_for_timeout(2500)
                for y in (4,0): await g.evaluate(f'scrollTo({{top:{y},behavior:"instant"}})'); await g.wait_for_timeout(1500)      # a drawn scene has drawn itself before the film starts: its first picture is what stands in the phone
                idx=range(0,len(ys),max(1,len(ys)//9)) if test else range(len(ys))
                for k,i in enumerate(idx):
                    await g.evaluate(f'scrollTo({{top:{ys[i]*H},behavior:"instant"}})'); await g.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))'); await g.wait_for_timeout(900 if test else 70); await g.screenshot(path=f'{d}/{k:04d}.png')
                n=len(ys)
            await c.close()
            if test: sheet(d,name)
            else: enc(d,name,n)
        await b.close()
a=[x for x in sys.argv[1:] if not x.startswith('--')]
if '--enc' in sys.argv:      # again from the pictures that are already there
    for n in a: enc(f'/tmp/film/{n}',n,len(glob.glob(f'/tmp/film/{n}/*.png')))
else: asyncio.run(main(a or [*PAGES],'--test' in sys.argv))
