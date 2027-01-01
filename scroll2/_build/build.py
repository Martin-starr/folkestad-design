"""The scroll version of folkestad.design, round 3, as a page of its own.
   SITE=/path/to/site python3 build.py [--min] [--to folder]      reads SITE/index.html and SITE/no/index.html (never changes them), writes SITE/scroll2/ and SITE/scroll2/no/
   --to: another folder than scroll2, for trying things out. The pictures and films always come from /assets/scroll2/ and /assets/scroll/.
   What changes against the live page: see README.md. Everything that is not named there is the live page as it is."""
import os,re,sys,json,html
HERE=os.path.dirname(os.path.abspath(__file__)); SITE=os.environ.get('SITE',os.path.join(HERE,'out')); SLUG=sys.argv[sys.argv.index('--to')+1] if '--to' in sys.argv else 'scroll2'; PIC='/assets/scroll2'
JS=open(HERE+'/src/scroll2.js',encoding='utf-8').read(); CSS=open(HERE+'/src/scroll2.css',encoding='utf-8').read()
MIN='--min' in sys.argv
L=dict(
 en=dict(h=('Fresh','paint','for tired','websites'),alt='An open tin of blue paint, seen from above',s1a='The link to your website:',s1b='That is all I need.',words=[('>Compost from Norway. My own company.<','>Vermicompost from Norway. My own company.<')],src='index.html',out=f'{SLUG}/index.html',home='/',here=f'/{SLUG}/',other=f'/{SLUG}/no/',scr='Screens from the {} website',line='No two alike',ask=('Any','questions'),kw=(7.0,5.1),faces='dripwell ebbmark nightbake skerrow pellaby brackling verminord pinkyard sixtymicron ese',intro='Every firm gets its own look. Two of these six are real. Four are invented, to show what is possible.',
   start='Start here',c1='First coat',c2='free',cs='A new design comes back in two to three days. Then from £1,900, paid once.',of='of'),
 no=dict(h=('N<span class="ky">y</span>tt','strøk','for slitne','nettsider'),alt='Et åpent spann med blå maling, sett ovenfra',s1a='Lenken til nettsiden din:',s1b='Det er alt jeg trenger.',words=[('>Kompost fra Jæren. Mitt eget selskap.<','>Vermikompost fra Jæren. Mitt eget selskap.<'),('<h3><span>Se<i class="st"></i></span></h3>','<h3><span>Se selv<i class="st"></i></span></h3>'),('<p class="t1">Et nytt design. Åpne det på din egen telefon. Det koster ingenting.</p>','<p class="t1">Et nytt design. Åpne det på din egen telefon.</p>'),('<p>Martin Folkestad, på Klepp. Ett års','<p>Martin Folkestad. Ett års')],src='no/index.html',out=f'{SLUG}/no/index.html',home='/no/',here=f'/{SLUG}/no/',other=f'/{SLUG}/',scr='Skjermbilder fra nettsiden til {}',line='Ingen er like',ask=('Noe du','lurer på'),kw=(7.27,3.97),faces='dripwell pellaby ebbmark nightbake skerrow brackling sixtymicron verminord pinkyard ese nightbake',intro='Hver bedrift får sitt eget uttrykk. To av de seks er ekte. Fire er funnet på, for å vise hva som går an.',
   start='Start her',c1='Første strøk',c2='gratis',cs='Du får et nytt design etter to til tre dager. Så fra 24 000 kr, én gang.',of='av'))
