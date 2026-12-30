import sys
from PIL import Image
import numpy as np
def col(P,ids):      # ids: {number: '#rrggbb'}
    o,w,k,i=[np.asarray(Image.open(f'{P}-{n}.png').convert('RGB')).astype(float)/255 for n in('old','white','black','id')]; q=np.round(i[...,0]*255).astype(int); out=o.copy()
    for a,c in ids.items(): rgb=np.array([int(c[j:j+2],16)/255 for j in(1,3,5)]); m=q==a; out[m]=(k+(w-k)*rgb)[m]
    return Image.fromarray((np.clip(out,0,1)*255).astype('uint8'))
def sheet(ims,out,cols=2,g=10):
    W=max(i.width for i in ims); H=max(i.height for i in ims); r=(len(ims)+cols-1)//cols; S=Image.new('RGB',(cols*(W+g)-g,r*(H+g)-g),'#f0a')
    for n,i in enumerate(ims): S.paste(i,((n%cols)*(W+g),(n//cols)*(H+g)))
    S.save(out); print(S.size)
