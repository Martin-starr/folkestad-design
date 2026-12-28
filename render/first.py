"""first screens of reference sites, desktop and phone, cookie windows declined"""
import asyncio,os,sys
from playwright.async_api import async_playwright
S=dict(reflekt='https://reflekt.agency/',niice='https://niice.nl/',seasats='https://seasats.com/',kookie='https://kookie-kollective.com/')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',proxy={'server':os.environ['HTTPS_PROXY'],'bypass':'127.0.0.1'},args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for n,u in S.items():
            for m,w,h,d in(('d',1440,900,2),('p',393,852,3)):
                try:
                    c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,is_mobile=m=='p',has_touch=m=='p'); g=await c.new_page(); await g.goto(u,wait_until='load',timeout=60000); await g.wait_for_timeout(3500)
                    for t in ['Alles weigeren','Reject all','Decline','Refuse','Reject','Deny']:
                        try:
                            e=g.get_by_text(t,exact=False).first
                            if await e.is_visible(timeout=250): await e.click(timeout=1200); await g.wait_for_timeout(900); break
                        except Exception: pass
                    await g.wait_for_timeout(3000); await g.screenshot(path=f'/root/shots/ref-{n}-{m}.png'); await c.close(); print(n,m,'ok')
                except Exception as e: print(n,m,str(e)[:100])
        await b.close()
asyncio.run(main())
