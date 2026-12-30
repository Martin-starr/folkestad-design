"""What the five UK scenes share: scanned models from Poly Haven (CC0), a real sky, honest colour (scene light in, any RAL out), masks and a camera that keeps walls upright."""
import os,sys,json,math,random,time,urllib.request
E=os.environ.get
from studio import *
import photo
from photo import Scan, MATS
from objects import join,tube,refresh
LOG=set()
def used():
    f=E("USED")
    if f: json.dump(sorted(LOG),open(f,"w"))
import atexit; atexit.register(used)
UA={'User-Agent':'site-studio/1.0'}
def get(u,t=600):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t) as r: return r.read()
        except Exception as e:
            if k==3: raise
            time.sleep(3+4*k)
def model(n,res='2k'):
    """A scanned model into $MATS/m_name_res/. Returns the .blend."""
    LOG.add(("model",n,res)); d=f'{MATS}/m_{n}_{res}'; f=f'{d}/{n}.blend'
    if os.path.exists(d+'/.ok'): return f
    j=json.loads(get(f'https://api.polyhaven.com/files/{n}'))['blend']; r=res if res in j else sorted(j)[-1]; b=j[r]['blend']; os.makedirs(d,exist_ok=True); open(f,'wb').write(get(b['url']))
    for p,v in b.get('include',{}).items(): q=f'{d}/{p}'; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(get(v['url']))
    open(d+'/.ok','w').close(); return f
def tex(n,res='2k'):
    """A scanned surface into $MATS/ph_name or ph_name_4k."""
    res=E('TRES') or res; LOG.add(('tex',n,res)); d=f'{MATS}/ph_{n}' if res=='2k' else f'{MATS}/ph_{n}_{res}'
    if os.path.isdir(d) and os.path.exists(d+'/.ok'): return os.path.basename(d)
    j=json.loads(get(f'https://api.polyhaven.com/files/{n}')); os.makedirs(d,exist_ok=True)
    for a,b in(('Diffuse','Color'),('Rough','Roughness'),('Displacement','Displacement'),('nor_gl','NormalGL')):
        f=j.get(a,{}).get(res,{}).get('jpg')
        if f: open(f'{d}/{n}_{b}.jpg','wb').write(get(f['url']))
    open(d+'/.ok','w').close(); return os.path.basename(d)
def sky(n,res='4k'):
    LOG.add(('sky',n,res)); f=f'{MATS}/{n}_{res}.hdr'
    if not os.path.exists(f): os.makedirs(MATS,exist_ok=True); j=json.loads(get(f'https://api.polyhaven.com/files/{n}'))['hdri']; b=get(j[res]['hdr']['url']); open(f+'.part','wb').write(b); os.replace(f+'.part',f)
    return f
def names(n,res='1k'):
    with D.libraries.load(model(n,res)) as (a,b): return list(a.objects)
def bring(n,res='2k',only=None,skip=None):
    """Append a scanned model. Returns its mesh objects, linked to the scene, at the place the author gave them."""
    with D.libraries.load(model(n,res)) as (a,b): b.objects=[o for o in a.objects if (not only or any(q in o for q in only)) and not(skip and any(q in o for q in skip))]
    out=[]
    for o in b.objects:
        if o is None: continue
        bpy.context.collection.objects.link(o)
        if o.type=='MESH': out.append(o)
    refresh(); return out
def group(objs,loc=(0,0,0),rot=0,scale=1.0,name='g'):
    e=D.objects.new(name,None); bpy.context.collection.objects.link(e)
    for o in objs:
        if o.parent is None or o.parent not in objs: M=o.matrix_world.copy(); o.parent=e; o.matrix_parent_inverse=Matrix(); o.matrix_world=M
    refresh(); e.location=loc; e.rotation_euler=(0,0,math.radians(rot)); e.scale=(scale,)*3; refresh(); return e
def bounds(objs):
    refresh(); P=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]; return Vector((min(p.x for p in P),min(p.y for p in P),min(p.z for p in P))),Vector((max(p.x for p in P),max(p.y for p in P),max(p.z for p in P)))
_h=photo.hdri
def _hd(name,strength=.8,rot=0.0,res='2k'): sky(name,res); return _h(name,strength,rot,res)
photo.hdri=_hd

if __name__=='__main__' and len(sys.argv)>2 and sys.argv[1]=='fetch':      # python ukit.py fetch assets.json scene
    from concurrent.futures import ThreadPoolExecutor
    L=json.load(open(sys.argv[2]))[sys.argv[3]]; F=dict(model=model,tex=tex,sky=sky)
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda q:(F[q[0]](q[1],q[2]),print(*q,flush=True)),L))
