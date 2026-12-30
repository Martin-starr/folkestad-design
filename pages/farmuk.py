"""My own render branch for the five UK pages. Never touches render-farm, render-films or main.   farmuk.py jobs .16 [filter] | push "msg" | get out runid"""
import sys,os,json,subprocess,time,zipfile,io,shutil,glob,re
from datetime import datetime
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.expanduser('~/ukfarm'); REPO='/home/claude/folkestad-design'; R='repos/Martin-starr/folkestad-design'; B='render-uk'
sh=lambda *a,c=W:subprocess.run(a,cwd=c,check=True)
def setup():
    if not os.path.isdir(W): sh('git','worktree','add','--detach',W,c=REPO); sh('git','checkout','-q','--orphan',B); sh('git','rm','-rfq','.')
    sync(); print('ready in',W,subprocess.run(['git','branch','--show-current'],cwd=W,capture_output=True,text=True).stdout)
def sync():
    os.makedirs(W+'/.github/workflows',exist_ok=True); os.makedirs(W+'/render',exist_ok=True); shutil.copy(H+'/uk.yml',W+'/.github/workflows/'); [shutil.copy(f'{H}/{f}',W) for f in('assets.json','grab.py')]; open(W+'/requirements.txt','w').write('bpy==5.3.1\nnumpy\npillow\nscipy\nshapely\nfonttools\n'); open(W+'/README.md','w').write('Render scripts for five proposal pages. Never merged into main.\n')
    [shutil.copy(f,W+'/render/') for f in glob.glob(os.path.expanduser('~/uk/*.py'))+glob.glob(os.path.expanduser('~/uk/*.json'))+glob.glob(os.path.expanduser('~/uk/*.png'))+glob.glob(os.path.expanduser('~/uk/*.ttf'))]
