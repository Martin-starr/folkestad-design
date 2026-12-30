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
def hook(x,top,k=1.0):      # a wire with a proper hook, its bowl right where the thing hangs
    P=[(x,0,TOPZ+.02),(x,0,top+.21*k),(x-.012*k,0,top+.165*k),(x-.040*k,0,top+.12*k)]+[(x-.050*k*math.cos(t),0,top+.055*k-.055*k*math.sin(t)) for t in np.linspace(-.25,math.pi+.15,22)]+[(x+.062*k,0,top+.095*k)]; J.append(([tube(P,.0095*k)],None))
def hang(x,w,top=3.86,wire=True):
    for q in(-w/2,w/2): hook(x+q,top)
def hangon(objs,*xs):      # an eye is welded on top of the thing, and the hook goes through the eye
    from mathutils.bvhtree import BVHTree
    refresh(); dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[]
    for q in objs:
        e=q.evaluated_get(dg); me=e.to_mesh(); k=len(V); V+=[tuple(q.matrix_world@v.co) for v in me.vertices]; F+=[tuple(k+i for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    T=BVHTree.FromPolygons(V,F); out=[]
    for x in xs:
        best=None
        for y in np.linspace(-.5,.5,41):
            h=T.ray_cast(Vector((x,float(y),9)),Vector((0,0,-1)))
            if h[0] is not None and (best is None or h[0].z>best.z+.004): best=h[0]
        if best is None: print('nothing to hang on at',x); continue
        R0,rt=.034,.0085; c=best.z-.007+R0; e=tube([(x,best.y+R0*math.cos(a),c+R0*math.sin(a)) for a in np.linspace(0,2*math.pi,40)],rt); out.append(e); hook(x,best.z+.044)
    return out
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
def spline(P,n=10):
    P=[Vector((*p,0)) for p in P]; o=[]; N=len(P)
    for i in range(N):
        a,b,c,d=P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]
        for k in range(n): t=k/n; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o
def dog():      # cut out of 10 mm plate, the way garden dogs are
    B=[(-1.00,.575),(-.93,.625),(-.82,.665),(-.735,.745),(-.66,.80),(-.56,.805),(-.475,.755),(-.40,.665),(-.24,.605),(0,.585),(.30,.585),(.56,.585),(.70,.560),(.775,.565),(.87,.655),(.965,.80),(1.055,.93),(1.085,.915),(1.035,.75),(.945,.585),(.855,.46),(.835,.35),(.855,.20),(.835,.085),(.87,.035),(.845,.0),(.66,.0),(.675,.085),(.655,.19),(.575,.265),(.36,.265),(.06,.245),(-.20,.225),(-.295,.18),(-.30,.085),(-.265,.035),(-.29,.0),(-.475,.0),(-.465,.085),(-.485,.21),(-.545,.33),(-.625,.44),(-.70,.485),(-.83,.485),(-.955,.505),(-1.005,.535)]
    def plate(P,y,t,nm):
        n=len(P); V=[(p.x,y,p.y) for p in P]+[(p.x,y+t,p.y) for p in P]; o=mesh(nm,V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]); bv=o.modifiers.new('b','BEVEL'); bv.width=.004; bv.segments=2; bv.limit_method='ANGLE'; return o
    body=plate(spline(B),-.009,.018,'dog'); ear=plate(spline([(-.60,.775),(-.52,.765),(-.455,.665),(-.435,.535),(-.485,.445),(-.555,.470),(-.600,.575),(-.625,.695)]),-.040,.014,'ear'); eye=cyl((-.735,-.012,.690),.021,.012,None,(math.pi/2,0,0),28,0,'eye'); refresh(); return [body,ear],[eye]
