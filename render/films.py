"""python films.py <object> [--test] [--fit] [--coat "#2f8351" --as gate-green]      --coat paints a finished object in the customer's colour, --as names the new film"""
import sys,time,os; sys.path.insert(0,'.'); from objects2 import *; from sponge import Sponge,smooth,lerp
TEST='--test' in sys.argv; STILL='--still' in sys.argv; SC=.36 if TEST else 1
def base(w,h,spp,ex=-.35,low=(.34,.37,.40),ws=.42): reset(int(w*SC),int(h*SC),12 if TEST else spp,exposure=ex); world(ws,(1,1,1),low)
def std(c=(0,0,1),k=1.0,s=1.0):
    c=Vector(c); light(tuple(c+Vector((4.5,-5,6))*s),tuple(c),4.5*s,720*k*s*s); light(tuple(c+Vector((-6,-2.5,3))*s),tuple(c),2.4*s,250*k*s*s,(.92,.96,1)); light(tuple(c+Vector((3,6,4))*s),tuple(c),4*s,380*k*s*s)
def f_stair(spp=26,coat='#c8321f'):
    base(800,1060,spp); o=make_stair(); m,f=process(coat,axis=(0,0,1),wob=.10); paint_all([o],m); std((0,0,2)); camera((5.6,-10.4,3.3),(0,0,2.2),64,4)
    def at(t):
        o.rotation_euler=(0,0,math.radians(lerp(-40,92,t))); a=lerp(-.4,5.0,smooth(.12,.47,t)); b=lerp(-.4,5.0,smooth(.53,.88,t)); f[0].default_value=a; f[1].default_value=f[2].default_value=b
    return at,f,56
def f_beam(spp=24,coat='#1f64a8'):
    base(1000,800,spp); o=make_beam(); m,f=process(coat,wob=.15); paint_all([o],m); o.location=(0,0,.89); std((0,0,.8)); camera((6.3,-9.4,4.3),(0,0,.84),60,2.8)
    def at(t):
        o.rotation_euler=(0,0,math.radians(lerp(-58,-16,t)))
        for k,(p,q) in enumerate(((.08,.36),(.36,.60),(.62,.90))): f[k].default_value=lerp(3.4,-3.4,1-smooth(p,q,t)) if False else lerp(-3.4,3.4,smooth(p,q,t))
    return at,f,42
def f_bridge(spp=18,coat='#1c6c9c'):
    base(2000,800,spp,-.3,ws=.46); o,ab=make_bridge(); m,f=process(coat,wob=.2); paint_all([o],m); paint_all([ab],matte('#b9b7b1',.95,.3)); light((8,-10,12),(0,0,1),8,3300); light((-12,-6,7),(0,0,1),5,950,(.92,.96,1)); light((4,10,9),(0,0,1),7,1500); c=camera((-9,-21,1.0),(0,0,1.0),50)
    def at(t):
        L=Vector((lerp(-10.5,8.5,t),-21.5,lerp(.7,2.6,t))); c.location=L; c.rotation_euler=(Vector((lerp(-.25,.2,t),0,.86))-L).to_track_quat('-Z','Y').to_euler()
        for k,(p,q) in enumerate(((.04,.62),(.16,.76),(.30,.92))): f[k].default_value=lerp(-7.6,7.6,smooth(p,q,t)*.35+max(0,min(1,(t-p)/(q-p)))*.65)
    return at,f,46
def obj(make,w,h,cam,rot,n,coat,old=None,dirt=None,rough=.3,c=(0,0,.8),spp=22,axis=(0,0,1),span=(-.3,2.4),z=0,k=1.0,s=1.0,wob=.08,pre=None):
    base(w,h,spp); o=make(); m,f=process(coat,axis=axis,wob=wob,old=old,coat_rough=rough,dirt=dirt); paint_all([o],m); o.location=(0,0,z); std(c,k,s); camera(*cam)
    def at(t):
        o.rotation_euler=(pre(t) if pre else (0,0,0))[:2]+(math.radians(lerp(rot[0],rot[1],t)),) if not pre else pre(t); a=lerp(*span,smooth(.10,.42,t)); b=lerp(*span,smooth(.46,.80,t)); f[0].default_value=a; f[1].default_value=f[2].default_value=b
    return at,f,n
