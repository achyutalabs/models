# badge mesh with "colour only where visible": every colour keeps >=1.0 mm over the yellow base and is coloured down to its lowest exposed side wall; below that is hidden yellow filler
import cv2, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
exec(open('work/mesh.py').read().split("k3=cv2.getStructuringElement")[0])   # reuse helpers + c,h,geom
k3=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
CAP=1.0; pxmm_=pxmm
H=np.where(c>=0,h,0).astype(np.float32)
r=int(round(0.5*pxmm_)); ke=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
z=np.minimum(cv2.erode(H,ke),H-CAP); z=np.maximum(z,BASE)
zq=BASE+np.floor((z-BASE)/0.2+1e-4)*0.2           # floor to the 0.2 grid -> never thinner than CAP
grid=np.round(np.arange(BASE,4.4001,0.2),2)
def mask2poly(m):
    m=cv2.dilate(m.astype(np.uint8),k3)&(c>=0)
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,k3)
    P=unary_union(polys(m)).buffer(0.03,join_style=2).buffer(-0.025,join_style=2)
    return P.intersection(Point(0,0).buffer(RAD-0.001,resolution=256))
for k,nm in names.items():
    parts=[]
    if nm=='yellow': parts.append(trimesh.creation.cylinder(radius=RAD,height=BASE,sections=360).apply_translation([0,0,BASE/2]))
    for a,b in zip(grid[:-1],grid[1:]):
        if nm=='yellow': m=((c==2)&(h>=b-1e-4))|((c>=0)&(c!=2)&(h>=b-1e-4)&(zq>a+1e-4))
        else:            m=(c==k)&(h>=b-1e-4)&(zq<=a+1e-4)
        if m.sum()==0: continue
        parts+=slab([mask2poly(m)],a,b)
    acc=mf.Manifold.batch_boolean([to_mf(p) for p in parts],mf.OpType.Add)
    mm=acc.to_mesh(); tm=trimesh.Trimesh(mm.vert_properties[:,:3],mm.tri_verts)
    tm.export(f'out/stl_cap/AL00016_Dads Badge_{nm}.stl'); print(nm,len(tm.faces),tm.is_watertight,round(tm.volume,1),tm.bounds.round(2).tolist())
