"""A film again, in light that has a direction, and large enough for a sharp screen. The first film is never touched: the new one is <object>-g.
   python relight.py stair --at .92 look.png     one frame first, to look at
   python relight.py stair --wide 1280           the whole film into frames/stair-g/, 1280 pixels across (left out: the film's own width)
   python relight.py stair --wide 2048 --part 2/4   every fourth frame, starting at the third: one machine's share when many render at once
   LIGHT=1 python stills.py stair                the hero pictures in the same light, into stills-g/
   --spp 40 samples: fewer is faster and grainier.
   The light: one large lamp on the camera's side, a tall one from behind that draws the edges, hardly any fill. The object keeps its camera,
   its place in the picture and its size, so the new frames drop in where the old ones were. assets.py makes the sets from them:
   the film itself at its own width, s/ for phones, x/ for the frame a film comes to rest on (1.6 to 1.76 times the width) and, when the
   frames were rendered larger still (2.56 to 2.88 times fills a 5K screen), xx/ as rendered for the largest screens."""
import sys,os,time,math,bpy
from mathutils import Vector
from studio import light,world,render
def lamps(key=(-24,38,1500),wd=.16,fill=90):
    """new lamps for the scene as it stands, placed by where the camera is. Nothing else is changed"""
    cam=bpy.context.scene.camera; bpy.context.view_layer.update(); P=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type=='MESH' and not o.hide_render for c in o.bound_box]
    lo,hi=Vector(min(p[i] for p in P) for i in range(3)),Vector(max(p[i] for p in P) for i in range(3)); c=(lo+hi)/2; k=max(hi-lo)/4.5; az=math.atan2(cam.location.y-c.y,cam.location.x-c.x)
    pos=lambda turn,up,far:tuple(c+Vector((math.cos(az+math.radians(turn))*math.cos(math.radians(up)),math.sin(az+math.radians(turn))*math.cos(math.radians(up)),math.sin(math.radians(up))))*far*k)
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o,do_unlink=True)
    world(wd,(1,1,1),(.30,.32,.35))
    light(pos(key[0],key[1],11),tuple(c),5.5*k,key[2]*k*k)                          # key: large and soft, high, on the camera's side
    light(pos(150,30,9),tuple(c),1.6*k,900*k*k,(1,.98,.95),size_y=7*k)      # rim: a tall strip from behind, it draws the edges
    light(pos(62,5,8),tuple(c),6*k,fill*k*k,(.92,.96,1))                    # fill: almost nothing, from low on the other side
    if cam.data.dof.use_dof: cam.data.dof.aperture_fstop=max(cam.data.dof.aperture_fstop,8)   # the whole object in focus
# profiles is white and the page tints it, so its shape is all in the light. Its camera walks 46 degrees round it: lamps that stay where they were set would be
# behind the camera at one end (flat) and far to the side at the other (dark). So its lamps walk with the camera, and the key stands further to the side
OWN={'profiles':dict(key=(-42,42,1650),wd=.17,fill=150)}
if __name__=='__main__':
    A=sys.argv[1:]; val=lambda k,d=None:A[A.index(k)+1] if k in A else d; name=A[0]; new=name+'-g'; AT=val('--at'); WIDE=val('--wide'); pi,pn=map(int,val('--part','0/1').split('/')); sys.argv=sys.argv[:1]
    import films; at,f,N=films.F[name](); at(.5); L=OWN.get(name); lamps(**(L or {})); s=bpy.context.scene; s.cycles.samples=int(val('--spp',40)); x=int(WIDE)/s.render.resolution_x if WIDE else 1; s.render.resolution_percentage=round(100*x); a=time.time()
    films.frame(name)
    if AT: at(float(AT)); L and lamps(**L); render(A[A.index('--at')+2])
    else:
        d=f'frames/{new}'; os.makedirs(d,exist_ok=True); open(d+'/x','w').write(str(x))     # how many times the film's own width these frames are: assets.py reads it
        for i in range(N):
            p=f'{d}/{i:03d}.png'
            if i%pn!=pi or os.path.exists(p): continue
            at(i/(N-1)); L and lamps(**L); render(p+'.part.png'); os.rename(p+'.part.png',p)
    print(new,round(time.time()-a,1),'s',flush=True)
