"""Films for the phone in the work section: each site as a short film of the real page being scrolled, in the size of the phone's screen.
   SITE=/path/to/site python3 films.py [ese-en ese-no pellaby brackling verminord-en verminord-no] [--test]
   Writes SITE/assets/scroll/f-<name>.mp4, .av1.mp4, .webp and .avif (the first picture).  --test: a few pictures only, as a sheet in /tmp."""
import asyncio,os,sys,threading,http.server,functools,shutil,subprocess,glob
from playwright.async_api import async_playwright
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); SITE=os.environ.get('SITE',HERE+'/out'); OUT=f"{SITE}/assets/{os.environ.get('SLUG','scroll')}"; os.makedirs(OUT,exist_ok=True)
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
# where: screens scrolled, per page
PAGES={
 'ese-en':('/ese/',[(0,0),(.6,0),(1.7,1.25),(.3,1.25),(2.2,3.9),(1.6,5.9),(.2,5.9),(1.7,9.0),(1.0,9.0)]),
 'ese-no':('/ese/no/',[(0,0),(.6,0),(1.7,1.25),(.3,1.25),(2.2,3.9),(1.6,5.9),(.2,5.9),(1.7,9.0),(1.0,9.0)]),
 'pellaby':('/pellaby/',[(0,0),(.7,0),(1.7,1.45),(.25,1.45),(1.7,2.9),(.25,2.9),(1.6,4.1),(.25,4.1),(1.6,5.3),(.9,5.3)]),
 'brackling':('/brackling/',[(0,0),(.7,0),(1.8,1.3),(.3,1.3),(1.9,2.9),(.3,2.9),(1.9,4.5),(.3,4.5),(1.6,5.9),(.9,5.9)]),
}
FV={'verminord-en':'prosess-en.js','verminord-no':'prosess-no.js'}
STORY=[0,.3441,.5672,.8043,1]
CRF={'ese-en':(28,44),'ese-no':(28,44)}       # photographs in motion weigh more: a little firmer here, and it does not show at the size of the phone
def enc(d,name,n):
    x,v=CRF.get(name,(24,36)); o=f'{OUT}/f-{name}'; a=['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{d}/%04d.png']
    subprocess.run(a+['-c:v','libx264','-preset','veryslow','-crf',str(x),'-pix_fmt','yuv420p','-profile:v','high','-movflags','+faststart','-an',o+'.mp4'],check=True)
    subprocess.run(a+['-c:v','libsvtav1','-preset','4','-crf',str(v),'-pix_fmt','yuv420p','-svtav1-params','tune=0','-movflags','+faststart','-an',o+'.av1.mp4'],check=True)
    im=Image.open(f'{d}/0000.png').convert('RGB'); im.save(o+'.webp',quality=84,method=6)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{d}/0000.png','-c:v','libaom-av1','-still-picture','1','-crf','30','-cpu-used','4','-pix_fmt','yuv420p',o+'.avif'],check=True)
    print(name,n,'frames',f'{n/FPS:.1f}s',*(f"{e} {os.path.getsize(o+e)//1024}KB" for e in('.mp4','.av1.mp4','.webp','.avif')),flush=True)
def sheet(d,name):
    fs=sorted(glob.glob(d+'/*.png')); ims=[Image.open(f).convert('RGB').resize((W//2*1,H//2*1)) for f in fs]; S=Image.new('RGB',((W//2+6)*len(ims),H//2),'#ff00aa')
    for i,m in enumerate(ims): S.paste(m,(i*(W//2+6),0))
    S.save(f'/tmp/film-{name}.png'); print(f'/tmp/film-{name}.png',len(ims))
async def main(names,test):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--force-color-profile=srgb'])
        for name in names:
            c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=2,is_mobile=True,has_touch=True,color_scheme='light'); g=await c.new_page(); d=f'/tmp/film/{name}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
            if name in PAGES:
                u,keys=PAGES[name]; ys=path(keys); await g.goto(U+u,wait_until='load'); await g.add_style_tag(content='.note{display:none!important}html{scrollbar-width:none}::-webkit-scrollbar{display:none}'); await g.evaluate('dispatchEvent(new Event("resize"))'); await g.wait_for_timeout(2500)
                idx=range(0,len(ys),max(1,len(ys)//9)) if test else range(len(ys))
                for k,i in enumerate(idx):
                    await g.evaluate(f'scrollTo({{top:{ys[i]*H},behavior:"instant"}})'); await g.wait_for_timeout(700 if test else 90); await g.screenshot(path=f'{d}/{k:04d}.png')
                n=len(ys)
            else:
                html=f'<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><style>html,body{{margin:0;height:100%;overflow:hidden;background:#fff}}#h{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:hidden;--rs-ch:0px}}</style><div id=h></div><script src="/assets/ny3/{FV[name]}"></script>'
                await g.route('**/__fv.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html)); await g.goto(U+'/__fv.html',wait_until='load')
                await g.evaluate('window.F=window.FV(document.getElementById("h"));F.measure();F.draw(0,0,0,.016)'); await g.wait_for_timeout(1500)
                for i in range(42): await g.evaluate(f'F.draw(0,{i/FPS},{i/FPS},{1/FPS})'); await g.wait_for_timeout(25)      # the drawing has come in before the film starts: its first picture is what stands in the phone
                T0=42/FPS; keys=[(0,0),(.9,0)];
                for a_,b_ in zip(STORY,STORY[1:]): keys+=[(1.35,b_),(.75,b_)]
                ps=path(keys); idx=range(0,len(ps),max(1,len(ps)//9)) if test else range(len(ps))
                for k,i in enumerate(idx):
                    t=T0+i/FPS; await g.evaluate(f'F.draw({ps[i]},{t},{t},{1/FPS})'); await g.wait_for_timeout(300 if test else 40); await g.screenshot(path=f'{d}/{k:04d}.png')
                n=len(ps)
            await c.close()
            if test: sheet(d,name)
            else: enc(d,name,n)
        await b.close()
a=[x for x in sys.argv[1:] if not x.startswith('--')]
if '--enc' in sys.argv:      # again from the pictures that are already there
    for n in a: enc(f'/tmp/film/{n}',n,len(glob.glob(f'/tmp/film/{n}/*.png')))
else: asyncio.run(main(a or [*PAGES,*FV],'--test' in sys.argv))
