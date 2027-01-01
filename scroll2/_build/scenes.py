"""Two sites fill the whole screen in the work section: at Ebbmark the tide goes out and the coat runs along the pier, at Sixty Micron the picture goes from a building down to the paint on it.
   The scenes are the sites' own, drawn live by their pages, without their text.  SITE=/path/to/site python3 scenes.py [ebbmark sixtymicron] [--enc]
   Writes SITE/assets/scroll2/s-<name>-d|p.mp4 and .av1.mp4, the first and the last picture as w-<name>-bd|bp and w-<name>-d|p (see places.py), and the numbers that run along (numbers.json, read by build.py)."""
import asyncio,functools,glob,http.server,json,math,os,shutil,subprocess,sys,threading
from playwright.async_api import async_playwright
from PIL import Image
SITE=os.environ['SITE']; O=f'{SITE}/assets/scroll2'; FPS=30
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE)); threading.Thread(target=s.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{s.server_address[1]}'
HIDE='.note{display:none!important}.top,.cap,.z,.leg,.gau,.card,.t1,.t2,.t3,.dim,.span{visibility:hidden!important}html{scrollbar-width:none}::-webkit-scrollbar{display:none}'
sm=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t))); io=lambda t:(lambda t:4*t**3 if t<.5 else 1-(2-2*t)**3/2)(min(1,max(0,t)))
def tide(t): h=4.4+(.12-4.4)*sm((t-.3)/2.9); u=sm((t-2.15)/2.5); return h,(-9 if t<2.15 else 999 if t>4.65 else 9*(190/9)**u)
def zoom(t): return .425*io((t-.35)/2.0) if t<2.6 else .425+.355*io((t-2.6)/2.0)
LEN=dict(ebbmark=4.9,sixtymicron=5.0)
CUT=dict(sixtymicron=(61,90))      # between the two zooms the picture stands still for a second too long: these frames go out, and the join is blended over four
VIEW=dict(d=(1920,1044,1,0),p=(390,679,2,1)); BIG=dict(d=(1440,783,2,0),p=(414,721,3,1)); SIZE=dict(d=(1600,2880),p=(780,1240))
async def frame(g,n,t):
    if n=='ebbmark': h,b=tide(t); await g.evaluate(f'(()=>{{const S=E.S;S.h={h};S.a=S.b={b};S.zm=1;S.t={8+t*.8};E.draw()}})()'); return f'{h-.45*min(1,h/2.5)+.02:.1f} m'
    await g.evaluate(f"scrollTo({{top:(document.querySelector('#top').offsetHeight-innerHeight)*{zoom(t)},behavior:'instant'}})"); await g.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))'); await g.wait_for_timeout(60); return await g.evaluate("document.querySelector('#wd').textContent")
async def open_(b,n,v,V):
    w,h,d,m=V[v]; c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,is_mobile=bool(m),has_touch=bool(m)); g=await c.new_page(); await g.goto(f'{U}/scroll2/{n}/',wait_until='load'); await g.add_style_tag(content=HIDE); await g.wait_for_timeout(2000)
    if n=='ebbmark': await g.evaluate('E.more()'); await g.evaluate('frozen=true')      # the page no longer moves the sea by itself
    bar=round(await g.evaluate("document.querySelector('#stage').getBoundingClientRect().top")); await g.set_viewport_size({'width':w,'height':h+bar})      # the page leaves room for its own header: that much more, and the scene has the size asked for
    await g.evaluate('dispatchEvent(new Event("resize"))'); await g.wait_for_timeout(2500); print(n,v,'header',bar,flush=True); return c,g,lambda f:g.screenshot(path=f,clip={'x':0,'y':bar,'width':w,'height':h})
def put(im,f,q): im.save(f+'.webp',quality=q[0],method=6); im.save(f+'.avif',quality=q[1],speed=4)
def cut(n,v):
    d=f'/tmp/scene/{n}-{v}'
    if n not in CUT: return d
    a,b=CUT[n]; o=d+'-cut'; shutil.rmtree(o,ignore_errors=True); os.makedirs(o); N=len(glob.glob(d+'/*.png')); k=0; op=lambda i:Image.open(f'{d}/{i:04d}.png').convert('RGB')
    for i in [*range(a),*range(b,N)]:
        t=i-(a-4); (Image.blend(op(i),op(b-4+t),(t+1)/5).save(f'{o}/{k:04d}.png') if 0<=t<4 else shutil.copy(f'{d}/{i:04d}.png',f'{o}/{k:04d}.png')); k+=1
    return o
def shift(n,num): a,b=CUT.get(n,(0,0)); return [[round(t-(b-a)/FPS,2) if b and t>=a/FPS else t,x] for t,x in num]
def enc(n,v):
    d=cut(n,v); o=f'{O}/s-{n}-{v}'; a=['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{d}/%04d.png','-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2']; x,y=((25,38) if v=='d' else (26,40))
    subprocess.run(a+['-c:v','libx264','-preset','veryslow','-crf',str(x),'-pix_fmt','yuv420p','-profile:v','high','-movflags','+faststart','-an',o+'.mp4'],check=True)
    subprocess.run(a+['-c:v','libsvtav1','-preset','4','-crf',str(y),'-pix_fmt','yuv420p','-svtav1-params','tune=0','-movflags','+faststart','-an',o+'.av1.mp4'],check=True,stderr=subprocess.DEVNULL)
    print(n,v,len(glob.glob(d+'/*.png')),'frames',*(f'{e} {os.path.getsize(o+e)//1024} KB' for e in ('.mp4','.av1.mp4')),flush=True)
async def main(names):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--force-color-profile=srgb','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for n in names:
            for v in VIEW:
                d=f'/tmp/scene/{n}-{v}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); c,g,shot=await open_(b,n,v,VIEW); N=round(LEN[n]*FPS); num=[]
                for i in range(N):
                    m=await frame(g,n,i/FPS); await shot(f'{d}/{i:04d}.png')
                    if not num or num[-1][1]!=m: num.append([round(i/FPS,2),m])
                await c.close(); c,g,shot=await open_(b,n,v,BIG)
                if v=='d': f=os.path.dirname(os.path.abspath(__file__))+'/numbers.json'; J=json.load(open(f,encoding='utf-8')) if os.path.exists(f) else {}; J[n]=shift(n,num); json.dump(J,open(f,'w',encoding='utf-8'),ensure_ascii=False)
                for k,t in (('b',0),('',LEN[n])):
                    await frame(g,n,t); await g.wait_for_timeout(1500); await shot('/tmp/scene/x.png'); im=Image.open('/tmp/scene/x.png').convert('RGB')
                    for w in (SIZE[v] if not k else SIZE[v][:1]): put(im.resize((w,round(im.height*w/im.width)),Image.LANCZOS),f'{O}/w-{n}-{k}{v}-{w}',(80,58) if not k else (78,54))
                await c.close(); enc(n,v)
        await b.close()
a=[x for x in sys.argv[1:] if x in LEN] or list(LEN)
if '--enc' in sys.argv: [enc(n,v) for n in a for v in VIEW]
else: asyncio.run(main(a))