def f_gate(coat='#20262b'): return obj(make_gate,960,760,((2.2,-8.9,1.75),(0,0,1.0),58,5),(-60,-13),30,coat,None,None,.34,(0,0,1),span=(-.3,2.6))
def f_chair(coat='#e0621a'): return obj(make_chair,760,820,((1.75,-2.95,1.12),(-.02,0,.44),60,3.2),(-72,3),34,coat,'#e9e4d8',None,.32,(0,0,.45),span=(-.12,1.02),k=1.0,s=.5,wob=.03)
def f_wheel(coat='#2b3136'): return obj(make_wheel,800,800,((5.4,-2.7,1.5),(0,0,1.0),70,3.2),(0,0),34,coat,'#8d9092',('#2f2a26','#4a433c','#6a625a','#7f7a73','#98948d'),.24,(0,0,1),span=(-1.25,1.25),z=1.0,wob=.05,pre=lambda t:(math.radians(lerp(-10,58,t)),0,math.radians(lerp(-48,14,t))))
def f_profiles(spp=26):
    base(1200,900,spp,-1.0,(.20,.21,.23),.30); o=make_profiles(); m=paint('#f2f2f0',.5,.12); paint_all([o],m); light((6,-5,9),(0,0,1.4),3.6,1500); light((-7,-3,5),(0,0,1.4),2.2,420); light((3,7,6),(0,0,1.5),4,520); c=camera((4,-10,5),(.25,0,1.5),50,5)
    def at(t): a=math.radians(lerp(-104,-58,t)); L=Vector((.25+11.4*math.cos(a),11.4*math.sin(a),lerp(4.2,6.4,t))); c.location=L; c.rotation_euler=(Vector((.25,0,1.52))-L).to_track_quat('-Z','Y').to_euler()
    return at,None,32
def f_sponge(spp=26):
    base(1040,940,spp,-.42,(.32,.36,.37)); s=Sponge(); light((4.5,-4.5,6.5),(0,0,.8),4,620); light((-6,-2.2,3.4),(0,0,.8),2.2,230,(.92,.97,1)); light((2.5,6,4.5),(0,0,1),3.6,420); P=Vector((4.5,-8.2,3.9)); camera(tuple(P),(0,0,1.16),43,2.8,(P-Vector((.2,-.6,.9))).length)
    return s.at,None,56
def f_pipe(spp=40):
    base(1700,1260,spp,-.35); o=make_pipe(); m,f=process('#cccccc',wob=.1,old='#d9a92f'); paint_all([o],m); a=math.radians(-42); o.rotation_euler=(0,0,a); light((10,-6,8),(4,-3,0),5,1300); light((-2,-9,5),(3,-3,0),3,420,(.92,.96,1)); light((9,4,6),(5,-4,0),4,600)
    T=Vector((math.cos(a)*5.1,math.sin(a)*5.1,0)); c=camera(tuple(T+Vector((4.4,-8.6,3.7))),tuple(T+Vector((-.55,.2,.0))),50,4)
    from bpy_extras.object_utils import world_to_camera_view as w2c
    refresh(); import json; pts=[]
    for i in range(61):
        x=-1+9*i/60; r=.62 if (x<4.5 or 4.9<x<7.8) else 1.0; b=[w2c(bpy.context.scene,c,o.matrix_world@Vector((x,r*math.cos(t),r*math.sin(t)))) for t in(math.radians(60),)][0]; pts.append((round(b.x,4),round(1-b.y,4)))
    json.dump(pts,open('pipe_ridge.json','w'))
    def at(t): f[0].default_value=lerp(-9,12,t)
    return at,f,2
import json
FIT=json.load(open('fit.json')) if os.path.exists('fit.json') else {}
def frame(n):
    if n not in FIT: return
    k,cx,cy=FIT[n]; s=bpy.context.scene; c=s.camera.data; W,H=s.render.resolution_x,s.render.resolution_y; M=max(W,H); c.lens*=k; c.shift_x=k*(cx-.5)*W/M; c.shift_y=-k*(cy-.5)*H/M
F=dict(stair=f_stair,beam=f_beam,bridge=f_bridge,gate=f_gate,chair=f_chair,wheel=f_wheel,profiles=f_profiles,sponge=f_sponge,pipe=f_pipe)
if __name__=='__main__':
    val=lambda k:sys.argv[sys.argv.index(k)+1] if k in sys.argv else None; coat,name=val('--coat'),val('--as')
    assert bool(coat)==bool(name),'--coat and --as go together, so the original film is never overwritten'
    for o in [a for i,a in enumerate(sys.argv[1:],1) if not a.startswith('--') and sys.argv[i-1] not in('--coat','--as')]:
        n=name or o; at,f,N=F[o](coat=coat) if coat else F[o](); frame(o); d=f'frames/{n}'; os.makedirs(d,exist_ok=True); a=time.time()
        if TEST:
            T_=(0,.33,.66,1) if '--fit' not in sys.argv else (0,.12,.25,.4,.55,.7,.85,1)
            for i,t in enumerate(T_): at(t); render(f'test/{n}_{i}.png')
            if '--fit' in sys.argv:
                import numpy as np
                from PIL import Image
                A=np.max([np.asarray(Image.open(f'test/{n}_{i}.png'))[...,3] for i in range(len(T_))],0)>12; ys,xs=np.where(A); h,w=A.shape; x0,x1,y0,y1=xs.min()/w,(xs.max()+1)/w,ys.min()/h,(ys.max()+1)/h; k=min(.955/(x1-x0),.955/(y1-y0)); FIT[n]=(round(k,4),round((x0+x1)/2,4),round((y0+y1)/2,4)); json.dump(FIT,open('fit.json','w')); print(n,FIT[n])
        else:
            for i in range(N):
                p=f'{d}/{i:03d}.png'
                if os.path.exists(p): continue
                at(i/(N-1)); render(p+'.part.png'); os.rename(p+'.part.png',p)
        print(n,round(time.time()-a,1),flush=True)
