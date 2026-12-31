"""The header's links, the page opened on an anchor, and the offer's form: where does each one land, and does anything throw?"""
import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ['SITE'])); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
POS="""()=>{const y=scrollY,o=[];for(const s of ['.dive','.wall','.work','.show','.how','.know','.price','.fin','footer']){const e=document.querySelector(s);if(!e)continue;const r=e.getBoundingClientRect();if(r.top<=innerHeight*.5&&r.bottom>innerHeight*.5)o.push(s+' '+(-r.top/innerHeight).toFixed(2))}return [Math.round(y),o.join(' | '),location.hash,document.activeElement&&(document.activeElement.id||document.activeElement.tagName)]}"""
async def main(path,w,h,mob):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob); g=await c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]))
        await g.goto(BASE+path,wait_until='load'); await g.wait_for_timeout(1500)
        links=await g.evaluate("[...document.querySelectorAll('#hd a, #hd button')].map(a=>[a.textContent.trim().slice(0,22),a.getAttribute('href'),a.className,getComputedStyle(a).display!=='none'&&a.getBoundingClientRect().width>0])")
        print('header:',links)
        for txt,href,cls,vis in links:
            if not href or not href.startswith('#'): continue
            await g.evaluate("scrollTo({top:0,behavior:'instant'})"); await g.wait_for_timeout(700)
            await g.evaluate(f"document.querySelector('#hd a[href=\"{href}\"]').click()"); await g.wait_for_timeout(2600)
            print(f'  click {txt!r:26} {href:10} ->',await g.evaluate(POS))
        for hsh in ('#free','#send','#work'):
            g2=await c.new_page(); g2.on('pageerror',lambda e:er.append(str(e)[:200])); await g2.goto(BASE+path+hsh,wait_until='load'); await g2.wait_for_timeout(2200); print(f'  open  {hsh:8} ->',await g2.evaluate(POS)); await g2.close()
        # the offer's form: too short an address says so; a real one asks for the mail program
        await g.evaluate("scrollTo({top:0,behavior:'instant'})"); await g.wait_for_timeout(600)
        await g.evaluate("document.querySelector('.base a.b').click()"); await g.wait_for_timeout(2400)
        await g.evaluate("window.__nav=[];document.querySelector('#f1').addEventListener('submit',()=>{},true)")
        await g.fill('#f1 input','a'); await g.evaluate("document.querySelector('#f1').requestSubmit()"); await g.wait_for_timeout(300)
        print('  short address ->',await g.evaluate("[document.querySelector('#f1 .say').textContent,document.querySelector('#f1 input').getAttribute('aria-invalid')]"))
        rq=[]; g.on('request',lambda r: rq.append(r.url[:60])); 
        await g.fill('#f1 input','www.example.com')
        try:
            await g.evaluate("document.querySelector('#f1').requestSubmit()"); await g.wait_for_timeout(500)
        except Exception as e: print('   (navigation to mail)',str(e)[:80])
        try: print('  real address ->',await g.evaluate("[document.querySelector('#f1 .say').textContent,document.querySelector('#f1 input').getAttribute('aria-invalid')]"))
        except Exception as e: print('   after submit:',str(e)[:90])
        print('errors:',er or 'none'); await b.close()
a=sys.argv; asyncio.run(main(a[1],int(a[2]),int(a[3]),a[4]=='1'))
