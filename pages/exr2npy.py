import bpy,sys,numpy as np
for f in sys.argv[1:]:
    i=bpy.data.images.load(f); i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*i.channels,'f4'); i.pixels.foreach_get(a); a=a.reshape(h,w,i.channels)[::-1,:,:3]; np.save(f.replace('.exr','.npy'),a); print(f,w,h,[(float(a[...,k].min()),float(a[...,k].max())) for k in range(3)])
