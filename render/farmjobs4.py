"""python farmjobs4.py .13|1 [names]   the pictures of the last push: steel letters, the sheet under the roller, the roller itself. Writes ~/farm/jobs.json"""
import json,sys,os
q=float(sys.argv[1]); fin=q>=1; J=[]; f=lambda v:round(v*(1 if fin else .13),3)
def tin(n,s,sp=96,x='',o=None): o=o or n; J.append(dict(n=o,c=f"python shots3.py {n} {f(s)} SPP={sp if fin else 4} OUT=../out/{o} {x} && rm -f ../out/{o}_?.png"))
for k in('en','no'):
    for w in('steel','inked'): tin(f'{w}-{k}-d',2.0,64); tin(f'{w}-{k}-p',1.25,128)
    for w in('paper','coat'): tin(f'{w}-{k}-d',2.0,160); tin(f'{w}-{k}-p',1.5,160)
tin('handset',2.4,128)
tin('pool-d',2.0,96); tin('pool-p',3.0,96); tin('cloth-d',2.0,96); tin('cloth-p',1.25,128)
for n,s,sp in(('roll-m',2.0,128),('roll-w',2.0,160),('roll-p',1.25,128),('nap-d',2.0,96),('fleece-d',2.0,96),('nap-p',1.25,96),('fleece-p',1.25,96)): tin(n,s,sp)
for w in('steel','inked'): tin(f'{w}-xx-d',1.2,64,o=f'xx-{w}-d'); tin(f'{w}-xx-p',1.0,64,o=f'xx-{w}-p')
for n,s in(('roll-m',2.0),('roll-w',2.0),('roll-p',1.0)): tin(n,s,64,'STAMP=halden',f'xx-{n}')
only=sys.argv[2].split(',') if len(sys.argv)>2 else None; J=[j for j in J if not only or j['n'] in only]
json.dump(J,open(os.path.expanduser('~/farm/jobs.json'),'w'),indent=1); print(len(J),[j['n'] for j in J])
