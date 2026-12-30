"""shot.py out.png WxH[@dpr] url [url ...]   several pages (or states) next to each other"""
import asyncio,sys,threading,http.server,functools,os
from playwright.async_api import async_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ.get('ROOT','/root/uk'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{srv.server_address[1]}/'
async def main():
    sz,_,d=sys.argv[2].partition('@'); w,h=map(int,sz.split('x'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=float(d or 1)); ims=[]
        for i,u in enumerate(sys.argv[3:]):
            g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:600])); g.on('console',lambda m:print('LOG',m.text[:300]) if m.type in('error','warning') else None); await g.goto(B+u,wait_until='load')
            try: await g.wait_for_function("document.title==='ok'",timeout=40000)
            except Exception: print('no ok',u)
            await g.wait_for_timeout(300); f=f'/tmp/s{i}.png'; await g.screenshot(path=f); ims.append(Image.open(f).convert('RGB')); await g.close()
        await b.close()
    k=int(os.environ.get('COLS','2')); W,H=ims[0].size; S=Image.new('RGB',((W+8)*min(k,len(ims))-8,(H+8)*((len(ims)+k-1)//k)-8),'#f0a')
    for i,m in enumerate(ims): S.paste(m,((i%k)*(W+8),(i//k)*(H+8)))
    if os.environ.get('MAX'): S.thumbnail((int(os.environ['MAX']),9999),Image.LANCZOS)
    S.save(sys.argv[1]); print(sys.argv[1],S.size)
asyncio.run(main())
