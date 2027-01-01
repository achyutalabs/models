import numpy as np, cv2
from scipy import ndimage
c=np.load('c2_v9.npy');h=np.load('h_v9.npy');c10=np.load('c2_v10.npy')
yy,xx=np.mgrid[0:2600,0:2600].astype(np.float32);rr=np.hypot(xx-1300,yy-1300)
aa=np.degrees(np.arctan2(yy-1300,xx-1300))%360
k=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
Y=(c==2)&(rr<762.5);ly,_=ndimage.label(Y);hand=ly==ly[1300,1300]
hs=(c==0)&(rr<763)
O=(cv2.dilate(hs.astype(np.uint8),k(39))>0)
wide=cv2.morphologyEx((Y&~hand).astype(np.uint8),cv2.MORPH_OPEN,k(61))>0
rays=Y&~hand&(rr<741)&~O&~(cv2.dilate(wide.astype(np.uint8),k(7))>0)&(np.abs(h-3.4)<0.05)
# rays touching the hill outline: include the part inside O too? keep outline at 3.4 (step down into outline)
h[rays]=3.8
band=(rr>840)&(rr<1056)
top=band&(c==1)&(np.abs(h-3.7)<0.05)
bot=band&(c==3)&(np.abs(h-3.7)<0.05)&(aa>50)&(aa<130)
h[top|bot]=4.0
hook=(c==1)&(np.abs(h-3.9)<0.05); h[hook]=4.1
print('rays',rays.sum(),'top',top.sum(),'bot',bot.sum(),'hook',hook.sum())
np.save('c2.npy',c);np.save('h.npy',h)
