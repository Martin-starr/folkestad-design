"""Two places that are the job themselves: a ship in dry dock and a row of stone columns. Same switches as place.py.
   PLACE=ship S=.3 SPP=14 OUT=/tmp/x python place2.py        PLACE=facade PORTRAIT=1 ...        AT=9 moves the line between blasted and old (metres)"""
import sys,os,time,math; E=os.environ.get; sys.argv=[sys.argv[0]]
import hall
from hall import *
from objects3 import *
V=lambda k,d:[float(x) for x in E(k,d).split(',')]
def sun(dirn,energy,col=(1,.93,.84),soft=1.6):
    l=bpy.data.lights.new('sun','SUN'); l.energy=energy; l.angle=math.radians(soft); l.color=col; o=bpy.data.objects.new('sun',l); o.rotation_euler=Vector(dirn).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
def rod(a,b,r,mat,seg=12): a,b=Vector(a),Vector(b); d=b-a; o=cyl((0,0,0),r,d.length,mat,(0,0,0),seg,0); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.location=(a+b)/2; return o
def beam2(a,b,w,h,mat): a,b=Vector(a),Vector(b); d=b-a; o=box(-w/2,-h/2,0,w,h,d.length,mat,.02); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.location=a; return o
# ---------------------------------------------------------------- the ship
SH=dict(L=46,H=13.5,B=8.0)
def half(x,z):
    """Half the width of the hull at x metres from the bow and z metres above the keel: a sharp raked stem, a bulb below, full sides further aft."""
    H,B=SH['H'],SH['B']; stem=2.8*max(0,1-z/3.8)**2-.20*max(0,z-5.2)**1.42; dz=(z-2.35)/2.0; q=math.sqrt(max(0,1-dz*dz)); bz=B-2.4+2.4*math.sqrt(max(0,1-(1-min(1,z/2.4))**2)); le=19-7.5*(z/H); p=1.5+1.5*(z/H)**1.6
    u=min(1,max(0,(x-stem)/le)); a=bz*(1-(1-u)**p); b=1.45*math.sqrt(max(0,q*q-((x-1.4)/4.7)**2)) if x<1.4 else 1.45*q*max(0,1-(x-1.4)/11); k=.55*min(1,q*3); return max(0,(a+b+math.sqrt((a-b)**2+k*k))/2-k/2),min(stem,1.4-4.7*q if abs(dz)<1 else 99)
def hull():
    L,H=SH['L'],SH['H']; nz,nx=130,230; v=[];f=[]
    for sd in(-1,1):
        o=len(v)
        for j in range(nz+1):
            z=H*j/nz; x0=half(0,z)[1]
            for i in range(nx+1): x=x0+(L-x0)*(i/nx)**2.1; v.append((x,sd*half(x,z)[0],z))
        for j in range(nz):
            for i in range(nx): p=o+j*(nx+1)+i; q=(p,p+1,p+nx+2,p+nx+1); f.append(q if sd<0 else q[::-1])
    n=(nz+1)*(nx+1)
    for i in range(nx): f.append((i,n+i,n+i+1,i+1))
    m=mesh('hull',v,f); [setattr(q,'use_smooth',True) for q in m.data.polygons]; w=m.modifiers.new('w','WELD'); w.merge_threshold=.004; return m
