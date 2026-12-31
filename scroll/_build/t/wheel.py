import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
SITE=os.environ['SITE']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE)); threading.Thread(target=s.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{s.server_address[1]}'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':1440,'height':900}); g=await c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300])); g.on('console',lambda m:er.append('console:'+m.text[:200]) if m.type=='error' else None)
        await g.goto(U+sys.argv[1],wait_until='load'); await g.wait_for_timeout(1500)
        info="(()=>{const r=document.querySelector('#reel').getBoundingClientRect();return [Math.round(scrollY),+(-r.top/innerHeight).toFixed(2),getComputedStyle(document.querySelector('.spin')).getPropertyValue('--x')]})()"
        top=await g.evaluate("document.querySelector('#reel').getBoundingClientRect().top+scrollY")
        await g.evaluate(f"scrollTo(0,{top-700})"); await g.wait_for_timeout(600); await g.mouse.move(400,450)
        print('start',await g.evaluate(info))
        for i in range(9):
            await g.mouse.wheel(0,100); await g.wait_for_timeout(1700); print('notch',i+1,await g.evaluate(info))
        for i in range(3):
            await g.mouse.wheel(0,-100); await g.wait_for_timeout(1700); print('back',i+1,await g.evaluate(info))
        # the button on the first screen
        await g.evaluate("scrollTo(0,0)"); await g.wait_for_timeout(900)
        await g.click('.base a.b'); await g.wait_for_timeout(2200)
        print('after button', await g.evaluate("[Math.round(scrollY), document.activeElement.id, getComputedStyle(document.querySelector('.hole')).visibility, location.hash]"))
        await g.keyboard.type('folkestad.design'); await g.wait_for_timeout(300)
        print('typed', await g.evaluate("[document.querySelector('#u1').value, document.querySelector('#u2').value, document.querySelector('[data-url]').textContent]"))
        # keyboard: tab through to panel links
        await g.evaluate(f"scrollTo(0,{top-200})"); await g.wait_for_timeout(800)
        await g.focus('.pn:nth-child(1) a.opn'); await g.keyboard.press('Tab'); await g.keyboard.press('Tab'); await g.wait_for_timeout(2600)
        print('focus panel 3', await g.evaluate(info), await g.evaluate("document.activeElement.textContent"))
        print('errors',er or 'none'); await b.close()
asyncio.run(main())
