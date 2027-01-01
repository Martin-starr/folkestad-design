"""Exact moments of a page, also half-way through a move.  SITE=... python3 shots.py /path/ out.png [desktop|phone|short|iphone|dark|calm] spot ...
   A spot is pixels (900) or a point inside a section (#reel:.31). Nothing is allowed to settle onto a stop: the page is held where it was put.
   --full keeps full-size pictures, --cols N sets the columns, --eval "js" prints the value of an expression at the last spot."""
import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); BASE=os.environ.get('BASE')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
if not BASE: s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ.get('SITE',os.path.join(HERE,'out')))); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
VIEW=dict(desktop=(1440,900,'light',0,0,'c'),laptop=(1280,720,'light',0,0,'c'),wide=(1920,1080,'light',0,0,'c'),tablet=(820,1180,'light',1,0,'c'),phone=(390,844,'light',1,0,'c'),short=(393,659,'light',1,0,'c'),small=(360,640,'light',1,0,'c'),dark=(393,659,'dark',1,0,'c'),calm=(393,659,'light',1,1,'c'),calmd=(1440,900,'light',0,1,'c'),iphone=(393,659,'light',1,0,'w'))
AT="(y)=>{if(y[0]==='#'||y[0]==='.'){const[a,f]=y.split(':'),e=document.querySelector(a),r=e.getBoundingClientRect(),t=r.top+scrollY;return t+(f===undefined?0:Math.max(0,r.height-innerHeight)*f)}return +y}"
async def main(path,out,mode,spots,full,cols,ev,wait):
    w,h,cs,mob,calm,eng=VIEW[mode]
    async with async_playwright() as p:
        px={'server':os.environ['HTTPS_PROXY'],'bypass':'127.0.0.1'} if os.environ.get('HTTPS_PROXY') else None
        b=await (p.webkit.launch(proxy=px) if eng=='w' else p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),proxy=px,args=['--no-sandbox']))
        c=await b.new_context(viewport={'width':w,'height':h},color_scheme=cs,is_mobile=bool(mob),has_touch=bool(mob),device_scale_factor=2 if full else 1,reduced_motion='reduce' if calm else 'no-preference'); g=await c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300])); g.on('response',lambda r:er.append(f'{r.status} {r.url[-50:]}') if r.status>=400 else None)
        await g.add_init_script('window.__st=window.scrollTo.bind(window)')
        await g.goto(BASE+path,wait_until='load'); await g.wait_for_timeout(1800); H=await g.evaluate('document.documentElement.scrollHeight'); ims=[]
        for i,y in enumerate(spots):
            t=await g.evaluate(AT,y); cur=await g.evaluate('scrollY')
            await g.evaluate('window.scrollTo=()=>{};document.documentElement.style.scrollSnapType="none"')
            for k in range(1,7): await g.evaluate(f'__st({{top:{cur+(t-cur)*k/6},behavior:"instant"}})'); await g.wait_for_timeout(40)
            await g.evaluate('window.scrollTo=()=>{};document.documentElement.style.setProperty("scroll-snap-type","none","important")'); await g.wait_for_timeout(wait); f=f'/tmp/shot_{i}.png'; await g.screenshot(path=f); ims.append(Image.open(f).convert('RGB'))
        if ev: print('eval:',await g.evaluate(ev))
        await b.close()
    cols=min(cols or (5 if mob else 3),len(ims)); iw,ih=ims[0].size; W=iw if full else (270 if mob else 640); K=round(W*ih/iw); S=Image.new('RGB',((W+10)*cols-10,(K+10)*((len(ims)+cols-1)//cols)-10),'#ff00aa')
    for i,m in enumerate(ims): S.paste(m if full else m.resize((W,K),Image.LANCZOS),((i%cols)*(W+10),(i//cols)*(K+10)))
    S.save(out); print(out,S.size,f'{H/h:.1f} screens','errors:',sorted(set(er)) or 'none')
a=sys.argv[1:]; full='--full' in a; a=[x for x in a if x!='--full']
def opt(k,d=None):
    if k in a: i=a.index(k); v=a[i+1]; del a[i:i+2]; return v
    return d
cols=int(opt('--cols',0)); ev=opt('--eval'); wait=int(opt('--wait',1300)); asyncio.run(main(a[0],a[1],a[2],a[3:],full,cols,ev,wait))
