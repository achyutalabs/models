import cv2, numpy as np
im=cv2.imread('src/emblem.png')
(cx,cy),(a,b),ang=((626.96,606.80),(1211.18,1246.31),106.72)
t=np.radians(ang); Rm=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
r0=(a+b)/4; M=Rm@np.diag([r0/(a/2),r0/(b/2)])@Rm.T
out=1300; c0=out/2
A=np.c_[M, np.array([c0,c0])-M@np.array([cx,cy])]
w=cv2.warpAffine(im,A,(out,out),flags=cv2.INTER_CUBIC,borderValue=(255,255,255))
cv2.imwrite('work/rect.png',w); print('r0',r0)
