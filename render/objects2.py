from objects import *
def process(coat='#1f5f9e',prim='#8f4a3c',axis=(1,0,0),wob=.16,old=None,coat_rough=.3,dirt=None):
    """Rust, bare steel, primer and paint in one material. Three fronts travel along an axis: m.front[0..2]."""
    m=Mat('process'); t=m.t
    dot=t.nodes.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; dot.inputs[1].default_value=axis; t.links.new(m.c.outputs['Object'],dot.inputs[0]); d=dot.outputs['Value']
    n1=m.noise(2.2,5,.65); n2=m.noise(19,5,.7); pos=m.math('ADD',d,m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),wob*3),m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),wob*.9)))
    fr=[]; ms=[]
    for k in range(3):
        v=t.nodes.new('ShaderNodeValue'); v.outputs[0].default_value=-99; fr.append(v.outputs[0]); mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; t.links.new(m.math('SUBTRACT',v.outputs[0],pos),mr.inputs['Value']); w=.035 if k==0 else .012; mr.inputs['From Min'].default_value=-w; mr.inputs['From Max'].default_value=w; ms.append(mr.outputs[0])
    big=m.noise(1.6,8,.62,.4); mid=m.noise(7,9,.7,.6); fine=m.noise(46,8,.72); f=m.math('ADD',m.math('MULTIPLY',big,.45),m.math('ADD',m.math('MULTIPLY',mid,.35),m.math('MULTIPLY',fine,.2)))
    r=m.ramp(f,[(.33,srgb('#2c1610')),(.45,srgb('#5e2b17')),(.54,srgb('#8f4420')),(.63,srgb('#b9662f')),(.74,srgb('#d38f4e'))])
    if dirt: r=m.ramp(f,[(p,srgb(c)) for p,c in zip((.33,.45,.54,.63,.74),dirt)])
    if old:
        pk=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.7),m.math('MULTIPLY',mid,.35)),[(.49,(0,0,0)),(.505,(1,1,1))]); r=m.mix(pk,r,srgb(old))
    lo=m.noise(3,4,.5); st=m.ramp(lo,[(.3,srgb('#bfc4c6')),(.7,srgb('#dcdfe0'))])
    col=m.mix(ms[2],m.mix(ms[1],m.mix(ms[0],r,st),srgb(prim)),srgb(coat)); inv=lambda x:m.math('SUBTRACT',1.0,x)
    bare=m.math('MULTIPLY',ms[0],inv(ms[1])); metal=m.math('MULTIPLY',bare,.62); rough=m.math('ADD',m.math('MULTIPLY',inv(ms[0]),.92),m.math('ADD',m.math('MULTIPLY',bare,.5),m.math('ADD',m.math('MULTIPLY',m.math('MULTIPLY',ms[1],inv(ms[2])),.76),m.math('MULTIPLY',ms[2],coat_rough))))
    m.set(Base_Color=col,Metallic=metal,Roughness=rough,Coat_Weight=m.math('MULTIPLY',ms[2],.45),Coat_Roughness=.12)
    hh=m.math('ADD',m.math('MULTIPLY',inv(ms[0]),m.math('ADD',m.math('MULTIPLY',mid,.6),m.math('MULTIPLY',fine,.8))),m.math('MULTIPLY',bare,m.math('MULTIPLY',m.noise(150,4,.75),.12))); m.bump(hh,.75,.032); m.m['fronts']=0
    return m.m,fr
def make_bridge(S=13.0,rise=2.55,Y=.78):
    o=[]; arch=lambda x:.35+rise*(1-(2*x/S)**2); N=60
    for y in(-Y,Y):
        pts=[(-S/2+S*i/N,y,arch(-S/2+S*i/N)) for i in range(N+1)]; o.append(tube(pts,.085,res=8))
        o.append(box(-S/2,y-.06,.12,S,.12,.30,None,.01,'girder')); o.append(box(-S/2,y-.13,.40,S,.26,.03,None,.006)); o.append(box(-S/2,y-.13,.11,S,.26,.03,None,.006))
        K=16; xs=[-S/2+S*i/K for i in range(1,K)]
        for i,x in enumerate(xs):
            z=arch(x); 
            if z>.75: o.append(cyl((x,y,(z+.42)/2),.022,z-.42,None,(0,0,0),20,0)); o.append(cyl((x,y,.47),.05,.08,None,(0,0,0),20,.006))
            if i<len(xs)-1:
                x2=xs[i+1]; z2=arch(x2)
                if min(z,z2)>.9: o.append(tube([(x,y,.45),(x2,y,z2-.06)] if x<0 else [(x,y,z-.06),(x2,y,.45)],.013,res=3))
        for zr in(.72,.93,1.14): o.append(tube([(-S/2+.2,y*.86,zr),(S/2-.2,y*.86,zr)],.012 if zr<1.1 else .02,res=3))
        for i in range(41): x=-S/2+.2+(S-.4)*i/40; o.append(cyl((x,y*.86,.78),.011,.74,None,(0,0,0),10,0))
    o.append(box(-S/2,-Y+.02,.36,S,2*Y-.04,.06,None,.004,'deck'))
    for i in range(27): x=-S/2+.25+(S-.5)*i/26; o.append(box(x-.04,-Y,.16,.08,2*Y,.16,None,.004))
    for x in(-2.6,-1.3,0,1.3,2.6): o.append(tube([(x,-Y,arch(x)),(x,Y,arch(x))],.045,res=5))
    for a,b in((-2.6,-1.3),(-1.3,0),(0,1.3),(1.3,2.6)): o.append(tube([(a,-Y,arch(a)),(b,Y,arch(b))],.022,res=3)); o.append(tube([(a,Y,arch(a)),(b,-Y,arch(b))],.022,res=3))
    refresh(); br=join(o,'bridge'); ab=[]
    for s in(-1,1):
        x0=min(s*(S/2-.5),s*(S/2+1.6)); ab.append(box(x0,-1.35,-1.5,2.1,2.7,1.58,None,.05,'abut'))
    refresh(); a=join(ab,'abut'); return br,a
def make_pipe():
    o=[]; 
    def shell(x0,x1,r,ri=None,bv=.012):
        ri=ri or r-.09; m=lathe([(x0,r),(x1,r),(x1,ri),(x0,ri)],160); bevel(m,bv,3,.7); return m
    tools=[]
    def flange(x,w=.17,R=1.0):
        f=shell(x,x+w,R,.53)
        for i in range(8):
            t=(i+.5)/4*math.pi; c=cyl((x+w/2,math.cos(t)*.84,math.sin(t)*.84),.062,.6,None,(0,math.pi/2,0),32,0); cut(f,c); tools.append(c)
        return f
    o+=[shell(-3,4.5,.62,.53),flange(4.5),flange(4.72),shell(4.67,4.72,.78,.53,.004),shell(4.89,7.8,.62,.53),flange(7.8,.2),shell(8.0,8.03,.72,.53,.006)]
    for i in range(8):
        t=(i+.5)/4*math.pi; y,z=math.cos(t)*.84,math.sin(t)*.84
        for x,h in((4.45,.1),(4.94,.1)): o.append(cyl((x,y,z),.1,h,None,(0,math.pi/2,0),6,.01)); 
        o.append(cyl((4.7,y,z),.05,.72,None,(0,math.pi/2,0),24,.008))
    refresh(); j=join(o,'pipe')
    for t in tools: D.objects.remove(t,do_unlink=True)
    return j
