# v14: reconnect the ష stem to the ట-vattu (v8 moved the vattus down 40/75 font px and cut the stem). Patches c2_v13.
import numpy as np, cv2
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont
yy,xx=np.mgrid[0:2600,0:2600].astype(np.float32);rr=np.hypot(xx-1300,yy-1300);aa=(np.degrees(np.arctan2(yy-1300,xx-1300))+360)%360
B4,B5=840,1056;mid=(B4+B5)/2;TXT_H=150;D1,D2=40,75
F=ImageFont.truetype('/tmp/fonts/Ramabhadra-Regular.ttf',600,layout_engine=ImageFont.Layout.RAQM)
T='రాష్ట్రోపాధ్యాయ సంఘం, ఆం.ప్ర.'
im=Image.new('L',(14000,1800),0);ImageDraw.Draw(im).text((300,400),T,font=F,fill=255)
t=np.array(im).astype(np.float32)/255
ys,xs=np.nonzero(t>0.5);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();Ht0=y1-y0
lab=ndimage.label(t>0.5)[0];Y,X=np.mgrid[0:t.shape[0],0:t.shape[1]]
ta=(lab==lab[1068,1140])&(Y>=1210)&(X>=1000)&(X<=1420)
stub=(lab==lab[1068,1140])&(Y>=1185)&(Y<1210)&(X>=1095)&(X<=1160)
sub=lab[1380:1460,1006:1390];ids,cn=np.unique(sub[sub>0],return_counts=True);ra=(lab==ids[np.argmax(cn)])
def shift(m,dy):
    o=np.zeros_like(t);a,b=np.nonzero(m);o[a+dy,b]=t[a,b];return o
base=t.copy();base[ta|ra|stub]=0
A=np.maximum(np.maximum(base,shift(ta,D1)),shift(ra,D1+D2))
B=A.copy()
for dy in range(0,D1+1,2): B=np.maximum(B,shift(stub,dy))   # stretched stem
def warp(tt):
    ys,xs=np.nonzero(A>0.5);Ht=ys.max()-y0;Wt=x1-x0
    Hh=TXT_H*Ht/Ht0;ro=mid+TXT_H/2;ri=ro-Hh;rm=(ro+ri)/2;span=np.degrees(Wt/Ht*Hh/rm)*1.1;a0,a1=270-span/2,270+span/2
    sel=(rr>ri-3)&(rr<ro+3)&(aa>a0-2)&(aa<a1+2)
    u=(aa[sel]-a0)/(a1-a0)*Wt+x0;v=(ro-rr[sel])/Hh*Ht+y0
    m=np.zeros((2600,2600),bool);m[sel]=ndimage.map_coordinates(tt,[v,u],order=1,cval=0)>0.5
    return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(4,4)))>0
new=warp(B)&~warp(A)
c=np.load('work/c2_v13.npy');h=np.load('work/h_v13.npy')
band=(rr>=B4)&(rr<B5)
add=new&band&(c==0)
th=np.median(h[(c==1)&band&(rr<1040)&(rr>870)])
print('added px',add.sum(),'text h',th)
c[add]=1;h[add]=th
np.save('work/c2_v14.npy',c);np.save('work/h_v14.npy',h)
np.save('/tmp/warpB.npy',warp(B))
