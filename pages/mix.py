"""mix.py white.png black.png '#hex' out.png [gain] [x0,y0,x1,y1 fractions] [width]"""
import sys,numpy as np
from PIL import Image
w,k=[np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255 for p in sys.argv[1:3]]; c=np.array([int(sys.argv[3][i:i+2],16)/255 for i in(1,3,5)],np.float32); g=float(sys.argv[5]) if len(sys.argv)>5 else 1
im=Image.fromarray(((k+(w-k)*c)*g*255).clip(0,255).round().astype('uint8'))
if len(sys.argv)>6 and sys.argv[6]: b=[float(v) for v in sys.argv[6].split(',')]; im=im.crop((int(b[0]*im.width),int(b[1]*im.height),int(b[2]*im.width),int(b[3]*im.height)))
if len(sys.argv)>7: W=int(sys.argv[7]); im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS)
im.save(sys.argv[4]); print(im.size)
