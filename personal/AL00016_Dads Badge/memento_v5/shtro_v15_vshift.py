# move the ట+ra vattus along the arc (reading direction) by K px so the full Mandali ష tail clears them
import numpy as np,cv2,sys
from scipy import ndimage
from PIL import Image
K=float(sys.argv[1]);out=sys.argv[2]
c13=np.load('work/c2_v13.npy');c=np.load('work/c2_v15.npy');h=np.load('work/h_v15.npy')
X0,Y0,X1,Y1=560,440,900,760
L,n=ndimage.label(c13[Y0:Y1,X0:X1]==1);vat=np.zeros((Y1-Y0,X1-X0),bool)
for i in range(1,n+1):
    y,x=ndimage.center_of_mass(L==i)
    if 110<y<175 and 175<x<265: vat|=L==i
cy,cx=ndimage.center_of_mass(vat);gx,gy=cx+X0-1300,cy+Y0-1300;r=np.hypot(gx,gy);tx,ty=-gy/r,gx/r
if tx<0: tx,ty=-tx,-ty
M=np.float32([[1,0,K*tx],[0,1,K*ty]])
import os
SC=float(os.environ.get('SC','1'))
vs=cv2.warpAffine(vat.astype(np.uint8),M,(vat.shape[1],vat.shape[0]),flags=cv2.INTER_NEAREST)>0
if SC!=1:
    ys_,xs_=np.nonzero(vs);rr_=np.hypot(xs_+X0-1300,ys_+Y0-1300);j=np.argmin(rr_)
    vy,vx=ndimage.center_of_mass(vs);ux,uy=(vx+X0-1300),(vy+Y0-1300);nrm=np.hypot(ux,uy);ux,uy=ux/nrm,uy/nrm
    rin=rr_.min();px_,py_=1300+ux*rin-X0,1300+uy*rin-Y0   # innermost point on the vattu axis
    Ms=cv2.getRotationMatrix2D((float(px_),float(py_)),0,SC)
    vs=cv2.warpAffine(vs.astype(np.uint8),Ms,(vat.shape[1],vat.shape[0]),flags=cv2.INTER_LINEAR)>0
TA=os.environ.get('TA')
if TA:
    for _ in range(3):
        ys_,xs_=np.nonzero(vs);a_=np.degrees(np.arctan2(ys_+Y0-1300,xs_+X0-1300)).mean();r_=np.hypot(xs_+X0-1300,ys_+Y0-1300).mean()
        Mr=cv2.getRotationMatrix2D((1300-X0,1300-Y0),-(float(TA)-a_),1.0)
        vs=cv2.warpAffine(vs.astype(np.uint8),Mr,(vat.shape[1],vat.shape[0]),flags=cv2.INTER_NEAREST)>0
    print('vattu angle now',round(np.degrees(np.arctan2(np.nonzero(vs)[0]+Y0-1300,np.nonzero(vs)[1]+X0-1300)).mean(),2))
W=c[Y0:Y1,X0:X1];Hh=h[Y0:Y1,X0:X1]
W[vat]=0;Hh[vat]=3.0
sha=(W==1).copy()
W[vs]=1;Hh[vs]=4.0
others=sha
d=cv2.distanceTransform((~vs).astype(np.uint8),cv2.DIST_L2,5)
print('K',K,'min gap vattu-to-anything mm',round(d[others].min()/24.572,2))
np.save('work/c2_v15b.npy',c);np.save('work/h_v15b.npy',h)
img=np.full(W.shape+(3,),235,np.uint8);img[W==1]=(190,30,40)
Image.fromarray(img).resize((680,640),Image.LANCZOS).save(out)
# optional: trim ష pixels closer than GAP mm to the moved vattus (tail tip only)
import os
G=float(os.environ.get('GAP','0'))
if G>0:
    tr=sha&(d<G*24.572);W[tr]=0;Hh[tr]=3.0
    R=(W==1).astype(np.uint8);R2=cv2.morphologyEx(R,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    off=(R==1)&(R2==0)&~vs;W[off]=0;Hh[off]=3.0
    print('trimmed px',tr.sum())
    np.save('work/c2_v15b.npy',c);np.save('work/h_v15b.npy',h)
    img=np.full(W.shape+(3,),235,np.uint8);img[W==1]=(190,30,40)
    Image.fromarray(img).resize((680,640),Image.LANCZOS).save(out)
