"""Where the gate sees text on text across two sections: is the lower text really in sight there, or is it under the sheet that has come over it?"""
import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ['SITE'])); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
JS="""([A,B])=>{const tx=e=>{const g=document.createRange();g.selectNodeContents(e);return g.getBoundingClientRect()},out=[];
for(const a of document.querySelectorAll(A)){const ra=tx(a);if(ra.width<2||ra.bottom<0||ra.top>innerHeight)continue;
 for(const b of document.querySelectorAll(B)){const rb=tx(b);if(rb.width<2)continue;const x=Math.min(ra.right,rb.right)-Math.max(ra.left,rb.left),y=Math.min(ra.bottom,rb.bottom)-Math.max(ra.top,rb.top);if(x>2&&y>2){
  const cx=Math.max(ra.left,rb.left)+x/2,cy=Math.max(ra.top,rb.top)+y/2,top=document.elementFromPoint(cx,cy);
  out.push([a.textContent.trim().slice(0,18),b.textContent.trim().slice(0,18),Math.round(x)+'x'+Math.round(y),'on top there: '+(top?(top.closest('.wst')?'the wall (LOWER TEXT IN SIGHT)':top.closest('.spin')&&!top.closest('.how')?'the work stage':top.closest('.how')?'the how sheet':top.closest('.work')?'the work sheet':top.className||top.tagName):'nothing')])}}}return out}"""
async def main(path,w,h,mob,pairs):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=await b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob); g=await c.new_page()
        await g.add_init_script('window.__st=window.scrollTo.bind(window)')
        await g.goto(BASE+path,wait_until='load'); await g.wait_for_timeout(1500)
        await g.evaluate('document.documentElement.style.setProperty("scroll-snap-type","none","important")')
        H=await g.evaluate('document.documentElement.scrollHeight'); seen={}
        y=0
        while y<H:
            await g.evaluate(f'window.__st({{top:{y},behavior:"instant"}})'); await g.wait_for_timeout(90)
            for A,B in pairs:
                for r in await g.evaluate(JS,[A,B]): seen.setdefault((r[0],r[1],r[3]),[]).append(y)
            y+=h//6
        for k,v in seen.items(): print(' ',k[0],'/',k[1],'|',k[2],'| at scroll',v[0],'to',v[-1],f'({len(v)} looks)')
        if not seen: print('  no such overlap found at this size')
        await b.close()
a=sys.argv; asyncio.run(main(a[1],int(a[2]),int(a[3]),a[4]=='1',[('.wst .who, .wst .who *, .wst p, .wst span','.show .nm, .show .t1, .show .pk span, .show .opn span'),('.show .t1, .show .nm','.how h3, .how h3 *, .how p')]))
