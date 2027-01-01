"""No film is asked for before the work stage is in sight. Then each film is asked for when its panel lands, and only one plays at a time."""
import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ['SITE'])); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
ST="""()=>[...document.querySelectorAll('.fr video')].map(v=>(v.currentSrc?v.currentSrc.split('/').pop():'-')+(v.paused?' paused':' PLAYING'))"""
async def main(path,w,h,mob):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob); g=await c.new_page(); rq=[]; er=[]
        g.on('request',lambda r: rq.append(r.url.split('/')[-1]) if '/assets/scroll/' in r.url and r.url.endswith('.mp4') else None); g.on('pageerror',lambda e:er.append(str(e)[:200]))
        await g.add_init_script('window.__st=window.scrollTo.bind(window)')
        await g.goto(BASE+path,wait_until='load'); await g.wait_for_timeout(3000)
        await g.evaluate('document.documentElement.style.setProperty("scroll-snap-type","none","important")')
        top,ht=await g.evaluate("(()=>{const r=document.querySelector('.show').getBoundingClientRect();return [r.top+scrollY,r.height]})()"); ok=True
        async def at(y,label,expect):
            nonlocal ok
            cur=await g.evaluate('scrollY')
            for k in range(1,9): await g.evaluate(f'window.__st({{top:{cur+(y-cur)*k/8},behavior:"instant"}})'); await g.wait_for_timeout(60)
            await g.wait_for_timeout(1500); got=sorted(set(rq)); st=await g.evaluate(ST); good=expect(got,st); ok=ok and good
            print(f'  {label:34} films asked for so far: {got or "none"} | {st}  {"ok" if good else "NOT AS EXPECTED"}')
        L=(ht-h)
        await at(0,'top of the page, 3 s after load',lambda r,s:not r)
        await at(top-h*1.6,'the wall, work still out of sight',lambda r,s:not r)
        await at(top-h*.45,'the work stage is coming up',lambda r,s:len(r)==1 and 'ese' in r[0])
        await at(top+L*.0369,'first panel',lambda r,s:len(r)==1 and sum('PLAYING' in x for x in s)==1 and 'PLAYING' in s[0])
        await at(top+L*.3033,'second panel',lambda r,s:len(r)==2 and sum('PLAYING' in x for x in s)==1 and 'PLAYING' in s[1])
        await at(top+L*.8361,'last panel',lambda r,s:sum('PLAYING' in x for x in s)==1 and 'PLAYING' in s[3])
        await at(top+ht+h*1.2,'past the work, in the next section',lambda r,s:sum('PLAYING' in x for x in s)==0)
        print('as expected:',ok,'| errors:',er or 'none'); await b.close()
a=sys.argv; asyncio.run(main(a[1],int(a[2]),int(a[3]),a[4]=='1'))
