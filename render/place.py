"""Any object in a real place, with scanned metal and daylight: stair beam gate wheel chair tank bollard fan column bridge.
   OBJ=stair SET=yard COAT=#b3231b OUT=/tmp/x python place.py          one picture with old, steel and paint on the same object
   WHAT=old,clean,coat,data                                              the four layers air.js needs (data: distance in red, position in green, mask in blue)
   PORTRAIT=1 for the phone. S=.3 SPP=14 for a test (ten seconds), S=.62 SPP=40 for a full-screen picture (two minutes), S=.92 for one the camera moves into (ten)."""
import sys,os,time,math; E=os.environ.get; sys.argv=[sys.argv[0]]
import hall
from hall import *
from objects3 import *
V=lambda k,d:[float(x) for x in E(k,d).split(',')]
# object: maker, turn, height above floor, axis the work travels along, where blast and paint stand, camera from, camera to, lens (wide), same for phone, scan scale
O=dict(
 stair=(lambda:make_stair(),-18,0,(0,0,1),(2.5,1.15),(-3.9,-9.6,1.55),(-1.75,0,2.55),40,(.3,-10.4,1.5),(.35,0,2.2),40,.55),
 beam=(lambda:make_beam(),-38,1.30,(1,0,0),(.55,-1.15),(-3.4,-10.2,1.6),(-1.15,0,1.95),36,(1.2,-11.2,1.6),(.35,0,1.55),36,.5),
 gate=(lambda:make_gate(),-24,.02,(0,0,1),(1.32,.62),(-2.5,-7.4,1.35),(-1.25,0,1.55),38,(.5,-8.4,1.3),(.15,0,1.0),40,.8),
 wheel=(lambda:make_wheel(),0,1.0,(0,0,1),(.42,-.34),(3.2,-5.6,1.15),(.95,0,1.45),46,(3.4,-6.4,1.15),(.05,0,1.1),44,.7),
 chair=(lambda:make_chair(),-32,0,(0,0,1),(.60,.30),(-.85,-3.2,.80),(-.55,0,.72),46,(.35,-3.7,.8),(0,0,.5),46,1.6),
 tank=(lambda:make_tank(),-26,1.46,(1,0,0),(.35,-99),(-3.7,-9.6,1.5),(-1.35,0,1.85),36,(.9,-11.4,1.5),(.25,0,1.75),36,.42),
 bollard=(lambda:make_bollard(),12,0,(0,0,-1),(-.52,-99),(-1.35,-4.3,.95),(-.62,0,.78),40,(.12,-4.6,.95),(.02,0,.86),40,.9),
 fan=(lambda:make_fan(),62,1.29,(0,1,0),(.05,-99),(-2.6,-6.4,1.45),(-1.15,0,1.45),40,(.25,-7.4,1.4),(.05,0,1.45),40,.9),
 column=(lambda:make_column(),16,0,(0,0,-1),(-2.05,-99),(-2.3,-6.9,1.35),(-1.15,0,1.95),36,(.25,-8.0,1.35),(.05,0,2.0),36,.35),
 bridge=(lambda:make_bridge(),-34,.78,(1,0,0),(.6,-99),(-4.6,-15.6,1.7),(-2.55,0,2.55),34,(.6,-23,1.7),(.25,0,2.9),36,.5))
OLD=dict(tank='PaintedMetal010',bollard='PaintedMetal009',fan='Metal038',bridge='Metal022')
TINT=dict(bollard=(.46,1.05,1.0))
def yard():
    """A wet yard on a misty morning: ground that mirrors the sky, low land in the distance, a fence that gives the scale. The object owns the picture."""
    fl=scanned('ground','ph_concrete_floor_worn_001',.23,.36,-.03,.95,.30,.008,tint=('#9fa9a6',.30)); box(-60,-60,-.2,120,106,.2,fl,0,'floor'); outside(30)
    pt=plain('post','#5b6765',.6,.3)
    for k in range(-9,12): cyl((k*2.5,19,.62),.028,1.24,pt,(0,0,0),10,0)
    for z in(.22,.72,1.20): box(-24,18.985,z,52,.03,.018,pt,0)
    photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','1.15')),float(E('ROT','200'))); light((7,5,6),(0,0,1),4.5,float(E('KEY','900')),(1,.93,.84)); light((-7,-3,5),(0,0,1),4,float(E('FILL','240')),(.86,.93,1))
    for l in [x for x in bpy.data.objects if x.type=='LIGHT']: l.visible_camera=False
