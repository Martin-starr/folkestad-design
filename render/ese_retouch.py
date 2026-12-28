"""ese_retouch.py raw fin [hall fan pipe back]   What happened to the ESE pictures after the render: the fjord painted into every opening, black corner squares closed (their cause is fixed in hall.py). Everything else is linked. Then: REN=fin python3 ../examples/build_ese.py
   Copy this file for the next page and change the numbers: corners of the opening, horizon, size."""
import os,shutil,subprocess,sys,cv2,numpy as np
if len(sys.argv)<3: sys.exit(__doc__)
RAW,F=[os.path.abspath(os.path.expanduser(a))+'/' for a in sys.argv[1:3]]; V=os.path.dirname(os.path.abspath(__file__))+'/vista.py'; os.makedirs(F+'use',exist_ok=True)
src=lambda n:RAW+n if os.path.exists(RAW+n) else None
def corners(f,spots):
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED); g=a[:,:,:3].max(2); k=0
    for x,y,side in spots:                     # a black square near x,y: the frame next to it is copied over it
        r=26; X0=max(0,x-r); Y0=max(0,y-r); sub=np.ascontiguousarray((g[Y0:y+r,X0:x+r]<14).astype(np.uint8)); n,l,st,c=cv2.connectedComponentsWithStats(sub,connectivity=8); best=max(range(1,n),key=lambda i:st[i][4],default=0)
        if not best: print('  none at',x,y); continue
        bx,by,bw,bh,_=map(int,st[best]); X=X0+bx-1; Y=Y0+by-1; bw+=2; bh+=2; o=bw+1 if side>0 else -(bw+1); a[Y:Y+bh,X:X+bw]=a[Y:Y+bh,X+o:X+o+bw]; k+=1
    cv2.imwrite(f,a,[cv2.IMWRITE_PNG_COMPRESSION,3]); print(os.path.basename(f),'corners closed',k)
def vista(*a,**e): subprocess.run([sys.executable,V,*map(str,a)],check=True,env=dict(os.environ,**e))
only=sys.argv[3:]
want=lambda n:not only or n in only
for w in('old','clean'):
    if want('hall'):
        for t in('d','p'): shutil.copy(src(f'{t}-{w}.png'),F); shutil.copy(src(f'{t}-data.png'),F)
        corners(F+f'd-{w}.png',[(1281,990,1),(2021,1004,-1)]); corners(F+f'p-{w}.png',[(21,968,1),(469,987,-1)])
        vista('door',F+f'd-{w}.png','1289,1006 2010,1018 2010,1640 1283,1581',1590,1440,560,F+'d-data.png'); vista('door',F+f'p-{w}.png','26,977 463,994 463,1370 31,1320',215,1220,330,F+'p-data.png')
if want('fan'):
    shutil.copy(src('d3-mix.png'),F+'use/'); shutil.copy(src('p3-mix.png'),F+'use/'); corners(F+'use/d3-mix.png',[(830,568,1),(1865,601,-1)]); corners(F+'use/p3-mix.png',[(527,923,1),(1207,920,-1)])
    vista('door',F+'use/d3-mix.png','842,592 1842,620 1840,1386 841,1395',1290,1200,700)
if want('pipe'):
    for n,cx,cy,r in(('t',1919.6,1241.8,123.1),('t2',1899.6,1188.,270.8),('t3',1919.5,1200.,615.4),('t4',1919.,1200.,1230.8)):
        if src(n+'-clean.png'): shutil.copy(src(n+'-clean.png'),F); vista('into',F+n+'-clean.png',cx,cy,r)
for n in('bits.png','dn.png','dn.json','pn.png','pn.json','dz-clean.png','pz-clean.png','sponge'):
    if not os.path.lexists(F+n): os.symlink(src(n),F+n)
if want('back'):
    for n,hy,un,pal,seed,thr in(('d1',1471,520,'.62','7','208,1350,193'),('p1',1495,330,'.62','7','208,1405,193'),('d4',1903,560,'.62','11','203,1600,186'),('p4',None,360,'.62','11','203,9999,203')):
        if hy is None or not src(n+'-mix.png'): continue
        if os.path.lexists(F+f'use/{n}-mix.png'): os.remove(F+f'use/{n}-mix.png')
        shutil.copy(src(n+'-mix.png'),F+'use/'); vista('behind',F+f'use/{n}-mix.png',hy,un,PALE=pal,SEED=seed,THR=thr)
for n in[f'{t}{i}-mix.png' for t in'dp' for i in(0,2)]+['p4-mix.png']:
    if os.path.lexists(F+'use/'+n): os.remove(F+'use/'+n)
    os.symlink(src(n),F+'use/'+n)
