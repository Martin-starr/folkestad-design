import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        for n,w,h,d in(('fresh',1000,760,3),('fresh2',1080,1080,3)):
            g=await (await b.new_context(viewport={'width':w,'height':h},device_scale_factor=d)).new_page(); await g.goto(f'file:///root/work/old/{n}.html'); await g.evaluate('document.fonts.ready'); await g.wait_for_timeout(300); await g.screenshot(path=f'/root/work/old/old-{n}.png')
        await b.close()
asyncio.run(main())