def hullpaint(at,wl=6.3):
    """Red below the water line, deep blue above, rust from the scan, plates and welds, and steel where the sponge has been."""
    m=Mat('hull'); t=m.t; s=photo.Scan(m,'PaintedMetal010',.17); col=s.map('Color',True); dis=s.map('Displacement'); rgh=s.map('Roughness'); sp=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(col,sp.inputs[0]); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(m.c.outputs['Object'],sx.inputs[0]); X,Z=sx.outputs[0],sx.outputs[2]
    rust=m.ramp(m.math('SUBTRACT',sp.outputs[0],sp.outputs[2]),[(.06,(0,0,0)),(.20,(1,1,1))]); n1=m.noise(.32,4,.6); n2=m.noise(2.2,6,.72); n3=m.noise(24,4,.7); streak=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(m.math('MULTIPLY',X,2.6),streak.inputs[0]); t.links.new(m.math('MULTIPLY',Z,.16),streak.inputs[2]); run=m.noise(1.0,5,.7,vec=streak.outputs[0])
    step=lambda a,w=.03:(lambda r:(t.links.new(m.math('SUBTRACT',Z,a),r.inputs['Value']),setattr(r.inputs['From Min'],'default_value',-w),setattr(r.inputs['From Max'],'default_value',w),r.outputs[0])[-1])(t.nodes.new('ShaderNodeMapRange'))
    p=m.mix(step(wl),srgb('#8a3a2c'),srgb('#e9e7df')); p=m.mix(step(wl+.34),p,srgb('#27475a')); fade=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.6),m.math('MULTIPLY',n2,.4)),[(.36,(0,0,0)),(.68,(1,1,1))]); p=m.mix(m.math('MULTIPLY',fade,.36),p,srgb('#b9b2a4'))
    old=m.mix(rust,p,m.mix(.55,col,srgb('#7c3a1c'))); old=m.mix(m.math('MULTIPLY',m.ramp(run,[(.52,(0,0,0)),(.70,(1,1,1))]),.62),old,srgb('#6d3a22'))
    br=t.nodes.new('ShaderNodeTexBrick'); cb=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(X,cb.inputs[0]); t.links.new(Z,cb.inputs[1]); t.links.new(cb.outputs[0],br.inputs['Vector'])
    for k,q in(('Scale',1.0),('Mortar Size',.014),('Mortar Smooth',.6),('Brick Width',5.6),('Row Height',2.05)): br.inputs[k].default_value=q
    weld=br.outputs['Fac']
    edge=m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),2.2),m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),1.3),m.math('MULTIPLY',m.math('SUBTRACT',dis,.5),.35))); pos=m.math('ADD',m.math('ADD',X,m.math('MULTIPLY',Z,.10)),edge)
    mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; t.links.new(m.math('SUBTRACT',at,pos),mr.inputs['Value']); mr.inputs['From Min'].default_value=-.06; mr.inputs['From Max'].default_value=.06; bare=mr.outputs[0]
    steel=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.5),m.math('MULTIPLY',m.noise(.9,5,.6),.5)),[(.26,srgb('#9aa0a2')),(.76,srgb('#afb4b5'))]); steel=m.mix(m.math('MULTIPLY',weld,.35),steel,srgb('#7d8385')); gr=m.ramp(m.math('ADD',m.math('MULTIPLY',m.noise(34,4,.8),.6),m.math('MULTIPLY',m.noise(90,2,.7),.4)),[(.36,(.70,.70,.71)),(.50,(.93,.93,.93)),(.64,(1.10,1.10,1.09))]); mg=t.nodes.new('ShaderNodeMix'); mg.data_type='RGBA'; mg.blend_type='MULTIPLY'; mg.inputs[0].default_value=.8; t.links.new(steel,mg.inputs[6]); t.links.new(gr,mg.inputs[7]); steel=mg.outputs[2]
    m.set(Base_Color=m.mix(bare,old,steel),Roughness=photo.mixf(m,bare,m.math('ADD',m.math('MULTIPLY',rgh,.5),.36),.60),Metallic=m.math('MULTIPLY',bare,.80)); m.bump(m.math('ADD',m.math('MULTIPLY',weld,.55),m.math('ADD',photo.mixf(m,bare,m.math('MULTIPLY',dis,.8),m.math('MULTIPLY',n3,.08)),m.math('MULTIPLY',n1,.35))),1.0,.035); return m.m
