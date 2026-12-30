"""og.py slug [...]   the picture people see when the address is shared: the page's own first screen, 1200x630"""
import asyncio,sys,os,threading,http.server,functools
from playwright.async_api import async_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.expanduser('~/site'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{srv.server_address[1]}'
JS=dict(excel="document.querySelectorAll('.hs').forEach((b,i)=>{if([1,3].includes(i))b.click()})")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for s in sys.argv[1:]:
            c=await b.new_context(viewport=dict(width=1200,height=630),device_scale_factor=2); g=await c.new_page(); g.set_default_timeout(120000); await g.goto(f'{B}/{s}/',wait_until='load'); await g.add_style_tag(content='.note{display:none!important}:root{--nh:0px!important}'); await g.evaluate("dispatchEvent(new Event('resize'))"); await g.wait_for_timeout(5000)
            if s in JS: await g.evaluate(JS[s]); await g.wait_for_timeout(5000)
            t=f'/tmp/og-{s}.png'; await g.screenshot(path=t); im=Image.open(t).convert('RGB').resize((1200,630),Image.LANCZOS); o=os.path.expanduser(f'~/site/{s}/og.jpg'); im.save(o,quality=86,optimize=True,progressive=True); print(o,os.path.getsize(o)//1024,'KB'); await c.close()
        await b.close()
asyncio.run(main())
