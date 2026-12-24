import numpy as np, cv2, trimesh
from PIL import Image
m=trimesh.load('AL00020_STU Keychain_red.stl')
s=m.section(plane_origin=[0,0,2.5],plane_normal=[0,0,1]); p2,_=s.to_2D(to_2D=np.eye(4)); 
ppm=16; W=int(70*ppm); H=int(30*ppm)
mask=np.zeros((H,W),np.uint8)
for poly in p2.polygons_full:
    ext=np.array(poly.exterior.coords); 
    f=lambda a: np.c_[(a[:,0]+2.5)*ppm, H-(a[:,1]+2.5)*ppm].astype(np.int32)
    cv2.fillPoly(mask,[f(ext)],1)
    for i in poly.interiors: cv2.fillPoly(mask,[f(np.array(i.coords))],0)
# check orientation: section to_2D may transform; use bounds
ys,xs=np.nonzero(mask)
X=xs/ppm; Y=(H-ys)/ppm
edge=cv2.morphologyEx(mask,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0
ey,ex=np.nonzero(edge&(mask>0))
pts=[];cols=[]
red=np.array([205,32,28],float)
pts.append(np.c_[X,Y,np.full(len(X),5.0)]); 
# top shading slight bevel near edges
dist=cv2.distanceTransform(mask,cv2.DIST_L2,5)[ys,xs]/ppm
tone=0.85+0.15*np.clip(dist/0.6,0,1)
cols.append(red[None]*tone[:,None]*1.08)
for z in np.arange(0,5,0.08):
    pts.append(np.c_[ex/ppm,(H-ey)/ppm,np.full(len(ex),z)]); cols.append(np.tile(red*0.55,(len(ex),1)))
P=np.concatenate(pts);C=np.clip(np.concatenate(cols),0,255)
tilt=np.radians(50);rot=np.radians(-18)
x1=P[:,0]*np.cos(rot)-P[:,1]*np.sin(rot); y1=P[:,0]*np.sin(rot)+P[:,1]*np.cos(rot)
u=x1; v=y1*np.cos(tilt)+P[:,2]*np.sin(tilt); d=-y1*np.sin(tilt)+P[:,2]*np.cos(tilt)
sc=22; S=2000; pu=(u*sc+200).astype(int); pv=(S/2-v*sc+300).astype(int)
o=np.argsort(d); img=np.full((S,S,3),255,np.uint8)
for du in (0,1):
  for dv in (0,1): img[np.clip(pv[o]+dv,0,S-1),np.clip(pu[o]+du,0,S-1)]=C[o]
yy,xx=np.nonzero(img.min(2)<250); img=img[yy.min()-40:yy.max()+40,xx.min()-40:xx.max()+40]
Image.fromarray(img).save('iso.png')
a=Image.open('top.png'); b=Image.open('iso.png'); b=b.resize((a.width,int(b.height*a.width/b.width)))
Wd=Image.new('RGB',(a.width,a.height+b.height),'white'); Wd.paste(a,(0,0)); Wd.paste(b,(0,a.height)); Wd.save('preview.png')
