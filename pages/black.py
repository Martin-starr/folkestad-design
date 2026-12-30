"""black.py /slug/ ...   scrolls every page in four settings and says where a picture has gone black (an opaque box on top of a live canvas can do that)"""
import asyncio,sys,threading,http.server,functools,io
from playwright.async_api import async_playwright
from PIL import Image; import numpy as np
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/root/site')); threading.Thread(target=srv.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{srv.server_address[1]}'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for path in sys.argv[1:]:
            for calm in(1,0):
                for w,h,m in((390,844,1),(1440,900,0)):
                    c=await b.new_context(viewport=dict(width=w,height=h),is_mobile=bool(m),has_touch=bool(m),reduced_motion='reduce' if calm else 'no-preference'); g=await c.new_page(); await g.goto(B+path,wait_until='load'); await g.wait_for_timeout(2500); H=await g.evaluate('document.documentElement.scrollHeight'); bad=[]; y=0
                    while y<H-h:
                        await g.evaluate(f'scrollTo({{top:{y},behavior:"instant"}})'); await g.wait_for_timeout(260); a=np.asarray(Image.open(io.BytesIO(await g.screenshot(type='png'))).convert('RGB')); k=(a.max(-1)==0); r=(k.mean(1)>.45).sum()
                        if r>12: bad.append((round(y),int(r)))
                        y+=h*.31
                    print(path,'calm' if calm else 'moving','phone' if m else 'desktop','BLACK '+str(bad[:8]) if bad else 'fine',flush=True); await c.close()
        await b.close()
asyncio.run(main())
