import cv2, numpy as np
from scipy import ndimage
W_,R_,Y_,G_=0,1,2,3
cls=np.load('work/cls.npy'); H,W=cls.shape
CX,CY,R=650.0,650.0,614.3
S=2; DIAM=100.0
pxmm=2*R*S/DIAM
oh=np.stack([(cls==k).astype(np.float32) for k in range(4)])
up=np.stack([cv2.GaussianBlur(cv2.resize(o,(W*S,H*S),interpolation=cv2.INTER_LINEAR),(0,0),1.4) for o in oh])
c=up.argmax(0)
yy,xx=np.mgrid[:H*S,:W*S]; r=np.hypot(xx/S-CX,yy/S-CY)
inside=r<=R
def disk(mm):
    p=max(1,int(round(mm*pxmm/2))); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*p+1,2*p+1))
def fill_from_nearest(c,lost):
    idx=ndimage.distance_transform_edt(lost,return_distances=False,return_indices=True)
    return c[idx[0],idx[1]]
def drop_specks(c,mm2,region):
    amin=mm2*pxmm**2
    lost=np.zeros_like(region)
    for k in range(4):
        n,lab,st,_=cv2.connectedComponentsWithStats(((c==k)&region).astype(np.uint8),connectivity=4)
        small=np.nonzero(st[:,4]<amin)[0]; small=small[small>0]
        lost|=np.isin(lab,small)
    return fill_from_nearest(c,lost)
# zones (in source px radius)
def q(e):
    (ex,ey),(a,b),ang=e; t=np.radians(ang); X=xx/S-ex; Y=yy/S-ey
    u=X*np.cos(t)+Y*np.sin(t); v=-X*np.sin(t)+Y*np.cos(t)
    return np.hypot(u/(a/2),v/(b/2)), (a+b)/4
qr,rr=q(((659.52,637.68),(800.53,827.65),86.40))
qb,rb=q(((654.50,638.74),(1024.53,1067.24),93.84))
band=(qr>1+10/rr)&(qb<1)
c[band&(c==Y_)]=W_            # bevel outlines around text/leaves -> cream
beadz=(qb>=1)&(r<R-12)
c[(r>R-12)&inside]=Y_         # gold rim
# --- bead zone: clean beads, regenerate 0.5mm gold outline, red ground
bz=c.copy(); bead=((bz==W_)&beadz).astype(np.uint8)
bead=cv2.morphologyEx(bead,cv2.MORPH_OPEN,disk(0.6))
n,lab,st,_=cv2.connectedComponentsWithStats(bead); 
bead=np.isin(lab,np.nonzero(st[:,4]>4*pxmm**2)[0][1:])
outl=cv2.dilate(bead.astype(np.uint8),disk(1.0)).astype(bool)&~bead
c[beadz]=R_; c[beadz&outl]=Y_; c[beadz&bead]=W_
# thin gold lines at bead-zone borders (0.6mm)
c[(qb>=1)&(qb<1+0.7*pxmm/S/rb)]=Y_
# --- everywhere: drop specks < 0.25 mm2
c[~inside]=0
c=drop_specks(c,0.25,inside)
# --- thicken thin features: for each class, parts thinner than 0.45mm get dilated to 0.45mm
mw=disk(0.45)
for k in [R_,W_,G_,Y_]:
    m=((c==k)&inside).astype(np.uint8)
    thin=m.astype(bool)&~cv2.morphologyEx(m,cv2.MORPH_OPEN,mw).astype(bool)
    n,lab,st,_=cv2.connectedComponentsWithStats(thin.astype(np.uint8))
    keep=np.isin(lab,np.nonzero(st[:,4]>0.6*pxmm**2)[0][1:])
    grow=cv2.dilate(keep.astype(np.uint8),disk(0.2)).astype(bool)&inside
    c[grow]=k
c=drop_specks(c,0.15,inside)
inner=qr<1-6/rr
m=((c==W_)&inner).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(m)
big=np.nonzero(st[:,4]>20*pxmm**2)[0][1:]
c=fill_from_nearest(c,(m>0)&~np.isin(lab,big))
np.save('work/zones.npy',np.stack([qr*rr,qb*rb]).astype(np.float32))
c[(r>R-12)&inside]=Y_
c[~inside]=-1
np.save('work/c2.npy',c); np.save('work/geom.npy',np.array([CX,CY,R,S,pxmm]))
pal=np.array([[235,230,215],[205,35,30],[250,205,30],[40,130,50],[255,255,255]],np.uint8)
cv2.imwrite('work/c2.png',cv2.cvtColor(pal[c],cv2.COLOR_RGB2BGR))
