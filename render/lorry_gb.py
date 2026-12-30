"""The lorry outside the works in Glossop: another firm, another livery, curtains shut. Alone, on nothing.   LIGHT=dusk|dawn S=.5 SPP=32 OUT=out/gb"""
import os; os.environ.setdefault('CLOSED','1')
from ukit import *
import lorry
from lorry import matt
S=float(E('S','.5')); s=reset(int(2400*S),int(1080*S),int(E('SPP','32')),'AgX'); s.render.film_transparent=True; s.cycles.max_bounces=6; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','0')))
V,L=lorry.build(E('BODY','#e9e3d6'),E('CURT','#d9601f')); [D.objects.remove(o,do_unlink=True) for o in L]; [setattr(o,'hide_render',True) for o in V if o.name.split('.')[0] in('strap','ratchet','timber')]
f=box(-20,-20,-.02,60,60,.02,matt('yard','#6b675f',.8),0,'yard'); f.visible_camera=False
if E('LIGHT','dawn')=='dawn': photo.hdri('kloofendal_misty_morning_puresky',.95,float(E('ROT','60'))); q=light((-6,-14,7),(4,0,1.5),6,900,(1,.92,.80))
else: photo.hdri('kloofendal_misty_morning_puresky',.16,float(E('ROT','60'))); q=light((18,-6,5),(4,0,1.5),9,700,(1,.62,.50))
cam=camera((4.0+float(E('CX','-2.6')),-26,1.75),(4.0,0,1.72),float(E('LENS','102'))); cam.data.sensor_width=36
os.makedirs(os.path.dirname(E('OUT','out/gb')) or '.',exist_ok=True); refresh(); render(E('OUT','out/gb')+'-'+E('LIGHT','dawn')+'.png')
