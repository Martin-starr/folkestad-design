import sys; sys.argv=[sys.argv[0]]
import hall; from hall import *
from bpy_extras.object_utils import world_to_camera_view as w2c
por=bool(E('PORTRAIT')); W,H=((1240,2100) if por else (2400,1500)); o=build(int(W*.1),int(H*.1),1,por); bpy.context.view_layer.update(); c=bpy.context.scene.camera
if E('TUNNEL'):
    for lx,r in((-3,.53),(-3,0)):
        for a in((0,1.5708,3.1416,4.7124) if r else (0,)): p=w2c(bpy.context.scene,c,o.matrix_world@Vector((lx,r*math.cos(a),r*math.sin(a)))); print('END',lx,r,round(p.x,4),round(1-p.y,4))
else:
    for lx,r in((8.03,.53),(8.03,0),(7.0,0)):
        for a in((0,1.5708,3.1416,4.7124) if r else (0,)): p=w2c(bpy.context.scene,c,o.matrix_world@Vector((lx,r*math.cos(a),r*math.sin(a)))); print('HOLE',lx,r,round(p.x,4),round(1-p.y,4))
