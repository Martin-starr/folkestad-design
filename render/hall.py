"""A bright, quiet workshop with one pipe in it. Beauty passes (old / clean) and a data pass (distance, blast position, mask) from the same camera,
   so a page can fill the hall with dust in true depth and clean the pipe while you scroll. ese.sh holds the exact commands behind examples/ese-air.html.
   WHAT=old,clean,data · S size (1 = 2400x1500) · SPP samples · PORTRAIT=1 the phone's camera · TILE=x0,y0,x1,y1,k a sharp part · TUNNEL=1 the view out through the pipe
   SUN EL AZ sun strength, height, direction · EXP exposure · FLOOR how pale · CAM=x,y,z,tx,ty,tz,lens · ANG PX PY where the pipe lies"""
import sys,os,time,math; E=os.environ.get; ARGV=sys.argv; sys.argv=[sys.argv[0]]
from films import *
import photo
from mathutils import Vector
def plain(name,c,rough=.8,metal=0.0,bump=0,scale=60):
    m=Mat(name); m.set(Base_Color=srgb(c),Roughness=rough,Metallic=metal)
    if bump: m.bump(m.noise(scale,5,.7),bump,.01)
    return m.m
def scanned(name,ident,scale,rough_mul=1.0,rough_add=0.0,val=1.0,sat=1.0,depth=.01,rot=(0,0,0),spec=None,tint=None):
    m=Mat(name); s=photo.Scan(m,ident,scale,rot); c=s.map('Color',True); h=m.t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; m.t.links.new(c,h.inputs['Color']); c=h.outputs[0]
    if tint: c=m.mix(tint[1],c,srgb(tint[0]))
    m.set(Base_Color=c,Roughness=m.math('ADD',m.math('MULTIPLY',s.map('Roughness'),rough_mul),rough_add))
    if spec is not None: m.b.inputs['Specular IOR Level'].default_value=spec
    d=s.map('Displacement')
    if d: m.bump(d,.6,depth)
    return m.m
def outside(y1):
    """What you see through the gate: a yard, then low land, each ridge paler than the one before. Flat white is what gives a render away."""
    import random; r=random.Random(3); yd=plain('yard','#c3c9c5',.95); box(-60,y1+.3,-.25,120,40,.2,yd,0,'yard'); fd=plain('field','#cdd4cf',1); box(-300,y1+40,-.6,600,400,.2,fd,0,'field')
    for i,(dist,top,c) in enumerate(((52,3.2,'#a9b4b0'),(105,7.5,'#bcc6c3'),(210,18,'#ced6d5'))):
        n=120; W=dist*3.2; pts=[]; ph=[r.uniform(0,6.28) for _ in range(5)]
        for k in range(n+1):
            u=k/n; h=top*(.45+.30*math.sin(u*5+ph[0])+.16*math.sin(u*13+ph[1])+.07*math.sin(u*31+ph[2])+(.10*math.sin(u*90+ph[3])*math.sin(u*171+ph[4]) if i<2 else 0)); pts.append((-W/2+W*u,max(.1,h)))
        me=bpy.data.meshes.new('ridge'); v=[(x,y1+dist,-1) for x,_ in pts]+[(x,y1+dist,z) for x,z in pts]; me.from_pydata(v,[],[(k,k+1,n+2+k,n+1+k) for k in range(n)]); o=bpy.data.objects.new('ridge',me); bpy.context.collection.objects.link(o)
        m=bpy.data.materials.new('ridge'); m.use_nodes=True; t=m.node_tree; e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*srgb(c),1); e.inputs[1].default_value=float(E('RIDGE','1.7')); t.links.new(e.outputs[0],[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0]); me.materials.append(m)
