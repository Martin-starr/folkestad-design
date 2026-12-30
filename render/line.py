"""Garie Bevan: what hangs on the line. 28 metres of real job types from their own gallery, on nothing, seen by the same straight camera as night.py.
   PART=0|1 (14 m each)   STATE=old|steel|coat|hot   S=.25"""
from ukit import *
from objects import join,tube,prism
import numpy as np
S=float(E('S','.25')); SPP=int(E('SPP','24')); out=E('OUT','out/line'); RES=E('RES','2k'); PART=int(E('PART','0')); STATE=E('STATE','coat'); TW=14.0; HT=4.62; W=2400; H=round(W*HT/TW)
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=True; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=3; s.cycles.sample_clamp_indirect=4; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','0')))
TOPZ=4.36; J=[]      # (objects, colour)
def norm(objs,h,x,rot=0,top=3.86,tilt=0):
    """Scale to h metres high, turn, hang with its top at `top`."""
    a,b=bounds(objs); e=D.objects.new('e',None); bpy.context.collection.objects.link(e); e.location=((a.x+b.x)/2,(a.y+b.y)/2,b.z); refresh()
    for q in objs:
        if q.parent is None or q.parent not in objs: M=q.matrix_world.copy(); q.parent=e; q.matrix_parent_inverse=e.matrix_world.inverted(); q.matrix_world=M
    k=h/(b.z-a.z); e.scale=(k,)*3; e.rotation_euler=(0,math.radians(tilt),math.radians(rot)); e.location=(x,0,top); refresh(); return objs
def hang(x,w,top=3.86,wire=True):
    for q in(-w/2,w/2): J.append(([tube([(x+q,0,TOPZ+.02),(x+q,0,top+.16),(x+q+.045,0,top+.10),(x+q+.03,0,top+.02),(x+q-.01,0,top+.0)],.010)],None))
def hook(x,top): J.append(([tube([(x,0,TOPZ+.02),(x,0,top+.16),(x+.045,0,top+.10),(x+.03,0,top+.02),(x-.01,0,top+.0)],.010)],None))      # one hook, where the thing really is
def rodp(a,b,r,seg=20): a,b=Vector(a),Vector(b); d=b-a; o=cyl((0,0,0),r,d.length,None,(0,0,0),seg,0,'r'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.location=(a+b)/2; return o
# 1 a bike frame
def bike():
    bb,st,hd,hb,dr=(0,0,0),(-.17,0,.52),(.46,0,.56),(.49,0,.44),(-.42,0,.03); o=[rodp(bb,st,.017),rodp(st,hd,.017),rodp(bb,hb,.021),rodp((.455,0,.60),(.498,0,.42),.022)]
    for y in(-.055,.055): o+=[rodp((dr[0],y,dr[2]),(-.03,y*.35,0),.010),rodp((dr[0],y,dr[2]),(st[0]+.012,y*.3,st[2]-.06),.009),cyl((dr[0],y,dr[2]),.026,.008,None,(math.pi/2,0,0),24,.001)]
    o.append(cyl((0,0,0),.023,.075,None,(math.pi/2,0,0),32,.002)); f=[(.505,.0,.40),(.525,0,.34)]
    for y in(-.05,.05): o+=[rodp((.505,y,.385),(.60,y,.02),.012)]
    o+=[rodp((.505,-.05,.385),(.505,.05,.385),.014),rodp((.505,0,.385),(.498,0,.44),.016)]; refresh(); return [join(o,'bike')]
# 2 a cast-iron column radiator
def radiator(n=11):
    o=[]
    for i in range(n):
        x=(i-(n-1)/2)*.062
        for y in(-.055,0,.055): o.append(cyl((x,y,.36),.021,.60,None,(0,0,0),28,.006))
        for z in(.06,.66): c=cyl((x,0,z),.030,.17,None,(math.pi/2,0,0),28,.022); c.scale=(1,1,1); o.append(c)
    for z in(.06,.66): o.append(cyl((0,0,z),.017,.062*n+.05,None,(0,math.pi/2,0),24,.003))
    for s_ in(-1,1):
        for y in(-.05,.05): o.append(cyl((s_*(n-1)/2*.062,y,.01),.018,.06,None,(0,0,0),20,.004))
    refresh(); return [join(o,'radiator')]
def unicorn():
    q=bring('horse_statue_01',RES)[0]; M=q.matrix_world.copy(); me=q.data.copy(); me.transform(M); o=D.objects.new('horse',me); bpy.context.collection.objects.link(o); D.objects.remove(q,do_unlink=True); a,b=bounds([o]); import bmesh
    bm=bmesh.new(); bm.from_mesh(me); zc=a.z+(b.z-a.z)*float(E('CUT','.118')); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<zc],context='VERTS')
    # what is left of the stand's rim is a small island: keep only the biggest piece
    seen=set(); best=[]; 
    for v0 in bm.verts:
        if v0 in seen: continue
        st=[v0]; seen.add(v0); isl=[]
        while st:
            v=st.pop(); isl.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in seen: seen.add(w); st.append(w)
        if len(isl)>len(best): best=isl
    k=set(best); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in k and False],context='VERTS'); bm.to_mesh(me); bm.free(); return o
