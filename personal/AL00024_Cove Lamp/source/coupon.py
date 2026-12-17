import numpy as np, trimesh, os
from manifold3d import Manifold, CrossSection
SEG=192
def cyl(h,r,z=0): return Manifold.cylinder(h,r,r,SEG).translate((0,0,z))
def to_man(t):
    from manifold3d import Mesh; return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def to_t(m): me=m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts))
O='/home/claude/cove/out/'; F=O+'fit/'; os.makedirs(F,exist_ok=True)
# T1 body coupon: same numbers as build.py, stacked: chamber Ø66.4 (8) | lip Ø63 (2) | passage Ø63 (3) | recess Ø69 x5 on a floor ring
c = cyl(18, 40) - cyl(8.0, 33.2, -1)
c -= CrossSection([[(33.1, 8.0), (33.2, 8.0), (33.1, 8.1)]]).revolve(SEG)
c -= cyl(20, 31.5, -1)
c -= cyl(6, 34.5, 13)
c -= Manifold.cube((5, 50, 6)).translate((-2.5, 0, -1))          # 5x5 cable groove (real size)
to_t(c).export(F+'T1_body_coupon.stl')
orb = to_man(trimesh.load(O+'Orb_shade.stl')); zb = orb.bounding_box()[2]
sk = orb ^ cyl(10, 60, zb); to_t(sk.translate((0,0,-zb))).export(F+'T2_orb_skirt.stl')
sp = to_man(trimesh.load(O+'Spacer.stl')) ^ cyl(12, 60, 0); to_t(sp).export(F+'T3_spacer_short.stl')
for n in ['T1_body_coupon','T2_orb_skirt','T3_spacer_short']:
    t=trimesh.load(F+n+'.stl'); print(n, t.extents.round(1), t.is_watertight, round(t.volume/1000,1),'cm3')