def lived_in(fl,X0,Y1,H,gx0,dk,st):
    """The small things nobody notices and everybody misses: wheel tracks, stains, a door that gives the scale, a sign, a cable, an extinguisher."""
    t=fl.node_tree; b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; m=Mat.__new__(Mat); m.m=fl; m.t=t; m.b=b; m.c=[n for n in t.nodes if n.type=='TEX_COORD'][0]; src=b.inputs['Base Color'].links[0].from_socket
    sp=t.nodes.new('ShaderNodeSeparateXYZ'); ge=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(ge.outputs['Position'],sp.inputs[0]); x,y=sp.outputs[0],sp.outputs[1]; mark=None
    for a,k,w in((-.55,-.055,.13),(1.15,-.055,.13),(-2.6,.032,.11),(-.95,.032,.11)):
        d=m.math('ABSOLUTE',m.math('SUBTRACT',x,m.math('ADD',m.math('MULTIPLY',y,k),a))); g=m.math('SUBTRACT',1.0,m.math('DIVIDE',d,w)); g=m.math('MAXIMUM',g,0.0); g=m.math('POWER',g,.6); mark=g if mark is None else m.math('MAXIMUM',mark,g)
    worn=m.ramp(m.noise(.9,5,.66,vec=ge.outputs['Position']),[(.40,(0,0,0)),(.68,(1,1,1))]); soft=m.ramp(m.noise(.23,4,.6,vec=ge.outputs['Position']),[(.36,(0,0,0)),(.66,(1,1,1))]); k=m.math('ADD',m.math('MULTIPLY',m.math('MULTIPLY',mark,worn),float(E('TRACK','.45'))),m.math('MULTIPLY',soft,float(E('STAIN','.16')))); t.links.new(m.mix(k,src,srgb('#3f4543')),b.inputs['Base Color'])
    yy=Y1-.07; box(-7.62,yy+.02,0,1.14,.06,2.22,st,.004,'frame'); box(-7.54,yy-.01,.03,.98,.05,2.11,dk,.004,'door'); box(-7.30,yy-.03,1.28,.50,.04,.55,plain('pane','#dfe6e3',.15),.003); box(-6.72,yy-.09,1.02,.10,.06,.025,st,.004)
    g=plain('sign','#0d7a52',.5); g.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(*srgb('#1fae78'),1); g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.55; box(-7.27,yy-.02,2.42,.44,.06,.20,g,.004)
    box(-5.63,yy-.05,1.25,.34,.12,.46,st,.006,'box'); box(-5.48,yy,1.70,.045,.045,H-1.7,st,.004); red=plain('red','#a3271b',.35); cyl((-6.12,yy-.08,.98),.085,.46,red,(0,0,0),24,.01); cyl((-6.12,yy-.08,1.24),.03,.08,dk,(0,0,0),12,0); box(-6.24,yy+.03,1.42,.24,.02,.24,red,0)
    box(X0+.36,10.2,1.05,.16,.9,1.3,st,.01,'cabinet'); box(X0+.42,10.62,2.35,.05,.05,H-2.35,st,.004)
def tile():
    """TILE=x0,y0,x1,y1,scale: render only that part of the frame, sharper. The page lays it over the big picture when it moves in close."""
    if not E('TILE'): return
    x0,y0,x1,y1,k=[float(v) for v in E('TILE').split(',')]; r=bpy.context.scene.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,1-y1,1-y0; r.resolution_percentage=int(100*k)
