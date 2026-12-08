import numpy as np, trimesh, manifold3d as mf, fast_simplification as fs, sys
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0,'/mnt/project-files/can-carrier/tools'); from logo import logo_cs
OUT='/home/claude/zz/out/'; import os; os.makedirs(OUT,exist_ok=True)
ZC=13.0      # cut the tilted, uneven bottom here (walls are full and vertical above ~12 mm)
BASE=2.4     # new flat base thickness
BANDZ=float(sys.argv[1]) if len(sys.argv)>1 else 28.0   # pink band depth below the tallest point
LOGO_W=46; LD=0.6
src=trimesh.load('/home/claude/zz/src.ply')
v,f=fs.simplify(src.vertices.astype(np.float32),src.faces.astype(np.int32),target_reduction=0.85)
m=trimesh.Trimesh(v,f); print('faces',len(m.faces),m.is_watertight)
def M(t): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def T(x): o=x.to_mesh(); return trimesh.Trimesh(o.vert_properties[:,:3],o.tri_verts)
def box(z0,z1): return mf.Manifold.cube([400,400,z1-z0]).translate([-200,-200,z0])
print('status',M(m).status(), M(m).num_tri()); walls=M(m)^box(ZC,500); walls=walls.translate([0,0,BASE-ZC-0.0])    # walls now start at z=BASE
# base outline from the wall section, slots closed so brushes have a floor
polys=[]
for zz in [ZC+0.3,ZC+3,30,70]:
    s=m.section(plane_origin=[0,0,zz],plane_normal=[0,0,1]); p2,tf=s.to_2D()
    polys+=[affinity.affine_transform(g,[tf[0,0],tf[0,1],tf[1,0],tf[1,1],tf[0,3],tf[1,3]]).buffer(0) for g in p2.polygons_full]
sect=unary_union(polys)
foot=sect.buffer(9,quad_segs=16).buffer(-9,quad_segs=16)
foot=unary_union([foot,sect]).buffer(0)
foot=Polygon(max((list(foot.geoms) if isinstance(foot,MultiPolygon) else [foot]),key=lambda g:g.area).exterior)
geoms=[foot]
print('base pieces',len(geoms),round(foot.area))
base=None
for g in geoms:
    b=M(trimesh.creation.extrude_polygon(g,BASE+0.6)); base=b if base is None else base+b
zt=T(walls).bounds[1][2]
whole=walls+base
# logo: lotus icon, mirrored so it reads from below, centred on the base
cs=logo_cs('/mnt/project-files/logos/achyuta-labs/achyuta-labs-icon-small.svg',LOGO_W).mirror([1,0])
c=foot.centroid; cs=cs.translate([c.x,c.y])
inlay=mf.Manifold.extrude(cs,LD)
recess=mf.Manifold.extrude(cs,LD+0.3).translate([0,0,-0.3])
whole=whole-recess
pink_base=whole^box(-1,BASE)
white=whole^box(BASE,zt-BANDZ)
band=whole^box(zt-BANDZ,500)
for n,x in [('base_pink',pink_base),('body_white',white),('band_pink',band),('logo_white',inlay)]:
    t=T(x); t.export(OUT+n+'.stl'); print(n,t.is_watertight,t.bounds.round(1).tolist())
