# v15: ష+ో of ష్ట్రో re-set in Mandali (vattus kept from v8) (Maruthi picked Mandali's ష: loop + stem, no bar), emboldened to Ramabhadra weight. Patches c2_v13.
import numpy as np, cv2
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont
exec(open('work/shtro_v14.py').read().split("new=warp(B)")[0])   # t, A (v8 layout), warp()
OX,OY=300,400
lab2=ndimage.label(A>0.5)[0]
cx=ndimage.center_of_mass(A>0.5,lab2,range(1,lab2.max()+1))
cl=np.zeros(A.shape,bool)
for i,(cy_,cx_) in enumerate(cx):
    if OX+500<cx_<OX+1135 and cy_<1150: cl|=lab2==i+1
# Mandali cluster
M=ImageFont.truetype('/tmp/fonts/Mandali-Regular.ttf',600,layout_engine=ImageFont.Layout.RAQM)
S=float(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 1.0
BOLD=int(__import__('sys').argv[2]) if len(__import__('sys').argv)>2 else 9
im=Image.new('L',(1400,1600),0);ImageDraw.Draw(im).text((200,200),'షో',font=M,fill=255)
m=np.array(im)>127
m=cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*BOLD+1,2*BOLD+1)))
ys,xs=np.nonzero(m);m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]
ysA,xsA=np.nonzero(cl);W0=xsA.max()-xsA.min();top=ysA.min();bot=ysA.max()
sc=S*(bot-top)/m.shape[0]
m=cv2.resize(m,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
new=np.zeros(A.shape,np.float32)
DX=int(__import__("os").environ.get("DX","0"));y0n=top; x0n=xsA.min()+(W0-m.shape[1])//2+DX
hh=min(m.shape[0],A.shape[0]-y0n); new[y0n:y0n+hh,x0n:x0n+m.shape[1]]=m[:hh]
TC=int(__import__("os").environ.get("TC","-45"))
if TC<900: new[bot+TC:,x0n+int(0.6*m.shape[1]):]=0
new=cv2.morphologyEx((new>0.5).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))).astype(np.float32)
print('cluster old h',bot-top,'new h',m.shape[0],'scale',round(sc,3))
Image.fromarray(((np.where(cl,0.5,0)+new*0.5)*255).astype(np.uint8)[OY:OY+900,OX+300:OX+1400]).save('/tmp/cl_fontspace.png')
oldW=warp(cl.astype(np.float32)); newW=warp(new)
c=np.load('work/c2_v13.npy');h=np.load('work/h_v13.npy')
band=(rr>=B4)&(rr<B5)
old=cv2.dilate(oldW.astype(np.uint8),np.ones((11,11),np.uint8))>0
rm_=old&band&(c==1);c[rm_]=0;h[rm_]=3.0
ad=newW&band;c[ad]=1;h[ad]=4.0
# drop specks left from the old glyph
ys_,xs_=np.nonzero(old);win=np.zeros_like(old);win[ys_.min()-10:ys_.max()+10,xs_.min()-10:xs_.max()+10]=True
L,n=ndimage.label((c==1)&win&band)
for i in range(1,n+1):
    q=L==i
    if q.sum()<60: c[q]=0;h[q]=3.0
np.save('work/c2_v15.npy',c);np.save('work/h_v15.npy',h)
