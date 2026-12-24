# v3: same-colour terraces thinner than 0.3 mm take the height of the nearest wider terrace of that colour
import numpy as np, cv2
from scipy import ndimage
c=np.load('work/c2.npy'); h=np.load('work/h.npy'); CX,CY,R,S,pxmm=np.load('work/geom.npy')
key=(c+1)*100+np.round(h*10).astype(int); key[c<0]=-1
thin=np.zeros(c.shape,bool)
for v in np.unique(key[key>0]):
    m=(key==v).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m); dt=cv2.distanceTransform(m,cv2.DIST_L2,5)
    mx=ndimage.maximum(dt,lab,index=np.arange(n)); ids=np.nonzero(mx*2/pxmm<0.3)[0]; ids=ids[ids>0]
    thin|=np.isin(lab,ids)
for k in range(4):
    t=thin&(c==k); good=(c==k)&~thin
    if not t.any(): continue
    idx=ndimage.distance_transform_edt(~good,return_distances=False,return_indices=True)
    h[t]=h[idx[0][t],idx[1][t]]
print('reassigned px',thin.sum()); np.save('work/h.npy',h)
