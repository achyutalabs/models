import numpy as np, cv2, sys
c=np.load('work/c2.npy'); h=np.load('work/h.npy'); CX,CY,R,S,pxmm=np.load('work/geom.npy')
lit=cv2.cvtColor(cv2.imread('work/relief_top.png'),cv2.COLOR_BGR2RGB)
ins=c>=0
yy,xx=np.nonzero(ins)
X=(xx-CX*S)/pxmm; Y=-(yy-CY*S)/pxmm; Z=h[yy,xx]
col=lit[yy,xx].astype(np.float32)
Xs,Ys,Zs,Cs=[X],[Y],[Z],[col]
for zz in np.arange(2.9,4.4,0.12):
    k=Z>zz+0.06
    Xs.append(X[k]);Ys.append(Y[k]);Zs.append(np.full(k.sum(),zz));Cs.append(col[k]*0.6)
X=np.concatenate(Xs);Y=np.concatenate(Ys);Z=np.concatenate(Zs);col=np.concatenate(Cs)
# add side wall points for the rim edge
th=np.linspace(0,2*np.pi,6000); zs=np.linspace(0,4.2,60)
T,ZZ=np.meshgrid(th,zs); T=T.ravel(); ZZ=ZZ.ravel()
X=np.r_[X,50*np.cos(T)]; Y=np.r_[Y,50*np.sin(T)]; Z=np.r_[Z,ZZ]
side=np.array([220,170,20],np.float32)*(0.55+0.45*np.clip(-np.sin(T)*0.8+np.cos(T)*0.3,0,1))[:,None]
col=np.r_[col,side]
tilt=np.radians(float(sys.argv[2]) if len(sys.argv)>2 else 50); rot=np.radians(-20)
x1=X*np.cos(rot)-Y*np.sin(rot); y1=X*np.sin(rot)+Y*np.cos(rot)
# camera: looking along tilted axis; depth = y1*sin+... 
u=x1; v=y1*np.cos(tilt)+Z*np.sin(tilt); d=-y1*np.sin(tilt)+Z*np.cos(tilt)   # larger d = closer
sc=14; Wd=1600
pu=(u*sc+Wd/2).astype(int); pv=(Wd/2-v*sc).astype(int)
o=np.argsort(d)  # far first
img=np.full((Wd,Wd,3),255,np.uint8)
for du in (0,1):
  for dv in (0,1):
    img[np.clip(pv[o]+dv,0,Wd-1),np.clip(pu[o]+du,0,Wd-1)]=col[o]
ys,xs=np.nonzero(img.min(2)<250); img=img[ys.min()-30:ys.max()+30, xs.min()-30:xs.max()+30]
cv2.imwrite(sys.argv[1],cv2.cvtColor(img,cv2.COLOR_RGB2BGR))
