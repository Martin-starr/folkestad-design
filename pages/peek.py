"""peek.py out.png /path/ WxH@dpr[t] spot [js] [crop x,y,w,h]   one exact view at real pixels. spot: px or #id:.5"""
import asyncio,sys,threading,http.server,functools,os
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.expanduser('~/site'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); B=f'http://127.0.0.1:{srv.server_address[1]}'
AT="(y)=>{if(y[0]==='#'){const[a,f]=y.split(':'),e=document.querySelector(a),r=e.getBoundingClientRect(),t=r.top+scrollY;return t+(f===undefined?0:Math.max(0,r.height-innerHeight)*f)}return +y}"
async def main(out,path,size,spot='0',js='',crop=''):
    mob=size.endswith('t'); size=size.rstrip('t'); sz,_,d=size.partition('@'); w,h=map(int,sz.split('x'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=float(d or 1),is_mobile=mob,has_touch=mob); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:400])); g.set_default_timeout(120000)
        await g.goto(B+path,wait_until='load'); await g.wait_for_timeout(int(os.environ.get('W0','3500'))); y=await g.evaluate(AT,spot); cur=0
        for k in range(1,9): await g.evaluate(f'scrollTo({{top:{y*k/8},behavior:"instant"}})'); await g.wait_for_timeout(60)
        if js: await g.evaluate(js)
        await g.wait_for_timeout(int(os.environ.get('W1','3000'))); k=dict(clip=dict(zip(('x','y','width','height'),map(float,crop.split(','))))) if crop else {}; await g.screenshot(path=out,**k); await b.close(); print(out)
asyncio.run(main(*sys.argv[1:]))
