import sys,numpy as np
from PIL import Image
w,k,o=sys.argv[1:4]; hx=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)])/255; w,k=[np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255 for f in(w,k)]; d=np.clip((w-k)/.12,0,1); im=k*(1-d*(float(sys.argv[5]) if len(sys.argv)>5 else .1))+(w-k)*hx(sys.argv[4] if len(sys.argv)>4 else '#de5307')*1.05; Image.fromarray((im.clip(0,1)*255).round().astype('uint8')).save(o)
