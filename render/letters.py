"""The story of the wall as steel letters: outlines from Manrope 800, set the way the browser sets it, in stage pixels. python letters.py  writes type/<name>.json: pieces = [[outer, hole, ...], ...], dots = [[x, y, r, 'steel' | 'paint'], ...]"""
import os,json,sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
H=os.path.dirname(os.path.abspath(__file__)); F=H+'/tex/Manrope-800.ttf'; tt=TTFont(F); GS=tt.getGlyphSet(); UPM=tt['head'].unitsPerEm; face=hb.Face(open(F,'rb').read()); fnt=hb.Font(face)
def flat(cmds,n=14):
    """contours as point lists"""
    out=[]; cur=[]; p=None
    for op,a in cmds:
        if op=='moveTo': cur=[a[0]]; p=a[0]
        elif op=='lineTo': cur.append(a[0]); p=a[0]
        elif op=='qCurveTo':
            pts=list(a); on=[]
            for i in range(len(pts)-1):
                c=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                for k in range(1,n+1): t=k/n; cur.append(((1-t)**2*p[0]+2*t*(1-t)*c[0]+t*t*e[0],(1-t)**2*p[1]+2*t*(1-t)*c[1]+t*t*e[1]))
                p=e
        elif op=='curveTo':
            c1,c2,e=a
            for k in range(1,n+1): t=k/n; cur.append(tuple((1-t)**3*p[j]+3*t*(1-t)**2*c1[j]+3*t*t*(1-t)*c2[j]+t**3*e[j] for j in(0,1)))
            p=e
        elif op in('closePath','endPath'):
            if len(cur)>2: out.append(cur)
            cur=[]
    return out
def glyph(name):
    pen=DecomposingRecordingPen(GS); GS[name].draw(pen); cs=flat(pen.value); area=lambda c:sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)))/2
    pos=[Polygon(c).buffer(0) for c in cs if area(c)<0]; neg=[Polygon(c).buffer(0) for c in cs if area(c)>0]; g=unary_union(pos); return g.difference(unary_union(neg)) if neg else g
def setline(t,z,x,y,tr,ws,gap=0,extra={}):
    """pieces of steel for one line of type"""
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(fnt,b,{'kern':True,'liga':False,'clig':False}); s=z/UPM; order=tt.getGlyphOrder(); X=x; P=[]
    from shapely.affinity import affine_transform as at
    last=None
    for i,(inf,ps) in enumerate(zip(b.glyph_infos,b.glyph_positions)):
        g=glyph(order[inf.codepoint]); X+=extra.get(t[max(0,inf.cluster-1):inf.cluster+1],0)*z if inf.cluster else 0
        if not g.is_empty:
            q=at(g,[s,0,0,-s,X+ps.x_offset*s,y-ps.y_offset*s])
            if last is not None:      # real letters cannot run into each other: push this one until a saw blade fits between
                from shapely.affinity import translate as mv
                d=q.distance(last)
                if q.intersects(last) or d<GAPMIN*z:
                    k=0
                    while q.intersects(last) or q.distance(last)<GAPMIN*z: q=mv(q,.1,0); X+=.1; k+=1
            P.append(q); last=q
        X+=ps.x_advance*s+tr*z+(ws*z if t[inf.cluster]==' ' else 0)
    return P,X-tr*z
GAPMIN=.0125      # the smallest gap, in ems
LSB=dict(d=.03,I=.08,o=.028,t=.01,N=.07,J=.02,f=.03,s=.03,w=.02,i=.08,n=.069,y=.01)
WALL=dict(en=dict(d=(['I painted steel','offshore for close','to fifteen years.','Now, websites*'],176.4,163.5,200,48),p=(['I painted','steel','offshore','for close','to fifteen','years.','Now,','websites*'],84.2,0,77,16)),
          no=dict(d=(['Jeg malte stål','offshore i nesten','femten år.','Nå: nettsider*'],181,165,200,48),p=(['Jeg malte','stål','offshore','i nesten','femten år.','Nå:','nettsider*'],79.6,0,76,16)),
          xx=dict(d=(['I painted ships','in dry dock for','twelve years.','Now, websites*'],181,165,200,48),p=(['I painted','ships in','dry dock','for twelve','years.','Now,','websites*'],82.8,0,79,16)))
GP=dict(en=[0]*6+[16]*2,no=[0]+[20]*4+[31]*2,xx=[0,3]+[13]*3+[25]*2)
def make(k,v):
    L,z,y,st,x=WALL[k][v]; gp=GP[k] if v=='p' else [0]*9; y=(330-((len(L)-1)*st+gp[len(L)-1])/2+z*.36) if v=='p' else y; tr=-.066 if v=='d' else -.062; P=[]; D=[]; ends=[]
    for i,t in enumerate(L):
        q=t.rstrip('.*'); by=y+i*st+gp[i]; g,X=setline(q,z,x-LSB[q[0]]*z,by,tr,.035); P+=g
        if q!=t: r=.1175*z; D.append([X+tr*z+(.115 if v=='d' else .105)*z+r+.03*z,by-r,r,'paint' if t[-1]=='*' else 'steel']); X=D[-1][0]+r
        ends.append(round(X,1))
    U=unary_union(P); U=list(U.geoms) if isinstance(U,MultiPolygon) else [U]; js=dict(pieces=[[[[round(a,3),round(b,3)] for a,b in ring.simplify(.02).coords[:-1]] for ring in [p.exterior,*p.interiors]] for p in U],dots=D)
    from itertools import combinations
    near=sorted((round(a.distance(b),2) for a,b in combinations(U,2) if a.distance(b)<6))[:6]
    os.makedirs(H+'/type',exist_ok=True); json.dump(js,open(f'{H}/type/wall-{k}-{v}.json','w'),separators=(',',':')); print(k,v,'pieces',len(U),'of',len(P),'glyphs, closest',near,'line ends',ends)
if __name__=='__main__': [make(k,v) for k in WALL for v in('d','p')]
