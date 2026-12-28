"""film.py url out.png y0 y1 n [cols] [w h]   frames of a scroll, small, in one sheet: how does it move?"""
import asyncio,sys,os,io
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    u,o,y0,y1,n=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); cols=int(sys.argv[6]) if len(sys.argv)>6 else 8; w,h=(int(sys.argv[7]),int(sys.argv[8])) if len(sys.argv)>8 else (1440,900)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',proxy={'server':os.environ['HTTPS_PROXY'],'bypass':'127.0.0.1'},args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await (await b.new_context(viewport={'width':w,'height':h},is_mobile=w<600,has_touch=w<600)).new_page(); await g.goto(u,wait_until='load',timeout=60000); await g.wait_for_timeout(3500); H=await g.evaluate('document.documentElement.scrollHeight'); print('height',H,round(H/h,1)); ims=[]; cur=0
        for i in range(n):
            y=y0+(y1-y0)*i/(n-1); y=y*H if y1<=1 else y
            for k in range(1,5): await g.evaluate(f'scrollTo({{top:{cur+(y-cur)*k/4},behavior:"instant"}})'); await g.wait_for_timeout(40)
            cur=y; await g.wait_for_timeout(650); ims.append(Image.open(io.BytesIO(await g.screenshot(type='jpeg',quality=80))).convert('RGB'))
        await b.close()
    W=1880//cols-6; K=round(W*h/w); S=Image.new('RGB',((W+6)*cols,(K+6)*((n+cols-1)//cols)),'#ff00aa')
    for i,m in enumerate(ims): S.paste(m.resize((W,K),Image.LANCZOS),((i%cols)*(W+6),(i//cols)*(K+6)))
    S.save(o); print(o,S.size)
asyncio.run(main())
