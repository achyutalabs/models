import numpy as np, cv2
from scipy import ndimage
c=np.load('c2_v10.npy');h=np.load('h_v10.npy');c8=np.load('c2_v8.npy')
yy,xx=np.mgrid[0:2600,0:2600].astype(np.float32);rr=np.hypot(xx-1300,yy-1300)
th=(np.degrees(np.arctan2(yy-1300,xx-1300))%360)
k=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
B1=763
Y=(c8==2)&(rr<B1-0.5);ly,_=ndimage.label(Y);hand=ly==ly[1300,1300]
hs=(c==0)&(rr<B1)
n,lab,st,_=cv2.connectedComponentsWithStats(hs.astype(np.uint8))
hs=np.isin(lab,np.argsort(st[1:,4])[::-1][:2]+1)
T=np.round(th*4).astype(int)%1440
ro=np.zeros(1440);np.maximum.at(ro,T[hs],rr[hs])
hm=np.zeros(1440);np.maximum.at(hm,T[hand],rr[hand])
tt=np.arange(1440)/4
lim=np.where(ro>0,ro-25,9999.0)
bot=(tt>45)&(tt<135)&(ro==0);lim[bot]=hm[bot]-3
keep=(rr>=lim[T])&(rr<B1-0.5)&~hand&~hs
# v10 rays
rays10=(c==2)&~hand&(rr<741)
# in keep: v8 yellow -> yellow, v8 red -> red, but keep v10 rays where they are
kz=keep
c[kz&(c8==2)]=2;h[kz&(c8==2)]=3.4
c[kz&(c8==1)&~rays10]=1;h[kz&(c8==1)&~rays10]=3.0
Yk=(c==2)&(rr<B1-0.5)&~hand
wideY=cv2.morphologyEx(Yk.astype(np.uint8),cv2.MORPH_OPEN,k(45))>0
O=(cv2.dilate(hs.astype(np.uint8),k(39))>0)&~hs
tipd=(np.hypot(xx-1856,yy-1788)<200)|(np.hypot(xx-751,yy-1764)<200)
aa_=np.degrees(np.arctan2(yy-1300,xx-1300))
fanside=((xx>1300)&(aa_<41.3))|((xx<1300)&(aa_>139.8))
stub=keep&Yk&~wideY&~rays10&~O&tipd&fanside
c[stub]=1;h[stub]=3.0
print('stub',stub.sum())
# small red islands/notches in keep -> yellow
R=(c==1)&(rr<B1-0.5)&~hand
lr,nr_=ndimage.label(R);sz=ndimage.sum(np.ones_like(lr),lr,range(1,nr_+1))
small=np.isin(lr,np.nonzero(sz<800)[0]+1)&keep
c[small]=2;h[small]=3.4
# smooth yellow/red boundary inside keep
Ym=((c==2)&(rr<B1-0.5)&~hand).astype(np.float32)
Ys=cv2.GaussianBlur(cv2.morphologyEx(cv2.morphologyEx(Ym.astype(np.uint8),cv2.MORPH_CLOSE,k(15)),cv2.MORPH_OPEN,k(15)).astype(np.float32),(0,0),2.5)>0.5
z=keep&~hs&(c!=0)
ty=z&Ys&(c==1);tr=z&~Ys&(c==2)
c[ty]=2;h[ty]=3.4;c[tr]=1;h[tr]=3.0
print('keep',keep.sum(),'small',small.sum(),ty.sum(),tr.sum())
np.save('c2.npy',c);np.save('h.npy',h)
