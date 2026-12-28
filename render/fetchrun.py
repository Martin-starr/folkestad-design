"""python3 fetchrun.py <run id> <folder for ours> <folder for the stand-ins>   every picture as soon as it is done; xx-* are the stand-ins for the jury"""
import sys,os,json,subprocess,io,zipfile,time
R='repos/Martin-starr/folkestad-design'; rid,a,b=sys.argv[1:4]; a,b=os.path.expanduser(a),os.path.expanduser(b); [os.makedirs(x,exist_ok=True) for x in(a,b)]; got=set()
def api(p,raw=False):
    for _ in range(6):
        r=subprocess.run(['gh','api',f'{R}/{p}'],capture_output=True)
        if r.returncode==0: return r.stdout if raw else json.loads(r.stdout)
        time.sleep(5)
    raise SystemExit(r.stderr.decode()[:300])
t0=time.time()
while time.time()-t0<6000:
    run=api(f'actions/runs/{rid}')
    for x in api(f'actions/runs/{rid}/artifacts?per_page=100')['artifacts']:
        if x['name'] in got: continue
        o=(b if x['name'].startswith('xx-') else a); zipfile.ZipFile(io.BytesIO(api(f"actions/artifacts/{x['id']}/zip",True))).extractall(o); got.add(x['name']); print('got',x['name'],x['size_in_bytes']//1024,'KB',round(time.time()-t0),flush=True)
    if run['status']=='completed':
        J=api(f'actions/runs/{rid}/jobs?per_page=100')['jobs']; print('RUN DONE',run['conclusion'],[q['name'] for q in J if q['conclusion']!='success'],flush=True); break
    time.sleep(15)
