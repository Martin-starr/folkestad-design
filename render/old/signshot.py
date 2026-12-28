import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); 
        for n,w,h in(('sign',1440,746),('sign-p',720,1036),('sheet',1000,1400)):
            g=await (await b.new_context(viewport={'width':w,'height':h},device_scale_factor=4)).new_page(); await g.goto(f'file:///root/work/old/{n}.html'); await g.wait_for_timeout(300); await g.screenshot(path=f'/root/work/old/old-{n}.png')
        await b.close()
asyncio.run(main())
