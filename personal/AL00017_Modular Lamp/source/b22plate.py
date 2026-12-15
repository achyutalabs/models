import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube
from manifold3d import Manifold
import numpy as np, trimesh
OUT=sys.argv[1]
def save(m,n):
    me=m.to_mesh(); t=trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts)); t.export(f'{OUT}/{n}.stl'); print(n,np.round(t.extents,1),t.is_watertight)
# loose: Ø32.5 hole (holder held by its own ring/nut if it has one)
save(cyl(1.5,30)-cyl(4,16.25,-1),'B4_plate_B22_hole32.5')
# grip: plate + 8 mm tall sleeve, Ø31.8 bore with 6 slots -> flex fingers squeeze a Ø32 holder
g=cyl(1.5,30)+tube(9.5,18.6,15.9,0)-cyl(12,15.9,-1)
for a in range(0,360,60):
    g-=Manifold.cube((1.6,6,8)).translate((-0.8,14,2)).rotate((0,0,a))
g+=tube(1.2,16.3,15.6,8.3)   # inner lip at top of fingers
g-=cyl(12,15.6,-1)
save(g,'B4b_plate_B22_grip32')
