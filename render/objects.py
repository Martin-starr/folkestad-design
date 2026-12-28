from studio import *
import numpy as np
def join(objs,name):
    """Apply every modifier and transform, then join, so one object = one coordinate system."""
    dg=bpy.context.evaluated_depsgraph_get(); vs=[];fs=[];n=0
    for o in objs:
        ev=o.evaluated_get(dg); me=ev.to_mesh(); M=o.matrix_world
        vs+=[tuple(M@v.co) for v in me.vertices]; fs+=[tuple(i+n for i in p.vertices) for p in me.polygons]; n=len(vs); ev.to_mesh_clear()
    me=D.meshes.new(name); me.from_pydata(vs,[],fs); me.update(); out=D.objects.new(name,me); bpy.context.collection.objects.link(out)
    for o in list(objs): D.objects.remove(o,do_unlink=True)
    out.name=name
    for p in me.polygons: p.use_smooth=True
    bpy.context.view_layer.objects.active=out; out.select_set(True)
    m=out.modifiers.new('sm','NODES') if False else None
    try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    except Exception as e: print('smooth',e)
    out.select_set(False); return out
def tube(points,r,mat=None,res=6,closed=False,name='tube'):
    c=D.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True; s=c.splines.new('POLY'); s.points.add(len(points)-1)
    for i,p in enumerate(points): s.points[i].co=(*p,1)
    s.use_cyclic_u=closed; s.use_smooth=True; o=D.objects.new(name,c); bpy.context.collection.objects.link(o); return o
def refresh(): bpy.context.view_layer.update()

def make_beam(L=5.2):
    H,B,tf,tw,r=1.5,1.15,.13,.085,.09; o=[]; M=math; q=[i*M.pi/2/5 for i in range(6)]
    prof=[(-B/2,-H/2),(B/2,-H/2),(B/2,-H/2+tf)]+[(tw/2+r-r*M.sin(a),-H/2+tf+r-r*M.cos(a)) for a in q]+[(tw/2+r-r*M.cos(a),H/2-tf-r+r*M.sin(a)) for a in q]+[(B/2,H/2-tf),(B/2,H/2),(-B/2,H/2),(-B/2,H/2-tf)]+[(-tw/2-r+r*M.sin(a),H/2-tf-r+r*M.cos(a)) for a in q]+[(-tw/2-r+r*M.cos(a),-H/2+tf+r-r*M.sin(a)) for a in q]+[(-B/2,-H/2+tf)]
    b=prism('beam',prof,L,None,'x',-L/2); bevel(b,.012,2); o.append(b)
    pl=box(L/2,-B/2-.12,-H/2-.14,.12,B+.24,H+.28,None,.014,'plate'); tools=[]
    for y in(-.4,.4):
        for z in(-.56,-.19,.19,.56): t=cyl((L/2+.06,y,z),.066,.5,None,(0,math.pi/2,0),32,0,'hole'); cut(pl,t); tools.append(t)
    o.append(pl)
    for s in(-1,1): o.append(box(L/2-1.55,(tw/2 if s>0 else -B/2+.02),-H/2+tf,.075,B/2-tw/2-.02,H-2*tf,None,.01,'stiff'))
    refresh(); j=join(o,'beam')
    for t in tools: D.objects.remove(t,do_unlink=True)
    n=j.modifiers.new('n','WEIGHTED_NORMAL'); n.keep_sharp=True; n.weight=100   # the flat faces stay flat: without it the plate with its bolt holes shades like a pillow in a light that has a direction
    return j