def jobs(q,flt=''):
    q=float(q); fin=q>=1; J=[]; s=lambda v:round(v*q,3); sp=lambda n:n if fin else max(6,n//4)
    def j(n,sc,c): J.append(dict(n=n,s=sc,c=c))
    T={'d':('',1.6),'p':('PORTRAIT=1 ',1.25)}
    for t,(por,S) in T.items():
        A=lambda n:f'{por}S={s(S)} SPP={sp(n)} RES=2k '
        for w in('old','white','black,id'): j(f'ex-{t}-{w[:5]}','excel',f'{A(48)}WHAT={w} OUT=../out/ex-{t} python excel.py')
        for w in('one','many','bar'): j(f'ex2-{t}-{w}','excel2',f'{A(48)}PIC={w} OUT=../out/ex2-{t} python excel2.py')
        for w in('old','gone','white','black,id'): j(f'sure-{t}-{w[:5]}','sureline',f'{A(48)}ROT=112 WHAT={w} OUT=../out/sure-{t} python sureline.py')
        j(f'sure-{t}-parts','sureline',f'{por}S={s(S)} SPP=1 RES=2k ROT=112 WHAT=parts OUT=../out/sure-{t} python sureline.py')
        for w in('old','steel','white','black,id'): j(f'kn-{t}-{w[:5]}','sureline2',f'{A(44)}WHAT={w} OUT=../out/kn-{t} python sureline2.py')
        V='FROM=-7.5,-15,1.7 TO=6.5,0,12.5 LENS=26 SH=-.25,0' if t=='d' else 'FROM=-9.5,-20,1.7 TO=3.2,0,15.8 LENS=25 SH=0,.24'
        for w in('white','black'): j(f'hull-{t}-{w}','surepowder',f'{A(56)}TREES= SKYN=kloofendal_misty_morning_puresky ROT=200 {V} WHAT={w} OUT=../out/hull-{t} python surepowder.py')
        for p in('fin','micro'):
            for w in('white','black'): j(f'sp-{t}-{p}-{w}','surepowder2',f'{A(56)}PIC={p} WHAT={w} OUT=../out/sp-{t} python surepowder2.py')
        for w in('old','steel','coat','data'): j(f'mo-{t}-{w}','moray',f'{A(48)}WHAT={w} OUT=../out/mo-{t} python moray.py')
        for w in('white','black'): j(f'sp3-{t}-{w}','surepowder2',f'{A(56)}WHAT={w} OUT=../out/sp3-{t} python surepowder3.py')
        M='CAMV=2.2,17.2,3.5,9.4,20.6,3.5 LENS=25 SH=-.15,0' if t=='d' else 'P0=15.5,14 P1=-46,150 CAMV=2.2,17.2,3.55,9.4,20.6,3.55 LENS=24.5 SH=-.20,0'
        for w in('old','steel','coat'): j(f'mc-{t}-{w}','moray',f'{A(48)}{M} WHAT={w} OUT=../out/mc-{t} python moray.py')
        j(f'gb-{t}-broom','garie2',f'{A(56)}PIC=broom OUT=../out/gb-{t} python garie2.py')
    for t,(por,S) in T.items():      # round two
        A=lambda n,k=1:f'{por}S={s(S*k)} SPP={sp(n)} RES=2k '
        LP='LENS=29.9 SHY=.1294 ' if t=='p' else ''      # the phone needs more wall above the lamp
        for w in('old','white','black,id'): j(f'r2ex-{t}-{w[:5]}','excel3',f'{A(48)}{LP}WHAT={w} OUT=../out/r2ex-{t} python excel3.py')
        for w in('white','black'): j(f'r2ee-{t}-{w}','excel3',f'{A(64)}{LP}EVE=1 WHAT={w} OUT=../out/r2ee-{t} python excel3.py')
        for w in('one','many','bar'): j(f'r2e2-{t}-{w}','excel2',f'{A(48)}{"RES=4k " if w=="bar" else ""}PIC={w} OUT=../out/r2e2-{t} python excel2.py')
        z,bo=(3,'.33333,.33333,.66667,.66667') if t=='d' else (2.4,'.29167,.29167,.70833,.70833')
        for w in('old','white','black'): j(f'r2eh-{t}-{w}','excel2',f'{A(48,z)}HM={w} BORDER={bo} PIC=one OUT=../out/r2eh-{t} python excel2.py')
    j('r2e4','excel4',f'S={s(1.6)} SPP={sp(64)} RES=2k OUT=../out/r2e4 python excel4.py')
    MH='CR=.52 CS=.35 GIOR=2.6 LAMP=10 CEILE=.55 SUND=.86,.34,-.42 SUN=6.2 TREES= SKYN=kloofendal_misty_morning_puresky ROT=200'
    for t,(por,S) in T.items():
        A=lambda n,k=1:f'{por}S={s(S*k)} SPP={sp(n)} RES=2k '
        V='N=5 POLE=-6.2,-5.5,7.2 FROM=-8.5,-17,1.7 TO=6.0,0,13.2 LENS=26 SH=-.25,0' if t=='d' else 'FROM=-9.5,-20,1.7 TO=3.2,0,15.8 LENS=25 SH=0,.24'; te='' if t=='d' else 'TY=.30 LENS=52 '
        for w in('white','black'):
            j(f'r2hu-{t}-{w}','surepowder',f'{A(64)}{MH} {V} WHAT={w} OUT=../out/r2hu-{t} python surepowder.py')
            j(f'r2fi-{t}-{w}','surepowder2',f'{A(56)}PIC=fin WHAT={w} OUT=../out/r2 python surepowder2.py'.replace('r2 py',f'r2fi-{t} py'))
            j(f'r2mi-{t}-{w}','micro2',f'{A(72)}WHAT={w} OUT=../out/r2mi-{t} python micro2.py')
            j(f'r2te-{t}-{w}','surepowder3',f'{A(56)}{te}SUND=.80,-.34,-.34 WIN=16 SUN=4.3 WHAT={w} OUT=../out/r2te-{t} python surepowder3.py')
            j(f'r2ra-{t}-{w}','surepowder4',f'{A(64)}PIC=rail WHAT={w} OUT=../out/r2ra-{t} python surepowder4.py')
        j(f'r2he-{t}','surepowder4',f'{A(72)}PIC=heaps OUT=../out/r2he-{t} python surepowder4.py')
    j('r2ba','surepowder4',f'S={s(1.6)} SPP={sp(80)} RES=2k PIC=baths OUT=../out/r2ba python surepowder4.py && S={s(3.2)} SPP={sp(48)} RES=2k PIC=load OUT=../out/r2ba python surepowder4.py')
    for t,(por,S) in T.items():
        A=lambda n,k=1:f'{por}S={s(S*k)} SPP={sp(n)} RES=2k '
        M='DET=1 CAMV=2.2,17.2,3.5,9.4,20.6,3.5 LENS=25 SH=-.15,0' if t=='d' else 'DET=1 P0=15.5,14 P1=-46,150 CAMV=2.2,17.2,3.55,9.4,20.6,3.55 LENS=24.5 SH=-.20,0'
        for w in('old','steel','coat','data'): j(f'r2mo-{t}-{w}','moray2',f'{A(48)}HEAD=1 WHAT={w} OUT=../out/r2mo-{t} python moray2.py')
        for w in('old','steel','coat'): j(f'r2mc-{t}-{w}','moray2',f'{A(56)}{M} WHAT={w} OUT=../out/r2mc-{t} python moray2.py')
    for t,(por,S) in T.items():
        for w in('dirty','clean'): j(f'r2pl-{t}-{w}','moray3',f'{por}S={s(S)} SPP={sp(56)} RES=2k WHAT={w} OUT=../out/r2pl-{t} python moray3.py')
    for t,(por,S) in T.items():
        A=lambda n,k=1:f'{por}S={s(S*k)} SPP={sp(n)} RES=2k ROT=112 SKYR=8k '
        for w in('old','gone','white','black,id'): j(f'r2su-{t}-{w[:5]}','sureline3',f'{A(56)}WHAT={w} OUT=../out/r2su-{t} python sureline3.py')
        j(f'r2su-{t}-parts','sureline3',f'{por}S={s(S)} SPP=1 RES=2k ROT=112 SKYR=8k WHAT=parts OUT=../out/r2su-{t} python sureline3.py')
    for w in('old','white','black'): j(f'r2sl-{w}','sureline3',f'S={s(1.6)} SPP={sp(64)} RES=2k ROT=112 STEP=.06 LORRY=-4.55,-1.75 WIDE=1.4 BORDER=.185,.088,.812,.704 WHAT=lorry-{w} OUT=../out/r2sl python sureline3.py')
    for b in range(4): j(f'r2ni-{b}','night2',f'BAY={b} S={s(1.6)} SPP={sp(64)} OUT=../out/r2ni python night2.py')
    j('r2ni-front','night2',f'LAYER=front BAY=2 S={s(1.6)} SPP={sp(48)} OUT=../out/r2ni python night2.py')
    for p in(0,1): j(f'r2li-{p}','line2',' && '.join(f'PART={p} STATE={w} S={s(1.4)} SPP={sp(56)} KEY={1100 if w=="old" else 620} OUT=../out/r2li python line2.py' for w in(('old','steel','coat','hot')+(('wrap',) if p==0 else ()))))
    j('r2it','line2',' && '.join(f'ITEM={i} STATE=coat S={s(1.0)} SPP={sp(64)} FILL={24 if i in("dog","beam","wing") else 120} OUT=../out/r2it python line2.py' for i in('unicorn','slide','wing','beam','dog','hook')))
    for t,(por,S) in T.items(): j(f'r2br-{t}','garie3',f'{por}S={s(S)} SPP={sp(56)} RES=2k PIC=broom OUT=../out/r2br-{t} python garie3.py')
    j('r2fit','garie3',f'PIC=fit S={s(1.6)} SPP={sp(56)} RES=2k OUT=../out/r2 python garie3.py')
    for t,(por,S) in T.items():      # round three: only what is new
        for c in('cut','bend','hit','drill','scratch'): j(f'r3tc-{t}-{c}','surepowder3',f'{por}S={s(1.15)} SPP={sp(64)} RES=2k CLOSE={c} CR=.24 TA=-24 WIN=16 SUND=.80,-.34,-.34 SUN=4.3 WHAT=white,black OUT=../out/r3tc-{t}-{c} python surepowder3.py')
    j('r3it','line2',' && '.join(f'ITEM={i} STATE=coat S={s(1.45 if i!="arrow" else 1.0)} SPP={sp(56)} {"KEY=900 EXP=.12 " if i!="aitch" else ""}OUT=../out/r2it python line2.py' for i in('aitch','gee','arrow')))
    for b in range(4): j(f'night-{b}','night',f'BAY={b} S={s(1.6)} SPP={sp(56)} OUT=../out/night python night.py')
    j('night-front','night',f'LAYER=front BAY=2 S={s(1.6)} SPP={sp(48)} OUT=../out/night python night.py')
    for p in(0,1): j(f'line-{p}','line',' && '.join(f'PART={p} STATE={w} S={s(1.4)} SPP={sp(48)} OUT=../out/line python line.py' for w in('old','steel','coat','hot')))
    j('gb-fit','garie2',f'PIC=fit S={s(1.6)} SPP={sp(56)} OUT=../out/gb python garie2.py')
    O=dict(r3=0,r2=0,ex=0,ni=1,li=1,gb=1,su=2,kn=2,hu=3,sp=3,mo=4,mc=4); J.sort(key=lambda q:O[q['n'][:2]])
    if flt: J=[q for q in J if re.search(flt,q['n'])]
    json.dump(J,open(W+'/jobs.json','w'),indent=1); print(len(J),'jobs',' '.join(q['n'] for q in J))
def push(msg): sync(); sh('git','add','-A'); sh('git','commit','-q','--allow-empty','-m','Render UK: '+msg); sh('git','push','-q','-u','origin',B); print('started')
def get(out,rid=None):
    out=os.path.expanduser(out); os.makedirs(out+'/.done',exist_ok=True); got=set(os.listdir(out+'/.done')); t0=time.time()
    def api(p,raw=False):
        for _ in range(4):
            r=subprocess.run(['gh','api',f'{R}/{p}'],capture_output=True)
            if r.returncode==0: return r.stdout if raw else json.loads(r.stdout)
            time.sleep(4)
        raise SystemExit(r.stderr.decode()[:300])
    rid=rid or api(f'actions/runs?branch={B}&per_page=1')['workflow_runs'][0]['id']; tm=lambda v:datetime.fromisoformat(v.replace('Z','+00:00')); print('run',rid)
    while 1:
        run=api(f'actions/runs/{rid}'); J=[]; pg=1
        while 1:
            d=api(f'actions/runs/{rid}/jobs?per_page=100&page={pg}')['jobs']; J+=d; pg+=1
            if len(d)<100: break
        for a in api(f'actions/runs/{rid}/artifacts?per_page=100')['artifacts']:
            if a['name'] in got or a['name'].startswith('assets-'): continue
            zipfile.ZipFile(io.BytesIO(api(f"actions/artifacts/{a['id']}/zip",True))).extractall(out); got.add(a['name']); open(f"{out}/.done/{a['name']}",'w').close(); x=[q for q in J if q['name']==a['name'] and q.get('completed_at')]; print('got',a['name'],a['size_in_bytes']//1024,'KB',f"{(tm(x[0]['completed_at'])-tm(x[0]['started_at'])).seconds} s" if x else '',flush=True)
        c={}
        for q in J: k=q['conclusion'] or q['status']; c[k]=c.get(k,0)+1
        if run['status']=='completed': print('RUN DONE',run['conclusion'],c); [print('FAILED',q['name'],f"gh api {R}/actions/jobs/{q['id']}/logs") for q in J if q['conclusion'] not in('success',None)]; break
        if time.time()-t0>float(os.environ.get('WAIT','540')): print('still going',c); break
        time.sleep(12)
if __name__=='__main__': a=sys.argv[1:]; dict(setup=setup,jobs=jobs,push=push,get=get)[a[0]](*a[1:])
