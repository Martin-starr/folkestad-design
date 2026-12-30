"""Sure Powder: five panels after the tests they list themselves. Cut in a grid, bent over a cone, hit with a ball, drilled, scratched to the metal. 1 unit = 100 mm.
   WHAT=white,black   PORTRAIT=1"""
from ukit import *
import bmesh
S=float(E('S','.25')); SPP=int(E('SPP','24')); por=bool(E('PORTRAIT')); out=E('OUT','out/sp3'); W,H=((1240,2800) if por else (2400,1500)); R=random.Random(5)
s=reset(int(W*S),int(H*S),SPP,'AgX'); s.render.film_transparent=False; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=3; s.cycles.sample_clamp_indirect=5; photo.look(lk='AgX - Medium High Contrast',exp=float(E('EXP','0')))
CO=[]; T=.012 if not E('CLOSE') else .008      # close up it is what it is in real life: sheet, not board
def coat(v,kind):
    """Colour everywhere, bright metal where the test went through."""
    m=Mat('coat'); sp=m.t.nodes.new('ShaderNodeSeparateXYZ'); uv=m.t.nodes.new('ShaderNodeUVMap'); m.t.links.new(uv.outputs[0],sp.inputs[0]); x,y=sp.outputs[0],sp.outputs[1]; M=m.math; wob=M('SUBTRACT',m.noise(16,3,.6),.5); wid=M('ADD',.62,M('MULTIPLY',m.noise(110,3,.75),.95)); line=lambda e,w:M('LESS_THAN',M('ABSOLUTE',e),w); k=0.0; br=0.0
    if kind=='cut':      # six cuts each way, 3 mm apart, then dragged along with a blade
        for a,b in((x,y),(y,x)):
            f=M('SUBTRACT',M('FRACT',M('ADD',M('DIVIDE',a,.05),.5)),.5); f=M('ADD',f,M('MULTIPLY',wob,.10)); en_=M('MULTIPLY',line(a,.140),line(M('ADD',b,M('MULTIPLY',wob,.05)),.205)); q=M('MULTIPLY',line(f,M('MULTIPLY',wid,.052)),en_); k=M('MAXIMUM',k,q); br=M('MAXIMUM',br,M('MULTIPLY',line(M('SUBTRACT',f,.10),.05),en_))
    if kind=='scratch':
        for sg in(1,-1): e_=M('ADD',M('SUBTRACT',y,M('MULTIPLY',x,1.38*sg)),M('MULTIPLY',wob,.010)); k=M('MAXIMUM',k,M('MULTIPLY',line(e_,M('MULTIPLY',wid,.0082)),line(x,.32))); br=M('MAXIMUM',br,M('MULTIPLY',line(M('SUBTRACT',e_,.0135),.0055),line(x,.32)))
    if kind=='drill': d=M('SQRT',M('ADD',M('MULTIPLY',x,x),M('MULTIPLY',y,y))); k=M('LESS_THAN',d,.128 if not E('CLOSE') else .1055)
    salt=0.0
    if kind=='scratch' and E('CLOSE'):      # after the salt: a crust along the cross, and the rims of drops that dried
        dl=None
        for sg in(1,-1): q=M('DIVIDE',M('ABSOLUTE',M('ADD',M('SUBTRACT',y,M('MULTIPLY',x,1.38*sg)),M('MULTIPLY',wob,.010))),1.704); dl=q if dl is None else M('MINIMUM',dl,q)
        out_=M('GREATER_THAN',M('ABSOLUTE',x),.33); salt=M('MULTIPLY',M('LESS_THAN',M('ADD',M('DIVIDE',dl,.052),M('MULTIPLY',m.noise(46,6,.74),1.75)),.93),M('SUBTRACT',1.0,out_)); vd=m.voro(17); vd2=m.voro(37); blot=M('LESS_THAN',m.noise(5.2,3,.6),.44)
        wv_=M('MULTIPLY',M('SUBTRACT',m.noise(24,3,.6),.5),.34); ring=M('MAXIMUM',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',M('ADD',vd,wv_),.30)),.017),M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',M('ADD',vd2,wv_),.24)),.022)); salt=M('MAXIMUM',salt,M('MULTIPLY',M('MULTIPLY',ring,blot),M('MULTIPLY',m.noise(60,3,.7),.50)))
    shade=M('SUBTRACT',1.0,M('MULTIPLY',m.noise(240,2,.7),.35)); mt=m.t.nodes.new('ShaderNodeVectorMath'); mt.operation='SCALE'; mt.inputs[0].default_value=srgb('#dfe2e2'); m.t.links.new(shade,mt.inputs['Scale']); col=m.mix(k,(v,v,v),mt.outputs[0]); col=m.mix(salt,col,(.82,.84,.85)) if salt else col; m.set(Base_Color=col,Roughness=photo.mixf(m,k,float(E('CR','.34')),.30) if k else float(E('CR','.34')),Metallic=k); h=M('ADD',M('MULTIPLY',m.noise(9,2,.5),.25),M('ADD',M('MULTIPLY',k,-3.0) if k else 0.0,M('MULTIPLY',br,1.6) if br else 0.0)); m.bump(h,.35,.004); return m.m
