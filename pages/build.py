"""python3 build.py excel [...]   puts the shared layer mixer and the picture facts into a page"""
import sys,json,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pos import pos
SRC=os.path.expanduser(os.environ.get('SRC','~/ren/full'))+'/'
def out(n,x):
    left=re.findall(r'/\*[A-Z]{2,}\*/',x); assert not left,left
    open(os.path.expanduser(f'~/site/{n}/index.html'),'w').write(x); print(n,len(x)//1024,'KB')
rd=lambda f:open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f)).read()
def J(o): return json.dumps({k:[float(x) for x in v] for k,v in o.items()},separators=(',',':'))
def excel(): out('excel',rd('excel.html').replace('/*GL*/',rd('gl.js')).replace('/*POS*/','{d:%s,p:%s}'%(J(pos(SRC+'r2ex-d-id.png')),J(pos(SRC+'r2ex-p-id.png')))))
def sureline():
    from geo import southwest; from vans import fleet; l,a,T=southwest(); out('sureline',rd('sureline.html').replace('/*GL*/',rd('gl.js')).replace('/*LAND*/',l).replace('/*A30*/',a).replace('/*TOWNS*/',json.dumps(T,separators=(',',':'))).replace('/*VANS*/',fleet()).replace('/*ROW*/',''.join(f'<img src="lorry-{i}.webp" alt="" width="760" height="333" loading="lazy">' for i in range(6))))
def gariebevan():      # where each wire meets its eye was measured when the pictures were packed
    import re; t=rd('gariebevan.html')
    for k,w in json.load(open(os.path.expanduser('~/build/wires.json'))).items(): t,n=re.subn(r"(\['%s','[^']*','[^']*',)[\d.]+,[\d.]+"%k,lambda m:m[1]+f'{w[0]},{w[-1]}',t); assert n==1,k
    out('gariebevan',t)
def surepowder():
    from ruler import ruler
    M={'d':dict(x=.2674,a=.2965,b=.4637,hx=.554,ha=.49,hb=.6824),'p':dict(x=.16,a=.4215,b=.4935,hx=.462,ha=.5026,hb=.5864)}; t={'d':[[.1304,.238],[.3154,.238],[.5024,.238],[.6912,.166],[.8743,.238]],'p':[[.2726,.613],[.2665,.39],[.7268,.6345],[.7455,.328],[.267,.084]]}
    out('surepowder',rd('surepowder.html').replace('/*GL*/',rd('gl.js')).replace('/*MARK*/',json.dumps(M)).replace('/*RULERS*/',json.dumps(dict(d=ruler('d'),p=ruler('p')))))
def morayblast():
    import math; from bridges import seventy; wv='M0 26V'+'L'.join(f'{x if x else 0} {13+6*math.sin(x/2400*2*math.pi*6)+3.4*math.sin(x/2400*2*math.pi*14+1):.1f}' for x in range(0,2401,20)).replace('0 ','',1)+'V26Z'
    out('morayblast',rd('morayblast.html').replace('/*GL*/',rd('gl.js')).replace('/*TIDE*/',rd('tide.js')).replace('/*BRIDGES*/',json.dumps(seventy(),separators=(',',':'))).replace('/*DUSK*/',json.dumps(json.load(open(os.path.expanduser('~/build/dusk.json'))),separators=(',',':'))))
if __name__=='__main__': [globals()[n]() for n in sys.argv[1:]]
