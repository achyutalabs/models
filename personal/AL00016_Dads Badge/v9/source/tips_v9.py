import numpy as np, cv2
c=np.load('c2.npy');h=np.load('h.npy')
yy,xx=np.mgrid[0:2600,0:2600].astype(np.float32);rr=np.hypot(xx-1300,yy-1300)
k=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
for tx,ty in [(1856,1788),(751,1764)]:
    disk=(np.hypot(xx-tx,yy-ty)<200)&(rr<762.5)&(c!=0)
    R=(c==1).astype(np.uint8)
    Rs=cv2.morphologyEx(cv2.morphologyEx(R,cv2.MORPH_OPEN,k(13)),cv2.MORPH_CLOSE,k(13))
    Rs=cv2.GaussianBlur(Rs.astype(np.float32),(0,0),3)>0.5
    ty_=disk&(c==1)&~Rs;tr=disk&(c==2)&Rs
    c[ty_]=2;h[ty_]=3.4;c[tr]=1;h[tr]=3.0
    print(ty_.sum(),tr.sum())
np.save('c2.npy',c);np.save('h.npy',h)
