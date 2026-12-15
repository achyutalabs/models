import trimesh,numpy as np,sys
from manifold3d import Manifold,Mesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
t=trimesh.load(sys.argv[1])
M=Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def sec(z):
    cs=M.slice(z)
    ps=[Polygon(p) for p in cs.to_polygons() if len(p)>2]
    # even-odd
    g=None
    for p in ps:
        g=p if g is None else g.symmetric_difference(p)
    return g
prev=None
for z in np.arange(0.1,t.bounds[1,2],0.2):
    cur=sec(z)
    if prev is not None and cur is not None:
        for p in getattr(cur,'geoms',[cur]):
            if not p.intersects(prev.buffer(0.05)):
                print('FLOATING z=%.1f area %.2f at %s'%(z,p.area,np.round(p.centroid.coords[0],1)))
        new=cur.difference(prev.buffer(0.5))
        for g in getattr(new,'geoms',[new]):
            if g.area>2: print('overhang z=%.1f area %.1f at %s r=%.1f'%(z,g.area,np.round(g.centroid.coords[0],1),np.hypot(*g.centroid.coords[0])))
    prev=cur
