import numpy as np, cv2
from scipy import ndimage
c=np.load('c2.npy');h=np.load('h.npy');CX,CY,Rg,S,pxmm=np.load('geom.npy')
yy,xx=np.mgrid[0:2600,0:2600];rr=np.hypot(xx-1300,yy-1300);inside=rr<=1228.6
# ---------- cleanup: slivers < 0.42 mm, then narrow terraces ----------
for it in range(4):
    lost=np.zeros(c.shape,bool)
    for k in range(4):
        m=((c==k)&inside).astype(np.uint8);n_,lab_,st_,_=cv2.connectedComponentsWithStats(m)
        dt_=cv2.distanceTransform(m,cv2.DIST_L2,5);mx=ndimage.maximum(dt_,lab_,index=np.arange(n_))
        th=np.nonzero(mx*2/pxmm<0.42)[0];th=th[th>0];lost|=np.isin(lab_,th)
    print('sliver px',lost.sum())
    if not lost.any():break
    keep=~lost&inside;ii=ndimage.distance_transform_edt(~keep,return_distances=False,return_indices=True)
    c[lost]=c[ii[0][lost],ii[1][lost]];h[lost]=h[ii[0][lost],ii[1][lost]]
key=(c+1)*100+np.round(h*10).astype(int);key[c<0]=-1;thin=np.zeros(c.shape,bool)
for v in np.unique(key[key>0]):
    m=(key==v).astype(np.uint8);n_,lab_,st_,_=cv2.connectedComponentsWithStats(m);dt_=cv2.distanceTransform(m,cv2.DIST_L2,5)
    mx=ndimage.maximum(dt_,lab_,index=np.arange(n_));ids=np.nonzero(mx*2/pxmm<0.3)[0];ids=ids[ids>0];thin|=np.isin(lab_,ids)
for k in range(4):
    tt=thin&(c==k);gd=(c==k)&~thin
    if tt.any():
        ii=ndimage.distance_transform_edt(~gd,return_distances=False,return_indices=True);h[tt]=h[ii[0][tt],ii[1][tt]]
print('terrace px',thin.sum())
np.save('c2.npy',c);np.save('h.npy',h)
