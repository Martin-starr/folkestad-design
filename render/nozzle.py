"""The blast nozzle on its hose, lit by the hall while the hall itself stays invisible. One picture with transparency; jet.js moves and scales it along the pipe.
   PORTRAIT=1 for the phone (there the hose leaves to the right, so it never crosses the headline). Prints the numbers jet.js needs. OUT=x/dn python nozzle.py -> x/dn.png and x/dn.json"""
import sys,os,json,math; E=os.environ.get; sys.argv=[sys.argv[0]]
from hall import *
from bpy_extras.object_utils import world_to_camera_view as w2c
S=float(E('S','1')); SPP=int(E('SPP','64')); por=bool(E('PORTRAIT')); W,H=((1240,2100) if por else (2400,1500)); out=E('OUT','out/nozzle'); k=float(E('BIG','1.9')); X=float(E('REFX','6.4')); OFF=float(E('OFF','.62'))
o=build(int(W*S),int(H*S),SPP,por); m,f=photo.blasted('PaintedMetal006',scale=.36,tint=(.5,.55,.95)); f[0].default_value=99; paint_all([o],m)
sc=bpy.context.scene; sc.render.film_transparent=True; [setattr(q,'visible_camera',False) for q in bpy.data.objects if q.type in('MESH','CURVE')]
ang=o.rotation_euler[2]; org=o.location.copy(); ax=Vector((math.cos(ang),math.sin(ang),0)); side=Vector((-ax.y,ax.x,0)); up=Vector((0,0,1)); top=org+ax*X+up*.62
d=(ax*.46+side*.20+up*.86).normalized(); tip=top+d*OFF
q=d.to_track_quat('X','Z'); M=lambda a:tip+d*(a*k)
def turned(name,prof,mat,seg=48): b=lathe([(x*k,r*k) for x,r in prof],seg,name); b.rotation_mode='QUATERNION'; b.rotation_quaternion=q; b.location=tip; b.data.materials.append(mat); bevel(b,.0022*k,2); return b
pu=plain('jacket',E('JACKET','#0f6d51'),.42); st=plain('carbide','#8e9294',.32,1.0); br=plain('brass','#b8924e',.30,1.0); al=plain('alu','#c3c7c8',.36,1.0); ru=plain('rubber','#17191a',.62,0,.25,90); rd=plain('lever','#c23a24',.42); bk=plain('grip','#101213',.5)
turned('bore',[(0,.0095),(0,.0165),(.010,.0165),(.010,.0095)],st); turned('jacket',[(.006,.017),(.006,.0225),(.020,.0245),(.135,.0305),(.150,.0305),(.150,.017)],pu); turned('flange',[(.150,.018),(.150,.0365),(.163,.0365),(.163,.018)],al)
turned('holder',[(.163,.02),(.163,.0405),(.178,.0425),(.186,.0385),(.194,.0425),(.202,.0385),(.210,.0425),(.218,.0385),(.226,.0425),(.262,.0405),(.262,.02)],br); [turned('band',[(a,.028),(a,.0335),(a+.013,.0335),(a+.013,.028)],al) for a in(.285,.335)]
# the hose: straight out of the holder, then up to the ceiling (or away to the right)
P0,P1=M(.25),M(.25)+d*1.15; P2,P3=((P1+side*1.5+up*.55,P1+side*5.2+up*.95+ax*.3) if por else (P1+up*1.5+side*.25,P1+up*6.4+side*.95+ax*.2)); pt=[(P0*(1-t)**3+P1*(3*t*(1-t)**2)+P2*(3*t*t*(1-t))+P3*t**3) for t in[i/90 for i in range(91)]]; e_=(P3-P2).normalized(); pt+=[P3+e_*(.25*i) for i in range(1,21)]   # and on, so it never ends inside the picture
h=tube([tuple(p) for p in pt],.029*k,ru,10); h.data.materials.append(ru)
# dead man's handle and its two thin lines, tied along the hose
n=(side*-.75+up*.1-d*(-.05)); n=(n-d*n.dot(d)).normalized(); grip=M(.41)+n*.040*k
def bar(a,b,r,mat): t=tube([tuple(a),tuple(b)],r,mat,6); t.data.materials.append(mat); return t
bar(grip-d*.055*k,grip+d*.070*k,.015*k,bk); bar(grip-d*.060*k+n*.022*k,grip+d*.062*k+n*.034*k,.0075*k,rd)
for s_ in(-1,1):
    b=n.cross(d)*s_*.010*k; l=tube([tuple(p+n*.036*k+b) for p in pt[7:]],.0052*k,bk,6); l.data.materials.append(bk)
for i in(12,26,42,60): t=(pt[i+1]-pt[i]).normalized(); c=cyl(tuple(pt[i]),.0365*k,.02*k,al if i==12 else bk,tuple(t.to_track_quat('Z','Y').to_euler()),32,.002)
# look a little higher (or further right), so the hose has no end on the page
c=sc.camera; c.data.shift_y=sh=float(E('SHIFT','.0' if por else '.17')); c.data.shift_x=sx=float(E('SHIFTX','.355' if por else '0')); refresh(); asp=1 if por else W/H; asx=H/W if por else 1
new=[b for b in bpy.data.objects if b.type in('MESH','CURVE') and b.visible_camera]; uv=[]
for p in pt+[tip,grip+n*.05*k,tip-side*.05*k,tip+side*.05*k]: a=w2c(sc,c,p); uv.append((a.x,1-a.y))
mx,my=.02,.03; x0,x1=max(0,min(a for a,_ in uv)-mx),min(1,max(a for a,_ in uv)+mx); y0,y1=max(0,min(b for _,b in uv)-my),min(1,max(b for _,b in uv)+my)
r=sc.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,1-y1,1-y0
a=w2c(sc,c,tip); L=c.location; F=(c.matrix_world.to_quaternion()@Vector((0,0,-1))).normalized(); R=(c.matrix_world.to_quaternion()@Vector((1,0,0))).normalized(); U=R.cross(F); kf=c.data.lens/36
rr=lambda v:[round(x,5) for x in v]
json.dump(dict(cam=dict(L=rr(L),F=rr(F),R=rr(R),U=rr(U),kx=round(kf*(H/W if por else 1),5),ky=round(kf*(1 if por else W/H),5)),pipe=dict(o=rr(org),a=rr(ax),d=rr(d),off=OFF),rect=rr((x0+sx*asx,y0-sh*asp,x1-x0,y1-y0)),tip=rr((a.x+sx*asx,1-a.y-sh*asp)),z=round((tip-L).dot(F),4)),open(out+'.json','w'))
t=time.time(); render(out+'.png'); print('nozzle seconds',round(time.time()-t),open(out+'.json').read(),flush=True)
