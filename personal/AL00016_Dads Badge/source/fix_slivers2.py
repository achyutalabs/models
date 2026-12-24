# v3: remove ANY colour region thinner than 0.42 mm anywhere (fill from neighbours)
import numpy as np, cv2
from scipy import ndimage
c=np.load('work/c2.npy'); CX,CY,R,S,pxmm=np.load('work/geom.npy'); inside=c>=0
for it in range(3):
    lost=np.zeros(c.shape,bool)
    for k in range(4):
        m=((c==k)&inside).astype(np.uint8)
        n,lab,st,_=cv2.connectedComponentsWithStats(m)
        dt=cv2.distanceTransform(m,cv2.DIST_L2,5)
        mx=ndimage.maximum(dt,lab,index=np.arange(n))
        thin=np.nonzero(mx*2/pxmm<0.42)[0]; thin=thin[thin>0]
        lost|=np.isin(lab,thin)
    print('iter',it,'thin px',lost.sum())
    if not lost.any(): break
    keep=~lost&inside
    idx=ndimage.distance_transform_edt(~keep,return_distances=False,return_indices=True)
    c2=c[idx[0],idx[1]]; c2[~inside]=-1; c=c2
np.save('work/c2.npy',c)
