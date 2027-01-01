"""The closed tin of the last screen, from the live page (assets/ny3/lid-*), without the pale rings of paint round its foot.  SITE=/path/to/site python3 lid.py      writes SITE/assets/scroll2/lid-*"""
import os,cv2,numpy as np
from PIL import Image
S=os.environ['SITE']; A,O=f'{S}/assets/ny3',f'{S}/assets/scroll2'
def clean(f,c):
    """c: the middle of the tin and the half axes of an ellipse that holds the tin and its wire, and nothing of the rings (parts of the width)"""
    a=np.asarray(Image.open(f).convert('RGB')).copy(); h,w=a.shape[:2]; cx,cy,ra,rb=[v*w for v in c]; x0,x1,y0,y1=round(cx-1.35*ra),round(cx+1.35*ra),round(cy),round(cy+1.4*rb); p=a[y0:y1,x0:x1]; k=w/4800
    y,x=np.mgrid[y0:y1,x0:x1]; keep=((x-cx)/ra)**2+((y-cy)/rb)**2<1; g=p.astype(int); q=p.copy(); q[keep]=np.median(p[~keep],0).astype('uint8'); soft=cv2.medianBlur(q,2*round(60*k)+1).astype(int)
    m=((g-soft).max(-1)>7)&~keep; m=cv2.morphologyEx(m.astype('uint8'),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); m=cv2.dilate(m,np.ones((round(21*k)|1,)*2,np.uint8)); m[keep]=0; print(os.path.basename(f),a.shape,'ring',int(m.sum()))
    a[y0:y1,x0:x1]=cv2.inpaint(p[...,::-1].copy(),m,max(3,12*k),cv2.INPAINT_TELEA)[...,::-1]; return Image.fromarray(a)
def put(im,n,ws,W):
    for w in ws: q=im if w==W else im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); q.save(f'{O}/{n}-{w}.webp',quality=84,method=6); q.save(f'{O}/{n}-{w}.avif',quality=62,speed=4); print(n,w,os.path.getsize(f'{O}/{n}-{w}.avif')//1024,os.path.getsize(f'{O}/{n}-{w}.webp')//1024,'KB')
if __name__=='__main__':
    put(clean(f'{A}/lid-d-4800.webp',(.6267,.3125,.125,.146)),'lid-d',(1600,2400,3900,4800),4800)
    put(clean(f'{A}/lid-p-1550.webp',(.5806,1.1013,.3,.3587)),'lid-p',(800,1200,1550),1550)