def panel(kind,x,y,rot,z=0,fn=None,hole=None):
    """1.0 x 1.5 with round corners and the hole it hung from. fn(u,v)->x,y,z of the mid surface, u across, v along, both from the middle."""
    nu,nv=(150,220) if fn or hole else (60,90); fn=fn or (lambda u,v:(u,v,0)); V=[];U=[];F=[]; rc=.06 if not E('CLOSE') else .018; idx={}
    def inside(u,v): 
        a,b=abs(u)-(.5-rc),abs(v)-(.75-rc); return not(a>0 and b>0 and a*a+b*b>rc*rc) and math.hypot(u,v-.655)>.034 and not(hole and math.hypot(u,v)<hole)
    gu=[-.5+i/nu for i in range(nu+1)]; gv=[-.75+1.5*j/nv for j in range(nv+1)]
    bm=bmesh.new(); vs=[[bm.verts.new((u,v,0)) for u in gu] for v in gv]; 
    for j in range(nv):
        for i in range(nu): bm.faces.new((vs[j][i],vs[j][i+1],vs[j+1][i+1],vs[j+1][i]))
    # cut the outline exactly: corners, hang hole, drill hole
    def ring(cx,cy,r,n=72): return [(cx+r*math.cos(a/n*2*math.pi),cy+r*math.sin(a/n*2*math.pi)) for a in range(n)]
    for f in list(bm.faces):
        c=f.calc_center_median()
        if not inside(c.x,c.y): bm.faces.remove(f)
    for v in list(bm.verts):
        if not v.link_faces: bm.verts.remove(v); continue
        if any(e.is_boundary for e in v.link_edges):      # pull the stairs of the edge onto the true curve
            u_,v_=v.co.x,v.co.y; a,b=abs(u_)-(.5-rc),abs(v_)-(.75-rc)
            if a>0 and b>0: q=math.hypot(a,b); v.co.x=math.copysign(.5-rc+a/q*rc,u_); v.co.y=math.copysign(.75-rc+b/q*rc,v_)
            elif math.hypot(u_,v_-.655)<.06: q=math.hypot(u_,v_-.655) or 1; v.co.x=u_/q*.034; v.co.y=.655+(v_-.655)/q*.034
            elif hole and math.hypot(u_,v_)<hole*1.5: q=math.hypot(u_,v_) or 1; v.co.x=u_/q*hole; v.co.y=v_/q*hole
    uvl=bm.loops.layers.uv.new('uv')
    for f in bm.faces:
        for l in f.loops: l[uvl].uv=(l.vert.co.x,l.vert.co.y)
    for v in bm.verts: v.co=Vector(fn(v.co.x,v.co.y))
    me=D.meshes.new(kind); bm.to_mesh(me); bm.free(); o=D.objects.new(kind,me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    so=o.modifiers.new('s','SOLIDIFY'); so.thickness=T; so.offset=1; so.material_offset_rim=1 if E('CLOSE') else 0; o.location=(x,y,z); o.rotation_euler=(0,0,math.radians(rot)); CO.append((o,kind)); return o
def cone(u,v):      # bent over a cone, the coat on the outside where it has to stretch; it stands on its own four corners
    r=.035+(u+.5)*.27; h=math.radians(62); q=abs(v); sg=1 if v>=0 else -1; dr=lambda r:r-r*math.cos(h)+(.75-r*h)*math.sin(h); f=q/r
    if f<h: y,z=r*math.sin(f),-(r-r*math.cos(f))
    else: d_=q-r*h; y,z=r*math.sin(h)+d_*math.cos(h),-(r-r*math.cos(h))-d_*math.sin(h)
    return (u,y*sg,z+dr(r))
def dent(u,v):      # it rests on the bump under it and on its far edge
    d=math.hypot(u,v+.05); r=.155; h=.062; return (u,v,(.75-v)*.0775-h*(math.exp(-(d/r)**2*1.9))+.008*math.exp(-((d-.26)/.08)**2))
L=[('cut',-3.02,.10,5),('bend',-1.50,-.06,-9),('hit',.02,.14,3),('drill',1.55,-.12,-6),('scratch',3.06,.12,4)] if not por else [('cut',-.76,2.10,5),('hit',.76,2.20,-4),('bend',-.74,.02,-6),('drill',.78,.12,5),('scratch',-.70,-1.96,-5)]
ONE=E('CLOSE')      # one panel by itself, near, on a dark bench
if ONE: L=[(ONE,0,0,dict(cut=-13,bend=24,hit=12,drill=-11,scratch=15)[ONE])]
P={k:(x,y,r) for k,x,y,r in L}
for k in('cut','bend','hit','drill','scratch'): P.setdefault(k,(99,99,0))
for k,x,y,r in L: panel(k,x,y,r,.006 if k!='hit' else .004,dict(bend=cone,hit=dent).get(k),hole=.10 if k=='drill' else None)
bench=Mat('bench'); n=bench.noise(1.1,4,.5); n2=bench.noise(70,4,.7); bench.set(Base_Color=bench.ramp(bench.math('ADD',bench.math('MULTIPLY',n,.7),bench.math('MULTIPLY',n2,.3)),[(.3,srgb(E('B1','#d3d7d8'))),(.7,srgb(E('B2','#e3e6e6')))] if not E('CLOSE') else [(.3,srgb('#26292b')),(.7,srgb('#31353a'))]),Roughness=.62); bench.bump(n2,.10,.004); box(-30,-30,-1,60,60,1,bench.m,0,'bench')
st=Mat('ball'); st.set(Base_Color=srgb('#c9ced0'),Metallic=1.0,Roughness=.10); st.bump(st.noise(40,3,.6),.02,.002)
def ball(x,y,r): bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=r,location=(x,y,r)); o=bpy.context.object; o.data.materials.append(st.m); [setattr(p,'use_smooth',True) for p in o.data.polygons]
hx,hy,hr=P['hit']; ball(hx+(.72 if not por else -.74),hy-(.66 if not por else .70),.13) if not ONE else (ball(-.12,-.60,.13) if ONE=='hit' else None)
def curl(x,y,a,turns,r0,mat,rs=R):      # a chip from the drill: a thin ribbon wound into a spiral
    n=int(turns*40); v=[];f=[]; w=.040; ph=rs.uniform(0,6.28)
    for i in range(n+1):
        t=i/40*2*math.pi; r=r0*(1-.34*i/n)*(1+.05*math.sin(i*.23+ph)); c=Vector((i/n*turns*.056,r*math.cos(t),r*math.sin(t)+r0)); d=Vector((w,0,0))*(.80+.10*math.sin(i*.21+ph)+.05*math.sin(i*1.7))*min(1,.25+i/9,.25+(n-i)/7); v+=[tuple(c-d/2),tuple(c+d/2)]
        if i: k=2*i; f.append((k-2,k-1,k+1,k))
    o=mesh('curl',v,f,mat); o.rotation_euler=(0,0,a); o.location=(x,y,.004); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.0025; [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
al=Mat('al'); al.set(Base_Color=srgb('#d9dcdc'),Metallic=1.0,Roughness=.28); dx,dy,dr=P['drill']
for i in range(9): a=R.uniform(0,6.28); q=R.uniform(.16,.44); o=curl(dx+math.cos(a)*q,dy+math.sin(a)*q*1.1-.06,R.uniform(0,6.28),R.uniform(1.2,3.6),R.uniform(.016,.034),al.m); o.location.z=.024
for i in range(5): a=R.uniform(3.6,5.6); q=R.uniform(.98,1.22); curl(dx+math.cos(a)*q*.7,dy+math.sin(a)*q,R.uniform(0,6.28),R.uniform(1.5,3.2),R.uniform(.018,.032),al.m)
from mathutils import Euler
for i in range(64):      # crumbs of metal and powder, every one its own shape, lying as they fell
    a=R.uniform(0,6.28); q=.12+.34*R.random()**1.3; n=R.randint(3,6); u=R.uniform(.004,.013); e=R.uniform(.35,.9); pts=[(u*math.cos(k/n*6.283+R.uniform(-.3,.3))*R.uniform(.7,1.2),u*e*math.sin(k/n*6.283+R.uniform(-.3,.3))*R.uniform(.7,1.2),R.uniform(-.001,.0015)) for k in range(n)]
    o=mesh('dust',pts,[tuple(range(n))],al.m); o.rotation_euler=Euler((R.uniform(-.35,.35),R.uniform(-.35,.35),R.uniform(0,6.28))); o.location=(dx+math.cos(a)*q,dy+math.sin(a)*q,.0225); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.0022
edge=Mat('edge'); edge.set(Base_Color=srgb('#d3d7d8'),Metallic=1.0,Roughness=.34)      # cut to size after coating: the edge is bare
if ONE=='scratch':      # what the salt left behind
    nr=random.Random(11); V=[];F=[]; a_=math.radians(P['scratch'][2]); ca,sa=math.cos(a_),math.sin(a_); cube=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
    for i in range(int(E('SALT','3600'))):
        if nr.random()<.66: t=nr.uniform(-.325,.325); u,v=t+nr.gauss(0,.012),t*1.38*nr.choice((1,-1))+nr.gauss(0,.012)
        else: u=nr.uniform(-.48,.48); v=.73-1.46*nr.random()**.62
        if abs(u)>.49 or abs(v)>.74: continue
        z=nr.choice((.0016,.0022,.003,.0044,.006))*nr.uniform(.7,1.25); e_=Euler((nr.uniform(0,6.3),nr.uniform(0,6.3),nr.uniform(0,6.3))) if nr.random()<.5 else Euler((0,0,nr.uniform(0,6.3))); b=len(V)
        for c in cube: q=Vector(c)*z*.5; q.x*=nr.uniform(.8,1.3); q.rotate(e_); V.append((u*ca-v*sa+q.x,u*sa+v*ca+q.y,.006+T+z*.42+q.z))
        F+=[tuple(b+k for k in f) for f in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    sm=Mat('salt'); sm.set(Base_Color=(.90,.92,.93),Roughness=.28,Transmission_Weight=.35,IOR=1.54); mesh('salt',V,F,sm.m)
if ONE=='cut':      # and the tape that is pulled off it afterwards, with nothing on it
    tm=D.materials.new('tape'); tm.use_nodes=True; tt=tm.node_tree; tt.nodes.clear(); N=tt.nodes.new; ou=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); m2=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.955,.95,.925,1); gl_=N('ShaderNodeBsdfGlossy'); gl_.inputs['Roughness'].default_value=.10; df=N('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(.9,.9,.88,1); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=3.2; tt.links.new(lw.outputs['Facing'],pw.inputs[0]); fr=N('ShaderNodeMath'); fr.operation='MULTIPLY_ADD'; fr.inputs[1].default_value=.62; fr.inputs[2].default_value=.045; tt.links.new(pw.outputs[0],fr.inputs[0]); m2.inputs[0].default_value=float(E('HAZE','.07'))
    tt.links.new(fr.outputs[0],mx.inputs[0]); tt.links.new(tr.outputs[0],m2.inputs[1]); tt.links.new(df.outputs[0],m2.inputs[2]); tt.links.new(m2.outputs[0],mx.inputs[1]); tt.links.new(gl_.outputs[0],mx.inputs[2]); tt.links.new(mx.outputs[0],ou.inputs[0])
    a_=math.radians(P['cut'][2]+float(E('TA','-31'))); d_=Vector((math.cos(a_),math.sin(a_),0)); w_=Vector((-d_.y,d_.x,0)); n=150; L_=float(E('TL','1.16')); s0=-.40; st_=float(E('TS','.27')); th=0.0; q=Vector((s0,.0,.006+T+.0016)); V=[];F=[]; nw=10
    for i in range(n+1):
        for j in range(nw+1): V.append(tuple(d_*q.x+w_*((j/nw-.5)*.25)+Vector((0,0,q.z))))
        if i: b=(i-1)*(nw+1); F+=[(b+j+nw+1,b+j+nw+2,b+j+1,b+j) for j in range(nw)]
        ds=L_/n; x_=max(0,q.x-st_) if th==0 else 1; th+=ds/(.42-.24*min(1,max(0,(i*ds-(st_-s0))/(L_-(st_-s0))))) if i*ds>(st_-s0) else 0; q=q+Vector((math.cos(th)*ds,0,math.sin(th)*ds))
    o=mesh('tape',V,F,tm); [setattr(p_,'use_smooth',True) for p_ in o.data.polygons]
bore=cyl((dx,dy,.0),.10,.020,None,(0,0,0),72,0,'bore'); D.objects.remove(bore,do_unlink=True)
photo.hdri('kloofendal_misty_morning_puresky',float(E('SKY','.62')),float(E('ROT','120')))
l=D.lights.new('sun','SUN'); l.energy=float(E('SUN','3.4')); l.angle=math.radians(1.6); l.color=(1,.94,.86); q=D.objects.new('sun',l); q.rotation_euler=Vector([float(v) for v in E('SUND','.74,-.34,-.50').split(',')]).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(q)
if float(E('WIN','24')):
    a=D.lights.new('win','AREA'); a.shape='RECTANGLE'; a.size=float(E('WW','17')); a.size_y=float(E('WH','1.0')); a.energy=float(E('WIN','24'))*16; a.color=(1,.98,.95); wo=D.objects.new('win',a); wo.location=(float(E('WX','0')),float(E('WY','8.4')),float(E('WZ','9.5'))); wo.rotation_euler=(Vector((float(E('WX','0'))*.3,0,0))-wo.location).to_track_quat('-Z','Y').to_euler(); wo.rotation_euler.rotate_axis('Z',math.radians(float(E('WR','7')))); bpy.context.collection.objects.link(wo)
    co_=D.collections.new('lit'); [co_.objects.link(o) for o,_ in CO]; wo.light_linking.receiver_collection=co_
el=math.radians(float(E('EL','58' if not por else '66'))); d=16; ty=float(E('TY','.62' if not por else '.46')); cam=camera((0,ty-d*math.cos(el),d*math.sin(el)),(0,ty,0),float(E('LENS','67' if not por else '69')),float(E('FST','5.6')),d); cam.data.sensor_width=36; cam.data.sensor_fit='VERTICAL' if por else 'HORIZONTAL'
if ONE:
    el=math.radians(float(E('EL','46'))); d=9.0; vw=float(E('VW','2.70' if not por else '1.62')); tx,ty=(-.56,.02) if not por else (.0,.42); cam.location=(tx,ty-d*math.cos(el),d*math.sin(el)); cam.rotation_euler=(Vector((tx,ty,0))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.sensor_fit='HORIZONTAL'; cam.data.lens=36*d/vw; cam.data.dof.use_dof=True; cam.data.dof.focus_distance=d; cam.data.dof.aperture_fstop=float(E('FST','2.2'))
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); refresh()
from bpy_extras.object_utils import world_to_camera_view as wv
print('MARK',json.dumps({k:[round(c,4) for c in wv(s,cam,Vector((x,y-.98,0)))[:2]] for k,x,y,r in L})) if not ONE else None
MW={k:coat(.86,k) for k,*_ in L}; MK={k:coat(0.0,k) for k,*_ in L}
for k in E('WHAT','white').split(','):
    t0=time.time(); M=MW if k=='white' else MK
    if k.startswith('#'): M={q:coat(1,q) for q in MW}
    for o,kd in CO: o.data.materials.clear(); o.data.materials.append(M[kd]); o.data.materials.append(edge.m)
    render(f'{out}-{k}.png'); print(k,'seconds',round(time.time()-t0),flush=True)
