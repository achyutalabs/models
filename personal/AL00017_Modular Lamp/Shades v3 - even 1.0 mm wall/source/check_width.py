import sys,numpy as np,trimesh
from manifold3d import Manifold,Mesh
from shapely.geometry import Polygon
def L(f):
    t=trimesh.load(f); return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32))),t
for f in sys.argv[1:]:
    M,t=L(f); print(f.split('/')[-1],'vol',round(t.volume/1000,1))
    rows=[]
    for z in np.arange(40.1,t.bounds[1,2]-0.5,2.0):
        ps=[np.array(p) for p in M.slice(z).to_polygons()]
        ps=[p for p in ps if len(p)>50]
        r=[np.hypot(p[:,0],p[:,1]).mean() for p in ps]; o=ps[int(np.argmax(r))]; i=ps[int(np.argmin(r))]
        A=Polygon(o).area-Polygon(i).area; per=(Polygon(o).length+Polygon(i).length)/2
        # min in-plane thickness: distance from inner vertices to outer ring
        from shapely.geometry import LinearRing,Point
        LO=LinearRing(o); d=[LO.distance(Point(q)) for q in i[::7]]
        rows.append((round(z,1),round(A/per,3),round(min(d),3),round(max(d),3)))
    a=np.array(rows); print(' z  meanW  minW  maxW'); 
    for r in rows[::3]: print(' ',r)
    print(' overall mean',a[:,1].mean().round(3),'min',a[:,2].min(),'max',a[:,3].max())
