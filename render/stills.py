import sys; sys.argv=[sys.argv[0]]+[a for a in sys.argv[1:]]
from films import *
def save(p):
    if not os.path.exists(p): render(p+'.part.png'); os.rename(p+'.part.png',p); print(p,flush=True)
os.makedirs('stills',exist_ok=True)
COL=dict(blue='#1f64a8',red='#c1121c',green='#2f8351',grey='#383e42',yellow='#e9a00b',orange='#e0561a')
def size(w,h,spp): s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=spp
# beam: same camera, every layer
at,f,n=f_beam(); size(1500,1200,26); frame('beam'); at(.62)
o=[x for x in D.objects if x.name.startswith('beam')][0]; P=o.data.materials[0]
bpy.context.scene.camera.data.lens*=1.06
for k,v in dict(rust=(-9,-9,-9),steel=(9,-9,-9),primer=(9,9,-9)).items():
    for i in range(3): f[i].default_value=v[i]
    save(f'stills/beam-{k}.png')
for c in('blue','red','green','grey','yellow'):
    at2=process(COL[c],wob=.15); 
    for i in range(3): at2[1][i].default_value=9
    paint_all([o],at2[0]); save(f'stills/beam-{c}.png')
at,f,n=f_stair(); size(1080,1431,26); frame('stair'); at(.36); o=[x for x in D.objects if x.name.startswith('stair')][0]
for k,v in dict(rust=(-9,-9),steel=(9,-9)).items(): f[0].default_value,f[1].default_value,f[2].default_value=v[0],v[1],v[1]; save(f'stills/stair-{k}.png')
for c in('red','blue','orange','yellow','grey','green'):
    m,g=process(COL[c],axis=(0,0,1),wob=.10); 
    for i in range(3): g[i].default_value=9
    paint_all([o],m); save(f'stills/stair-{c}.png')
at,f,n=f_pipe(28); frame('pipe'); at(0); save('stills/pipe-old.png'); at(1); save('stills/pipe-clean.png')
from bpy_extras.object_utils import world_to_camera_view as w2c
o=[x for x in D.objects if x.name.startswith('pipe')][0]; refresh(); c=bpy.context.scene.camera; pts=[]
for i in range(91):
    x=-2.9+10.9*i/90; r=.62 if (x<4.5 or 4.9<x<7.8) else 1.0; a=math.radians(62); b=w2c(bpy.context.scene,c,o.matrix_world@Vector((x,r*math.cos(-a),r*math.sin(a)))); pts.append((round(b.x,4),round(1-b.y,4)))
json.dump(pts,open('stills/pipe_ridge.json','w'))
