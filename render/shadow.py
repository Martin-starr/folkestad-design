"""The staircase's shadow on the wall as if the wall went on below the ground. One picture serves every height it is lifted to, and the slate as well."""
from ukit import *
from objects import make_stair
from mathutils.bvhtree import BVHTree
import numpy as np
reset(100,100,1,'AgX'); D2=(.26,1.16,3.56,5.52); SX,SY=.71,-1.62; o=make_stair(H=3.5,n=15,turn=1.12,R=1.12); o.location=(SX,SY,0); st=[o]; st.append(box(D2[0]-.02,SY,3.50,.94,1.50,.05,None,.006,'land'))
for x in(D2[0]-.02,D2[1]):
    for y in(SY+.02,SY+.48,SY+.94,-.14): st.append(cyl((x+.01,y,3.98),.014,.92,None,(0,0,0),14,0))
    st.append(cyl((x+.01,(SY-.14)/2,4.45),.021,1.52,None,(math.pi/2,0,0),16,0))
refresh(); V=[];F=[]
for q in st:
    dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(q.evaluated_get(dg)); M=np.array(q.matrix_world); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; b=len(V); V+=[tuple(c) for c in co]; F+=[tuple(b+i for i in p.vertices) for p in me.polygons]
t=BVHTree.FromPolygons(V,F); L=-Vector((-.56,.62,-.62)).normalized(); X0,X1,Z0,Z1=-3.3,2.1,-2.95,4.7; pm=400; w,h=round((X1-X0)*pm),round((Z1-Z0)*pm); im=np.zeros((h,w),'u1'); t0=time.time(); rc=t.ray_cast
for j in range(h):
    z=Z1-(j+.5)/pm; row=im[j]
    for i in range(w):
        if rc(Vector((X0+(i+.5)/pm,0,z)),L)[0] is not None: row[i]=255
np.save('out/shadow.npy',im); print(w,h,'seconds',round(time.time()-t0),(im>0).mean())