def make_stair(H=3.5,n=15,turn=1.12,R=1.15):
    o=[cyl((0,0,H/2+.12),.075,H+.5,None,(0,0,0),48,.01)]; o.append(cyl((0,0,.02),.2,.05,None,(0,0,0),48,.01)); dz=H/n; da=turn*2*math.pi/n
    for i in range(n):
        a=i*da; w=da*1.32; z=dz*(i+1); inner,outer=.11,R; pts=[]
        for k in range(9): t=a-w/2+w*k/8; pts.append((outer*math.cos(t),outer*math.sin(t)))
        for k in range(5): t=a+w*.42-w*.84*k/4; pts.append((inner*math.cos(t)*1.0,inner*math.sin(t)*1.0))
        t_=prism('tread',pts,.045,None,'z',z-.045); bevel(t_,.007,2,.9); o.append(t_)
        o.append(cyl((0,0,z-.05),.115,.12,None,(0,0,0),40,.008))
        for k in(-.5,0): 
            t=a+w*.5+k*da; x,y=(R-.045)*math.cos(t),(R-.045)*math.sin(t); o.append(cyl((x,y,z+.46+(k+.5)*dz*.5),.0115,.95,None,(0,0,0),16,0))
    N=160; hr=[]
    for k in range(N+1):
        t=-da*.05+(n-1+1.0)*da*k/N; hr.append(((R-.045)*math.cos(t),(R-.045)*math.sin(t),dz*(t/da+1)+.93))
    o.append(tube(hr,.026)); refresh(); j=join(o,'stair'); return j

def lathe(profile,seg=128,name='lathe'):
    v=[];f=[];n=len(profile)
    for s in range(seg):
        a=2*math.pi*s/seg
        for x,r in profile: v.append((x,r*math.cos(a),r*math.sin(a)))
    for s in range(seg):
        for i in range(n): a,b=s*n+i,s*n+(i+1)%n; c,d=((s+1)%seg)*n+(i+1)%n,((s+1)%seg)*n+i; f.append((a,b,c,d))
    return mesh(name,v,f)
def make_wheel(R=1.0,W=.62,spokes=10):
    # rim cross-section, x = width (outer face at +), r = radius
    x0,x1=-W/2,W/2; t=.028
    outer=[(x0,R),(x0+.035,R),(x0+.05,R-.06),(x0+.17,R-.085),(x0+.24,R-.17),(x1-.20,R-.15),(x1-.13,R-.075),(x1-.045,R-.055),(x1-.03,R),(x1,R)]
    inner=[(x1+.004,R-.03),(x1-.02,R-.085),(x1-.12,R-.115),(x1-.2,R-.185),(x0+.24,R-.205),(x0+.17,R-.12),(x0+.05,R-.095),(x0,R-.04)]
    o=[lathe(outer+inner,160)]
    hub=lathe([(x1-.17,0.001),(x1-.13,.10),(x1-.12,.105),(x1-.115,.21),(x1-.16,.245),(x1-.30,.25),(x1-.30,.001)],96,'hub'); 
    tools=[]
    for k in range(5):
        a=2*math.pi*k/5+.3; c=cyl((x1-.15,.155*math.cos(a),.155*math.sin(a)),.027,.2,None,(0,math.pi/2,0),28,0,'lug'); cut(hub,c); tools.append(c)
    o.append(hub); o.append(cyl((x1-.10,0,0),.075,.05,None,(0,math.pi/2,0),48,.012))
    for k in range(spokes):
        a=2*math.pi*k/spokes; vs=[];sec=9
        for i in range(sec):
            u=i/(sec-1); r=.2+(R-.12-.2)*u; w=(.078-.036*math.sin(u*math.pi*.62)+.028*u**4)*1.0; xf=x1-.15+.075*math.sin(u*math.pi*.9)-.055*u; dp=.15-.05*u
            for (yy,xx) in((-w,xf-dp),(-w*.92,xf-.03),(-w*.5,xf),(w*.5,xf),(w*.92,xf-.03),(w,xf-dp)): vs.append((xx,yy,r))
        f=[]
        for i in range(sec-1):
            for j in range(6): p,q=i*6+j,i*6+(j+1)%6; f.append((p,q,q+6,p+6))
        f+=[tuple(range(5,-1,-1)),tuple(range((sec-1)*6,sec*6))]; s=mesh('spoke',vs,f); s.rotation_euler=(a,0,0); sb=s.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=2; o.append(s)
    refresh(); j=join(o,'wheel')
    for t_ in tools: D.objects.remove(t_,do_unlink=True)
    return j