def build(w,h,spp,portrait=False):
    base(w,h,spp,0); s=bpy.context.scene; s.render.film_transparent=False; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=5; s.cycles.glossy_bounces=4; s.cycles.sample_clamp_indirect=4
    X0,X1,Y0,Y1,H=-10.5,9.5,-14,26,float(E('H','10.4')); gx0,gx1,gh=-3.4,4.2,6.0
    fl=scanned('floor','ph_hangar_concrete_floor',.21,.60,-.02,float(E('FLOOR','3.7')),.40,.006,tint=('#dadcd8',.16)); wl=scanned('wall','ph_concrete_slab_wall',.13,.9,.05,1.25,.25,.012,tint=('#dfe6e2',.45)); st=plain('steel','#c9d1cd',.5); dk=plain('dark','#4a5550',.55); rf=plain('roof','#dbe2de',.85); gl=None
    box(X0,Y0,-.2,X1-X0,Y1-Y0+.3,.2,fl,0,'floor')
    # saw cuts in the slab, every bay
    jt=plain('joint','#4b524f',.9)
    for k in range(1,8): box(X0,Y0+k*5,0,X1-X0,.011,.0012,jt,0)
    for x in(-5.5,-.5,4.5): box(x,Y0,0,.011,Y1-Y0,.0012,jt,0)
    outside(Y1); lived_in(fl,X0,Y1,H,gx0,dk,st)
    box(X0-.3,Y0,0,.3,Y1-Y0,H,wl,0,'wallL'); box(X0,Y0,H,X1-X0,Y1-Y0,.3,rf,0,'roof')
    # back wall with an open gate
    box(X0,Y1,0,gx0-X0,.35,H,wl,0,'backL'); box(gx1,Y1,0,X1-gx1,.35,H,wl,0,'backR'); box(gx0,Y1,gh,gx1-gx0,.35,H-gh,wl,0,'backT')
    for x in(gx0-.16,gx1): box(x,Y1-.12,0,.16,.2,gh+.16,dk,.01)
    box(gx0-.164,Y1-.126,gh,gx1-gx0+.328,.212,.166,dk,.01)      # a few mm proud of the posts: two boxes in the same plane render as a black square
    # window wall on the right, bays of 5 m
    n=8; bay=(Y1-Y0)/n
    for i in range(n):
        y=Y0+i*bay
        box(X1,y,0,.35,bay,1.15,wl,0); box(X1,y,7.0,.35,bay,H-7.0,wl,0); box(X1,y,1.15,.35,.55,5.85,wl,0); box(X1,y+bay-.55,1.15,.35,.55,5.85,wl,0)
        for k in(1,2,3): box(X1+.1,y+.55+(bay-1.1)*k/4-.03,1.15,.08,.06,5.85,dk,0)
        for k in(1,2,3,4): box(X1+.1,y+.55,1.15+5.85*k/5-.03,.08,bay-1.1,.06,dk,0)
    # frames every bay: columns and beams, the crane rail
    for i in range(n+1):
        y=Y0+i*bay
        for x in(X0+.02,X1-.32):
            box(x,y-.15,0,.30,.02,H,st,0); box(x,y+.13,0,.30,.02,H,st,0); box(x+.14,y-.13,0,.02,.26,H,st,0)
        box(X0,y-.13,H-.62,X1-X0,.26,.03,st,0); box(X0,y-.13,H-.06,X1-X0,.26,.03,st,0); box(X0,y-.015,H-.6,X1-X0,.03,.55,st,0)
    for x in(X1-.75,): box(x,Y0,6.55,.22,Y1-Y0,.03,st,0); box(x,Y0,6.95,.22,Y1-Y0,.03,st,0); box(x+.1,Y0,6.56,.02,Y1-Y0,.4,st,0)
    # the pipe on timber
    o=make_pipe(); ang=math.radians(float(E('ANG','-73'))); org=Vector((float(E('PX','-.2')),float(E('PY','4.3')),1.36)); o.rotation_euler=(0,0,ang); o.location=org
    wd=scanned('wood','ph_rough_wood',.55,.8,.15,1.1,.7,.006)
    ax=Vector((math.cos(ang),math.sin(ang),0)); 
    for lx in(-.6,6.35):
        c=org+ax*lx
        for lay in range(3):
            along=(lay%2==1)
            for off in(-.34,.34):
                b=box(-.95 if not along else -.55,-.12,0,1.9 if not along else 1.1,.24,.235,wd,.012,'timber'); a2=ang+math.pi/2 if not along else ang; b.rotation_euler=(0,0,a2); d=ax*off if not along else Vector((-ax.y,ax.x,0))*off*1.6; b.location=Vector((c.x,c.y,.24*lay))+d
        for sgn in(() if E('TUNNEL') else (-1,1)):
            sd=Vector((-ax.y,ax.x,0))*sgn*.47; wg=prism('wedge',[(0,0),(.34,0),(.34,.2)],.5,wd,'x',-.25); wg.rotation_euler=(0,0,ang+(0 if sgn<0 else math.pi)); wg.location=Vector((c.x,c.y,.715))+sd-Vector((-ax.y,ax.x,0))*sgn*(-.0)
    # light: mist outside, soft daylight through the windows and the gate
    photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','1.5')),float(E('ROT','60')))
    for i in range(n):
        y=Y0+(i+.5)*bay
        if y<-6 or y>24: continue
        light((X1+.9,y,4.3),(X1-6,y-.4,1.2),3.6,float(E('WIN','330')),(1,.985,.96),size_y=5.4)
    light(((gx0+gx1)/2,Y1+1.5,3.6),(0,0,1.2),7.2,float(E('GATE','900')),(.95,.985,1),size_y=5.6)
    for l in [x for x in bpy.data.objects if x.type=='LIGHT']: l.visible_camera=False; l.visible_glossy=True
    photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','.42')))
    if float(E('SUN','12')):   # low winter sun through the windows: panes of light on floor and pipe, the text wall stays calm
        l=bpy.data.lights.new('sun','SUN'); l.energy=float(E('SUN','12')); l.angle=math.radians(float(E('SOFT','1.1'))); l.color=(1,.925,.82); so=bpy.data.objects.new('sun',l); el,az=math.radians(float(E('EL','27'))),math.radians(float(E('AZ','30'))); d=Vector((-math.cos(el)*math.cos(az),-math.cos(el)*math.sin(az),-math.sin(el))); so.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(so)
    if E('TUNNEL'):   # inside the pipe, looking out at the light
        lx=float(E('LX','6.2')); p0=org+ax*lx+Vector((0,0,float(E('PZ','-.02')))); p1=org+ax*(-20)+Vector((0,0,float(E('TT','.55')))); c=camera(tuple(p0),tuple(p1),float(E('LENS','20')),None)
    elif portrait: c=camera(tuple(float(v) for v in E('PCAM','-2.2,-9.6,1.75').split(',')),tuple(float(v) for v in E('PTO','1.9,2.0,1.15').split(',')),float(E('PLENS','26')),None)
    else: cx,cy,cz,tx,ty,tz,ln=[float(v) for v in E('CAM','-1.95,-10.3,1.45,.08,4.0,2.45,32.5').split(',')]; c=camera((cx,cy,cz),(tx,ty,tz),ln,None)
    c.data.sensor_width=36; tile()
    return o