def ship(por):
    Z=1.55; at=float(E('AT','7.8' if por else '8.6')); h=hull(); h.location=(0,0,Z); paint_all([h],hullpaint(at)); fl=scanned('ground','ph_concrete_floor_worn_001',.16,.42,.02,.95,.30,.008,tint=('#a7b0ac',.34)); con=scanned('dock','ph_concrete_slab_wall',.10,.9,.05,1.05,.25,.02,tint=('#c4ccc8',.40)); wd=scanned('wood','ph_rough_wood',.4,.8,.15,.95,.7,.01)
    box(-90,-70,-.3,190,170,.3,fl,0,'floor')
    for k,(y,z) in enumerate(((17,2.2),(18.2,4.6),(19.4,7.4))): box(-90,y,0,190,14,z,con,0,'altar')          # the dock wall in three steps
    pt=plain('post','#6a7875',.6,.3)
    for k in range(-22,26): cyl((k*3.0,19.9,8.0),.035,1.2,pt,(0,0,0),8,0)
    for z in(7.75,8.2,8.6): box(-80,19.88,z,170,.04,.03,pt,0)
    outside(34)
    for k in range(20):                                                                                        # what it stands on
        x=1.7+k*2.1; box(x,-.55,0,1.0,1.1,Z-.32,con,.02,'block'); box(x-.08,-.6,Z-.32,1.16,1.2,.31,wd,.01,'cap')
        if x>9:
            for s in(-1,1): y=s*min(4.6,half(x,.05)[0]-.7); box(x,y-.5,0,1.0,1.0,Z-.28,con,.02,'block'); box(x-.05,y-.55,Z-.28,1.1,1.1,.27,wd,.01,'cap')
    # a boom lift at the line where the work is, with its hose: that is the scale
    ye=plain('lift','#d6a11f',.42); dk=plain('dark','#262b2a',.6); gr=plain('grey','#8d9694',.5,.4); bx,by=at-4.0,-12.2
    box(bx-1.5,by-.62,.52,3.0,1.24,.30,dk,.05,'chassis'); cyl((bx,by,.88),.52,.14,gr,(0,0,0),48,.01); [box(bx+x-.12,by-1.02,.40,.24,2.04,.20,dk,.03,'axle') for x in(-1.05,1.05)]
    cw=prism('body',[(-1.55,.98),(.95,.98),(1.05,1.12),(1.05,1.52),(.62,1.92),(-1.30,1.92),(-1.62,1.62),(-1.62,1.06)],1.16,ye,'y',by-.58); cw.location.x=bx; bevel(cw,.035,3)
    for x,w0 in((-1.28,.82),(-.38,.82)): box(bx+x,by-.60,1.16,w0,.03,.50,dk,.012,'panel'); [box(bx+x+.07,by-.615,1.23+.075*k,w0-.14,.012,.035,gr,.004,'vent') for k in range(5)]
    box(bx+.55,by-.60,1.22,.36,.03,.22,plain('label','#e8e8e2',.5),.004); box(bx-1.60,by-.60,.99,2.6,.022,.09,plain('stripe','#e8e8e2',.5),0); cyl((bx-1.0,by+.35,1.98),.07,.16,plain('lamp','#c85a1a',.3),(0,0,0),24,.02)
    for x in(-1.05,1.05):
        for y in(-.92,.72): w=cyl((bx+x,by+y+.1,.48),.48,.34,dk,(math.pi/2,0,0),32,.05); cyl((bx+x,by+y+(-.09 if y<0 else .29),.48),.22,.02,ye,(math.pi/2,0,0),24,0)
    yb=-(half(at+.2,6.0)[0]+1.15); el=(bx-1.9,by+1.0,4.4); tip=(at-.6,yb-.6,6.75); beam2((bx+.2,by,1.7),el,.34,.40,ye); beam2(el,tip,.26,.32,ye); rod(el,(el[0]+.25,el[1],el[2]-.5),.2,dk)
    c=(at-.3,yb); zb=6.55; box(c[0]-.95,c[1]-.45,zb,1.9,.9,.08,gr,.01)
    for z in(.5,1.08):
        for a,b in(((-.95,-.45),(.95,-.45)),((.95,-.45),(.95,.45)),((.95,.45),(-.95,.45)),((-.95,.45),(-.95,-.45))): rod((c[0]+a[0],c[1]+a[1],zb+z),(c[0]+b[0],c[1]+b[1],zb+z),.026,ye)
    for x in(-.95,0,.95):
        for y in(-.45,.45): rod((c[0]+x,c[1]+y,zb),(c[0]+x,c[1]+y,zb+1.08),.026,ye)
    cu=bpy.data.curves.new('hose','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.05; cu.bevel_resolution=4; sp=cu.splines.new('BEZIER'); P=[(c[0]+.9,c[1]-.3,zb+.9),(c[0]+2.6,c[1]-1.2,3.4),(c[0]+1.6,by+.6,.07),(bx+5.5,by-2.2,.06),(bx+15,by-1.0,.06)]; sp.bezier_points.add(len(P)-1)
    for q,pp in zip(sp.bezier_points,P): q.co=pp; q.handle_left_type=q.handle_right_type='AUTO'
    ho=bpy.data.objects.new('hose',cu); bpy.context.collection.objects.link(ho); cu.materials.append(dk)
    photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','1.05')),float(E('ROT','200'))); sun((.62,.66,-.44),float(E('SUNS','2.6')))
    return (V('FROM','-15.5,-24,1.7'),V('TO','4.5,0,8.4'),float(E('LENS','30'))) if por else (V('FROM','-15.5,-20.5,1.7'),V('TO','.4,0,7.1'),float(E('LENS','28')))
# ---------------------------------------------------------------- the facade
def facade(por):
    D,N=2.75,7; at=float(E('AT','-4.6')); c0=make_column(); parts=[]; me=c0.data
    for k in range(N):
        o=c0 if k==0 else bpy.data.objects.new('col',me.copy())
        if k: bpy.context.collection.objects.link(o)
        o.location=(-k*D,0,1.0); parts.append(o); x=-k*D
        parts.append(upright([(7.36,.44),(7.40,.47),(7.44,.47),(7.47,.455),(7.52,.50),(7.60,.60),(7.66,.655),(7.70,.665),(7.71,.0001)],96,'echinus')); parts[-1].location=(x,0,0); parts.append(box(x-.70,-.70,7.70,1.4,1.4,.24,None,.012,'abacus'))
    x0,x1=-(N-1)*D-.95,.95; w=x1-x0
    for k in range(3): parts.append(box(x0-.35*(3-k),-1.0-.38*(3-k),k*.333,w+.7*(3-k),7.2,.334,None,.012,'step'))
    parts+=[box(x0,-.60,7.94,w,1.2,.42,None,.01,'arch1'),box(x0-.03,-.64,8.36,w+.06,1.28,.44,None,.01,'arch2'),box(x0-.09,-.71,8.80,w+.18,1.42,.10,None,.012,'taenia'),box(x0,-.60,8.90,w,1.2,.86,None,.006,'frieze'),box(x0-.12,-.74,9.76,w+.24,1.48,.10,None,.01),box(x0-.55,-1.18,9.96,w+1.1,2.4,.22,None,.02,'cornice'),box(x0-.63,-1.27,10.18,w+1.26,2.6,.14,None,.03,'cyma')]
    n=int(w/(D/2)); 
    for i in range(2*N-1):
        x=-i*D/2
        for q in(-.24,0,.24): parts.append(box(x+q-.09,-.68,8.90,.18,.10,.80,None,.03,'tri'))
        parts.append(box(x-.36,-.71,9.68,.72,.14,.09,None,.006))
    x=x0-.1
    while x<x1: parts.append(box(x,-.92,9.84,.15,.24,.13,None,.004,'dentil')); x+=.27
    parts+=[box(x0+.2,4.2,1.0,w-.4,.6,8.95,None,0,'wall'),box(x1-.75,.75,1.0,.62,13,8.95,None,0,'side'),box(x0,.55,9.90,w,13.2,.20,None,.01,'roof'),box(x1-.86,.6,8.36,.86,13.1,1.62,None,.01,'archs'),box(x1-.2,.6,9.96,.75,13.1,.36,None,.02,'cornices'),box(x1-.75,.75,.0,1.2,13,1.0,None,.01,'plinths')]      # a building, not a screen
    for i in range(N-1):                                                     # tall windows between the columns
        x=-(i+.5)*D
        for a in((x-.80,3.98,1.9,.16,.3,3.9),(x+.64,3.98,1.9,.16,.3,3.9),(x-.95,3.90,5.8,1.9,.4,.26),(x-.95,3.86,1.70,1.9,.45,.20)): parts.append(box(*a,None,.012,'frame'))
    refresh(); o=join(parts,'facade'); m,f,pos=photo.washed(stone='ph_concrete_slab_wall',axis=(1,0,0),scale=.26,light='#ddd0b8',crust='#2f3027',depth=.008,wob=.42); paint_all([o],m); f[0].default_value=at
    gl=plain('glass','#39443f',.12); 
    for i in range(N-1): x=-(i+.5)*D; box(x-.66,4.12,1.9,1.32,.05,3.9,gl,0,'glass'); [box(x-.66,4.08,1.9+q,1.32,.05,.05,plain('bar','#dcd6c8',.6),0) for q in(1.3,2.6)]; box(x-.025,4.074,1.9,.05,.05,3.9,plain('bar','#dcd6c8',.6),0)      # 6 mm in front of the others: two bars in the same plane give a black square where they cross
    fl=scanned('ground','ph_concrete_floor_worn_001',.20,.55,.05,1.15,.30,.008,tint=('#cfcabd',.45)); box(-120,-80,-.3,240,200,.3,fl,0,'floor'); jt=plain('joint','#8f8b7f',.9)
    for k in range(-14,6): box(-60,-1.5+k*1.6-1.5,0,90,.012,.0015,jt,0)
    for k in range(-30,14): box(k*1.6,-26,0,.012,24.5,.0015,jt,0)
    outside(26); photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','1.0')),float(E('ROT','120'))); sun(V('SUND','.66,.62,-.42'),float(E('SUNS','4.2')),(1,.90,.76),.9)
    return (V('FROM','4.6,-11.5,1.6'),V('TO','-3.4,0,7.0'),float(E('LENS','27'))) if por else (V('FROM','4.6,-11.2,1.6'),V('TO','-7.6,0,5.7'),float(E('LENS','25')))
if __name__=='__main__':
    n=E('PLACE','ship'); S=float(E('S','.33')); SPP=int(E('SPP','40')); por=bool(E('PORTRAIT')); W,H=((1240,2100) if por else (2400,1500)); out=E('OUT','out/'+n); base(int(W*S),int(H*S),SPP,0); s=bpy.context.scene; s.render.film_transparent=False
    a,b,l=dict(ship=ship,facade=facade)[n](por); photo.look(lk=E('LOOK','AgX - Medium High Contrast'),exp=float(E('EXP','.2'))); c=camera(tuple(a),tuple(b),l,None); c.data.sensor_width=36; c.data.clip_end=900; tile(); refresh(); t=time.time(); render(f'{out}-mix.png'); print(n,'seconds',round(time.time()-t),flush=True)
