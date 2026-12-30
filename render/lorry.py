"""A 7.5 tonne curtain-sider seen from its right side, drawn from scratch. Local metres: x forward (0 the tail, 8 the nose), y -1.2 the side towards us, z up."""
from ukit import *
from objects import lathe,tube,make_stair
import numpy as np
def dust(m,base,top=1.25,amount=.55,c='#a49b89',film=.0):      # road dust: thick low down, thin above, washed down in streaks
    g=m.t.nodes.new('ShaderNodeNewGeometry'); sp=m.t.nodes.new('ShaderNodeSeparateXYZ'); m.t.links.new(g.outputs['Position'],sp.inputs[0]); n=m.noise(5,6,.65); h=m.math('ADD',sp.outputs[2],m.math('MULTIPLY',m.math('SUBTRACT',n,.5),.9)); f=m.math('MULTIPLY',m.math('SUBTRACT',1.0,m.math('SMOOTH_MIN',1.0,m.math('MAXIMUM',m.math('DIVIDE',h,top),0.0),.25)),amount); f=m.math('MAXIMUM',m.math('MINIMUM',f,1.0),0.0)
    if film: mp=m.t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,9,.55); m.t.links.new(g.outputs['Position'],mp.inputs[0]); nz=m.t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1; nz.inputs['Detail'].default_value=5; m.t.links.new(mp.outputs[0],nz.inputs['Vector']); st=m.ramp(nz.outputs[0],[(.46,(0,0,0)),(.72,(1,1,1))]); f=m.math('MINIMUM',m.math('ADD',f,m.math('ADD',film*.45,m.math('MULTIPLY',st,film))),.92)
    m.set(Base_Color=m.mix(f,base,srgb(c)),Roughness=m.math('ADD',m.math('MULTIPLY',f,.6),m.b.inputs['Roughness'].default_value)); return f
def pressed(m):      # the cab side is not flat: it leans in above the waist and has a crease along it
    sp=m.t.nodes.new('ShaderNodeSeparateXYZ'); m.t.links.new(m.c.outputs['Object'],sp.inputs[0]); z=m.math('SUBTRACT',sp.outputs[2],1.52); xx=m.math('SUBTRACT',sp.outputs[0],6.95); M=m.math
    h=M('ADD',M('MULTIPLY',M('MULTIPLY',z,z),-.050),M('MULTIPLY',M('MULTIPLY',xx,xx),-.030)); cr=M('MULTIPLY',M('SMOOTH_MIN',M('ABSOLUTE',M('ADD',z,.16)),.05,.03),.16); bu=m.t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=1; m.t.links.new(M('ADD',h,cr),bu.inputs['Height']); b2=m.t.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.03; b2.inputs['Distance'].default_value=.01; m.t.links.new(m.noise(3,2,.4),b2.inputs['Height']); m.t.links.new(bu.outputs[0],b2.inputs['Normal'])
    for k in('Normal','Coat Normal'): m.t.links.new(b2.outputs[0],m.b.inputs[k])
def paint(name,c,r=.16,coat=.6,metal=0): m=Mat(name); m.set(Base_Color=srgb(c),Roughness=r,Metallic=metal); m.b.inputs['Coat Weight'].default_value=coat; m.b.inputs['Coat Roughness'].default_value=.03; m.bump(m.noise(3,2,.4),.012,.01); return m.m
def matt(name,c,r=.7,metal=0,bump=0,sc=60): m=Mat(name); m.set(Base_Color=srgb(c),Roughness=r,Metallic=metal); (m.bump(m.noise(sc,4,.7),bump,.004) if bump else None); return m.m
def poly(name,P,y0,y1,mt,bv=.0,seg=3):      # an outline in x and z, given a width
    n=len(P); V=[(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P]; ar=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)); F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    if ar<0: F=[f[::-1] for f in F]
    o=mesh(name,V,F,mt)
    if bv: b=o.modifiers.new('b','BEVEL'); b.width=bv; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(28); b.harden_normals=False; [setattr(p,'use_smooth',True) for p in o.data.polygons]; w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=False
    return o
