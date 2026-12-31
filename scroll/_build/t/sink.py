"""The stage that has sunk under the next sheet is still measured at full size: resize while it is sunk, go back, and the phone's screens must sit exactly on the glass."""
import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ['SITE'])); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
JS="""()=>{const scr=document.querySelector('.ph .scr'),fs=document.querySelector('.fs'),sp=document.querySelector('.spin'),m=new DOMMatrix(getComputedStyle(fs).transform);return {y:Math.round(scrollY),sw:+scr.getBoundingClientRect().width.toFixed(2),tx:+m.e.toFixed(2),stage:getComputedStyle(sp).transform,rad:getComputedStyle(sp).borderTopLeftRadius,x:getComputedStyle(sp).getPropertyValue('--x')}}"""
async def main(path):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':1440,'height':900}); g=await c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]))
        await g.goto(BASE+path,wait_until='load'); await g.wait_for_timeout(1500)
        await g.add_style_tag(content='html{scroll-snap-type:none!important}')
        top=await g.evaluate("(()=>{const r=document.querySelector('.how').getBoundingClientRect();return r.top+scrollY})()")
        await g.evaluate(f'scrollTo({{top:{top-250},behavior:"instant"}})'); await g.wait_for_timeout(900)
        print('sunk, 1440 wide  ',await g.evaluate(JS))
        await g.set_viewport_size({'width':1280,'height':800}); await g.wait_for_timeout(900)
        print('resized while sunk',await g.evaluate(JS))
        top=await g.evaluate("(()=>{const r=document.querySelector('.how').getBoundingClientRect();return r.top+scrollY})()")
        await g.evaluate(f'scrollTo({{top:{top-1000},behavior:"instant"}})'); await g.wait_for_timeout(1200)
        a=await g.evaluate(JS); print('back on last panel',a)
        ok=abs(a['tx']+3*a['sw'])<0.6 and a['stage']=='none'
        print('screens sit on the glass:',ok,'(strip at',a['tx'],', three screens =',round(-3*a['sw'],2),')','errors:',er or 'none'); await b.close()
asyncio.run(main(sys.argv[1]))
