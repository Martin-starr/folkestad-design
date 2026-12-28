"""python farmjobs3.py .12|1 [names]   writes ~/farm/jobs.json for the third front page"""
import json,sys,os
q=float(sys.argv[1]); fin=q>=1; J=[]; f=lambda v:round(v*(1 if fin else .13),3)
def tin(n,s,sp=96): J.append(dict(n=n,c=f"python shots3.py {n} {f(s)} SPP={sp if fin else 4} OUT=../out/{n} && rm -f ../out/{n}_h.png ../out/{n}_t.png ../out/{n}_s.png ../out/{n}_l.png ../out/{n}_r.png"))
for k in('en','no'): tin(f'hero-{k}-d',2.0); tin(f'hero-{k}-p',1.25)
tin('ring',5.2,128); tin('lid-d',2.0); tin('lid-p',1.25); J.append(dict(n='rad',c=f"S={f(1)} SPP={128 if fin else 4} OUT=../out/rad.png python radiator2.py"))
only=sys.argv[2].split(',') if len(sys.argv)>2 else None; J=[j for j in J if not only or j['n'] in only]
json.dump(J,open(os.path.expanduser('~/farm/jobs.json'),'w'),indent=1); print(len(J),[j['n'] for j in J])
