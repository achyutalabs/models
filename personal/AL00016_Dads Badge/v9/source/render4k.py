import numpy as np, cv2, sys
from PIL import Image
c=np.load('work/c2.npy');h=np.load('work/h.npy');CX,CY,R,S,pxmm=np.load('work/geom.npy')
N=int(sys.argv[1]) if len(sys.argv)>1 else 4096;f=N/2600;out_path=sys.argv[2]
if N!=2600:
    oh=np.stack([(c==k).astype(np.float32) for k in range(-1,4)],0)
    up=np.stack([cv2.resize(cv2.GaussianBlur(o,(0,0),0.7),(N,N),interpolation=cv2.INTER_LINEAR) for o in oh],0)
    c=up.argmax(0)-1; h=cv2.resize(h.astype(np.float32),(N,N),interpolation=cv2.INTER_NEAREST); pxmm=pxmm*f
inside=c>=0
src=open('work/heights.py').read().split("# lit render")[1].replace("print(","(").replace("'work/relief_top.png'","out_path").replace("0.8)*pxmm",f"{0.8*f})*pxmm")
exec(src)
a=np.array(Image.open(out_path).convert('RGB'));al=(a.min(2)<255).astype(np.uint8)*255
Image.fromarray(np.dstack([a,al])).save(out_path)
