import trimesh, numpy as np
from shapely.geometry import LineString, Polygon, MultiPolygon
from shapely.ops import unary_union, polygonize
D='/mnt/project-files/modular-lamp/fit-test/stl_min/'
def load(name, flip=False):
    m=trimesh.load(D+name+'.stl')
    if flip:
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
    m.apply_translation([0,0,-m.bounds[0][2]])
    return m
def section(m, axis='y', off=0.0):
    n=[0,1,0] if axis=='y' else [1,0,0]
    o=[0,off,0] if axis=='y' else [off,0,0]
    s=m.section(plane_origin=o, plane_normal=n)
    lines=[]
    for pl in s.discrete:
        h=pl[:,0] if axis=='y' else pl[:,1]
        lines.append(np.c_[h,pl[:,2]])
    polys=[Polygon(l) for l in lines if len(l)>=3]
    # even-odd fill
    res=None
    for p in polys:
        p=p.buffer(0)
        res=p if res is None else res.symmetric_difference(p)
    return res
def spans(poly, z, w=100):
    g=poly.intersection(LineString([(-w,z),(w,z)]))
    segs=[g] if g.geom_type=='LineString' else list(getattr(g,'geoms',[]))
    out=sorted([tuple(sorted([s.coords[0][0],s.coords[-1][0]])) for s in segs if s.length>1e-6])
    return [(round(a,2),round(b,2)) for a,b in out]
def vspans(poly, x, w=100):
    g=poly.intersection(LineString([(x,-w),(x,w)]))
    segs=[g] if g.geom_type=='LineString' else list(getattr(g,'geoms',[]))
    out=sorted([tuple(sorted([s.coords[0][1],s.coords[-1][1]])) for s in segs if s.length>1e-6])
    return [(round(a,2),round(b,2)) for a,b in out]
