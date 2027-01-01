"""As shots.py does it: jump, wait, one photograph. Then wait more, photograph again, then decode() and photograph again. Is the handset painted each time?"""
import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ['SITE'])); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
def rim(f):
    im=Image.open(f).convert('RGB'); p=im.getpixel((152,700)); return 'bezel' if sum(p)<650 else 'NO BEZEL'
async def one(p,path,n,css):
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=await b.new_context(viewport={'width':393,'height':659},is_mobile=True,has_touch=True,device_scale_factor=2); g=await c.new_page()
    await g.add_init_script('window.__st=window.scrollTo.bind(window)')
    await g.goto(BASE+path,wait_until='load'); await g.wait_for_timeout(1800)
    if css: await g.evaluate(css)
    await g.evaluate('document.documentElement.style.scrollSnapType="none"')
    for k in range(1,7): await g.evaluate(f'scrollTo({{top:{5452*k/6},behavior:"instant"}})'); await g.wait_for_timeout(40)
    await g.evaluate('window.scrollTo=()=>{};document.documentElement.style.setProperty("scroll-snap-type","none","important")')
    r=[]
    await g.wait_for_timeout(1800); await g.screenshot(path='/tmp/h3a.png'); r.append(rim('/tmp/h3a.png'))
    await g.wait_for_timeout(3000); await g.screenshot(path='/tmp/h3b.png'); r.append(rim('/tmp/h3b.png'))
    d=await g.evaluate("document.querySelector('.ph .hs').decode().then(()=>'decoded',e=>'decode failed '+e)")
    await g.wait_for_timeout(300); await g.screenshot(path='/tmp/h3c.png'); r.append(rim('/tmp/h3c.png'))
    print(n,r,d); await b.close()
async def main(path,runs,css):
    async with async_playwright() as p:
        for n in range(runs): await one(p,path,n,css)
asyncio.run(main(sys.argv[1],int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else ''))