def make_gate(W=3.0,H=1.75):
    """One arched driveway leaf pair: frame, bars, collars, rings."""
    o=[]; g=.03; t=.03
    arch=lambda x:H+.34*math.cos(x/(W/2)*math.pi/2)**1.0
    for s in(-1,1):
        x0,x1=(s*g/2,s*W/2); xs=[x0+(x1-x0)*i/28 for i in range(29)]
        o+= [box(min(x0,x0+s*.05),-.025,0.06,.05,.05,arch(x0)-.06,None,.006),box(min(x1,x1-s*.05),-.025,0.06,.05,.05,arch(x1)-.06+.0,None,.006)]
        o+= [box(min(x0,x1),-.02,z,abs(x1-x0),.04,.045,None,.006) for z in(.12,.52)]
        o.append(tube([(x,0,arch(x)) for x in xs],.024,res=4)); o.append(tube([(x,0,arch(x)-.2) for x in xs],.016,res=4))
        nb=10
        for i in range(1,nb):
            x=x0+(x1-x0)*i/nb; o.append(cyl((x,0,(arch(x)+.12)/2),.0125,arch(x)-.14,None,(0,0,0),20,0))
            if i%2==1:
                o.append(cyl((x,0,.98),.026,.05,None,(0,0,0),24,.006))
        for i in range(nb-1):
            x=x0+(x1-x0)*(i+1)/nb+ (x1-x0)/nb*.5*(1 if i<nb-1 else 0)
            if i<nb-1 and abs(x)<W/2-.1:
                zc=arch(x)-.1; o.append(tube([(x+.068*math.cos(a),0,zc+.068*math.sin(a)) for a in [2*math.pi*k/36 for k in range(36)]],.0085,res=3,closed=True))
        o.append(box(min(s*W/2,s*(W/2+.16)),-.09,0,.16,.18,H+.28,None,.012)); o.append(box(min(s*W/2-(0.02 if s>0 else -0.02),s*(W/2+.18)),-.11,H+.28,.2,.22,.05,None,.012))
    refresh(); return join(o,'gate')

def make_chair():
    """A French-style slatted metal garden chair."""
    o=[]; r=.0135; w=.42; f=lambda *p:o.append(tube(list(p),r,res=4))
    for s in(-1,1):
        y=s*w/2
        f(( .20,y,0),(-.17,y,.46),(-.215,y,.60),(-.255,y,.88)); f((-.24,y*1.0,0),(.20,y,.455))
        f(( .215,y,.458),(-.17,y,.452))
    for z,x in((.18,.055),): f((x,-w/2,z),(x,w/2,z))
    f((-.105,-w/2,.17),(-.105,w/2,.17)); f((-.255,-w/2,.88),(-.255,w/2,.88))
    for i in range(7): x=.205-.058*i; o.append(box(x-.022,-w/2-.012,.462,.044,w+.024,.006,None,.0025,'slat'))
    for z in(.63,.72,.81):
        u=(z-.60)/.28; xc=-.215-.04*u; pts=[(xc-.03*math.sin(math.pi*k/12)*1.0,-w/2+w*k/12) for k in range(13)]
        vs=[];fs=[]
        for k,(x,y) in enumerate(pts): vs+=[(x-.003,y,z-.03),(x+.004,y,z-.03),(x+.004,y,z+.03),(x-.003,y,z+.03)]
        for k in range(12):
            for j in range(4): a,b=k*4+j,k*4+(j+1)%4; fs.append((a,b,b+4,a+4))
        fs+=[(3,2,1,0),tuple(range(48,52))]; o.append(mesh('back',vs,fs))
    refresh(); return join(o,'chair')

