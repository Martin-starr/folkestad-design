"""Paint as a height map. Everything a roller leaves behind: nap texture, fat edges, dry ends. Units are millimetres.
   Used for the plate, the screen and the painted words. numpy + OpenCV only, float32."""
import numpy as np, cv2
def rng(s): return np.random.default_rng(s)
def noise(h,w,cell,seed=0,sx=1.0,sy=1.0):
    """smooth noise with features about `cell` pixels, 0..1"""
    r=rng(seed); a=r.random((max(2,int(h/(cell*sy))+3),max(2,int(w/(cell*sx))+3)),np.float32); b=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC); return b
def fbm(h,w,cell,oct=4,seed=0,gain=.5,sx=1.0,sy=1.0):
    o=np.zeros((h,w),np.float32); a=1.0; t=0.0
    for i in range(oct): o+=a*noise(h,w,max(1.2,cell/2**i),seed+i*17,sx,sy); t+=a; a*=gain
    return o/t
def band(h,w,cell,seed=0,sx=1.0,sy=1.0):
    """band-passed bumps, about -1..1"""
    n=rng(seed).standard_normal((h,w)).astype(np.float32); a=cv2.GaussianBlur(n,(0,0),sigmaX=max(.4,cell*.30*sx),sigmaY=max(.4,cell*.30*sy)); b=cv2.GaussianBlur(n,(0,0),sigmaX=cell*.62*sx,sigmaY=cell*.62*sy); o=a-b; return o/(o.std()*2.2+1e-6)
def smooth(a,b,x): t=np.clip((x-a)/(b-a+1e-9),0,1); return t*t*(3-2*t)
def nap(h,w,ppm,seed=0,horizontal=True):
    """what the fleece prints: 2.5 to 6 mm pimples, a little longer along the way it rolled"""
    s=(1.35,1.0) if horizontal else (1.0,1.35); return .55*band(h,w,5.2*ppm,seed,*s)+.33*band(h,w,2.6*ppm,seed+5,*s)+.12*band(h,w,1.2*ppm,seed+9)
def streaks(h,w,ppm,seed,horizontal=True):
    """what decides where a roller that runs dry still leaves paint: fine fleece, streaks the way it rolled, clumps. Returns (press, across)"""
    if not horizontal: a,b=streaks(w,h,ppm,seed); return a.T,b.T
    ac=noise(1,h,26*ppm,seed+70)[0][:,None]*.6+noise(1,h,9*ppm,seed+71)[0][:,None]*.4
    return band(h,w,1.15*ppm,seed+1,1.7,1.0)*.50+band(h,w,2.7*ppm,seed+2,2.4,1.0)*.55+band(h,w,9*ppm,seed+3,3.2,1.0)*.55+(noise(h,1,2.2*ppm,seed+4)-.5)*.56,ac
