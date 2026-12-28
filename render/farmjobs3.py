"""python farmjobs3.py .12|1 [names]   writes ~/farm/jobs.json for the third front page"""
import json,sys,os
q=float(sys.argv[1]); fin=q>=1; J=[]; f=lambda v:round(v*(1 if fin else .13),3)
def tin(n,s,sp=96): J.append(dict(n=n,c=f"python shots3.py {n} {f(s)} SPP={sp if fin else 4} OUT=../out/{n} && rm -f ../out/{n}_h.png ../out/{n}_t.png ../out/{n}_s.png ../out/{n}_l.png ../out/{n}_r.png"))
for k in('en','no'): tin(f'hero-{k}-d',2.0); tin(f'hero-{k}-p',1.55); tin(f'print-{k}',2.0,128)
tin('ring',5.2,128); tin('can',2.2,128); tin('handset',1.6,160); tin('lid-d',2.0); tin('lid-p',1.25); J.append(dict(n='rad',c=f"S={f(1)} SPP={128 if fin else 4} OUT=../out/rad.png python radiator2.py"))
for n in('wall-bare','wall-en','wall-no'):
    for v,s in(('d',2.0),('p',1.25)): J.append(dict(n=f'{n}-{v}',c=f"python steel3.py {v} && python shots3.py {n}-{v} {f(s)} SPP={96 if fin else 4} OUT=../out/{n}-{v} && rm -f ../out/{n}-{v}_*.png"))
P=lambda n,s,k,tile,nap,sp:dict(n=n,c=f"python steel3.py {n[-1]} && python shots3.py {n} {f(s)} SPP={sp if fin else 4} OUT=../out/{n} TILE={tile} && for i in $(seq 0 {k-1 if fin else 1}); do python shots3.py {n} {f(s)} SPP={sp if fin else 4} OUT=../out/{n}-nap-$i TILE={nap} PHASE=$(python -c \"print($i/{k})\") || exit 1; done; rm -f ../out/*_?.png")
J+=[P('roll-d',2.0,12,'.3533,.3763,.5857,.6605','.3658,.4063,.4023,.5922',96),P('roll-p',1.25,8,'0,.0652,1,.9674','0,.0913,1,.2565',80)]
XX=[dict(n=f'xx-{n}',c=f"{'python steel3.py '+n[-1]+' && ' if n[:4] in('wall','roll') else ''}python shots3.py {n} {f(s)} SPP={64 if fin else 4} OUT=../out/{n} LABELF=label-x STAMP=halden {x} && rm -f ../out/{n}_*.png") for n,s,x in(('hero-en-d',1.2,''),('hero-en-p',1.0,''),('lid-d',1.2,''),('lid-p',1.0,''),('wall-xx-d',1.2,''),('wall-xx-p',1.0,''),('roll-d',2.0,'TILE=.3533,.3763,.5857,.6605'),('roll-p',1.0,'TILE=0,.0652,1,.9674'),('can',1.4,''))]
if len(sys.argv)>2 and sys.argv[2]=='jury': J=XX
if len(sys.argv)>2 and 'xx-' in sys.argv[2]: J+=XX
only=sys.argv[2].split(',') if len(sys.argv)>2 else None; J=[j for j in J if not only or only==['jury'] or j['n'] in only]
json.dump(J,open(os.path.expanduser('~/farm/jobs.json'),'w'),indent=1); print(len(J),[j['n'] for j in J])
