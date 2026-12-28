"""fetch.py [acg:Name | ph:name | hdri:name | model:name ...]   Scanned surfaces and measured skies into $MATS (default ~/mats). All CC0.
   No names: the set that hall.py, place.py and macro.py use, about 180 MB. Names: ambientcg.com (acg), polyhaven.com (ph textures, hdri skies). What is already there is skipped."""
import os,sys,io,json,zipfile,urllib.request
M=os.environ.get('MATS',os.path.expanduser('~/mats')); RES=os.environ.get('RES','2k')
SET='acg:PaintedMetal006 acg:PaintedMetal009 acg:Rust007 ph:hangar_concrete_floor ph:concrete_slab_wall ph:rough_wood ph:concrete_floor_worn_001 hdri:kloofendal_misty_morning_puresky hdri:monochrome_studio_02'.split()
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'site-studio/1.0'}),timeout=180) as r: return r.read()
def acg(n):
    d=f'{M}/{n}'
    if os.path.isdir(d) and any('_Color' in f for f in os.listdir(d)): return 'there'
    z=zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={n}_{RES.upper()}-JPG.zip'))); os.makedirs(d,exist_ok=True); k=0
    for i in z.infolist():
        b=os.path.basename(i.filename)
        if b.endswith('.jpg') and '_NormalDX' not in b: open(f'{d}/{b}','wb').write(z.read(i)); k+=1
    return f'{k} maps'
def ph(n):
    d=f'{M}/ph_{n}'
    if os.path.isdir(d) and os.listdir(d): return 'there'
    j=json.loads(get(f'https://api.polyhaven.com/files/{n}')); os.makedirs(d,exist_ok=True); k=0
    for a,b in(('Diffuse','Color'),('Rough','Roughness'),('Displacement','Displacement'),('nor_gl','NormalGL')):
        f=j.get(a,{}).get(RES,{}).get('jpg')
        if f: open(f'{d}/{n}_{b}.jpg','wb').write(get(f['url'])); k+=1
    return f'{k} maps'
def hdri(n):
    f=f'{M}/{n}_{RES}.hdr'
    if os.path.exists(f): return 'there'
    os.makedirs(M,exist_ok=True); j=json.loads(get(f'https://api.polyhaven.com/files/{n}')); open(f,'wb').write(get(j['hdri'][RES]['hdr']['url'])); return 'sky'
def model(n):
    """a scanned prop as glTF (CC0) into $MATS/m_<name>/"""
    d=f'{M}/m_{n}'
    if os.path.isdir(d) and os.listdir(d): return 'there'
    j=json.loads(get(f'https://api.polyhaven.com/files/{n}'))['gltf']; g=(j.get(RES) or j[max(j,key=lambda k:int(k[:-1]))])['gltf']; os.makedirs(d+'/textures',exist_ok=True); open(f'{d}/{n}.gltf','wb').write(get(g['url']))
    for p,f in g['include'].items(): q=os.path.normpath(os.path.join(d,p)); assert q.startswith(d); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(get(f['url']))
    return f"{len(g['include'])} files"
if __name__=='__main__':
    if {'-h','--help'}&set(sys.argv): sys.exit(__doc__)
    for a in sys.argv[1:] or SET:
        k,n=a.split(':',1); print(a,dict(acg=acg,ph=ph,hdri=hdri,model=model)[k](n),flush=True)
