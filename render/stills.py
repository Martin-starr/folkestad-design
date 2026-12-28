"""Every hero picture, or only the objects named: python stills.py [beam stair pipe]
   LIGHT=1 python stills.py stair      the same pictures in the light of relight.py, into stills-g/. The first ones are never touched.
   BIG=2 SPP=48 LIGHT=1 python stills.py stair      twice the size, for large sharp screens. assets.py then makes three widths of each."""
import sys
from films import *
W=[a for a in sys.argv[1:] if a[0]!='-']; G=os.environ.get('LIGHT'); OUT='stills-g' if G else 'stills'
if G: from relight import lamps
def save(p):
    p=p.replace('stills/',OUT+'/')
    open(p.rsplit('-',1)[0]+'.x','w').write(str(BIG))      # how many times its usual size this object's pictures are: assets.py reads it
    if not os.path.exists(p): render(p+'.part.png'); os.rename(p+'.part.png',p); print(p,flush=True)
os.makedirs(OUT,exist_ok=True)
COL=dict(blue='#1f64a8',red='#c1121c',green='#2f8351',grey='#383e42',yellow='#e9a00b',orange='#e0561a')
BIG=float(os.environ.get('BIG',1))
def size(w,h,spp): s=bpy.context.scene; s.render.resolution_x=round(w*BIG); s.render.resolution_y=round(h*BIG); s.cycles.samples=int(os.environ.get('SPP',spp))
if not W or 'beam' in W:      # beam: same camera, every layer
    at,f,n=f_beam(); size(1500,1200,26); frame('beam'); at(.62); G and lamps()
    o=[x for x in D.objects if x.name.startswith('beam')][0]; P=o.data.materials[0]
    bpy.context.scene.camera.data.lens*=1.06
    for k,v in dict(rust=(-9,-9,-9),steel=(9,-9,-9),primer=(9,9,-9)).items():
        for i in range(3): f[i].default_value=v[i]
        save(f'stills/beam-{k}.png')
    for c in('blue','red','green','grey','yellow'):
        at2=process(COL[c],wob=.15)
        for i in range(3): at2[1][i].default_value=9
        paint_all([o],at2[0]); save(f'stills/beam-{c}.png')
if not W or 'stair' in W:
    at,f,n=f_stair(); size(1080,1431,26); frame('stair'); at(.36); G and lamps(); o=[x for x in D.objects if x.name.startswith('stair')][0]
    for k,v in dict(rust=(-9,-9),steel=(9,-9)).items(): f[0].default_value,f[1].default_value,f[2].default_value=v[0],v[1],v[1]; save(f'stills/stair-{k}.png')
    for c in('red','blue','orange','yellow','grey','green'):
        m,g=process(COL[c],axis=(0,0,1),wob=.10)
        for i in range(3): g[i].default_value=9
        paint_all([o],m); save(f'stills/stair-{c}.png')
if not W or 'pipe' in W:
    at,f,n=f_pipe(28); frame('pipe'); at(0); G and lamps(); save('stills/pipe-old.png'); at(1); save('stills/pipe-clean.png')
    from bpy_extras.object_utils import world_to_camera_view as w2c
    o=[x for x in D.objects if x.name.startswith('pipe')][0]; refresh(); c=bpy.context.scene.camera; pts=[]
    for i in range(91):
        x=-2.9+10.9*i/90; r=.62 if (x<4.5 or 4.9<x<7.8) else 1.0; a=math.radians(62); b=w2c(bpy.context.scene,c,o.matrix_world@Vector((x,r*math.cos(-a),r*math.sin(a)))); pts.append((round(b.x,4),round(1-b.y,4)))
    json.dump(pts,open(OUT+'/pipe_ridge.json','w'))
