"""B22 holder CRADLE (general, reusable) + AL00024 light puck.
Goldmedal B22 pendant holder (Maruthi's calipers): sleeve Ø32 x 27 above the red ring, red ring Ø35.3-35.5 x 1.5,
body Ø32, 23 below the ring incl. taper, cable out of the bottom centre (3.5-4 mm).
Fix for the 2026-12-18 failure: the holder slid DOWN when the bulb was pushed in -> the cradle has a SOLID FLOOR
right under the holder's bottom end, so the push goes into the floor, not into the 1.5 mm ring ledge."""
import numpy as np, trimesh, sys, os
from manifold3d import Manifold, Mesh
SEG = 192
def cyl(h, r, z=0): return Manifold.cylinder(h, r, r, SEG).translate((0, 0, z))
def box(x0, x1, y0, y1, z0, z1): return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))

# holder (measured) + clearances
RING_D, RING_H = 36.0, 1.6        # pocket for the red ring (ring Ø35.5 max, 1.5 thick), 3 crush ribs to Ø35.4
GUIDE_D = 32.4                    # body Ø32 -> 0.2/side (proven "B22 cup (final)" guide)
BELOW = 23.0                      # ring bottom -> holder bottom tip (measured, incl. taper)
SLOT_W = 5.0                      # cable 3.5-4 slides in sideways (pre-wired, plug never passes a hole)

def cradle_cut(top_z, depth_extra=0.0):
    """Subtract this from any solid whose top face is at top_z: ring pocket + guide bore + floor at the holder tip + side cable slot (+Y)."""
    floor_z = top_z - RING_H - BELOW - depth_extra
    c = cyl(RING_H + 0.01, RING_D / 2, top_z - RING_H)
    c += cyl(top_z - floor_z, GUIDE_D / 2, floor_z)
    c += box(-SLOT_W / 2, SLOT_W / 2, -SLOT_W / 2, 200, -1, top_z + 1)      # full-height slot from the centre out to +Y
    ribs = Manifold()
    for a in (90, 210, 330):
        ribs += box(-1.0, 1.0, 17.7, 18.5, top_z - RING_H - 0.01, top_z + 0.01).rotate((0, 0, a))
    return c - ribs, floor_z

def light_puck(od, h, chamfer=0.6):
    """AL00024: one part that goes up into the Ø66.4 chamber from below, stands on the table, top touches the lip."""
    p = cyl(h, od / 2)
    p -= (cyl(chamfer, od / 2 + 1) - Manifold.cylinder(chamfer, od / 2 - chamfer, od / 2, SEG))   # 45° elephant-foot chamfer
    cut, floor_z = cradle_cut(h)
    p -= cut
    return p, floor_z

if __name__ == '__main__':
    OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/cove/out_v2'
    OD = float(os.environ.get('PUCK_OD', 65.0))     # Maruthi measured the printed chamber at Ø66.0 (designed 66.4) -> 0.5/side; re-set from Maruthi's caliper reading
    H = 44.8                                        # chamber top (lip underside) at z 45.0; 0.2 gap so the body sits on the table
    p, fz = light_puck(OD, H)
    me = p.to_mesh(); t = trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts))
    t.export(f'{OUT}/Light_puck.stl')
    print('puck', t.extents.round(2), 'wt', t.is_watertight, 'vol cm3', round(t.volume / 1000, 1), 'floor z', round(fz, 2), 'ring top z', H)
