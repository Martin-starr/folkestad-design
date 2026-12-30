import numpy as np,json,os,sys,cv2
from PIL import Image
def pos(f):
    """id -> middle x, middle y, the box, and the thickest point: where a dot can sit on metal"""
    a=np.asarray(Image.open(os.path.expanduser(f)).convert('RGB'))[...,0]; i=np.round(a/20).astype(int); H,W=i.shape; o={}
    for k in range(1,i.max()+1):
        y,x=np.nonzero(i==k)
        if len(x)>3:
            d=cv2.distanceTransform((i==k).astype('u1'),cv2.DIST_L2,5); d=cv2.GaussianBlur(d,(0,0),W/700); ty,tx=np.unravel_index(d.argmax(),d.shape)
            o[k]=[round(float(np.median(x))/W,4),round(float((y.min()+y.max())/2)/H,4),round(x.min()/W,4),round(y.min()/H,4),round(x.max()/W,4),round(y.max()/H,4),round(tx/W,4),round(ty/H,4)]
    return o
if __name__=='__main__':
    for f in sys.argv[1:]: print(f); [print(' ',k,v) for k,v in pos(f).items()]
