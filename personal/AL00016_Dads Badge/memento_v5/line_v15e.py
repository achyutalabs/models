# v15d: slide the rest of the top line (from ప on) left by DEL deg to close the gap after ష్ట్రో, then re-centre the whole line
import numpy as np,cv2,sys
from scipy import ndimage
DEL=float(sys.argv[1])
c=np.load('work/c2_v15e0.npy');h=np.load('work/h_v15e0.npy')
yy,xx=np.mgrid[0:2600,0:2600];rr=np.hypot(xx-1300,yy-1300);aa=(np.degrees(np.arctan2(yy-1300,xx-1300))+360)%360
band=(rr>=845)&(rr<1050)&(yy<1300)
T=(c==1)&band
L,n=ndimage.label(T)
# the vattu cluster: components around image (780,580)
cl_max=0
for i in range(1,n+1):
    q=L==i;y,x=ndimage.center_of_mass(q)
    if 480<y<720 and 640<x<830: cl_max=max(cl_max,aa[q].max())
rest=np.zeros_like(T)
for i in range(1,n+1):
    q=L==i
    if aa[q].min()>cl_max-0.5: rest|=q
print('cluster max angle',round(cl_max,2),'rest px',rest.sum())
def rot(m,deg):
    M=cv2.getRotationMatrix2D((1300,1300),-deg,1.0)   # +deg = increasing image angle
    return cv2.warpAffine(m.astype(np.uint8),M,(2600,2600),flags=cv2.INTER_NEAREST)>0
left=T&~rest
newT=rot(left,DEL/2)|rot(rest,-DEL/2)
a=aa[T];b=aa[newT];print('span before',round(a.min(),2),round(a.max(),2),'mid',round((a.min()+a.max())/2,2),' after',round(b.min(),2),round(b.max(),2),'mid',round((b.min()+b.max())/2,2))
c[T]=0;h[T]=3.0;c[newT]=1;h[newT]=4.0
# min gap between the cluster and ప
L2,n2=ndimage.label(newT);lr=rot(rest,-DEL/2);ll=rot(left,DEL/2)
d=cv2.distanceTransform((~lr).astype(np.uint8),cv2.DIST_L2,5);print('min gap left part to rest mm',round(d[ll].min()/24.572,2))
np.save('work/c2_v15e.npy',c);np.save('work/h_v15e.npy',h)