def horn(base,tip,r=.045,turns=5,n=160,m=40):
    b,t=Vector(base),Vector(tip); d=t-b; L=d.length; z=d.normalized(); x=z.orthogonal().normalized(); y=z.cross(x); v=[];f=[]
    for i in range(n+1):
        u=i/n; rr=r*(1-u)**.92+.002
        for k in range(m): a=2*math.pi*k/m; g=1+.10*math.cos(a-turns*2*math.pi*u*1.0*1); p=b+d*u+(x*math.cos(a)+y*math.sin(a))*rr*g; v.append(tuple(p))
    for i in range(n):
        for k in range(m): f.append((i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k))
    o=mesh('horn',v,f); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
def slide():
    n,m=220,28; v=[];f=[]; R0=.78
    for i in range(n+1):
        u=i/n; a=u*2*math.pi*1.25; c=Vector((R0*math.cos(a),R0*math.sin(a),2.35*(1-u))); t=Vector((-R0*math.sin(a),R0*math.cos(a),-2.35/(2*math.pi*1.25))).normalized(); o_=Vector((math.cos(a),math.sin(a),0)); up=t.cross(o_)*-1
        for k in range(m+1): q=math.pi*1.12*(k/m)-math.pi*.06; p=c+o_*(-.36*math.cos(q))-up*(.36*math.sin(q))*(1 if up.z>0 else -1); v.append(tuple(p))
    for i in range(n):
        for k in range(m): f.append((i*(m+1)+k,i*(m+1)+k+1,(i+1)*(m+1)+k+1,(i+1)*(m+1)+k))
    o=mesh('slide',v,f); [setattr(p,'use_smooth',True) for p in o.data.polygons]; w=o.modifiers.new('s','SOLIDIFY'); w.thickness=.022; r1=tube([v[i*(m+1)] for i in range(n+1)],.028); r2=tube([v[i*(m+1)+m] for i in range(n+1)],.028); pl=cyl((0,0,1.3),.055,2.7,None,(0,0,0),40,.004); refresh(); return [join([o,r1,r2,pl],'slide')]
def monkey():
    o=[]
    for y in(-.32,.32): o+=[tube([(-1.35,y,0),(-1.35,y,1.55),(-1.28,y,1.70),(-1.12,y,1.76),(1.12,y,1.76),(1.28,y,1.70),(1.35,y,1.55),(1.35,y,0)],.030)]
    for i in range(8): o.append(rodp((-1.0+i*.286,-.32,1.76),(-1.0+i*.286,.32,1.76),.020))
    for x in(-1.35,1.35):
        for z in(.35,.70,1.05,1.40): o.append(rodp((x,-.32,z),(x,.32,z),.020))
    refresh(); return [join(o,'monkey')]
def bollard(): return [join([cyl((0,0,.55),.075,1.10,None,(0,0,0),48,.004),cyl((0,0,1.115),.082,.05,None,(0,0,0),48,.018),cyl((0,0,.92),.079,.012,None,(0,0,0),48,.003),cyl((0,0,.78),.079,.012,None,(0,0,0),48,.003),cyl((0,0,.006),.13,.012,None,(0,0,0),48,.002)],'bol')]
X=lambda x:x      # x along the line, first out is at the right
if PART==0 or E('ALL'):      # 0 to 14
    J.append((norm(slide(),2.55,1.85,20),'#c1121c')); hook(1.85,3.86); hook(2.72,3.72)
    for i in range(3): J.append((norm(bollard(),1.12,4.35+i*.52,0,3.4),'#0e0e10' if i!=1 else '#f3a505')); hang(4.35+i*.52,.0,3.4)
    ch=bring('outdoor_table_chair_set_01',RES); c1=[o for o in ch if 'chair_01' in o.name]; c2=[o for o in ch if 'chair_02' in o.name]; [D.objects.remove(o,do_unlink=True) for o in ch if 'table' in o.name.split('_01_')[-1]]
    J.append((norm(c1,1.05,7.0,62,3.5),'#f3a505')); hook(7.33,3.51); hook(6.68,2.90); J.append((norm(c2,1.05,8.0,-10,3.5),'#f3a505')); hang(8.0,.34,3.5)
    h=unicorn(); a,b=bounds([h]); k=(b.z-a.z); E_=lambda *f:Vector((a.x+(b.x-a.x)*f[0],a.y+(b.y-a.y)*f[1],a.z+k*f[2])); hb,ht=[Vector([float(v) for v in E(n,d).split(',')]) for n,d in(('HB','0,0,0'),('HT','0,0,0'))]
    print('HORSE',tuple(round(v,3) for v in a),tuple(round(v,3) for v in b)); hz=[]
    if E('HORN','1')=='1': hz=[horn((-.0445,-.0115,.1985),(-.0865,-.0160,.2415),r=.0044)]
    J.append((norm([h]+hz,2.52,11.1,float(E('HR','180')),3.47),'#efe9da')); hook(11.19,3.20); hook(10.50,1.97)