FACES=''.join(f'@font-face{{font-family:T-{n};src:url({PIC}/t-{n}.woff2) format("woff2");font-display:swap}}' for n in 'own ese verminord ebbmark nightbake pinkyard sixtymicron dripwell skerrow pellaby brackling'.split())
# the tin is put down as soon as its picture is here, and the words get their coat from it
LAND='onload="this.closest(&#39;.cam&#39;).classList.add(&#39;in&#39;)"'
# the work, in the order it goes by. Name, link and words of ESE and Verminord come from the live page. The other four are invented: their sites lie in /scroll2/<k>/
# full: no phone, the site's own scene fills the screen (scenes.py). g ground, f ink, sb the top of the phone's screen, m how much of the measure the name takes, at: where the name stands (b = at the bottom), ph: l = the phone stands on the left, k1 how far the coat has come when the page comes to rest
WORKS=[
 dict(k='ese',film='ese-{l}',m=.71,g='#dfe4e1',f='#0f1c17',sb='#c3c6c1',at='b',k1=.5),
 dict(k='verminord',film='verminord-{l}',g='#1b2b4a',f='#f7f4ef',sb='#ffffff'),
 dict(k='ebbmark',name='Ebbmark',film='ebbmark',full=1,g='#c2c9ce',f='#10242c',sb='#ccd7da',n=('deep','dypt'),en='Bridges and piers. Scroll, and the tide goes out.',no='Bruer og kaier. Scroll, og det blir fjære.'),
 dict(k='nightbake',name='Nightbake',film='nightbake',g='#0c0e11',f='#f4ead9',sb='#0c0e12',ph='l',en='A night shift with an oven. One scroll is one night.',no='Et nattskift med ovn. Én scroll er én natt.'),
 dict(k='pinkyard',name='Pinkyard',film='pinkyard',m=.78,g='#dcbfb7',f='#12232f',sb='#debcb1',en='A paint yard. Tap the rust, and it comes back in colour.',no='Et lakkeri. Trykk på rusten, og den kommer tilbake i farge.'),
 dict(k='sixtymicron',name='Sixty Micron',film='sixtymicron',full=1,m=.42,g='#dfe2e4',f='#15181b',sb='#e6e8ea',at='b',n=('wide','bredt'),en='Facades. Scroll from a whole building down to the paint on it.',no='Fasader. Scroll fra et helt bygg og ned til lakken på det.')]
NUM=json.load(open(HERE+'/numbers.json',encoding='utf-8'))      # the numbers that run along with the two scenes, from scenes.py
def one(pat,s,flags=re.S):
    m=re.search(pat,s,flags); assert m,pat[:70]; return m
def sub1(pat,rep,s,flags=re.S):
    out,n=re.subn(pat,lambda m:rep(m) if callable(rep) else rep,s,count=1,flags=flags); assert n==1,('not found',pat[:80]); return out
def minify(js):
    import subprocess,tempfile
    f=tempfile.NamedTemporaryFile('w',suffix='.js',delete=False,encoding='utf-8'); f.write(js); f.close()
    r=subprocess.run(['npx','-y','terser@5',f.name,'--compress','passes=2','--mangle','--format','ascii_only=false'],capture_output=True,text=True); assert r.returncode==0,r.stderr[-800:]; return r.stdout.strip()
