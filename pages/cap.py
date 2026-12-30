import asyncio,sys,io
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for n,(w,h,d,mob) in dict(d=(1600,1000,2,False),p=(430,932,3,True)).items():
            c=await b.new_context(viewport=dict(width=w,height=h),device_scale_factor=d,is_mobile=mob,has_touch=mob); g=await c.new_page(); g.set_default_timeout(120000); await g.goto('http://127.0.0.1:8127/morayblast/',wait_until='load'); await g.wait_for_timeout(6000)
            H=await g.evaluate("()=>{const r=document.querySelector('#top').getBoundingClientRect();return[r.top+scrollY,r.height-innerHeight]}")
            for k in range(1,41): await g.evaluate(f"scrollTo({{top:{H[0]+H[1]*k/40},behavior:'instant'}})"); await g.wait_for_timeout(60)
            await g.add_style_tag(content='.cap,.leg,.z,.gau,.top,.note{visibility:hidden!important}'); await g.wait_for_timeout(6000); m=await g.screenshot(); i=Image.open(io.BytesIO(m)).convert('RGB'); print(n,i.size); i.save(f'/tmp/pier-{n}.png'); await c.close()
        await b.close()
asyncio.run(main())
