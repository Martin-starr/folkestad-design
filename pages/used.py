"""used.py   which files does each page really ask for, on every kind of screen? Names the ones that nobody asks for, the letters a font lacks, and anything missing."""
import asyncio,sys,os,threading,http.server,functools,re,html
from playwright.async_api import async_playwright
from fontTools.ttLib import TTFont
S=os.path.expanduser('~/site'); LOG={}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def send_error(s,c,*a,**k): print('MISSING',s.path) if c==404 and 'favicon' not in s.path else None; super().send_error(c,*a,**k)
    def do_GET(s): LOG.setdefault(s.path.split('/')[1],set()).add(s.path.split('/',2)[-1].split('?')[0]); super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=S)); threading.Thread(target=srv.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{srv.server_address[1]}'
V=[(1440,900,1,0),(1440,900,2,0),(1920,955,2.2,0),(1280,720,1,0),(393,780,3,1),(360,640,2,1),(820,1180,2,1)]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        n=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--disable-3d-apis'])
        for s in sys.argv[1:]:
            for br,vs in ((b,V),(n,[(1440,900,1,0),(393,780,2,1)])):
                for w,h,d,m in vs:
                    c=await br.new_context(viewport=dict(width=w,height=h),device_scale_factor=d,is_mobile=bool(m),has_touch=bool(m)); g=await c.new_page(); g.set_default_timeout(120000); g.on('pageerror',lambda e:print('ERR',s,str(e)[:200])); await g.goto(f'{B}/{s}/',wait_until='load'); await g.wait_for_timeout(1500); H=await g.evaluate('document.documentElement.scrollHeight')
                    for y in range(0,H,int(h*.9)): await g.evaluate(f'scrollTo({{top:{y},behavior:"instant"}})'); await g.wait_for_timeout(140)
                    await g.wait_for_timeout(1200); await c.close()
            have=set(os.path.relpath(os.path.join(r,f),f'{S}/{s}') for r,_,fs in os.walk(f'{S}/{s}') for f in fs); un=sorted(have-LOG[s]-{'index.html','og.jpg'})
            t=open(f'{S}/{s}/index.html').read(); body=html.unescape(re.sub(r'<style>.*?</style>','',t,flags=re.S)); fonts=[f for f in have if f.endswith('.woff2')]; miss={f:sorted({x for x in body if ord(x)>126 and ord(x) not in TTFont(f'{S}/{s}/{f}').getBestCmap()}) for f in fonts}
            print(s,round(sum(os.path.getsize(f'{S}/{s}/{f}') for f in have)/1e6,1),'MB in',len(have),'files; not asked for:',[(f,os.path.getsize(f'{S}/{s}/{f}')//1024) for f in un],'letters missing:',miss)
        await b.close(); await n.close()
asyncio.run(main())