def rounded(pts): return pts
def make_profiles(seed=4):
    """A skyline of extruded aluminium sections."""
    t=.05
    def rect(a,b,t=t): return [[(0,0),(a,0),(a,b),(0,b)],[(t,t),(a-t,t),(a-t,b-t),(t,b-t)]]
    secs=[]
    secs.append(('tube',.62,.62)); secs.append(('L',.7,.5)); secs.append(('round',.33,0)); secs.append(('T',.72,.6)); secs.append(('U',.55,.7)); secs.append(('tube',.95,.36)); secs.append(('round',.24,0)); secs.append(('H',.6,.62)); secs.append(('tube',.4,.4)); secs.append(('mullion',.5,1.0)); secs.append(('fin',.16,.95)); secs.append(('L',.5,.8))
    pos=[(-2.35,.15,2.5),(-1.62,-.35,1.75),(-1.05,.55,3.15),(-.75,-.45,2.15),(-.05,.35,3.6),(.35,-.6,1.35),(.95,.5,2.8),(1.2,-.25,2.0),(1.75,.55,3.35),(1.95,-.5,1.6),(2.6,.25,2.55),(2.95,-.35,1.2)]
    order=['tube','mullion','round','U','tube2','L','round2','H','tube3','T','fin','L2']; shp=dict(tube=('box',.6,.6),tube2=('box',.5,.62),tube3=('box',.42,.42),mullion=('mul',.42,.8),round=('cyl',.31),round2=('cyl',.23),U=('U',.52,.6),L=('L',.7,.5),L2=('L',.42,.6),H=('H',.58,.56),T=('T',.66,.5),fin=('fin',.13,.86))
    o=[];tools=[]
    for k,(x,y,h) in zip(order,pos):
        s=shp[k]; kind=s[0]
        if kind=='cyl':
            r=s[1]; prof=[(0.0001,r),(h,r),(h,r-t),(h-1.0,r-t),(h-1.0,.0001)]; vs=[];fs=[];N=96
            for i in range(N):
                a=2*math.pi*i/N
                for z,rr in prof: vs.append((rr*math.cos(a),rr*math.sin(a),z))
            for i in range(N):
                for j in range(4): a,b=i*5+j,i*5+j+1; c,d=((i+1)%N)*5+j+1,((i+1)%N)*5+j; fs.append((a,b,c,d) if False else (d,c,b,a))
            m=mesh('p',vs,fs); m.location=(x,y,0); bevel(m,.008,2,.7); o.append(m); continue
        a,b=s[1],s[2]
        if kind=='box':
            m=prism('p',[(0,0),(a,0),(a,b),(0,b)],h,None,'z',0); m.location=(x-a/2,y-b/2,0); c=prism('c',[(t,t),(a-t,t),(a-t,b-t),(t,b-t)],1.4,None,'z',h-1.2); c.location=m.location; refresh(); cut(m,c); tools.append(c); bevel(m,.012,3); o.append(m); continue
        out=dict(U=[(0,0),(a,0),(a,b),(a-t,b),(a-t,t),(t,t),(t,b),(0,b)],L=[(0,0),(a,0),(a,t),(t,t),(t,b),(0,b)],H=[(0,0),(a,0),(a,t),(a/2+t/2,t),(a/2+t/2,b-t),(a,b-t),(a,b),(0,b),(0,b-t),(a/2-t/2,b-t),(a/2-t/2,t),(0,t)],T=[(0,0),(a,0),(a,t),(a/2+t/2,t),(a/2+t/2,b),(a/2-t/2,b),(a/2-t/2,t),(0,t)],fin=[(0,.05),(a*.35,0),(a*.65,0),(a,.05),(a,b-.05),(a*.65,b),(a*.35,b),(0,b-.05)],mul=[(0,0),(a,0),(a,.1),(a*.68,.1),(a*.68,.2),(a,.2),(a,b),(0,b),(0,.2),(a*.32,.2),(a*.32,.1),(0,.1)])[kind]
        m=prism('p',out,h,None,'z',0); m.location=(x-a/2,y-b/2,0); refresh()
        if kind=='mul': c=prism('c',[(t,.2+t),(a-t,.2+t),(a-t,b-t),(t,b-t)],1.4,None,'z',h-1.2); c.location=m.location; refresh(); cut(m,c); tools.append(c)
        bevel(m,.012,3); o.append(m)
    refresh(); j=join(o,'profiles')
    for t_ in tools: D.objects.remove(t_,do_unlink=True)
    return j
