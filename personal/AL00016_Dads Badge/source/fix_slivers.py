import numpy as np, cv2
c=np.load('work/c2.npy'); qr,qb=np.load('work/zones.npy'); CX,CY,R,S,pxmm=np.load('work/geom.npy')
band=(qr>=407-4)&(qb<522)
tot=0
for k in (1,2,3):
    m=((c==k)&band).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    dt=cv2.distanceTransform(m,cv2.DIST_L2,5)
    for i in range(1,n):
        sel=lab==i
        if dt[sel].max()*2/pxmm<0.5 and (k!=2 or qb[sel].mean()>495): c[sel]=0; tot+=sel.sum(); print('class',k,'comp',st[i][:4],'px',st[i,4])
print('fixed px',tot)
np.save('work/c2.npy',c)
