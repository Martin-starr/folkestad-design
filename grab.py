"""Fetches one scene's free assets (Poly Haven, CC0) into ./mats.   python3 grab.py assets.json excel"""
import sys,os,json,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
M='mats'; UA={'User-Agent':'site-studio/1.0'}
def get(u):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300) as r: return r.read()
        except Exception as e:
            if k==4: raise
            time.sleep(3+5*k)
files=lambda n:json.loads(get(f'https://api.polyhaven.com/files/{n}'))
def one(a):
    k,n,res=a
    if k=='model':
        d=f'{M}/m_{n}_{res}'; j=files(n)['blend']; r=res if res in j else sorted(j)[-1]; b=j[r]['blend']; os.makedirs(d,exist_ok=True); open(f'{d}/{n}.blend','wb').write(get(b['url']))
        for p,v in b.get('include',{}).items(): q=f'{d}/{p}'; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(get(v['url']))
        open(d+'/.ok','w').close()
    elif k=='tex':
        d=f'{M}/ph_{n}' if res=='2k' else f'{M}/ph_{n}_{res}'; j=files(n); os.makedirs(d,exist_ok=True)
        for x,y in(('Diffuse','Color'),('Rough','Roughness'),('Displacement','Displacement'),('nor_gl','NormalGL')):
            f=j.get(x,{}).get(res,{}).get('jpg')
            if f: open(f'{d}/{n}_{y}.jpg','wb').write(get(f['url']))
        open(d+'/.ok','w').close()
    else: j=files(n)['hdri']; os.makedirs(M,exist_ok=True); open(f'{M}/{n}_{res}.hdr','wb').write(get(j[res]['hdr']['url']))
    print(*a,flush=True)
os.makedirs(M,exist_ok=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(one,json.load(open(sys.argv[1]))[sys.argv[2]]))