def wing(L=4.3):      # an outer wing panel: ribs, a line of rivets on each, the gap round the aileron
    n,m=90,64; V=[];F=[]
    prof=[(1-math.cos(t))/2 for t in np.linspace(0,math.pi,m//2+1)]; th=lambda q:.60*(.2969*math.sqrt(q)-.126*q-.3516*q*q+.2843*q**3-.1036*q**4)*1.05
    for i in range(n+1):
        u=i/n; tip=max(0,(u-.90)/.10); c=(.98-.40*u)*math.sqrt(max(.0009,1-tip**2.2)); z0=.98-.10*u-(.98-.10*u-.52)*(1-math.sqrt(max(.0009,1-tip**2.2)))*.6; ring=[(q,th(q)) for q in prof]+[(q,-th(q)) for q in prof[-2:0:-1]]
        for q,y in ring: V.append((u*L-L/2,-y*c*.55,z0-q*c))
    k=len(ring)
    for i in range(n):
        for j in range(k): F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    F+=[tuple(range(k))[::-1],tuple(n*k+j for j in range(k))]; o=mesh('wing',V,F); [setattr(p,'use_smooth',True) for p in o.data.polygons]; dt=[]; dk_=[]
    surf=lambda u,q:(u*L-L/2,-th(q)*(.98-.40*u)*.55,(.98-.10*u)-q*(.98-.40*u))
    for rb in np.linspace(.03,.88,10):
        for q in np.linspace(.05,.93,24): x_,y_,z_=surf(rb,q); dt.append(cyl((x_,y_-.001,z_),.0052,.004,None,(math.pi/2,0,0),10,0,'rv'))
    for q in(.28,.66):
        for u in np.linspace(.02,.88,70): x_,y_,z_=surf(u,q); dt.append(cyl((x_,y_-.001,z_),.0042,.004,None,(math.pi/2,0,0),8,0,'rv'))
    gp=lambda P:tube([(x_,y_-.0005,z_) for x_,y_,z_ in P],.0045)
    dk_+=[gp([surf(u,.735) for u in np.linspace(.44,.86,30)]),gp([surf(.44,q) for q in np.linspace(.735,.995,10)]),gp([surf(.86,q) for q in np.linspace(.735,.995,10)])]; refresh(); return [join([o]+dt,'wing')],dk_
def beam(L=8.0):
    h,w,t=.62,.26,.018; o=[box(-L/2,-w/2,0,L,w,t,None,.002,'fl'),box(-L/2,-w/2,h-t,L,w,t,None,.002,'fl'),box(-L/2,-.006,t,L,.012,h-2*t,None,0,'web')]
    for i in range(9): x_=-L/2+.02+i*(L-.04)/8; o.append(box(x_-.007,-w/2+.01,t,.014,w-.02,h-2*t,None,0,'stiff'))
    for s_ in(-1,1): o.append(box(s_*(L/2+.012)-.012,-w/2-.05,-.05,.024,w+.10,h+.10,None,.003,'end')); o+=[cyl((s_*(L/2+.03),yy,zz),.020,.03,None,(0,math.pi/2,0),6,0,'bolt') for yy in(-.13,.13) for zz in(.02,.22,.42,.60)]
    refresh(); return [join(o,'beam')]
def wrap(obs):      # bubble wrap and tape
    dg=bpy.context.evaluated_depsgraph_get(); vs=[];fs=[]
    for o in obs: e=o.evaluated_get(dg); me=e.to_mesh(); k=len(vs); vs+=[tuple(o.matrix_world@v.co) for v in me.vertices]; fs+=[tuple(k+i for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    o=mesh('wrap',vs,fs); r_=o.modifiers.new('r','REMESH'); r_.mode='VOXEL'; r_.voxel_size=.034; d_=o.modifiers.new('d','DISPLACE'); d_.strength=.10; d_.mid_level=0; s_=o.modifiers.new('s','SMOOTH'); s_.factor=.6; s_.iterations=34; r2=o.modifiers.new('r2','REMESH'); r2.mode='VOXEL'; r2.voxel_size=.024; r2.use_smooth_shade=True; s2=o.modifiers.new('s2','SMOOTH'); s2.factor=.5; s2.iterations=6
    tx=D.textures.new('cr','CLOUDS'); tx.noise_scale=.16; tx.noise_depth=2; d2=o.modifiers.new('d2','DISPLACE'); d2.texture=tx; d2.strength=.05; d2.mid_level=.5; return o
def wrapmat():
    m=Mat('bub'); t=m.t; t.nodes.remove(m.b); vo=t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=13; vo.inputs['Randomness'].default_value=.18; t.links.new(m.c.outputs['Object'],vo.inputs['Vector']); dome=m.ramp(vo.outputs[0],[(.0,(1,1,1)),(.42,(.55,.55,.55)),(.56,(0,0,0))]); bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.02; bp.inputs['Strength'].default_value=1; t.links.new(dome,bp.inputs['Height'])
    tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.95,.97,1); df=t.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(.86,.90,.94,1); gl=t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.16; gl.inputs[0].default_value=(1,1,1,1); lw=t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42
    for q in(df,gl,lw): t.links.new(bp.outputs[0],q.inputs['Normal'])
    a=t.nodes.new('ShaderNodeMixShader'); t.links.new(m.math('ADD',.20,m.math('MULTIPLY',lw.outputs['Facing'],.55)),a.inputs[0]); t.links.new(tr.outputs[0],a.inputs[1]); t.links.new(df.outputs[0],a.inputs[2]); b=t.nodes.new('ShaderNodeMixShader'); t.links.new(m.math('ADD',.07,m.math('MULTIPLY',lw.outputs['Fresnel'],.55)),b.inputs[0]); t.links.new(a.outputs[0],b.inputs[1]); t.links.new(gl.outputs[0],b.inputs[2])
    sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(m.c.outputs['Object'],sp.inputs[0]); k=0.0      # brown tape, four times round
    for nx,nz,d_ in TAPE: k=m.math('MAXIMUM',k,m.math('LESS_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',m.math('ADD',m.math('MULTIPLY',sp.outputs[0],nx),m.math('MULTIPLY',sp.outputs[2],nz)),d_)),.034))
    tp=t.nodes.new('ShaderNodeBsdfPrincipled'); tp.inputs['Base Color'].default_value=(*srgb('#b98a52'),1); tp.inputs['Roughness'].default_value=.22; c_=t.nodes.new('ShaderNodeMixShader'); t.links.new(k,c_.inputs[0]); t.links.new(b.outputs[0],c_.inputs[1]); t.links.new(tp.outputs[0],c_.inputs[2]); t.links.new(c_.outputs[0],[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m.m
def glyph(ch,depth,off=0,y=0,bev=.010):      # one letter or shape out of a real typeface, standing up, facing us
    c=D.curves.new('g','FONT'); c.font=D.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sofia900.ttf')); c.body=ch; c.size=1.9; c.extrude=depth/2; c.bevel_depth=bev; c.bevel_resolution=3; c.offset=off; c.resolution_u=24; o=D.objects.new('g',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0); refresh(); dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); q=D.objects.new('gl',me); bpy.context.collection.objects.link(q); D.objects.remove(o,do_unlink=True); return q
def outline(ch,h=1.9,inset=0):      # the letter's own outline, and the same drawn a little further in
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from shapely.geometry import Polygon
    f=TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sofia900.ttf')); gs=f.getGlyphSet(); pn=DecomposingRecordingPen(gs); gs[f.getBestCmap()[ord(ch)]].draw(pn); P=[]
    for op,a in pn.value:
        if op in('moveTo','lineTo'): P.append(a[0])
        elif op=='qCurveTo':
            q=list(a); s0=P[-1]
            for i in range(len(q)-1):
                c=q[i]; e=q[i+1] if i==len(q)-2 else ((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)
                for k in range(1,15): t=k/14; P.append(tuple((1-t)**2*s0[j]+2*t*(1-t)*c[j]+t*t*e[j] for j in(0,1)))
                s0=e
        elif op=='closePath': break
    g=Polygon(P).buffer(0); a,b,c,d=g.bounds; k=h/(d-b); g=Polygon([((x_-a)*k,(z_-b)*k) for x_,z_ in g.exterior.coords]); g=g.buffer(-inset,join_style=2,mitre_limit=3) if inset else g; Q=list(g.simplify(.0006).exterior.coords)[:-1]; return Q
def words(t,cx,z0,size,y):      # letters standing on a sign: middle, bottom line, size, how far out
    cu=D.curves.new('w','FONT'); cu.body=t; cu.font=D.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sofia900.ttf')); cu.size=size; cu.extrude=.007; cu.bevel_depth=.0015; cu.align_x='CENTER'; cu.space_character=1.04; q=D.objects.new('w',cu); bpy.context.collection.objects.link(q); bpy.context.view_layer.update(); me=D.meshes.new_from_object(q); D.objects.remove(q); print('words',max(v.co.x for v in me.vertices)*2,max(v.co.y for v in me.vertices))
    for v in me.vertices: v.co=(v.co.x+cx,y-v.co.z,v.co.y+z0)
    me.flip_normals(); o=D.objects.new('words',me); bpy.context.collection.objects.link(o); return o
def flat(P,y,t,nm,bev=.012):      # a shape cut out of thick plate
    n=len(P); V=[(a,y,b) for a,b in P]+[(a,y+t,b) for a,b in P]; o=mesh(nm,V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]); [setattr(q,'use_smooth',True) for q in o.data.polygons]; o.data.set_sharp_from_angle(angle=math.radians(32)); bv=o.modifiers.new('b','BEVEL'); bv.width=bev; bv.segments=3; bv.limit_method='ANGLE'; bv.angle_limit=math.radians(40); return o
def theatre():      # an H the way theatres had them: a deep tray with a row of bulbs in it
    h,w,st,d,t=1.9,1.56,.46,.20,.014; a,b=w/2,w/2-st; c0,c1=h/2-st/2,h/2+st/2; P=[(-a,0),(-b,0),(-b,c0),(b,c0),(b,0),(a,0),(a,h),(b,h),(b,c1),(-b,c1),(-b,h),(-a,h)]; n=len(P); rim=[]
    back=flat(P,d-.012,.012,'back',.002)
    for i in range(n): (x0,z0),(x1,z1)=P[i],P[(i+1)%n]; X0,X1=sorted((x0,x1)); Z0,Z1=sorted((z0,z1)); rim.append(box(X0-t/2,0,Z0-t/2,X1-X0+t,d,Z1-Z0+t,None,.003,'rim'))
    B=[];C=[]; m=(a+b)/2
    pts=[(s_*m,.17+i*.195) for s_ in(-1,1) for i in range(9)]+[(k*.195-.195,h/2) for k in range(3)]
    for x_,z_ in pts:
        g=ball((x_,.070,z_),.052); B.append(g); C.append(cyl((x_,.15,z_),.030,.09,None,(math.pi/2,0,0),24,.004))
    refresh(); return back,rim,B,C
def ball(c,r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=r,location=c); o=bpy.context.object; [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
ARROW=[(-1.10,.36),(.18,.36),(.18,.02),(1.10,.62),(.18,1.22),(.18,.88),(-1.10,.88)]; ARROWI=[(-1.02,.44),(.26,.44),(.26,.168),(.953,.62),(.26,1.072),(.26,.80),(-1.02,.80)]
ITEM=E('ITEM'); DARK=[]; WR=None; BULB=[]; IN=[]; UNI=E('UNI','#dc3f88')
X=lambda x:x      # x along the line, first out is at the right
def horse(x_,h_=2.52,top=3.40):
    h=unicorn(); a,b=bounds([h]); hz=[horn((-.0445,-.0115,.1985),(-.0865,-.0160,.2415),r=.0044)]; o=norm([h]+hz,h_,x_,float(E('HR','180')),top); J.append((o+hangon(o,x_+.09,x_-.60),UNI)); return o
if ITEM:      # one thing alone on its hook, for the list
    PART=ITEM; Z={'unicorn':(3.3,4.4),'slide':(4.0,4.3),'wing':(5.0,2.6),'beam':(8.8,2.4),'dog':(2.9,2.6),'hook':(1.4,1.8),'aitch':(3.3,3.3),'gee':(3.3,3.3),'arrow':(3.0,2.6)}[ITEM]; TW=Z[0]; HT=Z[1]; W=1500; H=round(W*HT/TW); s.render.resolution_x=int(W*S); s.render.resolution_y=int(H*S); xm=TW/2
    if ITEM=='unicorn': horse(xm)
    if ITEM=='slide': q_=norm(slide(),2.55,xm,20); J.append((q_+hangon(q_,xm,xm+.87),'#c1121c'))
    if ITEM=='wing': w_,dk_=wing(); q_=norm(w_+dk_,1.02,xm,0,3.4); J.append((q_+hangon(w_,xm-1.35,xm+1.0),'#c1121c')); DARK+=dk_
    if ITEM=='beam': q_=norm(beam(),.72,xm,0,3.4); J.append((q_+hangon(q_,xm-2.6,xm+2.6),'#2a78b8'))
    if ITEM=='dog': d_,ey=dog(); q_=norm(d_+ey,1.16,xm,0,3.4); J.append((q_+hangon(d_,xm+.42,xm-.60),'#f3a505')); DARK+=ey
    if ITEM=='hook': hook(xm,3.3,2.2)
    if ITEM=='aitch':
        bk,rm_,BULB,sk=theatre(); norm([bk]+rm_+BULB+sk,1.92,xm,float(E('TR','-14')),3.38); J+=[(rm_+hangon(rm_,xm-.53,xm+.53),'#b3121d'),([bk]+sk,'#efe6d2')]
    if ITEM=='gee': g0,g1=flat(outline('G'),-.10,.20,'gb',.014),flat(outline('G',inset=.058),-.115,.03,'gi',.004); norm([g0,g1],1.98,xm,float(E('TR','-14')),3.38); J+=[([g0]+hangon([g0],xm+.02),'#0b5a3a'),([g1],'#fff4dc')]
    if ITEM=='arrow': g0,g1=flat(ARROW,-.06,.16,'a0'),flat(ARROWI,-.085,.03,'a1',.004); g2=words('ENTRANCE',-.20,.525,.35,-.092); norm([g0,g1,g2],1.26,xm,float(E('TR','-12')),3.32); J+=[([g0]+hangon([g0],xm-.92,xm-.10),'#1d6fb8'),([g1],'#fff4dc'),([g2],'#1d6fb8')]
elif PART==0:
    for i in range(3): q_=norm(bollard(),1.12,3.9+i*.52,0,3.36); J.append((q_+hangon(q_,3.9+i*.52),'#0e0e10' if i!=1 else '#f3a505'))
    d_,ey=dog(); q_=norm(d_+ey,1.10,7.35,0,3.38); J.append((q_+hangon(d_,7.75,6.78),'#f3a505')); DARK+=ey
    U=horse(11.1)
    if STATE=='wrap': refresh(); WR=wrap(U)
else:
    o=-14; w_,dk_=wing(); q_=norm(w_+dk_,1.02,16.42+o,0,3.38); J.append((q_+hangon(w_,15.1+o,17.4+o),'#c1121c')); DARK+=dk_
    q_=norm(radiator(),1.0,19.55+o,0,3.40); J.append((q_+hangon(q_,19.30+o,19.80+o),'#383e42')); q_=norm(radiator(7),1.0,20.55+o,0,3.40); J.append((q_+hangon(q_,20.40+o,20.70+o),'#383e42')); q_=norm(slide(),2.55,23.2+o,20,3.80); J.append((q_+hangon(q_,23.2+o,24.07+o),'#2a78b8'))
def coat(c,r=.24): m=Mat('coat'); m.set(Base_Color=srgb(c),Roughness=r); m.bump(m.math('ADD',m.math('MULTIPLY',m.noise(34,3,.5),.75),m.math('MULTIPLY',m.noise(210,2,.5),.25)),.16,.0045); return m.m
hk=Mat('hook'); hk.set(Base_Color=srgb('#50585a'),Metallic=.9,Roughness=.4)
rm=Mat('old'); a_,b_=Scan(rm,tex('rusty_metal_04',RES),1.0),Scan(rm,tex('rusty_metal_05',RES),.9); f=rm.ramp(rm.noise(.9,3,.5),[(.38,(0,0,0)),(.6,(1,1,1))]); rm.set(Base_Color=rm.mix(f,a_.map('Color',True),b_.map('Color',True)),Roughness=a_.map('Roughness')); rm.bump(a_.map('Displacement'),.9,.004)
sm=Mat('steel'); sm.set(Base_Color=sm.ramp(sm.noise(1.6,4,.5),[(.3,srgb('#9da2a3')),(.7,srgb('#c3c7c7'))]),Metallic=.85,Roughness=.58); sm.bump(sm.noise(260,4,.75),.4,.002)
dm=Mat('gap'); dm.set(Base_Color=(.01,.01,.012),Roughness=.8)
for obs,c in J: paint_all(obs,hk.m if c is None else {'old':rm.m,'steel':sm.m}.get(STATE) or coat(c))
if DARK: paint_all(DARK,dm.m)
if BULB:
    em=Mat('bulb'); em.set(Base_Color=(1,.86,.62),Roughness=.2,Emission_Color=(1,.60,.24),Emission_Strength=float(E('GLOW','9'))); paint_all(BULB,em.m)
if WR:
    a,b=bounds([WR]); cx,cz_=(a.x+b.x)/2,(a.z+b.z)/2; TAPE=[(1,.35,cx+.35*cz_-.34),(1,-.55,cx-.55*cz_+.30),(.25,1,.25*cx+cz_+.10),(.3,1,.3*cx+cz_-.62)]; paint_all([WR],wrapmat()); s.cycles.transparent_max_bounces=24
bg=s.world.node_tree.nodes['Background']; Xm=TW/2
if STATE=='hot':
    bg.inputs[0].default_value=(1,.42,.14,1); bg.inputs[1].default_value=.10
    for y,p in((2.4,620),(-1.6,300)): light((Xm,y,1.1),(Xm,0,2.4),TW+6,p,(1,.40,.12),size_y=2.6)
    light((Xm,.2,.05),(Xm,0,3),TW+6,520,(1,.55,.24),size_y=1.0)
else:
    bg.inputs[0].default_value=(.42,.52,.70,1); bg.inputs[1].default_value=float(E('AMB','.30')); light((Xm-4,-2.4,7.2),(Xm,0,2.2),TW+4,float(E('KEY','620')),(1,.90,.76),size_y=1.6); light((Xm+5,3.6,5.4),(Xm,0,2.4),TW+4,float(E('RIM','420')),(.80,.90,1),size_y=1.2); light((Xm,-8,1.2),(Xm,0,2),TW+4,float(E('FILL','120')),(.85,.92,1),size_y=2)
for l in D.objects:
    if l.type=='LIGHT': l.visible_camera=False
TL=math.radians(8); cz=2.30 if not ITEM else 4.52-HT/2; cam=camera((Xm,-60*math.cos(TL),cz+60*math.sin(TL)),(Xm,0,cz),50,None,None,TW); cam.data.clip_end=300; os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh(); t0=time.time(); render(f'{out}-{STATE}{PART}.png'); print(STATE,PART,'seconds',round(time.time()-t0),flush=True)
