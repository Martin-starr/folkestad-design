"""strip.py out.png /slug/ WxH@dpr[t] '#id' f0,f1,...   many points inside one pinned section, one contact sheet (4 across, 480 wide)"""
import asyncio,sys,os,threading,http.server,functools,io
from PIL import Image,ImageDraw
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.expanduser('~/site'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{srv.server_address[1]}'
async def main(out,path,size,sel,fs):
    mob=size.endswith('t'); size=size.rstrip('t'); sz,_,d=size.partition('@'); w,h=map(int,sz.split('x')); fs=[float(x) for x in fs.split(',')]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=float(d or 1),is_mobile=mob,has_touch=mob); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:300])); g.set_default_timeout(120000)
        await g.goto(B+path,wait_until='load'); await g.wait_for_timeout(int(os.environ.get('W0','4000'))); t,H=await g.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.top+scrollY,Math.max(0,r.height-innerHeight)]}",sel); cur=0; ims=[]
        for f in fs:
            y=t+H*f
            for k in range(1,7): await g.evaluate(f'scrollTo({{top:{cur+(y-cur)*k/6},behavior:"instant"}})'); await g.wait_for_timeout(50)
            cur=y; await g.wait_for_timeout(int(os.environ.get('W1','1300'))); m=Image.open(io.BytesIO(await g.screenshot())).convert('RGB'); ims.append((f,m))
        await b.close()
    W=int(os.environ.get('CW','260' if mob else '480')); n=int(os.environ.get('COLS','7' if mob else '4')); K=round(W*h/w); r=(len(ims)+n-1)//n; S=Image.new('RGB',((W+8)*n-8,(K+8)*r-8),'#ff00aa')
    for i,(f,m) in enumerate(ims): m=m.resize((W,K),Image.LANCZOS); ImageDraw.Draw(m).text((6,K-14),str(f),fill='#ff00aa'); S.paste(m,((i%n)*(W+8),(i//n)*(K+8)))
    S.save(out); print(out,S.size)
asyncio.run(main(*sys.argv[1:]))
