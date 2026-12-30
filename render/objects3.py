"""Five more things people get blasted: a pressure vessel, a bollard, a fan rotor and a stone column (the bridge is in objects2.py). Same rule as before: z is up, the object stands on z=0."""
from objects2 import *
def upright(prof,seg=128,name='turned'):   # prof: (height, radius)
    o=lathe(prof,seg,name); o.rotation_euler=(0,-math.pi/2,0); refresh(); o.data.transform(o.matrix_world); o.matrix_world=Matrix(); return o
def make_tank(L=4.3,R=.98):
    o=[]; q=[i/14 for i in range(15)]; dome=[(-L/2-.44*math.sin(a*math.pi/2),R*math.cos(a*math.pi/2)**.62) for a in q]; prof=[(x,max(r,.0001)) for x,r in reversed(dome)]+[(-L/2+.02,R)]+[(L/2-.02,R)]+[(-x,max(r,.0001)) for x,r in dome]
    o.append(lathe(prof,160,'shell'))
    for x in(-L/2,L/2,-.02): s=lathe([(x-.014,R),(x-.008,R+.009),(x+.008,R+.009),(x+.014,R)],160,'weld'); o.append(s)
    def neck(x,r,h,bolts,z0=R-.06):
        o.append(cyl((x,0,z0+h/2),r,h,None,(0,0,0),64,.004)); 
        for k in(0,1): o.append(cyl((x,0,z0+h+.022+.05*k),r*1.62,.042,None,(0,0,0),64,.006))
        for i in range(bolts): a=2*math.pi*(i+.5)/bolts; o.append(cyl((x+math.cos(a)*r*1.38,math.sin(a)*r*1.38,z0+h+.048),r*.10,.16,None,(0,0,0),6,.003))
    neck(-.95,.30,.24,16); neck(.75,.095,.24,8); neck(1.35,.065,.24,8)
    n=cyl((L/2+.44+.09,0,-.1),.13,.34,None,(0,math.pi/2,0),64,.004); o.append(n)
    for k in(0,1): o.append(cyl((L/2+.70+.045*k,0,-.1),.225,.038,None,(0,math.pi/2,0),64,.005))
    for i in range(8): a=2*math.pi*(i+.5)/8; o.append(cyl((L/2+.72,math.cos(a)*.182,-.1+math.sin(a)*.182),.018,.14,None,(0,math.pi/2,0),6,.003))
    for x in(-1.35,1.35):      # saddles
        a=[math.radians(d) for d in range(208,333,6)]; pr=[(math.cos(t)*(R+.004),math.sin(t)*(R+.004)) for t in a]+[(.86,-1.42),(-.86,-1.42)]
        s=prism('saddle',pr,.10,None,'x',x-.05); bevel(s,.006,2); o.append(s); o.append(box(x-.19,-1.0,-1.46,.38,2.0,.045,None,.006)); 
        for y in(-.55,0,.55): o.append(box(x-.17,y-.011,-1.42,.34,.022,.36,None,.003))
    refresh(); j=join(o,'tank'); j.location=(0,0,1.46); return j
def make_bollard():
    o=[upright([(0,.0001),(0,.60),(.06,.60),(.075,.585),(.085,.45),(.13,.385),(.22,.335),(.40,.298),(.60,.286),(.70,.292),(.77,.32),(.81,.375),(.845,.415),(.89,.432),(.94,.425),(.985,.385),(1.02,.30),(1.045,.17),(1.05,.0001)],160,'post')]
    for i in range(8): a=2*math.pi*(i+.5)/8; o.append(cyl((math.cos(a)*.515,math.sin(a)*.515,.105),.036,.06,None,(0,0,0),6,.005)); o.append(cyl((math.cos(a)*.515,math.sin(a)*.515,.15),.019,.07,None,(0,0,0),20,.003))
    refresh(); return join(o,'bollard')
def make_fan(R=1.12,B=24):
    o=[]; hub=lathe([(-.34,.0001),(-.335,.05),(-.30,.115),(-.22,.19),(-.12,.245),(-.02,.275),(.0,.285),(.30,.30),(.34,.29),(.34,.0001)],128,'hub'); o.append(hub)   # the axis is x, the nose looks to -x
    for b in range(B):
        t0=2*math.pi*b/B; v=[];f=[];nr,nc=16,9
        for j in range(nr+1):
            u=j/nr; r=.275+(R-.285)*u; beta=math.radians(28+36*u**.8); c=.30+.05*math.sin(u*math.pi)-.02*u; sweep=.05*math.sin(u*2.4)
            for k in range(nc+1):
                s=k/nc-.5; cam=.055*(1-(2*s)**2)*(1-.4*u); ax=s*c*math.cos(beta)-cam*math.sin(beta)+.14; tg=s*c*math.sin(beta)+cam*math.cos(beta)+sweep; a=t0+tg/r; v.append((ax,r*math.cos(a),r*math.sin(a)))
        for j in range(nr):
            for k in range(nc): p=j*(nc+1)+k; f.append((p,p+1,p+nc+2,p+nc+1))
        m=mesh('blade',v,f); [setattr(q,'use_smooth',True) for q in m.data.polygons]; z=m.modifiers.new('s','SOLIDIFY'); z.thickness=.013; z.offset=0; e=m.modifiers.new('b','BEVEL'); e.width=.004; e.segments=2; o.append(m)
    ring=lathe([(-.22,R+.012),(-.26,R+.05),(-.25,R+.10),(-.20,R+.125),(.46,R+.125),(.46,R+.17),(.50,R+.17),(.50,R+.012)],192,'ring'); bevel(ring,.006,2); o.append(ring)
    for i in range(36): a=2*math.pi*i/36; o.append(cyl((.48,math.cos(a)*(R+.148),math.sin(a)*(R+.148)),.011,.07,None,(0,math.pi/2,0),6,.002))
    refresh(); j=join(o,'fan'); j.location=(0,0,R+.17); return j
def make_column(H=6.4,R=.50,F=20):
    o=[box(-.86,-.86,0,1.72,1.72,.30,None,.02,'plinth'),box(-.72,-.72,.30,1.44,1.44,.16,None,.015,'step')]; z=.46; q=[i/10*math.pi for i in range(11)]
    o.append(upright([(z,.0001),(z,.60)]+[(z+.075-.075*math.cos(a),.62+.075*math.sin(a)) for a in q]+[(z+.17,.585),(z+.185,.575)]+[(z+.205+.05*(1-math.cos(a))/1,.575-.045*math.sin(a)) for a in q]+[(z+.33,.585)]+[(z+.375-.045*math.cos(a),.565+.045*math.sin(a)) for a in q]+[(z+.43,.545),(z+.46,.535),(z+.46,.0001)],160,'base'))
    n,m=F*14,90; v=[];f=[]; z0=z+.46
    for j in range(m+1):
        u=j/m; zz=z0+(H-z0)*u; rr=R*(1-.13*u**1.6); end=min(1,max(0,(zz-z0-.05)/.10))**.5
        for i in range(n): a=2*math.pi*i/n; w=abs(((i/14)%1)-.5)*2; fl=math.sqrt(max(0,1-(min(1,(1-w)/.86) if False else min(1,w/.86))**2)); v.append(((rr-.038*fl*end)*math.cos(a),(rr-.038*fl*end)*math.sin(a),zz))
    for j in range(m):
        for i in range(n): p=j*n+i; f.append((p,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    s=mesh('shaft',v,f); [setattr(q_,'use_smooth',True) for q_ in s.data.polygons]; o.append(s); refresh(); return join(o,'column')
