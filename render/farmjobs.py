"""python farmjobs.py .12 | 1   writes ~/farm/jobs.json: every picture in shots.py, small as a test or in 4K"""
import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from shots import SHOTS
q=float(sys.argv[1]); fin=q>=1; only=sys.argv[2].split(',') if len(sys.argv)>2 else SHOTS; J=[]
for n in only: s=(1.6 if n.endswith('-d') else 1.25)*(1 if fin else .13); J.append(dict(n=n,c=f"python shots.py {n} {round(s,3)} SPP={(96 if n[0]!='r' else 72) if fin else 4} OUT=../out/{n} Q={1 if fin else .3} SKYRES=16k"))
json.dump(J,open(os.path.expanduser('~/farm/jobs.json'),'w'),indent=1); print(len(J),[x['n'] for x in J])
