"""Garie Bevan, two quiet pictures. PIC=broom   the tool of the one who only cleans.   PIC=fit   the open end of the largest line, 3.0 x 2.2 m, 7.5 m deep; the page draws the visitor's own piece into it."""
from ukit import *
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); PIC=E('PIC','broom'); out=E('OUT','out/gb'); RES=E('RES','2k'); W,H=((1240,2100) if por else (2400,1500))
if PIC=='fit': W,H=2400,1650
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=5; s.cycles.sample_clamp_indirect=4; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','.1')))
def P(name,c,rough=.6,metal=0,emit=0,bump=0,scale=60):
    m=Mat(name); m.set(Base_Color=srgb(c),Roughness=rough,Metallic=metal)
    if bump: m.bump(m.noise(scale,5,.7),bump,.01)
    if emit: m.b.inputs['Emission Color'].default_value=(*srgb(c),1); m.b.inputs['Emission Strength'].default_value=emit
    return m.m
def scan(name,ident,scale,val=1.0,sat=1.0,rot=(0,0,0),rough=(1,0),depth=.01,bump=.6):
    m=Mat(name); q=Scan(m,tex(ident,RES),scale,rot); h=m.t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; m.t.links.new(q.map('Color',True),h.inputs['Color']); m.set(Base_Color=h.outputs[0],Roughness=m.math('ADD',m.math('MULTIPLY',q.map('Roughness'),rough[0]),rough[1])); m.bump(q.map('Displacement'),bump,depth); return m
def works(edge=1.5):      # green to the shoulder, cream above, painted over brick
    m=Mat('brick'); q=Scan(m,tex('brick_wall_006',RES),.80); hh=q.map('Displacement'); fine=m.noise(38,5,.7); wide=m.noise(1.1,4,.6); sp=m.t.nodes.new('ShaderNodeSeparateXYZ'); m.t.links.new(m.c.outputs['Object'],sp.inputs[0])
    def tn(c,k): v=m.t.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=srgb(c); m.t.links.new(m.math('ADD',.60,m.math('ADD',m.math('MULTIPLY',m.ramp(hh,[(.12,(0,0,0)),(.42,(1,1,1))]),.30),m.math('ADD',m.math('MULTIPLY',wide,.12),m.math('MULTIPLY',fine,.06)))),v.inputs['Scale']); return v.outputs[0]
    a=tn('#efe8d6',.42); b=tn('#1f4f3d',.42); cut_=m.math('LESS_THAN',sp.outputs[2],edge); li=m.math('MULTIPLY',m.math('GREATER_THAN',sp.outputs[2],edge),m.math('LESS_THAN',sp.outputs[2],edge+.05)); c=m.mix(cut_,a,b); c=m.mix(li,c,srgb('#17211c')); m.set(Base_Color=c,Roughness=m.math('SUBTRACT',.62,m.math('MULTIPLY',cut_,.26))); m.bump(m.math('ADD',hh,m.math('MULTIPLY',fine,.05)),1.0,.016); return m.m
def sun(d,energy,col,soft): l=D.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=D.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
def prop(n,loc,rot=0,scale=1.0,tilt=(0,0)):
    o=bring(n,RES); a,b=bounds(o); c=(a+b)/2; e=D.objects.new(n,None); bpy.context.collection.objects.link(e); e.location=(c.x,c.y,a.z); refresh()
    for q in o:
        if q.parent is None or q.parent not in o: M=q.matrix_world.copy(); q.parent=e; q.matrix_parent_inverse=e.matrix_world.inverted(); q.matrix_world=M
    e.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),math.radians(rot)); e.scale=(scale,)*3; e.location=loc; refresh(); return o
