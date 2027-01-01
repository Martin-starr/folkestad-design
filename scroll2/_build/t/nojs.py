"""The page with scripts switched off: a contact sheet."""
import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ['SITE'])); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
async def main(path,out,w,h,mob):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,java_script_enabled=False); g=await c.new_page(); bad=[]
        g.on('response',lambda r: bad.append(f'{r.status} {r.url[-40:]}') if r.status>=400 else None)
        await g.goto(BASE+path,wait_until='load'); await g.wait_for_timeout(800)
        await g.screenshot(path='/tmp/nojs_full.png',full_page=True); im=Image.open('/tmp/nojs_full.png').convert('RGB'); W,H=im.size; print('page',W,H,f'{H/h:.1f} screens','bad:',bad or 'none')
        n=(H+h-1)//h; cols=min(n,12 if mob else 6); tw=200 if mob else 480; th=round(tw*h/w); S=Image.new('RGB',((tw+8)*cols-8,(th+8)*((n+cols-1)//cols)-8),'#ff00aa')
        for i in range(n):
            t=im.crop((0,i*h,W,min(H,(i+1)*h))); t=t.resize((tw,round(tw*t.height/W))); S.paste(t,((i%cols)*(tw+8),(i//cols)*(th+8)))
        S.save(out); print(out,S.size); await b.close()
a=sys.argv; asyncio.run(main(a[1],a[2],int(a[3]),int(a[4]),a[5]=='1'))
