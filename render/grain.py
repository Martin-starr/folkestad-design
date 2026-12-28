"""Loose sponge grains in the light of the hall, turned a little for each picture, side by side on transparent ground. jet.js throws them past the camera. OUT=x/bits python grain.py (needs foam.npz)"""
import sys,os,time,math; E=os.environ.get; sys.argv=[sys.argv[0]]
import numpy as np
from hall import *
PX=int(E('PX','176')); N=int(E('N','8')); SPP=int(E('SPP','64')); out=E('OUT','out/bits')
o=build(PX,PX,SPP,False); sc=bpy.context.scene; sc.render.film_transparent=True; [setattr(q,'visible_camera',False) for q in bpy.data.objects if q.type in('MESH','CURVE')]
z=np.load('foam.npz'); V=z['v'].astype(np.float64); F=z['f']; V=V-(V.max(0)+V.min(0))/2; V=V/np.abs(V).max()
me=bpy.data.meshes.new('foam'); me.from_pydata(V.tolist(),[],F.tolist()); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); g=bpy.data.objects.new('foam',me); bpy.context.collection.objects.link(g)
m=Mat('grain'); a=m.noise(3.2,4,.6); b=m.noise(26,4,.7); c=m.ramp(m.math('ADD',m.math('MULTIPLY',a,.6),m.math('MULTIPLY',b,.4)),[(.34,srgb('#cdbb8e')),(.52,srgb('#eadfbd')),(.70,srgb('#f8f1dc'))]); s=m.ramp(m.noise(11,2,.4),[(.665,(0,0,0)),(.69,(1,1,1))]); m.set(Base_Color=m.mix(s,c,srgb('#6d2c1c')),Roughness=.66,Subsurface_Weight=.35,Subsurface_Scale=.08); m.bump(b,.25,.006); me.materials.append(m.m)
c0=sc.camera; P=Vector((.9,-7.2,1.75)); g.location=P; d=(P-c0.location).normalized(); g.scale=(.16,)*3; c=camera(tuple(P-d*3.0),tuple(P),290,None); c.data.sensor_width=36; ims=[]
import random; r=random.Random(5); t=time.time(); os.makedirs(os.path.dirname(out) or '.',exist_ok=True)
for i in range(N): g.rotation_euler=(r.uniform(0,6.28),r.uniform(0,6.28),r.uniform(0,6.28)); render(f'/tmp/bit{i}.png'); ims.append(f'/tmp/bit{i}.png')
from PIL import Image
S=Image.new('RGBA',(PX*N,PX),(0,0,0,0)); [S.paste(Image.open(f).convert('RGBA'),(i*PX,0)) for i,f in enumerate(ims)]; S.save(out+'.png'); print('bits seconds',round(time.time()-t),S.size,flush=True)