fl=scan('floor','concrete_floor_worn_001',.30,val=1.35,sat=.35,rough=(.5,.05),depth=.004,bump=.35); box(-14,-14,-.2,28,14.4 if PIC=='broom' else 40,.2,fl.m,0,'floor')
if PIC=='broom':
    box(-14,0,0,28,.3,8,works(1.42),0,'wall'); box(-14,-.02,0,28,.03,.12,P('skirt','#17211c',.4),.004,'skirt')
    x=.98 if not por else .16; prop('plastic_broom',(x,-.36,.0),float(E('BR','200')),1.12,(float(E('BT','14')),0))
    photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','.55')),120)
    # early sun through a barred window that we never see
    gb=P('bar','#111111',1)
    for k in range(7): box(-9.0+k*.62,-7.6,2.0,.05,.05,6,gb,0,'bar')
    for k in range(8): box(-9.0,-7.6,2.0+k*.72,3.8,.05,.05,gb,0,'bar')
    for q in((-30,-7.6,0,21.0,.05,12),(-5.28,-7.6,0,30,.05,12),(-9.0,-7.6,-1,3.9,.05,3.0),(-9.0,-7.6,7.05,3.9,.05,6)): box(*q,gb,0,'mask')
    for o in D.objects:
        if o.name.startswith(('bar','mask')): o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False
    sun([float(v) for v in E('SUND','.66,.62,-.40').split(',')],float(E('SUN','7')),(1,.82,.60),.5)
    cam=camera((0,-6.6,1.28),(0,0,1.28),float(E('LENS','45' if not por else '40'))); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL' if not por else 'HORIZONTAL'; cam.data.shift_y=float(E('SHY','-.012' if not por else '.26')); cam.data.shift_x=0
    if por: cam.data.lens=float(E('LENS','88'))
else:
    w,h,L=3.0,2.2,7.5; pa=P('panel','#aeb6b4',.38,.7); el=P('el','#ff6a1f',.5,0,float(E('GLOW','3.2'))); dk=P('dk','#20282a',.5,.3)
    WL=works(1.42); box(-14,0,0,14-w/2-.34,.3,8,WL,0,'wl'); box(w/2+.34,0,0,14,.3,8,WL,0,'wr'); box(-w/2-.34,0,h+.62,w+.68,.3,6,WL,0,'wt')
    for x0 in(-w/2-.34,w/2+.02): box(x0,-.10,0,.32,.5,h+.62,P('col','#1f6b4c',.4),.02,'col')
    box(-w/2-.34,-.106,h+.02,w+.68,.512,.60,P('head','#1f6b4c',.4),.02,'head'); box(-w/2,.1,-.004,w,L,.012,P('gr','#7d8584',.55,.5),0,'plate')
    box(-w/2-.06,.1,0,.06,L,h,pa,0,'sl'); box(w/2,.1,0,.06,L,h,pa,0,'sr'); box(-w/2,.1,h,w,L,.06,pa,0,'st'); box(-w/2,L+.1,0,w,.06,h,pa,0,'sb')
    for k in range(1,8): 
        y=.1+k*L/8
        for x0 in(-w/2,w/2-.018): box(x0,y-.02,0,.018,.04,h,dk,0,'rib')
        box(-w/2,y-.02,h-.02,w,.04,.018,dk,0,'rib')
    for k in range(12):
        y=.45+k*.6
        for x0 in(-w/2+.03,w/2-.06): box(x0,y,.35,.03,.05,1.5,el,0,'el')
    box(-.04,-.6,h-.10,.08,L+.7,.10,dk,0,'track')
    for y in(1.2,3.8,6.4): light((0,y,.30),(0,y,2),1.8,float(E('IN','46')),(1,.52,.22)); light((0,y,h-.15),(0,y,0),1.4,float(E('IN2','30')),(1,.66,.38))
    light((-3.5,-4.5,4.6),(0,0,1),2.6,float(E('KEY','420')),(1,.93,.82)); light((4.2,-4.8,4.2),(0,0,1),2.6,240,(.86,.93,1)); prop('hand_truck',(2.42,-.42,0),200); s.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.58,.62,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.28
    for l in D.objects:
        if l.type=='LIGHT': l.visible_camera=False; l.visible_glossy=False
    cam=camera((0,-5.6,1.55),(0,0,1.55),float(E('LENS','33'))); cam.data.sensor_width=36; cam.data.sensor_fit='HORIZONTAL'; cam.data.shift_y=float(E('SHY','-.02'))
    print('CAM',json.dumps(dict(y=-5.6,z=1.55,lens=cam.data.lens,sy=cam.data.shift_y)))
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh(); t0=time.time(); render(f'{out}-{PIC}.png'); print(PIC,'seconds',round(time.time()-t0),flush=True)
