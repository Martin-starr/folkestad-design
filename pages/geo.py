"""Cornwall and Devon as one quiet shape, the A30, and the towns. Natural Earth (public domain)."""
import json,math,sys,os
G=json.load(open(os.path.expanduser('~/geo/gb.json')))
def polys(names): 
    for f in G:
        if f['n'] in names:
            g=f['g']; yield from ([g['coordinates'][0]] if g['type']=='Polygon' else [p[0] for p in g['coordinates']])
def proj(lat0,lon0,k): c=math.cos(math.radians(50.6)); return lambda lon,lat:((lon-lon0)*c*k,(lat0-lat)*k)
def simp(P,e):      # Douglas-Peucker
    if len(P)<3: return P
    (x0,y0),(x1,y1)=P[0],P[-1]; L=math.hypot(x1-x0,y1-y0) or 1e-9; d=[abs((x1-x0)*(y0-y)-(x0-x)*(y1-y0))/L if L>1e-6 else math.hypot(x-x0,y-y0) for x,y in P]; i=max(range(len(P)),key=lambda q:d[q])
    return simp(P[:i+1],e)[:-1]+simp(P[i:],e) if d[i]>e else [P[0],P[-1]]
def path(P,close=True): return 'M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in P)+('Z' if close else '')
TOWNS=dict(Launceston=(50.637,-4.360),Penzance=(50.118,-5.537),Falmouth=(50.154,-5.071),Truro=(50.263,-5.051),Newquay=(50.413,-5.076),**{'St Austell':(50.340,-4.790)},Bodmin=(50.470,-4.720),Liskeard=(50.455,-4.465),Bude=(50.830,-4.545),Plymouth=(50.375,-4.143),Okehampton=(50.738,-4.003),Bideford=(51.017,-4.208),Barnstaple=(51.080,-4.060),Tiverton=(50.903,-3.489),Exeter=(50.722,-3.533),Torquay=(50.462,-3.525),Dartmouth=(50.351,-3.579),Sidmouth=(50.680,-3.239),Camborne=(50.213,-5.297),Wadebridge=(50.517,-4.837),Tavistock=(50.550,-4.144),Ilfracombe=(51.209,-4.113))
def miles(a,b):
    (p,l),(q,m)=[[math.radians(v) for v in t] for t in(a,b)]; h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin((m-l)/2)**2; return 2*3958.8*math.asin(math.sqrt(h))
def southwest():
    f=proj(51.26,-5.74,1000); land=''.join(path(simp([f(*p) for p in P],2.2)) for P in polys(('Cornwall','Devon','Plymouth','Torbay')) if len(P)>20)
    A30=[(50.118,-5.537),(50.185,-5.42),(50.222,-5.30),(50.24,-5.225),(50.275,-5.15),(50.345,-5.02),(50.395,-4.93),(50.462,-4.73),(50.561,-4.565),(50.628,-4.36),(50.648,-4.28),(50.70,-4.12),(50.73,-4.0),(50.72,-3.86),(50.71,-3.60),(50.722,-3.533)]
    T=[[n,*[round(v) for v in f(b,a)],round(miles((a,b),TOWNS['Launceston']))] for n,(a,b) in TOWNS.items()]; return land,path([f(b,a) for a,b in A30],False),T
if __name__=='__main__':
    l,a,T=southwest(); print(len(l),a[:80]); print(T)
