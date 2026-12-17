import numpy as np, trimesh, sys
from manifold3d import Manifold
sys.argv=['x','/home/claude/cove/out']
exec(open('verify.py').read().split('# ---------------- PASS 2')[0].replace("print(f'[{p}]","pass #"))
O='/home/claude/cove/out/'; M='/tmp/render/m/'
def tm(n): return trimesh.load(O+n)
def to_t(m):
    me=m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts))
body=to_man(tm('Body.stl'))
half=body - Manifold.cube((200,400,400)).translate((0,-200,-10))     # cut away the +X half to show inside
to_t(half).export(M+'X_bodyhalf.glb'); tm('Body.stl').export(M+'X_body.glb')
tm('Orb_shade.stl').export(M+'X_orb.glb'); tm('Spacer.stl').export(M+'X_spacer.glb')
cw=tm('B22_cup_wide.stl'); cw.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); cw.apply_translation([0,0,ZC-cw.bounds[1,2]]); cw.export(M+'X_cup.glb')
holder = cyl(27, 16, ring_top) + cyl(23, 16, ring_top - RING - 23)
to_t(holder).export(M+'X_holder.glb'); to_t(cyl(RING,17.75,ring_top-RING)).export(M+'X_ring.glb')
bulb = cyl(25, 11.5, cap_end) + cyl(50, 15, cap_end + 25, 29.5) + Manifold.sphere(29.5, SEG).translate((0, 0, bulb_top - 29.5))
to_t(bulb).export(M+'X_bulb.glb')
print('ok')
