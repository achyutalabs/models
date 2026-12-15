import cv2, numpy as np
im=cv2.imread('work/rect.png'); H,W=im.shape[:2]
im=cv2.bilateralFilter(im,7,40,7)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int)
h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
cls=np.full((H,W),-1)
WHITE,RED,YEL,GRN=0,1,2,3
cream=(s<90)&(v>150)
green=(h>=35)&(h<=95)&(s>=60)&~cream
red=((h<=12)|(h>=165))&(s>=90)
yel=(h>12)&(h<35)&(s>=90)
cls[cream]=WHITE; cls[red]=RED; cls[yel]=YEL; cls[green]=GRN
# unassigned -> nearest by distance transform
un=cls<0; print('unassigned',un.sum())
from scipy import ndimage
idx=ndimage.distance_transform_edt(un,return_distances=False,return_indices=True)
cls=cls[idx[0],idx[1]]
yy,xx=np.mgrid[:H,:W]; cx=cy=(W-1)/2
r=np.hypot(xx-cx,yy-cy); out=r>622
np.save('work/cls.npy',cls)
pal=np.array([[235,230,215],[205,35,30],[250,205,30],[40,130,50]],np.uint8)
vis=pal[cls]; vis[out]=255
cv2.imwrite('work/cls.png',cv2.cvtColor(vis,cv2.COLOR_RGB2BGR))
