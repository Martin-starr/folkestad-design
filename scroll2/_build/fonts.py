"""The typefaces of the sites in the work section, cut down to the letters that are used there.
   SITE=/path/to/site python3 fonts.py        writes SITE/assets/scroll2/t-<name>.woff2, one weight each, 1 to 4 KB
   They all get the same height above and below the line and the same x-height, so ten typefaces can stand on one line. All are under the SIL Open Font License."""
import os,sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
S=os.environ['SITE']; O=f'{S}/assets/scroll2'; os.makedirs(O,exist_ok=True); A=f'{S}/assets/fonts/g'; B=f'{S}/scroll2'
LINE='No two alikeIngen er like'
#  name: file, axes, letters, x-height wanted in hundredths of the em (54 is Manrope's)
F=dict(
 own=(f'{S}/assets/ny3/manrope.woff2',dict(wght=800),'',54),
 ese=(f'{B}/_build/src/host.woff2',dict(wght=800),'ESE Solutions',54),
 verminord=(f'{S}/assets/ny3/ibm-plex-sans-latin-700-normal.woff2',{},'Verminord',54),
 ebbmark=(f'{B}/ebbmark/anybody.woff2',dict(wdth=130,wght=500),'Ebbmark0123456789, ',54),
 nightbake=(f'{B}/nightbake/sofia-xc.woff2',dict(wght=500),'Nightbake',54),
 pinkyard=(f'{B}/pinkyard/parkinsans.woff2',dict(wght=500),'Pinkyard',54),
 sixtymicron=(f'{B}/sixtymicron/geologica.woff2',dict(wght=250),'Sixty Micron0123456789, ',54),
 dripwell=(f'{A}/fraunces-latin-758179.woff2',dict(opsz=144,wght=900),'',54),
 skerrow=(f'{A}/mona-sans-latin-43de09.woff2',dict(wdth=125,wght=900),'',54),
 pellaby=(f'{A}/hanken-grotesk-latin-e9265a.woff2',dict(wght=100),'',54),
 brackling=(f'{A}/bricolage-grotesque-latin-b022b1.woff2',dict(opsz=96,wght=800,wdth=75),'',54))
UP,DN=.96,.26
for n,(f,ax,tx,xh) in F.items():
    t=TTFont(f)
    if ax: t=instancer.instantiateVariableFont(t,ax,inplace=False)
    o=subset.Options(); o.layout_features=['kern','liga','locl','tnum']; o.hinting=False; o.name_IDs=[0,1,2,13,14]; o.notdef_outline=True; s=subset.Subsetter(o); s.populate(text=LINE+tx+'.'); s.subset(t)
    gs=t.getGlyphSet(); from fontTools.pens.boundsPen import BoundsPen
    b=BoundsPen(gs); gs[t.getBestCmap()[ord('i' if False else 'n')]].draw(b); x=b.bounds[3]/t['head'].unitsPerEm
    u=round(t['head'].unitsPerEm*x/(xh/100)); t['head'].unitsPerEm=u      # a smaller em makes the same letters larger
    a,d=round(UP*u),round(DN*u); h=t['hhea']; h.ascent,h.descent,h.lineGap=a,-d,0; q=t['OS/2']; q.sTypoAscender,q.sTypoDescender,q.sTypoLineGap=a,-d,0; q.usWinAscent,q.usWinDescent=a,d; q.fsSelection|=128
    for r in t['name'].names:
        if r.nameID==1: r.string=f'T {n}'
    t.flavor='woff2'; p=f'{O}/t-{n}.woff2'; t.save(p); print(f'{n:12} {os.path.getsize(p):6} bytes  x-height was {x:.3f} em')
