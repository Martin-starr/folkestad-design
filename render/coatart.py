"""The new page that is left bare in the paint: type as white on black (tex/art-<k>-<v>.png) and the radiator as a thin coat (tex/thin-<k>-<v>.png). python3 coatart.py (system python, playwright). Paper pixels: 610 x 431, upright 262 x 370"""
import asyncio,os
from playwright.async_api import async_playwright
R='file:///root/'
W=dict(en=dict(nm='Dripwell &amp; Sons',h=('Warm by','Friday.'),t='You ring. A person answers.',b='Book a visit',nav=['The week','Prices'],ph='01632 960417'),no=dict(nm='Drypp &amp; Sønner',h=('Varmt før','helga.'),t='Du ringer. Et menneske svarer.',b='Bestill time',nav=['Uka','Priser'],ph='Ring oss')); W['xx']=W['en']
G=dict(d=dict(W=1920,H=1200,x=655,y=384,w=610,h=431,z=3),p=dict(W=480,H=960,x=109,y=240,w=262,h=370,z=5))
CSS=f'''@font-face{{font-family:M;src:url({R}fonts/web/manrope.woff2);font-weight:200 800}}@font-face{{font-family:Drip;src:url({R}fonts/web/fraunces-dripwell.woff2)}}*{{margin:0;box-sizing:border-box}}body{{background:#000;overflow:hidden;color:#fff;font:600 13px/1 M;letter-spacing:-.02em}}#p{{position:absolute}}#p>*{{position:absolute;white-space:nowrap}}h1{{font:400 1em/.88 Drip;letter-spacing:-.045em}}.nm{{font-family:Drip;font-weight:400;letter-spacing:-.03em}}.b{{background:#fff;color:#000;border-radius:99px;display:flex;align-items:center;justify-content:center;font-weight:800;letter-spacing:-.03em}}img{{max-width:none}}'''
def page(k,v,what):
    d=W[k]; g=G[v]; a,b=d['h']; st=f'left:{g["x"]}px;top:{g["y"]}px;width:{g["w"]}px;height:{g["h"]}px'
    if what=='thin':
        rad=(f'<img src="{R}work/tex/rad.png" style="left:342px;top:262px;width:287px">' if v=='d' else f'<img src="{R}work/tex/rad.png" style="left:-17px;top:234px;width:286px">'); return f'<style>{CSS}</style><div id="p" style="{st}">{rad}</div>'
    if v=='d':
        z=98 if k!='no' else 92      # the roller comes to rest on the first 105 of the 610
        b_=f'<p class="nm" style="left:138px;top:20px;font-size:22px">{d["nm"]}</p><p style="right:15px;top:24px;font-size:13.5px;display:flex;gap:20px">{"".join(f"<span>{q}</span>" for q in d["nav"])}<b style="font-weight:800">{d["ph"]}</b></p><h1 style="left:135px;top:84px;font-size:{z}px">{a}<br>{b}</h1><p style="left:139px;top:287px;font-size:16px;font-weight:600">{d["t"]}</p><p class="b" style="left:138px;top:326px;height:45px;padding:0 22px 1px;font-size:16px">{d["b"]}</p>'
    else:
        z=58 if k!='no' else 52
        b_=f'<p class="nm" style="left:12px;top:12px;font-size:16px">{d["nm"]}</p><i style="right:13px;top:16px;width:17px;height:2px;background:#fff"></i><i style="right:13px;top:22px;width:17px;height:2px;background:#fff"></i><h1 style="left:11px;top:50px;font-size:{z}px">{a}<br>{b}</h1><p style="left:13px;top:167px;font-size:12px;font-weight:600">{d["t"]}</p><p class="b" style="left:12px;top:190px;height:31px;padding:0 15px 1px;font-size:12px">{d["b"]}</p>'
    return f'<style>{CSS}</style><div id="p" style="{st}">{b_}</div>'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        for k in('en','no'):
            for v in('d','p'):
                for w in('art','thin'):
                    if w=='thin' and k=='no': continue
                    g=G[v]; c=await b.new_context(viewport={'width':g['W'],'height':g['H']},device_scale_factor=g['z']); q=await c.new_page(); f='/tmp/coatart.html'; open(f,'w').write('<!doctype html><meta charset=utf-8>'+page(k,v,w)); await q.goto('file://'+f); await q.evaluate('document.fonts.ready'); await q.wait_for_timeout(300); o=f'/root/work/tex/{w}-{k}-{v}.png' if w=='art' else f'/root/work/tex/thin-{v}.png'; await q.screenshot(path=o); print(o); await c.close()
        await b.close()
asyncio.run(main())
