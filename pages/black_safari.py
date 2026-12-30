"""scrolls every page in Safari's engine, from the server and as single file, and reports black pictures"""
import asyncio,io,sys,urllib.parse
src=open('/tmp/dg.py').read().split('async def main')[0]; exec(src)
from PIL import Image; import numpy as np
N=dict(sureline='Sureline Finishing',excel='Excel Powder Coatings',gariebevan='Garie Bevan Coatings',surepowder='Sure Powder Coatings',morayblast='Moray Blast')
async def main():
  async with async_playwright() as p:
    for s,n in N.items():
      for u in (B+s+'/','file://'+urllib.parse.quote(f'/root/standalone/{n}.html')):
        for w,h in ((393,780),(1440,900)):
          if u[0]=='f' and w>1000: continue
          b=await p.webkit.launch(); g=await b.new_page(viewport=dict(width=w,height=h)); await g.goto(u); await g.wait_for_timeout(2500); H=await g.evaluate('document.documentElement.scrollHeight')-h; bad=[]; q=0
          while q<H+h*.3:
            y=min(q,H); await g.evaluate(f'scrollTo({{top:{y},behavior:"instant"}})'); await g.wait_for_timeout(450); a=np.asarray(Image.open(io.BytesIO(await g.screenshot())).convert('RGB')); r=int(((a.max(-1)==0).mean(1)>.45).sum())
            if r>60: bad.append((round(y),r))
            q+=h*.4
          print(s,'file' if u[0]=='f' else 'site',w,'BLACK '+str(bad[:5]) if bad else 'fine',flush=True); await b.close()
asyncio.run(main())
