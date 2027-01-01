"""The page as a visitor uses it, in one go.  SITE=/path/to/site python3 walk.py [/scroll2/ /scroll2/no/]
   Wheel: one notch is one stop, down and up. Films: none before the work is in sight, one at a time, the right one. Menu, anchors, form, keyboard.
   Resize while a stage is sunk. Finger: one swipe is one stop. Ends with 'all as expected' or a list of what is not."""
import asyncio,os,sys,threading,http.server,functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
BASE=os.environ.get('BASE')
if not BASE: s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ['SITE'])); threading.Thread(target=s.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{s.server_address[1]}'
GL=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']
# what a visitor sees now: the scroll, the site on the phone, the step that counts, the offer, the last screen
NOW="""()=>{const $=s=>document.querySelector(s),H=innerHeight,r=$('.show').getBoundingClientRect(),t=$('.trk').getBoundingClientRect(),x=-t.left/innerWidth,k=Math.round(x),w=r.top<=2&&r.bottom>=H*1.2;
 const hw=$('.how').getBoundingClientRect(),st=[...document.querySelectorAll('.stp h3')].map(e=>+getComputedStyle(e).fontWeight),f=$('.fin').getBoundingClientRect();
 return {y:Math.round(scrollY),at:w?(k?document.querySelectorAll('.nm')[k-1].textContent.trim():'line')+(Math.abs(x-k)>.01?' ~':''):hw.top<=2&&hw.bottom>=H*.9?'step '+(1+st.indexOf(Math.max(...st))):getComputedStyle($('.hole')).visibility==='visible'&&$('.hf1').getBoundingClientRect().bottom<2?'offer':scrollY<4?'top':$('.end.up')?'end':'between',
  films:[...document.querySelectorAll('.fr video')].map(v=>!!v.querySelector('source')),play:[...document.querySelectorAll('.fr video')].map((v,i)=>v.paused?-1:i).filter(i=>i>=0),on:document.activeElement.id||document.activeElement.textContent.trim().slice(0,30)}}"""
bad=[]
def want(c,what):
    print('  ','ok  ' if c else 'NOT ',what); c or bad.append(what)
async def rest(g,ms=3200):
    a=-1; n=0
    for _ in range(ms//100):
        await g.wait_for_timeout(100); b=await g.evaluate('scrollY'); n=n+1 if abs(a-b)<.5 else 0; a=b
        if n>=4: return
async def page(c,path,er):
    g=await c.new_page(); g.on('pageerror',lambda e:er.append(str(e)[:200])); g.on('response',lambda r:er.append(f'{r.status} {r.url[-60:]}') if r.status>=400 else None); await g.goto(BASE+path,wait_until='load'); await g.wait_for_timeout(2600); return g
async def wide(b,path):
    er=[]; c=await b.new_context(viewport={'width':1440,'height':900}); g=await page(c,path,er); await g.mouse.move(700,300); print(path,'wheel, 1440 x 900')
    await g.mouse.wheel(0,100); await rest(g); a=await g.evaluate(NOW); want(a['at']=='offer',f"one notch opens the first screen on the offer ({a['at']}, {a['y']})")
    await g.mouse.wheel(0,-100); await rest(g); a=await g.evaluate(NOW); want(a['at']=='top',f"one notch back shuts it ({a['y']})")
    y=await g.evaluate("document.querySelector('.show').getBoundingClientRect().top+scrollY"); await g.evaluate(f'scrollTo(0,{y}-innerHeight*.9)'); await rest(g); f=await g.evaluate(NOW); 
    await g.evaluate(f'scrollTo(0,{y}-innerHeight*.8)'); await rest(g); seen=[]; want(not any(f['films']),'no film is asked for before the work is in sight')
    for i in range(24):
        await g.mouse.wheel(0,100); await rest(g); await g.wait_for_timeout(700); a=await g.evaluate(NOW); seen.append(a)
        if a['at']=='step 3': break
    at=[a['at'] for a in seen]; i=at.index('line') if 'line' in at else 0; row=at[i:]; print('     ',' > '.join(at))
    want(len(row)==10 and len(set(row))==10 and not any('~' in x for x in row),'every notch is one stop: the line, six sites, three steps')
    want(all(a['play']==[k] for k,a in enumerate(seen[i+1:i+7])),f"the film of the site in sight plays, and no other ({[a['play'] for a in seen[i+1:i+7]]})")
    y=await g.evaluate("document.querySelector('#price').getBoundingClientRect().top+scrollY"); k=await g.evaluate('scrollY'); await g.evaluate(f'scrollTo(0,{y})'); await rest(g); await g.mouse.wheel(0,100); await rest(g,4200); a=await g.evaluate(NOW); await g.mouse.wheel(0,-100); await rest(g,4200); e=await g.evaluate('scrollY'); want(a['at']=='end' and abs(e-y)<3,f"the last full stop is one notch ({a['at']}), and one notch back ({e-y:.0f} px off)")
    await g.evaluate(f'scrollTo(0,{k})'); await rest(g)
    for _ in range(3): await g.mouse.wheel(0,-100); await rest(g)
    a=await g.evaluate(NOW); want(len(row)>6 and a['at']==row[6],f"three notches back: {a['at']}")
    # sunk under the next sheet, resized there, and back
    await g.evaluate("(()=>{const r=document.querySelector('.how').getBoundingClientRect();scrollBy(0,r.top-innerHeight*.35)})()"); await g.wait_for_timeout(500); await g.set_viewport_size({'width':1280,'height':800}); await g.wait_for_timeout(900)
    JS="(()=>{const s=document.querySelector('.ph .scr').getBoundingClientRect(),f=document.querySelectorAll('.fr')[5].getBoundingClientRect();return [Math.abs(f.left-s.left),Math.abs(f.width-s.width)]})()"
    d=await g.evaluate(JS); await g.evaluate("(()=>{const r=document.querySelector('.show').getBoundingClientRect();scrollBy(0,r.bottom-innerHeight*1.66)})()"); await g.wait_for_timeout(1500); d=await g.evaluate(JS); want(max(d)<1.5,f'resized while the stage was sunk, the last site still fills the glass ({d[0]:.1f} {d[1]:.1f} px)')
    await c.close()
    # menu, anchors, form, keyboard
    c=await b.new_context(viewport={'width':1440,'height':900}); g=await page(c,path,er)
    for h in ('#work','#know','#price'):
        await g.evaluate(f"document.querySelector('.bar a[href=\"{h}\"]').click()"); await rest(g); d=await g.evaluate(f"document.querySelector('{h}').getBoundingClientRect().top"); want(abs(d)<130,f'menu {h}: {d:.0f} px from the top')
    await g.evaluate("document.querySelector('.bar a.b').click()"); await rest(g); await g.wait_for_timeout(600); a=await g.evaluate(NOW); want(a['at']=='end' and a['on']=='u2',f"the button in the menu: {a['at']}, the cursor is in {a['on']}")
    await g.evaluate('scrollTo(0,0)'); await rest(g); await g.evaluate("document.querySelector('.pin>.base a.b').click()"); await rest(g); await g.wait_for_timeout(500); a=await g.evaluate(NOW); want(a['at']=='offer' and a['on']=='u1',f"the button on the first screen: {a['at']}, {a['on']}")
    await g.evaluate("window.__m=0"); await g.keyboard.type('ab'); await g.keyboard.press('Enter'); await g.wait_for_timeout(250); e=await g.evaluate("[document.querySelector('#s1').textContent,document.querySelector('#u1').getAttribute('aria-invalid')]"); want(e[1]=='true' and len(e[0])>10,f'too short an address: "{e[0]}"')
    await g.fill('#u1','https://www.joinery-in-harrogate.co.uk/home'); v=await g.evaluate("[document.querySelector('#u2').value,document.querySelector('#u3').value,document.querySelector('.ob3 [data-url]').textContent]"); want(v[0]==v[1] and v[2]=='joinery-in-harrogate.co.uk',f'what is typed stands in every field and on the lid: {v[2]}')
    w=await g.evaluate("(()=>{const e=document.querySelector('#u3');return [e.scrollWidth,e.clientWidth]})()"); want(w[0]<=w[1]+2,f'the long address fits the large field ({w[0]} of {w[1]} px)')
    await g.evaluate("document.querySelectorAll('.nm')[3].closest('.wk').querySelector('a.opn').focus()"); await g.keyboard.press('Shift+Tab'); await rest(g,5000); await g.wait_for_timeout(600); a=await g.evaluate(NOW); want('~' not in a['at'] and a['at'] not in ('between','top','offer'),f"the keyboard takes the row along: {a['at']}")
    await g.evaluate("document.querySelector('#u3').focus()"); await rest(g); a=await g.evaluate(NOW); want(a['at']=='step 1',f"the large field reached with the keyboard: {a['at']}")
    await c.close()
    for h,at in (('#send','end'),('#free','offer')):
        c=await b.new_context(viewport={'width':1440,'height':900}); g=await page(c,path+h,er); await rest(g); a=await g.evaluate(NOW); want(a['at']==at,f"opened on {h}: {a['at']}"); await c.close()
    want(not er,f'no errors {sorted(set(er))[:4]}')
async def finger(b,path,w=393,h=659):
    er=[]; c=await b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True,device_scale_factor=2); g=await page(c,path,er); cd=await c.new_cdp_session(g); print(path,f'finger, {w} x {h}')
    async def swipe(d,ms=150,n=10):
        x,y=w*.6,h*(.78 if d>0 else .35); await cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
        for i in range(1,n+1): await cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y-d*i/n}]}); await g.wait_for_timeout(ms/n)
        await cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); await g.wait_for_timeout(250); await rest(g,4200)
    await swipe(h*.4); a=await g.evaluate(NOW); want(a['at']=='offer',f"one swipe opens the first screen ({a['at']})")
    y=await g.evaluate("document.querySelector('.show').getBoundingClientRect().top+scrollY"); await g.evaluate(f'scrollTo({{top:{y}-innerHeight*.75,behavior:"instant"}})'); await rest(g); seen=[]
    KN="Math.abs(document.querySelector('#know').getBoundingClientRect().top)<3"
    for i in range(15):
        await swipe(h*.42); a=await g.evaluate(NOW); seen.append('questions' if await g.evaluate(KN) else a['at'])
        if seen[-1]=='questions': break
    print('     ',' > '.join(seen)); i=seen.index('line') if 'line' in seen else 0; row=seen[i:]; want(len(row)==11 and len(set(row))==11 and not any('~' in x for x in row),'every swipe is one stop: the line, six sites, three steps, the questions')
    await g.evaluate("scrollTo({top:document.querySelector('#price').getBoundingClientRect().top+scrollY,behavior:'instant'})"); await rest(g)
    for i in range(4):
        await swipe(h*.42); a=await g.evaluate(NOW)
        if a['at']=='end': break
    want(a['at']=='end',f"from the price to the last screen: {i+1} swipes ({a['at']})")
    o=await g.evaluate('document.documentElement.scrollWidth'); want(o<=w,f'nothing is wider than the screen ({o})'); want(not er,f'no errors {sorted(set(er))[:4]}'); await c.close()
async def main(paths):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=GL)
        for q in paths: await wide(b,q); await finger(b,q)
        await b.close()
    print('all as expected' if not bad else 'NOT AS EXPECTED:\n  '+'\n  '.join(bad))
asyncio.run(main(sys.argv[1:] or ['/scroll2/','/scroll2/no/']))