def smooth_line(P,n=8,closed=True):
    P=[Vector((*p,0)) for p in P]; N=len(P); o=[]
    for i in range(N if closed else N-1):
        a,b,c,d=(P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]) if closed else (P[max(0,i-1)],P[i],P[i+1],P[min(N-1,i+2)])
        for k in range(n): t=k/n; q=.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3); o.append((q.x,q.y))
    if not closed: o.append((P[-1].x,P[-1].y))
    return o
def arc(cx,cz,r,a0,a1,n=24): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def build(body='#17464d',curtain='#17464d',load=None):
    """Returns (everything but the load, the load)."""
    O=[]; A=lambda o:(O.append(o),o)[1]
    PM=Mat('cab'); PM.set(Roughness=.22); PM.b.inputs['Coat Weight'].default_value=1; PM.b.inputs['Coat Roughness'].default_value=.02; PM.b.inputs['Coat IOR'].default_value=1.6; dust(PM,srgb(body),1.12,.62,film=.045); pressed(PM); P=PM.m; CU=Mat('curt'); CU.set(Base_Color=CU.mix(CU.noise(2,4,.6),srgb(curtain),tuple(v*.82 for v in srgb(curtain))),Roughness=.42); CU.bump(CU.noise(420,2,.5),.10,.0008); CU.b.inputs['Coat Weight'].default_value=.15; CU=CU.m
    am=Mat('alu'); am.set(Metallic=.85,Roughness=.30); dust(am,srgb('#c3c7c9'),1.3,.6,'#8d8576',film=.10); am.bump(am.noise(160,3,.6),.04,.004); AL=am.m; at=Mat('tankalu'); at.set(Metallic=1.0,Roughness=.24); dust(at,srgb('#c9cccd'),1.0,.85,'#80776a',film=.2); at.bump(at.noise(4,3,.5),.05,.02); TA=at.m; BK=matt('blk','#15181a',.55); pm=Mat('plast'); pm.set(Roughness=.55); dust(pm,srgb('#22272a'),.95,.55,'#7f786b'); pm.bump(pm.noise(400,2,.5),.12,.001); PL=pm.m; CH=matt('chas','#2a2f31',.6,.2,.15,40); rm=Mat('rub'); rm.set(Roughness=.8); dust(rm,srgb('#1b1c1e'),.9,.45,'#6f685c'); rm.bump(rm.noise(90,4,.7),.2,.004); RU=rm.m; GL=Mat('glass'); GL.set(Base_Color=srgb('#0c1214'),Roughness=.03); GL.b.inputs['Specular IOR Level'].default_value=.9; GL=GL.m; ri=Mat('rim'); ri.set(Metallic=.25,Roughness=.38); dust(ri,srgb('#c4c8c8'),1.4,.85,'#6d6253'); RM=ri.m; WH=matt('white','#e9ebe8',.5); PLY=Mat('ply'); q=Scan(PLY,tex('rough_wood','2k'),.5); PLY.set(Base_Color=PLY.mix(.5,q.map('Color',True),srgb('#7a4a2a')),Roughness=.6); PLY=PLY.m; AM=Mat('amber'); AM.set(Base_Color=srgb('#e8860f'),Roughness=.25); AM=AM.m; RE=Mat('red'); RE.set(Base_Color=srgb('#a80f10'),Roughness=.22); RE=RE.m
    HO=matt('hole','#050606',.9)
    # ---------------------------------------------------------------- wheels
    def wheel(x,y,out,front):      # out: +1 the dish bulges, -1 it is hollow
        r=.405; tp=[(-.115,.26),(-.128,.30),(-.130,.345),(-.120,.385),(-.095,.402),(-.052,.405),(-.049,.393),(-.036,.393),(-.033,.405),(.033,.405),(.036,.393),(.049,.393),(.052,.405),(.095,.402),(.120,.385),(.130,.345),(.128,.30),(.115,.26),(.10,.24),(-.10,.24)]; t=lathe(tp,128,'tyre'); t.data.materials.clear(); t.data.materials.append(RU)
        d=[(-.105,.262),(-.115,.255),(-.105,.238),(-.05,.228),(-.02 if out>0 else .05,.200),(-.055 if out>0 else .065,.165),(-.085 if out>0 else .068,.130),(-.085 if out>0 else .068,.001)]; w=lathe(d,96,'disc'); w.data.materials.clear(); w.data.materials.append(RM); hb=lathe([(-.17 if out>0 else -.02,.001),(-.168 if out>0 else -.018,.050),(-.15 if out>0 else 0,.062),(-.08 if out>0 else .068,.072)],48,'hub'); hb.data.materials.clear(); hb.data.materials.append(RM if front else CH); ps=[t,w,hb]
        refresh(); wm=w.matrix_world.copy(); wi=wm.inverted()
        def on(rad,a,rr,dp,mt,v):      # lay it on the disc, whatever its shape
            ok,lo,no,_=w.ray_cast(wi@Vector((-.6,rad*math.cos(a),rad*math.sin(a))),(wi.to_3x3()@Vector((1,0,0))).normalized())
            if ok: lo=wm@lo; no=(wm.to_3x3()@no).normalized(); no=no if no.x<0 else -no; c_=cyl(lo+no*dp*.35,rr,dp,mt,(0,0,0),v,0,'on'); c_.rotation_euler=no.to_track_quat('Z','Y').to_euler(); ps.append(c_)
        for k in range(8): on(.180,2*math.pi*k/8,.028,.006,HO,28)
        for k in range(10): on(.112,2*math.pi*k/10+.15,.012,.030,CH,6)
        R_=Matrix.Rotation(math.radians(90),4,'Z')      # the lathe turns round x: its low end looks out of the page, towards -y
        for o in ps: refresh(); M=o.matrix_world.copy(); o.matrix_world=Matrix.Translation((x,y,r))@R_@M; A(o)
    wheel(6.72,-1.02,1,True); wheel(1.72,-1.07,-1,False); wheel(1.72,-.80,1,False); wheel(6.72,1.0,1,True); wheel(1.72,1.0,1,False)
    # ---------------------------------------------------------------- frame, tank, guards
    for y in(-.46,.38): A(box(.15,y,.62,7.1,.08,.24,CH,.004,'rail'))
    A(box(1.55,-.9,.36,.34,1.8,.12,CH,.02,'axle')); A(box(6.55,-.9,.36,.34,1.8,.12,CH,.02,'axle'))
    tk=poly('tank',[(5.02,.46),(5.10,.40),(5.80,.40),(5.88,.46),(5.88,.84),(5.80,.90),(5.10,.90),(5.02,.84)],-1.12,-.52,TA,.05,5); A(tk); [A(box(x,-1.13,.385,.035,.62,.53,CH,.004,'band')) for x in(5.22,5.64)]; A(cyl((5.42,-.98,.915),.045,.05,BK,(0,0,0),28,.006))
    A(box(4.36,-1.08,.46,.50,.5,.40,PL,.03,'batt')); 
    for z in(.44,.74): A(box(2.42,-1.17,z,1.76,.03,.11,AL,.010,'guard'))
    for x in(2.62,3.90): A(box(x,-1.13,.40,.05,.05,.62,CH,.004,'gpost'))
    mg=[(1.72+.50*math.cos(a),.42+.50*math.sin(a)) for a in np.linspace(math.radians(8),math.radians(172),30)]; mi=[(1.72+.47*math.cos(a),.42+.47*math.sin(a)) for a in np.linspace(math.radians(172),math.radians(8),30)]; A(poly('guardr',mg+mi,-1.17,-.62,PL)); A(box(1.19,-1.16,.22,.012,.5,.34,RU,0,'flap'))
    A(box(-.02,-1.1,.44,.10,2.2,.13,AL,.01,'under')); A(box(.0,-1.16,.60,.09,.34,.16,RE,.01,'tail')); A(box(.0,-1.165,.78,.09,.12,.07,AM,.01,'tail2'))
    for x in(.62,2.75,4.15): A(box(x,-1.205,.905,.07,.012,.035,AM,.004,'mark'))
    # ---------------------------------------------------------------- body
    L=5.98; Z0,Z1=1.10,3.42; A(box(.02,-1.17,.98,L-.02,2.34,.12,PLY,.002,'floor')); A(box(0,-1.205,.94,L,.05,.17,AL,.006,'rave')); A(box(0,-1.212,1.055,L,.012,.012,CH,0,'lip'))
    [A(cyl((x,-1.215,.985),.007,.03,CH,(0,0,0),10,0,'hookbar')) for x in np.arange(.16,L,.29)]
    A(box(L-.07,-1.18,Z0,.07,2.36,Z1-Z0,WH,.006,'head')); A(box(L-.10,-1.200,Z0+.012,.12,.06,Z1-Z0-.13,AL,.006,'hpost')); A(box(0,-1.200,Z0+.012,.11,.06,Z1-Z0-.13,AL,.006,'rpost')); A(box(0,-1.15,Z0,.06,2.30,Z1-Z0,WH,.004,'doors'))
    A(box(0,-1.21,Z1-.12,L+.02,.07,.20,AL,.012,'cant')); A(box(0,-1.17,Z1+.06,L,2.34,.030,WH,.010,'roof')); A(box(.05,-1.198,Z1-.135,L-.1,.03,.02,BK,0,'track'))
    fr=Mat('far'); fr.set(Base_Color=srgb('#cfd6d3'),Roughness=.6); n=160; V=[];F=[]      # the far curtain, seen from inside: pale, with a little slack
    for i in range(n+1): x=.05+(L-.10)*i/n; y=1.16+.012*math.sin(i*.33)+.006*math.sin(i*1.1); V+=[(x,y,Z0-.02),(x,y,Z1+.09)]
    A(mesh('farc',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],fr.m)); [A(box(x,1.10,Z0,.05,.05,Z1-Z0,AL,.004,'fpost')) for x in(2.05,4.05)]
    for zz in(1.55,2.05,2.55): A(box(.1,1.12,zz,L-.2,.022,.11,PLY,.003,'lath'))
    CL=bool(E('CLOSED')); n=460 if not CL else 1100; V=[];F=[]; X0,X1=.13,(1.02 if not CL else 5.86)      # our curtain, pushed back and gathered in folds
    for i in range(n+1):
        t=i/n; ph=t*2*math.pi*(9.5 if not CL else 19); am=(.058 if not CL else .016)*(1+.35*math.sin(t*17)); 
        for j in range(14): v=j/13; V.append((X0+(X1-X0)*t+.026*math.sin(ph*2+.6)*(1-.25*v)+.012*math.sin(v*5+t*9),-1.135-am*math.sin(ph+.25*math.sin(v*4+t*6))*(1-.15*v)-.035*math.sin(v*math.pi)*.5,Z0-.05+(Z1-Z0-.08)*v))
    F=[(i*14+j,(i+1)*14+j,(i+1)*14+j+1,i*14+j+1) for i in range(n) for j in range(13)]; c=mesh('curtain',V,F,CU); [setattr(p,'use_smooth',True) for p in c.data.polygons]; A(c)
    for k in range(5 if not CL else 17): x=X0+.10+k*(.175 if not CL else .345); A(box(x,-1.225,Z0-.07,.045,.006,.40,WH,0,'web')); A(box(x-.006,-1.236,Z0+.02,.058,.016,.08,AL,.003,'buckle'))
    # ---------------------------------------------------------------- cab
    arch=arc(6.72,.43,.515,0,180,26); prof=[(7.24,.36)]+[(7.86,.34),(7.955,.42),(7.985,.60),(7.985,.98),(7.965,1.34),(7.925,1.62),(7.80,1.98),(7.66,2.32),(7.56,2.50),(7.42,2.585),(7.18,2.62),(6.50,2.63),(6.36,2.60),(6.30,2.52),(6.27,2.30),(6.255,.80),(6.20,.62)]+arch[::-1][2:-0]
    A(poly('cabin',prof,-1.06,1.06,P,.055,5))
    A(poly('bump',[(7.27,.30),(7.80,.29),(7.975,.36),(8.02,.50),(8.02,.76),(7.92,.83),(7.60,.83),(7.52,.72),(7.27,.70)],-1.075,1.075,PL,.035,4))
    A(poly('archtrim',arc(6.72,.43,.560,-4,184,30)+arc(6.72,.43,.505,184,-4,30),-1.082,-.95,PL,.008,2))
    gx=[(6.44,1.86),(7.30,1.80),(7.46,1.83),(7.40,2.06),(7.22,2.44),(7.14,2.50),(6.50,2.50),(6.44,2.44)]; A(poly('sideglass',gx,-1.068,-1.02,GL,.012,2)); IN=lambda n,c,e=0:(lambda m:(m.set(Base_Color=srgb(c),Roughness=.03),m.b.inputs['Coat Weight'].__setattr__('default_value',1),m.b.inputs['Coat Roughness'].__setattr__('default_value',.01),m.b.inputs['Emission Color'].__setattr__('default_value',(*srgb(c),1)),m.b.inputs['Emission Strength'].__setattr__('default_value',e),m.m)[-1])(Mat(n))
    fw=IN('farwin','#b9bcb4',.55); ws=IN('scr','#c3d0d6',.8); dk=IN('inside','#15191b')
    for i,(q,mt) in enumerate((([(6.465,1.90),(6.775,1.895),(6.74,2.30),(6.70,2.345),(6.465,2.35)],fw),([(6.885,1.95),(7.10,1.90),(7.375,1.90),(7.325,2.07),(7.225,2.27),(7.17,2.33),(6.86,2.335)],ws),(smooth_line([(6.40,1.70),(6.74,1.72),(6.72,1.98),(6.665,2.16),(6.64,2.22),(6.645,2.36),(6.60,2.40),(6.53,2.40),(6.50,2.35),(6.50,2.24),(6.42,2.20)],6),dk),([(6.98,1.80),(7.42,1.78),(7.40,1.965),(7.21,1.985),(7.05,1.94)],dk))): A(poly('in%d'%i,q,-1.0695-.0006*i,-1.060,mt))
    A(tube([(7.04,-1.0725,1.93),(7.10,-1.0725,2.02),(7.185,-1.0725,2.125)],.011)); O[-1].data.materials.append(dk)
    A(poly('gasket',[(6.405,1.825),(7.31,1.762),(7.505,1.80),(7.44,2.075),(7.25,2.475),(7.16,2.535),(6.48,2.535),(6.405,2.465)],-1.064,-1.02,BK,.004,2)); A(box(7.21,-1.074,1.80,.028,.03,.62,BK,.003,'qbar'))
    A(poly('screen',[(7.945,1.60),(7.835,1.92),(7.695,2.27),(7.60,2.46),(7.54,2.44),(7.63,2.25),(7.77,1.90),(7.88,1.60)],-.95,.95,GL,.01,2)); A(poly('visor',[(7.56,2.56),(7.86,2.40),(7.875,2.42),(7.60,2.62)],-.98,.98,matt('vis','#1d2325',.25),.006,2))
    ln=lambda Q:A((lambda t:(t.data.materials.append(BK),t)[1])(tube([(x,-1.0615,z) for x,z in Q],.0055)))
    ln([(7.55,1.80),(7.53,1.30),(7.42,.98),(7.28,.86)]); ln([(6.375,2.50),(6.355,1.6),(6.35,1.12)]); ln(arc(6.72,.43,.70,55,168,18)); ln([(7.55,1.80),(7.50,2.05),(7.30,2.50),(7.17,2.57),(6.46,2.57),(6.375,2.50)]); ln([(6.36,1.58),(7.53,1.55)])
    A(box(6.47,-1.085,1.62,.19,.03,.045,PL,.012,'handle')); A(box(6.29,-1.10,1.35,.022,.03,.95,BK,.008,'grab')); A(poly('steps',[(7.30,.46),(7.56,.46),(7.56,.74),(7.36,.80)],-1.080,-1.02,BK,.004,2)); [A(box(7.31,-1.095,z,.24,.05,.018,AL,.003,'tread')) for z in(.50,.70)]
    A(box(7.80,-1.075,1.05,.11,.03,.085,AM,.012,'ind')); hl=Mat('lamp'); hl.set(Base_Color=srgb('#dfe6e8'),Roughness=.05); A(poly('headl',[(7.70,.58),(7.985,.56),(8.026,.62),(8.02,.72),(7.72,.72)],-1.085,-.70,hl.m,.02,3)); A(box(7.93,-.72,1.02,.065,1.44,.30,PL,.02,'grille'))
    A(tube([(7.66,-1.05,2.42),(7.74,-1.20,2.44),(7.78,-1.27,2.38)],.013)); O[-1].data.materials.append(BK); A(tube([(7.80,-1.05,1.72),(7.80,-1.20,1.70),(7.80,-1.27,1.78)],.013)); O[-1].data.materials.append(BK); A(box(7.73,-1.37,1.80,.13,.20,.56,BK,.04,'mirror')); 
    A(poly('fairing',smooth_line([(7.20,2.62),(6.95,2.86),(6.70,3.14),(6.50,3.34)],8,False)+[(6.40,3.36),(6.38,2.62)],-1.0,1.0,P,.05,4)); A(box(6.03,-.85,.86,.24,1.7,2.3,matt('gap','#101314',.8),.0,'dark')); A(tube([(6.14,-.98,.9),(6.14,-1.0,1.6),(6.14,-.98,2.5)],.045)); O[-1].data.materials.append(PL)
    A(box(6.62,-.9,1.35,.5,1.8,.9,matt('seat','#1a1e21',.8),.08,'seat'))
    def lettering(s_,x,y,z,size,mt):
        c=D.curves.new('tx','FONT'); c.font=D.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'park500.ttf')); c.body=s_; c.size=size; c.extrude=.0012; c.space_character=.97; o=D.objects.new('tx',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(x,y,z); refresh(); me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); me.materials.clear(); me.materials.append(mt); q=D.objects.new('txt',me); bpy.context.collection.objects.link(q); D.objects.remove(o,do_unlink=True); return A(q)
    SG=matt('sign','#f1ebdd',.5); lettering=lettering if not CL else (lambda *a:None); lettering('Sureline',6.50,-1.0655,1.33,.225,SG); lettering('Finishing',6.505,-1.0655,1.155,.170,SG); lettering('Sureline Finishing',.42,-1.2125,Z1-.075,.118,matt('sign2','#17464d',.5)); lettering('01566 776630',4.72,-1.2125,Z1-.075,.118,matt('sign3','#17464d',.5))
    # ---------------------------------------------------------------- the staircase, on its side, on three timbers, strapped down
    st=make_stair(H=3.5,n=15,turn=1.12,R=1.12); refresh(); st.matrix_world=Matrix.Translation((1.62,-.02,2.27))@Matrix.Rotation(math.radians(float(E('SPIN','40'))),4,'X')@Matrix.Rotation(math.radians(90),4,'Y'); LD=[st]; OR=matt('strap','#e0761c',.6)
    [A(box(x,-.75,1.10,.12,1.5,.055,PLY,.004,'timber')) for x in(1.95,3.35,4.70)]
    for x in(2.35,3.50,4.62):
        V=[];Q=[(-1.19,1.03),(-1.18,1.16),(-.155,2.315)]+[(-.02+.118*math.cos(a),2.27+.118*math.sin(a)) for a in np.linspace(math.radians(140),math.radians(40),14)]+[(.12,2.315),(1.10,1.16)]
        for y,z in Q: V+=[(x,y,z),(x+.05,y,z)]
        A(mesh('strap',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(Q)-1)],OR)); rq=box(-.012,-.02,-.075,.074,.035,.15,AL,.006,'ratchet'); rq.location=(x,-1.07,1.30); rq.rotation_euler=(math.radians(-41),0,0); A(rq)
    gl_=light((3.0,0,Z1+.02),(3.0,0,0),5.2,float(E('INSIDE','26')),(1,.99,.96),size_y=2.0); O.append(gl_)      # daylight through the roof sheet
    refresh(); return O,LD
def park(objs,loc):
    e=D.objects.new('lorry',None); bpy.context.collection.objects.link(e); refresh()
    for o in objs: M=o.matrix_world.copy(); o.parent=e; o.matrix_parent_inverse=Matrix(); o.matrix_world=M
    refresh(); e.location=loc; refresh(); return e
