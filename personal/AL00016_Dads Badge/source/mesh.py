import cv2, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon, Point
c=np.load('work/c2.npy'); h=np.load('work/h.npy'); CX,CY,R,S,pxmm=np.load('work/geom.npy')
BASE=2.0; RAD=50.0
names={0:'white',1:'red',2:'yellow',3:'green'}
def to_mm(pts): 
    p=pts.reshape(-1,2).astype(float); return np.c_[(p[:,0]+0.5-CX*S)/pxmm, -(p[:,1]+0.5-CY*S)/pxmm]
def polys(mask):
    cs,hi=cv2.findContours(mask.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    out=[]
    if hi is None: return out
    hi=hi[0]
    for i,cn in enumerate(cs):
        if hi[i][3]!=-1: continue
        sh=to_mm(cv2.approxPolyDP(cn,0.8,True))
        if len(sh)<3: continue
        holes=[]; j=hi[i][2]
        while j!=-1:
            hh=to_mm(cv2.approxPolyDP(cs[j],0.8,True))
            if len(hh)>=3: holes.append(hh)
            j=hi[j][0]
        p=Polygon(sh,holes).buffer(0)
        if p.area>0.02: out.append(p)
    return out
def slab(polylist,z0,z1):
    ms=[]
    for p in polylist:
        geoms=getattr(p,'geoms',[p])
        for g in geoms:
            if g.area<0.02: continue
            m=trimesh.creation.extrude_polygon(g,z1-z0); m.apply_translation([0,0,z0]); ms.append(m)
    return ms
def to_mf(m): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
k3=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
levels=sorted(set(np.unique(h[c>=0]).tolist()))
for k,nm in names.items():
    parts=[]
    if nm=='yellow':
        parts.append(trimesh.creation.cylinder(radius=RAD,height=BASE,sections=360).apply_translation([0,0,BASE/2]))
    prev=BASE
    for t in levels:
        m=(c==k)&(h>=t-1e-4)
        if m.sum()==0: prev=t; continue
        m=cv2.dilate(m.astype(np.uint8),k3)&(c>=0)
        m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,k3)
        from shapely.ops import unary_union
        P=unary_union(polys(m)).buffer(0.03,join_style=2).buffer(-0.025,join_style=2)
        P=P.intersection(Point(0,0).buffer(RAD-0.001,resolution=256))
        parts+=slab([P],prev,t); prev=t
    acc=mf.Manifold.batch_boolean([to_mf(p) for p in parts],mf.OpType.Add)
    mm=acc.to_mesh(); tm=trimesh.Trimesh(mm.vert_properties[:,:3],mm.tri_verts)
    tm.export(f'out/stl/AL00016_Dads Badge_{nm}.stl')
    print(nm,len(tm.faces),tm.is_watertight,tm.bounds.round(2).tolist())