def data_material(kind,pos=None,mat=None,far=42.0):
    """Distance in red, blast position in green, pipe mask in blue."""
    if mat is None: m=bpy.data.materials.new('data'); m.use_nodes=True; t=m.node_tree
    else: m=mat; t=m.node_tree
    N=t.nodes.new; cd=N('ShaderNodeCameraData'); dv=N('ShaderNodeMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=far; t.links.new(cd.outputs['View Distance'],dv.inputs[0]); cb=N('ShaderNodeCombineColor'); t.links.new(dv.outputs[0],cb.inputs[0])
    if pos: mr=N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-3.6; mr.inputs['From Max'].default_value=8.6; t.links.new(pos,mr.inputs['Value']); t.links.new(mr.outputs[0],cb.inputs[1]); cb.inputs[2].default_value=1
    em=N('ShaderNodeEmission'); t.links.new(cb.outputs[0],em.inputs[0]); out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; t.links.new(em.outputs[0],out.inputs[0]); return m
if __name__=='__main__':
    S=float(E('S','.33')); SPP=int(E('SPP','48')); por=bool(E('PORTRAIT')); W,H=((1240,2100) if por else (2400,1500)); out=E('OUT','out/hall'); what=(E('WHAT','old')).split(',')
    o=build(int(W*S),int(H*S),SPP,por); m,f,pos=photo.blasted(E('OLD','PaintedMetal006'),scale=.36,tint=tuple(float(v) for v in E('TINT','.5,.55,.95').split(',')),steel=('#9a9e9f','#b9bdbd'),depth=.009,want_pos=True); paint_all([o],m); os.makedirs(os.path.dirname(out) or '.',exist_ok=True)
    for k in what:
        t=time.time()
        if k=='data':
            s=bpy.context.scene; s.cycles.use_denoising=False; s.cycles.samples=24; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.render.image_settings.color_depth='16'
            g=data_material('all'); 
            for ob in [x for x in bpy.data.objects if x.type=='MESH' and x is not o]: ob.data.materials.clear(); ob.data.materials.append(g)
            data_material('pipe',pos,m); w=s.world.node_tree; bg=[n for n in w.nodes if n.type=='BACKGROUND'][0]
            for l in list(bg.inputs[0].links): w.links.remove(l)
            bg.inputs[0].default_value=(1,0,0,1); bg.inputs[1].default_value=1
            for l in [x for x in bpy.data.objects if x.type=='LIGHT']: l.hide_render=True
        else: f[0].default_value=dict(old=-99,clean=99).get(k,float(k) if k not in('old','clean') else 0)
        render(f'{out}-{k}.png'); print(k,'seconds',round(time.time()-t),flush=True)
