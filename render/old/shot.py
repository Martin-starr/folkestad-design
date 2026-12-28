import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for n,w,h,d,c in(('old-d',1440,900,2.6667,''),('old-p',393,852,4,'p f'),('old-tall',393,602,4,'p t'),('old-plate',1440,861,2.6667,'')):
            g=await (await b.new_context(viewport={'width':w,'height':h},device_scale_factor=d)).new_page(); await g.goto('file:///root/work/old/old.html'); 
            if c: await g.evaluate("c=>c.split(' ').forEach(x=>document.body.classList.add(x))",c)
            await g.wait_for_timeout(300); await g.screenshot(path=f'/root/work/old/{n}.png')
        await b.close()
asyncio.run(main())
