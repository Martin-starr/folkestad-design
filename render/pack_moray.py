"""Turns a render set into what tide.js reads: pack_moray.py out/moray t/m <width of the data map>"""
import sys,json,numpy as np,cv2
from PIL import Image
P,O,w=sys.argv[1],sys.argv[2],int(sys.argv[3]); a=np.load(P+'-data.npy'); h0,w0=a.shape[:2]; h=round(h0*w/w0); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_NEAREST) if w!=w0 else a
z,Y,k=a[...,0],a[...,1],np.round(a[...,2]); LO,HI=6.0,900.0; sky=Y<=0; Y=np.where(sky,HI,np.clip(Y,LO,HI)); r=np.log(Y/LO)/np.log(HI/LO)*255
# distance along the ground, so that the shader can work out the height again: dither it, neighbours put it back together
g=np.random.default_rng(1).random(r.shape)-.5; v=np.where(k<.5,r+g,r); im=np.zeros((h,w,3),'u1'); im[...,0]=np.clip(np.round(v),0,255); im[...,1]=np.where(sky,0,k); Image.fromarray(im).save(O+'-data.webp',lossless=True,quality=100,method=6)
import os; print('data',w,h,os.path.getsize(O+'-data.webp')//1024,'KB')