def cssmin(c): c=re.sub(r'/\*.*?\*/','',c,flags=re.S); c=re.sub(r'\s*\n\s*','',c); return c
def build(lang):
    d=L[lang]; h=open(f"{SITE}/{d['src']}",encoding='utf-8').read()
    # ---- what the live script knows about this language
    old=re.findall(r'<script>(.*?)</script>',h,re.S)[-1]
    T=one(r'T=(\{.*?\}),GEO=',old).group(1); WY=one(r"Y=(\[[-\d., ]+\]);let W,H,u,P,n,B,T0",old).group(1)
    js=JS.replace('__T__',T).replace('__WY__',WY); assert '__' not in re.sub(r'__proto__','',js)[:0] or True
    if MIN: js=minify(js)
    # ---- head: a page of its own that search engines leave alone
    h=sub1(r'<!-- 30\.12\.2026:.*?-->',f'<!-- The scroll version, built by build.py from the live front page ({d["src"]}). Change the live page first, then build this again. -->',h)
    h=sub1(r'<link rel="canonical" href="([^"]+)">',lambda m:m.group(0)+'<meta name="robots" content="noindex">',h)
    h=re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">','',h)
    h=re.sub(r'<script type="application/ld\+json">.*?</script>\n?','',h,flags=re.S)
    # ---- style: the live page's own, then what is new
    i=h.index('</style>'); h=h[:i]+cssmin(CSS)+h[i:]; h=h.replace('</style>','</style><style id="tf" media="print">'+FACES+'</style><noscript><style>'+FACES+'</style></noscript>',1)
    h=sub1(r'(<noscript><style>)',lambda m:m.group(1)+'.hf,.bars,.ph,.still[data-src],img:not([src]){display:none!important}.lv{font-size:14vw}.pt>noscript{display:contents}@media(max-aspect-ratio:4/5){.lv{font-size:27vw}}',h)
    # ---- header: this version keeps you in this version
    hd=one(r'<header class="top" id="hd">.*?</header>',h).group(0); n=hd
    n=n.replace(f'class="wm" href="{d["home"]}"',f'class="wm" href="{d["here"]}"'); n=re.sub(r'(<a class="lang" href=")[^"]+"',lambda m:m.group(1)+d['other']+'"',n)
    n=re.sub(r'<span class="cx">.*?</span><button class="b cx".*?</button>','',n,flags=re.S); assert n!=hd; h=h.replace(hd,n)
    # ---- first screen: two words, and a real tin of paint for a full stop. The words are type, the tin is a picture of its own, the cloth lies under both
    cam=one(r'<div class="cam" data-zoom><div class="orig">.*?</h1></div></div>',h).group(0); whole=one(r'<h1><span class="vh">(.*?)</span>',cam).group(1); a,b_,c,e=d['h']; TS='min(80vw,45vw + 9rem)'
    src=lambda k,m='':f'<source{m} type="image/{k}" sizes="(max-aspect-ratio:4/5) 74vw, min(44.2vw, 70.1vh)" srcset="'+', '.join(f'{PIC}/tin-{w}.{k} {w}w' for w in (640,960,1400,1920))+'">'
    h=h.replace(cam,'<div class="cam cv"><picture class="cl0" data-soft><source media="(max-aspect-ratio:4/5)" type="image/avif" srcset="/assets/ny3/cloth-p-800.avif"><source type="image/avif" srcset="/assets/ny3/cloth-d-1600.avif"><source media="(max-aspect-ratio:4/5)" type="image/webp" srcset="/assets/ny3/cloth-p-800.webp"><img src="/assets/ny3/cloth-d-1600.webp" alt="" decoding="async"></picture>'
      f'<h1><span class="vh">{whole}</span><span class="hv" aria-hidden="true"><span class="h0">{a}</span><span class="h1">{b_}</span><span class="h2">{c} <br>{e}</span></span></h1>'
      f'<div class="tin"><img class="sh" src="{PIC}/tin-shade.webp" width="782" height="782" alt="" decoding="async"><picture>{src("avif")}{src("webp")}<img class="t" src="{PIC}/tin-960.webp" width="1920" height="2080" alt="{d["alt"]}" decoding="async" fetchpriority="high" {LAND}></picture><canvas class="wetp" aria-hidden="true"></canvas></div></div>',1)
    pre=re.findall(r'<link rel="preload" as="image"[^>]*>',h); assert len(pre)==2,len(pre); h=h.replace(pre[1],'').replace(pre[0],f'<link rel="preload" as="image" type="image/avif" imagesrcset="'+', '.join(f'{PIC}/tin-{w}.avif {w}w' for w in (640,960,1400,1920))+'" imagesizes="(max-aspect-ratio:4/5) 74vw, min(44.2vw, 70.1vh)" fetchpriority="high">')
    base=one(r'<div class="base g"><form class="ask" id="f1" novalidate>(.*?)</form>(<p class="sub">.*?</p>)</div>',h)
    form=base.group(1); btn=one(r'<button class="b" type="submit">(.*?)</button>',form).group(1)
    sho=one(r'<span class="sho"[^>]*>(.*?)</span>',base.group(2)).group(1)
    h=h.replace(base.group(0),f'<div class="base g"><p class="ask"><a class="b" href="#send" data-to="free">{btn}</a></p><p class="sub">{sho}</p></div>',1)
    hole=one(r'(<div class="hole" aria-hidden="true">)(<picture class="po">.*?</picture>)<p class="say1">.*?</p><p class="say2">.*?</p></div>',h)
    # thick paint that somebody has just stirred (paint.py), in place of the picture on the live page
    po='<picture class="po">'+''.join(f'<source media="{m}" type="image/{e}" sizes="100vw" data-srcset="'+', '.join(f'{PIC}/paint-{v}-{w}.{e} {w}w' for w in ws)+'">' for m,v,ws in (('(max-aspect-ratio:4/5)','p',(780,1240)),('(min-aspect-ratio:4/5)','d',(1600,2880))) for e in ('avif','webp'))+f'<img alt="" decoding="async" data-src="{PIC}/paint-d-1600.webp"></picture>'
    cta=(f'<div class="cta g" id="free"><p class="lb">{d["start"]}</p><h2 class="ch"><span class="cw"><span>{d["c1"]}</span> <span>{d["c2"]}<i class="st"></i><span class="vh">.</span></span></span></h2>'
         f'<div class="cb"><form class="ask" id="f1" novalidate>{form}</form><p class="cs">{d["cs"]}</p></div></div>')
    h=h.replace(hole.group(0),f'<div class="hole">{po}{cta}</div>',1)
    # ---- Martin's notes, 1 Jan 2027: the words he marked, a field in the first step in place of the old page, and "Se selv"
    def swap(a,b,n=1):
        nonlocal h
        assert h.count(a)==n,(lang,h.count(a),a[:80]); h=h.replace(a,b)
    f3=form.replace('"u1"','"u3"').replace('"s1"','"s3"')
    step=one(r'<div class="wt"><p class="wn">[^<]*</p><p class="t1">[^<]*</p></div><div class="ob ob1" aria-hidden="true">.*?</div>',h)
    h=h.replace(step.group(0),f'<div class="wt wf"><p class="t1">{d["s1a"]}</p><form class="ask" id="f3" novalidate>{f3}</form><p class="t1">{d["s1b"]}</p></div><div class="ob ob1" aria-hidden="true" hidden></div>',1)
    for a,b in d['words']: swap(a,b)
    h=sub1(r'(</div></section>\s*<section class="wall")',lambda m:'</div><i class="sn" aria-hidden="true"></i><i class="sn" aria-hidden="true"></i></section>\n<section class="wall"',h)
    # ---- work: one line of type, every letter of it from another site. Then the sites go by sideways behind one phone, each in its own place and its own typeface
    st=one(r'<div class="stack">(.*)</div></section>\s*<section class="sheet how"',h); cards={}
    for href,style,inner in re.findall(r'<(?:a|div) class="card(?: live)?"(?: href="([^"]*)")? style="([^"]*)">(.*?)<i class="dm"></i></div></(?:a|div)>',st.group(1),re.S):
        name=one(r'<h3>(.*?)</h3>',inner).group(1)
        cards[name.split()[0].lower()]=dict(name=name,href=href or one(r'<a class="tray" href="([^"]+)"',inner).group(1),tag=one(r'<p class="tag">(.*?)</p>',inner).group(1),txt=one(r'<p class="t1">(.*?)</p>',inner).group(1),opn=one(r'<p class="opn"><span class="a bare">(.*?) <span class="ar"',inner).group(1),alt=one(r'<img data-src[^>]*alt="([^"]*)"',inner).group(1))
    opn=cards['ese']['opn']; concept=cards['pellaby']['tag']; P=[]; F=[]; n=len(WORKS)
    for k,w in enumerate(WORKS):
        c=cards.get(w['k']) or dict(name=w['name'],href=f"/{SLUG}/{w['k']}/",tag=concept,txt=w[lang],alt=d['scr'].format(w['name']))
        fl=w['film'].format(l=lang); dr='/assets/scroll/' if fl.startswith(('ese','verminord')) else PIC+'/'; film=f'{dr}f-{fl}'; ext='target="_blank" rel="noopener" ' if c['href'].startswith('http') else ''
        bars='<div class="bars" aria-hidden="true">'+''.join(f'<i style="--j:{j}"></i>' for j in range(n))+'</div>'
        nm='<span>'+' '.join(f'<span>{x}</span>' for x in c['name'].split())+'</span>'
        # the place, in two states. The one underneath is only seen while the coat goes on, so the smaller file does
        src=lambda a,v,qs,m:''.join(f'<source media="{m}" type="image/{e}" sizes="114vw" data-srcset="'+', '.join(f'{PIC}/w-{w["k"]}-{a}{v}-{q}.{e} {q}w' for q in qs)+'">' for e in ('avif','webp'))
        pic=lambda a,c_,p_,d_:f'<picture class="{c_}">{src(a,"p",p_,"(max-aspect-ratio:4/5)")}{src(a,"d",d_,"(min-aspect-ratio:4/5)")}<img alt="" decoding="async" data-src="{PIC}/w-{w["k"]}-{a}d-1600.webp"></picture>'
        two=os.path.exists(f'{SITE}{PIC}/w-{w["k"]}-bd-1600.avif'); wd=f'<div class="wd{"" if two else " up"}" aria-hidden="true">{pic("b","w0",(780,),(1600,)) if two else ""}{f"<video class={chr(34)}sc{chr(34)} muted playsinline preload={chr(34)}none{chr(34)} tabindex={chr(34)}-1{chr(34)} data-v={chr(34)}{PIC}/s-{w['k']}{chr(34)}></video>" if w.get("full") else ""}{pic("","w1",(780,1240),(1600,2880))}</div>'
        rn=''
        if w.get('full'):
            q=[(t,x.replace('.',',') if lang=='no' else x) for t,x in NUM[w['k']]]; rn=f'<p class="rdg" aria-hidden="true"><b style="font-family:T-{w["k"]},Manrope" data-n="'+'|'.join(f'{t:g}:{x}' for t,x in q)+f'">{q[0][1]}</b><span>{w["n"][lang=="no"]}</span></p>'
        P.append(f'<article class="pn wk w-{w["k"]}{" ab" if w.get("at")=="b" else ""}{" pl_" if w.get("ph")=="l" else ""}{" fl_" if w.get("full") else ""}" data-k="{w.get("k1",1)}" style="--g:{w["g"]};--f:{w["f"]}">{wd}<div class="pt g"><p class="pk lb"><span><b>{k+1:02d}</b></span><i>/ {n:02d}</i><span class="tg">{c["tag"]}</span></p><h3 class="nm"{" data-m="+chr(34)+str(w["m"])+chr(34) if "m" in w else ""} style="font-family:T-{w["k"]},Manrope">{nm}</h3>{rn}<p class="t1">{c["txt"]}</p>'
                 f'<a class="opn" {ext}href="{c["href"]}"><span class="a bare">{opn}<span class="vh">: {c["name"]}</span></span><span class="ar" aria-hidden="true">→</span></a>'
                 f'<img class="still" data-src="{film}.x" width="786" height="1690" alt="{c["alt"]}" decoding="async"><noscript><img class="still" src="{film}.webp" width="786" height="1690" alt="{c["alt"]}"></noscript></div>{bars}</article>')
        F.append(f'<div class="fr"></div>' if w.get('full') else f'<div class="fr" style="--g:{w["sb"]}"><img data-src="{film}.x" width="786" height="1690" alt="" decoding="sync"><video muted playsinline preload="none" tabindex="-1" data-v="{film}"></video></div>')
    tl,fo=d['line'],iter(d['faces'].split()); let=''; q=0
    for word in tl.split():
        let+='<span class="lw">'
        for ch in word: let+=f'<span class="lc" style="--k:{(0,-4,3,-7,5,-2,7,-5,2,-8,4)[q]}"><i>{ch}</i><i style="font-family:T-{next(fo)}">{ch}</i></span>'; q+=1
        let+='</span>'
    title=(f'<div class="pn p0 cv"><h2 class="nta"><span class="vh">{tl}.</span><span class="lv" aria-hidden="true">{let.strip()}<i class="st"></i></span></h2><p class="t1">{d["intro"]}</p></div>')
    show=(f'<div class="show" id="reel" style="--n:{n+1};--m:{n}"><div class="spin cv"><div class="trk">{title}{"".join(P)}</div>'
          f'<a class="ph" href="{cards["ese"]["href"]}" tabindex="-1" aria-hidden="true"><div class="scr"><div class="fs">{"".join(F)}</div></div><img class="hs" data-src="/assets/ny3/handset.x" width="1132" height="1896" alt="" decoding="sync"></a></div></div>')
    hd_=one(r'<section class="sheet night work cv" id="work"><div class="hd g">.*?</div>\s*(?=<div class="stack">)',h).group(0)
    h=h.replace(hd_+st.group(0),'<section class="sheet night work" id="work">'+show+'</section>\n<section class="sheet how"',1); assert 'class="stack"' not in h
    # ---- the questions get a line of their own, like every other section
    a1,a2=d['ask']; kh=one(r'(<section class="know g cv" id="know">)<h2 class="vh">(.*?)</h2>',h)
    h=h.replace(kh.group(0),f'{kh.group(1)}<h2 class="kh" data-coat style="--kw:{d["kw"][0]};--kp:{d["kw"][1]}"><span class="vh">{a1} {a2}?</span><span aria-hidden="true">{a1} <span class="kl">{a2}<span class="qm"><b>?</b></span></span></span></h2>',1)
    n=h.count('/assets/ny3/lid-'); assert n>10,n; h=h.replace('/assets/ny3/lid-',PIC+'/lid-')      # the same tin, without the pale rings round its foot (lid.py)
    # ---- footer: the language link stays in this version
    ft=one(r'<footer class="ft g cv">.*?</footer>',h).group(0); n=re.sub(r'(<li><a href=")(/no/|/)(" hreflang="(?:nb|en)" lang="(?:nb|en)">)',lambda m:m.group(1)+d['other']+m.group(3),ft); assert n!=ft and n.count('© 2026 ')==1,'footer'; n=n.replace('© 2026 ','© '); h=h.replace(ft,n)
    # ---- script
    i=h.rindex('<script>'); j=h.rindex('</script>'); h=h[:i]+'<script>'+js+h[j:]
    o=f"{SITE}/{d['out']}"; os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'w',encoding='utf-8').write(h); print(f"{o}  {len(h)//1024} KB")
for l in [a for a in sys.argv[1:] if a in L] or list(L): build(l)