if __name__=='__main__':
    n=E('OBJ','stair'); mk,turn,z,axis,fr,c0,t0,ln,c1,t1,ln1,sc=O[n]; S=float(E('S','.33')); SPP=int(E('SPP','40')); por=bool(E('PORTRAIT')); W,H=((1240,2100) if por else (2400,1500)); out=E('OUT','out/place')
    if E('SET','hall')=='yard': base(int(W*S),int(H*S),SPP,0); s=bpy.context.scene; s.render.film_transparent=False; yard(); photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','.2')))
    else:
        os.environ['TUNNEL']=''; o0=build(int(W*S),int(H*S),SPP,por)
        for ob in list(bpy.data.objects):
            if ob is o0 or ob.name.startswith(('timber','wedge')): bpy.data.objects.remove(ob,do_unlink=True)
        photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','.42')))
    o=mk(); o,rest=(o[0],list(o[1:])) if isinstance(o,(tuple,list)) else (o,[]); o.location=(0,0,z); o.rotation_euler=(0,0,math.radians(float(E('TURN',turn))))
    m,f,pos=photo.washed(axis=axis) if n=='column' else photo.blasted(E('OLD',OLD.get(n,'Rust007')),axis=axis,scale=sc,tint=TINT.get(n),depth=.006,wob=float(E('WOB','.05')),new=E('COAT','#b3231b') if n not in OLD else None,new_rough=.26,steel=('#b4b8b9','#d6d9d9') if n=='fan' else ('#9a9e9f','#bcc0c0'),want_pos=True); paint_all([o],m); refresh()
    for q in rest: q.location=(0,0,z); q.rotation_euler=o.rotation_euler      # what it stands on
    if rest: paint_all(rest,scanned('stand','ph_concrete_slab_wall',.3,.9,.05,1.0,.3,.01))
    if z>.5 and n=='beam':
        wd=scanned('wood','ph_rough_wood',.55,.8,.15,1.1,.7,.006)
        for x in(-1.7,1.7):
            for k in range(3): b=box(-.75,-.11,0,1.5,.22,.21,wd,.012,'block'); a=math.radians(turn); b.rotation_euler=(0,0,a+math.pi/2*(k%2==0)); b.location=(math.cos(a)*x,math.sin(a)*x,.215*k)
    a,b,l=(c1,t1,ln1) if por else (c0,t0,ln); a=V('FROM',','.join(map(str,a))); b=V('TO',','.join(map(str,b))); c=camera(tuple(a),tuple(b),float(E('LENS',l)),None); c.data.sensor_width=36; tile()
    for k in E('WHAT','mix').split(','):
        t=time.time()
        if k=='data':
            s=bpy.context.scene; s.cycles.use_denoising=False; s.cycles.samples=24; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; g=data_material('all')
            for ob in [x for x in bpy.data.objects if x.type=='MESH' and x is not o]: ob.data.materials.clear(); ob.data.materials.append(g)
            data_material('obj',pos,m); w=s.world.node_tree; bg=[q for q in w.nodes if q.type=='BACKGROUND'][0]
            for q in list(bg.inputs[0].links): w.links.remove(q)
            bg.inputs[0].default_value=(1,0,0,1); bg.inputs[1].default_value=1
            for q in [x for x in bpy.data.objects if x.type=='LIGHT']: q.hide_render=True
        else:
            v=dict(old=(-99,-99),clean=(99,-99),coat=(99,99),mix=fr)[k]; f[0].default_value=v[0]; [setattr(q,'default_value',v[1]) for q in f[1:]]
        render(f'{out}-{k}.png'); print(n,E('SET','hall'),k,'seconds',round(time.time()-t),flush=True)