if PART==1 or E('ALL'):      # 14 to 28
    o=-14*PART if not E('ALL') else 0
    g=[q for q in bring('large_iron_gate',RES) if not q.name.endswith('gate')]; [D.objects.remove(q,do_unlink=True) for q in list(D.objects) if q.name=='large_iron_gate']; J.append((norm(g,2.75,16.1+o),'#1f5f45')); hang(16.1+o,2.0,3.55)
    J.append((norm(radiator(),1.0,19.0+o,0,3.45),'#383e42')); hang(19.0+o,.5,3.45); J.append((norm(radiator(7),1.0,20.0+o,0,3.45),'#383e42')); hang(20.0+o,.3,3.45)
    J.append((norm(bike(),.78,21.7+o,0,3.55),'#e75b12')); hook(21.45+o,3.47); hook(21.95+o,3.50); J.append((norm(bike(),.78,22.95+o,0,3.30),'#2a78b8')); hook(22.70+o,3.21); hook(23.20+o,3.25)
    J.append((norm(monkey(),1.85,25.9+o,0,3.75),'#2a78b8')); hang(25.9+o,2.2,3.75)
def coat(c,r=.24): m=Mat('coat'); m.set(Base_Color=srgb(c),Roughness=r); m.bump(m.noise(120,2,.4),.05,.003); return m.m
hk=Mat('hook'); hk.set(Base_Color=srgb('#50585a'),Metallic=.9,Roughness=.4)
rm=Mat('old'); a_,b_=Scan(rm,tex('rusty_metal_04',RES),1.0),Scan(rm,tex('rusty_metal_05',RES),.9); f=rm.ramp(rm.noise(.9,3,.5),[(.38,(0,0,0)),(.6,(1,1,1))]); rm.set(Base_Color=rm.mix(f,a_.map('Color',True),b_.map('Color',True)),Roughness=a_.map('Roughness')); rm.bump(a_.map('Displacement'),.9,.004)
sm=Mat('steel'); sm.set(Base_Color=sm.ramp(sm.noise(1.6,4,.5),[(.3,srgb('#9da2a3')),(.7,srgb('#c3c7c7'))]),Metallic=.85,Roughness=.58); sm.bump(sm.noise(260,4,.75),.4,.002)
for obs,c in J: paint_all(obs,hk.m if c is None else {'old':rm.m,'steel':sm.m}.get(STATE) or coat(c))
bg=s.world.node_tree.nodes['Background']; Xm=TW/2
if STATE=='hot':
    bg.inputs[0].default_value=(1,.42,.14,1); bg.inputs[1].default_value=.10
    for y,p in((2.4,620),(-1.6,300)): light((Xm,y,1.1),(Xm,0,2.4),TW+6,p,(1,.40,.12),size_y=2.6)
    light((Xm,.2,.05),(Xm,0,3),TW+6,520,(1,.55,.24),size_y=1.0)
else:
    bg.inputs[0].default_value=(.42,.52,.70,1); bg.inputs[1].default_value=float(E('AMB','.30')); light((Xm-4,-2.4,7.2),(Xm,0,2.2),TW+4,float(E('KEY','620')),(1,.90,.76),size_y=1.6); light((Xm+5,3.6,5.4),(Xm,0,2.4),TW+4,float(E('RIM','420')),(.80,.90,1),size_y=1.2); light((Xm,-8,1.2),(Xm,0,2),TW+4,float(E('FILL','120')),(.85,.92,1),size_y=2)
for l in D.objects:
    if l.type=='LIGHT': l.visible_camera=False
TL=math.radians(8); cz=2.30; cam=camera((Xm,-60*math.cos(TL),cz+60*math.sin(TL)),(Xm,0,cz),50,None,None,TW); cam.data.clip_end=300; os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh(); t0=time.time(); render(f'{out}-{STATE}{PART}.png'); print(STATE,PART,'seconds',round(time.time()-t0),flush=True)
