import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
SITE=os.environ['SITE']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE)); threading.Thread(target=s.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{s.server_address[1]}'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':1440,'height':900}); g=await c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]))
        await g.goto(U+sys.argv[1],wait_until='load'); await g.wait_for_timeout(1500); await g.mouse.move(700,450)
        y=lambda: g.evaluate("Math.round(scrollY)")
        await g.mouse.wheel(0,100); 
        for t in (300,700,1300,2600): await g.wait_for_timeout(t if t==300 else 400 if t==700 else 600 if t==1300 else 1300); print('one notch, at',t,'ms:',await y())
        await g.mouse.wheel(0,-100); await g.wait_for_timeout(2800); print('one notch up:',await y())
        # trackpad-like small deltas: stop half way
        for i in range(12): await g.mouse.wheel(0,30); await g.wait_for_timeout(16)
        await g.wait_for_timeout(2600); print('trackpad 360px down then rest:',await y())
        for i in range(8): await g.mouse.wheel(0,-30); await g.wait_for_timeout(16)
        await g.wait_for_timeout(2600); print('trackpad 240px up then rest:',await y())
        for i in range(40): await g.mouse.wheel(0,30); await g.wait_for_timeout(16)
        await g.wait_for_timeout(2600); print('trackpad 1200px down then rest:',await y())
        print('errors',er or 'none'); await b.close()
asyncio.run(main())
