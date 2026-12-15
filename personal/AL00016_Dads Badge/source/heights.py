import cv2, numpy as np
from scipy import ndimage
W_,R_,Y_,G_=0,1,2,3
c=np.load('work/c2.npy'); CX,CY,R,S,pxmm=np.load('work/geom.npy')
qr,qb=np.load('work/zones.npy'); rr=407; 
Hh,Ww=c.shape; yy,xx=np.mgrid[:Hh,:Ww]; r=np.hypot(xx/S-CX,yy/S-CY)
inside=c>=0
def disk(mm):
    p=max(1,int(round(mm*pxmm/2))); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*p+1,2*p+1))
BASE=2.0
h=np.zeros(c.shape,np.float32)
inner=qr<rr-4; band=(~inner)&(qb<522); beadz=(qb>=522)
rim=r>R-12
# inner disc
yel=((c==Y_)&inner).astype(np.uint8)
core=cv2.erode(yel,disk(3.0)); n,lab,st,_=cv2.connectedComponentsWithStats(core)
core=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
hand=cv2.dilate(core,disk(3.6)).astype(bool)&(yel>0)
n,lab,st,_=cv2.connectedComponentsWithStats(hand.astype(np.uint8)); hand=lab==1+np.argmax(st[1:,4])
handfill=ndimage.binary_fill_holes(cv2.morphologyEx(hand.astype(np.uint8),cv2.MORPH_CLOSE,disk(1.2)))
h[inner&(c==R_)]=3.0; h[inner&(c==Y_)]=3.4; h[inner&(c==W_)]=3.4; h[inner&(c==G_)]=3.8
h[hand]=4.4; h[handfill&~hand&(c==R_)]=4.0
# band
h[band&(c==W_)]=3.0; h[band&(c==R_)]=3.7; h[band&(c==G_)]=3.7; h[band&(c==Y_)]=3.4
ring=(c==G_)&(qr>rr-8)&(qr<rr+20); h[ring]=3.8
# bead zone
h[beadz&(c==R_)]=3.0; h[beadz&(c==W_)]=3.6; h[beadz&(c==Y_)]=3.8; h[beadz&(c==G_)]=3.4
h[rim&inside]=4.2
h[~inside]=0
np.save('work/h.npy',h)
# lit render
pal=np.array([[236,230,214],[200,32,30],[248,200,28],[38,128,52]],np.float32)/255
col=pal[np.clip(c,0,3)]
hs=cv2.GaussianBlur(h,(0,0),0.8)*pxmm   # height in px units
gy,gx=np.gradient(hs)
nrm=np.dstack([-gx,-gy,np.ones_like(hs)]); nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)
L=np.array([-0.5,-0.6,0.62]); L/=np.linalg.norm(L)
diff=np.clip((nrm*L).sum(2),0,1); 
Hv=(L+np.array([0,0,1]));Hv/=np.linalg.norm(Hv); spec=np.clip((nrm*Hv).sum(2),0,1)**40
img=col*(0.3+0.7*diff[...,None]/L[2])+0.18*spec[...,None]
img=np.clip(img,0,1); img[~inside]=1
# drop shadow-ish background
out=(img*255).astype(np.uint8)
cv2.imwrite('work/relief_top.png',cv2.cvtColor(out,cv2.COLOR_RGB2BGR))
print({k:float(v) for k,v in zip(*np.unique(h[inside],return_counts=True))})
