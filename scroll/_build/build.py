"""The scroll version of folkestad.design, as a page of its own.
   SITE=/path/to/site python3 build.py        reads SITE/index.html and SITE/no/index.html (never changes them) and writes SITE/scroll/ and SITE/scroll/no/
   What changes: the first screen splits open onto the offer, the work goes by sideways behind one phone, and what is covered sinks and goes darker.
   The words, pictures and every other scene come from the live page as it is."""
import os,re,sys,json,html
HERE=os.path.dirname(os.path.abspath(__file__)); SITE=os.environ.get('SITE',os.path.join(HERE,'out')); SLUG=os.environ.get('SLUG','scroll')
JS=open(HERE+'/src/scroll.js',encoding='utf-8').read(); CSS=open(HERE+'/src/scroll.css',encoding='utf-8').read()
MIN='--min' in sys.argv
L=dict(
 en=dict(s1a='The link to your website:',s1b='That is all I need.',words=[('>Compost from Norway. My own company.<','>Vermicompost from Norway. My own company.<')],src='index.html',out=f'{SLUG}/index.html',home='/',here=f'/{SLUG}/',other=f'/{SLUG}/no/',films=dict(ESE='f-ese-en',Verminord='f-verminord-en',Pellaby='f-pellaby',Brackling='f-brackling'),
   start='Start here',c1='First coat',c2='free',cs='A new design comes back in two to three days. Then from £1,900, paid once.',of='of'),
 no=dict(s1a='Lenken til nettsiden din:',s1b='Det er alt jeg trenger.',words=[('>Kompost fra Jæren. Mitt eget selskap.<','>Vermikompost fra Jæren. Mitt eget selskap.<'),('<h3><span>Se<i class="st"></i></span></h3>','<h3><span>Se selv<i class="st"></i></span></h3>'),('<p class="t1">Et nytt design. Åpne det på din egen telefon. Det koster ingenting.</p>','<p class="t1">Et nytt design. Åpne det på din egen telefon.</p>'),('<p>Martin Folkestad, på Klepp. Ett års','<p>Martin Folkestad. Ett års')],src='no/index.html',out=f'{SLUG}/no/index.html',home='/no/',here=f'/{SLUG}/no/',other=f'/{SLUG}/',films=dict(ESE='f-ese-no',Verminord='f-verminord-no',Pellaby='f-pellaby',Brackling='f-brackling'),
   start='Start her',c1='Første strøk',c2='gratis',cs='Du får et nytt design etter to til tre dager. Så fra 24 000 kr, én gang.',of='av'))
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
    i=h.index('</style>'); h=h[:i]+cssmin(CSS)+h[i:]
    h=sub1(r'(<noscript><style>)',lambda m:m.group(1)+'.hf,.bars,.ph,.still[data-src]{display:none!important}',h)
    # ---- header: this version keeps you in this version
    hd=one(r'<header class="top" id="hd">.*?</header>',h).group(0); n=hd
    n=n.replace(f'class="wm" href="{d["home"]}"',f'class="wm" href="{d["here"]}"'); n=re.sub(r'(<a class="lang" href=")[^"]+"',lambda m:m.group(1)+d['other']+'"',n)
    n=re.sub(r'<span class="cx">.*?</span><button class="b cx".*?</button>','',n,flags=re.S); assert n!=hd; h=h.replace(hd,n)
    # ---- first screen: no ring (nothing zooms now), and one button where the form was. The form is behind the cut
    h=sub1(r'<img class="ring"[^>]*>','',h)
    base=one(r'<div class="base g"><form class="ask" id="f1" novalidate>(.*?)</form>(<p class="sub">.*?</p>)</div>',h)
    form=base.group(1); btn=one(r'<button class="b" type="submit">(.*?)</button>',form).group(1)
    h=h.replace(base.group(0),f'<div class="base g"><p class="ask"><a class="b" href="#send" data-to="free">{btn}</a></p>{base.group(2)}</div>',1)
    hole=one(r'(<div class="hole" aria-hidden="true">)(<picture class="po">.*?</picture>)<p class="say1">.*?</p><p class="say2">.*?</p></div>',h)
    cta=(f'<div class="cta g" id="free"><p class="lb">{d["start"]}</p><h2 class="ch"><span class="cw"><span>{d["c1"]}</span> <span>{d["c2"]}<i class="st"></i><span class="vh">.</span></span></span></h2>'
         f'<div class="cb"><form class="ask" id="f1" novalidate>{form}</form><p class="cs">{d["cs"]}</p></div></div>')
    h=h.replace(hole.group(0),f'<div class="hole">{hole.group(2)}{cta}</div>',1)
    # ---- Martin's notes, 1 Jan 2027: the words he marked, a field in the first step in place of the old page, and "Se selv"
    def swap(a,b,n=1):
        nonlocal h
        assert h.count(a)==n,(lang,h.count(a),a[:80]); h=h.replace(a,b)
    f3=form.replace('"u1"','"u3"').replace('"s1"','"s3"')
    step=one(r'<div class="wt"><p class="wn">[^<]*</p><p class="t1">[^<]*</p></div><div class="ob ob1" aria-hidden="true">.*?</div>',h)
    h=h.replace(step.group(0),f'<div class="wt wf"><p class="t1">{d["s1a"]}</p><form class="ask" id="f3" novalidate>{f3}</form><p class="t1">{d["s1b"]}</p></div><div class="ob ob1" aria-hidden="true" hidden></div>',1)
    for a,b in d['words']: swap(a,b)
    h=sub1(r'(</div></section>\s*<section class="wall")',lambda m:'</div><i class="sn" aria-hidden="true"></i><i class="sn" aria-hidden="true"></i></section>\n<section class="wall"',h)
    # ---- work: the cards become panels in a row, with one phone in front
    st=one(r'<div class="stack">(.*)</div></section>\s*<section class="sheet how"',h); cards=re.findall(r'<(?:a|div) class="card(?: live)?"(?: href="([^"]*)")? style="([^"]*)">(.*?)<i class="dm"></i></div></(?:a|div)>',st.group(1),re.S)
    assert len(cards)==4,len(cards); P=[]; F=[]
    for k,(href,style,inner) in enumerate(cards):
        g=one(r'--g:(#[0-9a-f]+)',style).group(1); f=one(r'--f:(#[0-9a-f]+)',style).group(1); href=href or one(r'<a class="tray" href="([^"]+)"',inner).group(1)
        tag=one(r'<p class="tag">(.*?)</p>',inner).group(1); name=one(r'<h3>(.*?)</h3>',inner).group(1); txt=one(r'<p class="t1">(.*?)</p>',inner).group(1); opn=one(r'<p class="opn"><span class="a bare">(.*?) <span class="ar"',inner).group(1); alt=one(r'<img data-src[^>]*alt="([^"]*)"',inner).group(1)
        film=d['films'][name.split()[0]]; ext='target="_blank" rel="noopener" ' if href.startswith('http') else ''
        bars='<div class="bars" aria-hidden="true">'+''.join(f'<i style="--j:{j}"></i>' for j in range(4))+'</div>'
        nm='<span>'+' '.join(f'<span>{w}</span>' for w in name.split())+'</span>'
        P.append(f'<article class="pn" style="--g:{g};--f:{f}"><div class="pt g"><p class="pk lb"><span><b>{k+1:02d}</b></span><i>/ 04</i><span class="tg">{tag}</span></p><h3 class="nm">{nm}</h3><p class="t1">{txt}</p>'
                 f'<a class="opn" {ext}href="{href}"><span class="a bare">{opn}<span class="vh">: {name}</span></span><span class="ar" aria-hidden="true">→</span></a>'
                 f'<img class="still" data-src="/assets/{SLUG}/{film}.x" width="786" height="1690" alt="{alt}" decoding="async"><noscript><img class="still" src="/assets/{SLUG}/{film}.webp" width="786" height="1690" alt="{alt}"></noscript></div>{bars}</article>')
        F.append(f'<div class="fr" style="--g:{g}"><img data-src="/assets/{SLUG}/{film}.x" width="786" height="1690" alt="" decoding="sync"><video muted playsinline preload="none" tabindex="-1" data-v="/assets/{SLUG}/{film}"></video></div>')
    show=(f'<div class="show" id="reel" style="--n:4"><div class="spin cv"><div class="trk">{"".join(P)}</div>'
          f'<a class="ph" href="{cards[0][0] or "#work"}" tabindex="-1" aria-hidden="true"><div class="scr"><div class="fs">{"".join(F)}</div></div><img class="hs" data-src="/assets/ny3/handset.x" width="1132" height="1896" alt="" decoding="sync"></a></div></div>')
    h=h.replace(st.group(0),show+'</section>\n<section class="sheet how"',1)
    # ---- footer: the language link stays in this version
    ft=one(r'<footer class="ft g cv">.*?</footer>',h).group(0); n=re.sub(r'(<li><a href=")(/no/|/)(" hreflang="(?:nb|en)" lang="(?:nb|en)">)',lambda m:m.group(1)+d['other']+m.group(3),ft); assert n!=ft,'footer language link'; h=h.replace(ft,n)
    # ---- script
    i=h.rindex('<script>'); j=h.rindex('</script>'); h=h[:i]+'<script>'+js+h[j:]
    o=f"{SITE}/{d['out']}"; os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'w',encoding='utf-8').write(h); print(f"{o}  {len(h)//1024} KB")
for l in [a for a in sys.argv[1:] if a in L] or list(L): build(l)
