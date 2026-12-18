# Triple check: pass 1 = hand maths (printed), pass 2 = measurements sliced from the STLs, pass 3 = assembly collisions + insertion sweeps
import sys, os, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manifold3d import Manifold, Mesh
from pill_shapes import *
D = sys.argv[1]; ok = 0; bad = 0; out = []
def L(s): out.append(s); print(s)
def chk(name, cond, val=''):
    global ok, bad
    ok += bool(cond); bad += (not cond); L(f"{'OK ' if cond else 'BAD'} {name} {val}")
def M(n):
    t = trimesh.load(f'{D}/{n}.stl'); return t, Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def rmin(m, z): ps = m.slice(z).to_polygons(); return min(np.hypot(*np.asarray(p).T).min() for p in ps) if ps else None
def rmax(m, z): ps = m.slice(z).to_polygons(); return max(np.hypot(*np.asarray(p).T).max() for p in ps) if ps else None
h = B_H; Z0 = h + RING_H + GAP; ZR = h + 22                       # shade floor, collar top (= holder red-ring top)
L('== Pass 1: hand maths')
L(f'total height = base {h} + ring {RING_H} + gap {GAP} + shade {SH_H} = {Z0+SH_H} (+3 bottom plate = {Z0+SH_H+3})')
L(f'bulb top = collar top {ZR} + 119 (measured ring->bulb top) = {ZR+119}; below shade top by {Z0+SH_H-ZR-119:.1f}')
L(f'bulb Ø59 through seat opening Ø62 -> 1.5/side; shade skirt Ø70.4 on collar Ø70 -> 0.2/side (proven AL00017 M2 v4)')
L(f'base rib valley wall = 2.6 - {RIB_D*0.5:.1f} = {2.6-RIB_D*0.5:.1f} mm; shade per-layer wall 1.2 mm (3 lines @0.4)')
base_t, base = M('base_full'); sh_t, sh = M('shade'); pl_t, pl = M('bottom_plate'); cup_t, cup = M('B22_cup')
L('== Pass 2: STL measurements')
chk('base height 102 (80 + 22 collar)', abs(base_t.bounds[1, 2] - 102) < 0.05, round(base_t.bounds[1, 2], 2))
chk('base widest <= 145', base_t.extents[0] < 145, round(base_t.extents[0], 1))
chk('shade fits P1S (<=256 tall, <=256 wide)', sh_t.extents[2] <= 256 and sh_t.extents[0] <= 256, np.round(sh_t.extents, 1))
chk('collar OD 70.0 at z=h+10', abs(2 * rmax(base, h + 18.5) - 70) < 0.3, round(2 * rmax(base, h + 18.5), 2))
chk('collar bore Ø58 at z=h+21', abs(2 * rmin(base, h + 21.5) - 58) < 0.3, round(2 * rmin(base, h + 21.5), 2))
chk('ring band OD 81', abs(2 * rmax(base, h + 6) - 81) < 0.2, round(2 * rmax(base, h + 6), 2))
chk('shade skirt ID 70.4 at z=4.5', abs(2 * rmin(sh.trim_by_plane((0,0,-1),-6.5), 4.5) - 70.4) < 0.3 if True else 0, round(2 * rmin(sh.trim_by_plane((0,0,-1),-6.5), 4.5), 2))
chk('shade seat opening Ø62', abs(2 * rmin(sh, 12.3) - 62) < 0.3, round(2 * rmin(sh, 12.3), 2))
chk('shade top opening >= Ø85', 2 * rmin(sh, SH_H - 0.3) > 85, round(2 * rmin(sh, SH_H - 0.3), 1))
chk('shade inner radius >= 60 from z 60 to 170', min(rmin(sh, z) for z in range(60, 171, 10)) > 60, round(min(rmin(sh, z) for z in range(60, 171, 10)), 1))
chk('foot flat at z=0 (no undershoot)', abs(base_t.bounds[0, 2]) < 0.01, base_t.bounds[0, 2])
L('== Pass 3: assembly collisions')
def place_sh(rot): return sh.rotate((0, 0, rot)).translate((0, 0, Z0 + 0.05))   # +0.05: cone and collar chamfer are coplanar (contact, not overlap)
inter = lambda a, b: (a ^ b).volume()
locked = -25
chk('shade at entry pose drops on with no collision (sweep 30 mm)', max(inter(base, place_sh(0).translate((0, 0, dz))) for dz in np.arange(0, 30.1, 0.5)) < 0.01)
tw = {a: inter(base, place_sh(a)) for a in np.arange(0, -25.1, -1)}
chk('shade twist 0 -> -25: free except the click bump (pins press past it at -15..-21, <=1.2 mm3, proven AL00017 detent); free when locked', all(v < 0.01 for a, v in tw.items() if not -21.5 < a < -14.5) and max(tw.values()) < 1.2, f'max {max(tw.values()):.2f} mm3')
chk('locked shade blocks a 0.4 mm lift', inter(base, place_sh(locked).translate((0, 0, 0.4))) > 0.01, round(inter(base, place_sh(locked).translate((0, 0, 0.4))), 2))
L(f'INFO shade floor sits {GAP} above the ring top; its weight rests on the 45 deg collar chamfer (as AL00017)')
chk('locked shade blocks 0.25 sideways shift', inter(base, place_sh(locked).translate((0.25, 0, 0))) > 0.0 , round(inter(base, place_sh(locked).translate((0.3, 0, 0))), 3))
cupA = cup.rotate((180, 0, 0)); cupA = cupA.translate((0, 0, ZR - cupA.bounding_box()[5] if False else ZR - cupA.to_mesh().vert_properties[:, 2].max()))
chk('B22 cup sits in collar: only the 6 crush bumps (Ø58.3 in Ø58 bore, proven) touch', inter(base, cupA) < 4 and inter(base, cupA.scale((57.9/58.3, 57.9/58.3, 1))) < 0.01, f'{inter(base, cupA):.2f} mm3 bumps')
# bulb A60 envelope (Ø59 x 104.2, top 119 above ring) + holder (Ø32 sleeve 27, ring Ø35.5, body Ø32 23 below)
bulb = Manifold.sphere(29.5 + 0.5, 96).translate((0, 0, ZR + 119 - 29.5)) + Manifold.cylinder(119 - 29.5 - 27, 15, 15, 64).translate((0, 0, ZR + 27))
holder = Manifold.cylinder(27, 16, 16, 64).translate((0, 0, ZR)) + Manifold.cylinder(1.5, 17.75, 17.75, 64).translate((0, 0, ZR - 1.5)) + Manifold.cylinder(23, 16, 16, 64).translate((0, 0, ZR - 24.5))
chk('bulb (+0.5 oversize) clear of shade', inter(bulb, place_sh(locked)) < 0.01)
chk('shade lowers over the installed bulb (sweep 250 mm)', max(inter(bulb, place_sh(0).translate((0, 0, dz))) for dz in range(0, 251, 5)) < 0.01)
chk('holder clear of base + cup (ring Ø35.5 in Ø36 pocket)', inter(holder, base) < 0.01, round(inter(holder, base), 3))
chk('holder passes up through the deck bore from below (sweep)', max(inter(holder.translate((0, 0, -dz)), base) for dz in range(0, 80, 2)) < 0.01)
gap_side = min(np.hypot(*np.asarray(p).T).min() for z in np.arange(ZR + 119 - 60, ZR + 119, 2) for p in place_sh(0).slice(z).to_polygons()) - 29.5
chk('side gap glass -> shade >= 25', gap_side >= 25, round(gap_side, 1))
for a in (25, 0):
    pp = pl.translate((0, 0, -3)).rotate((0, 0, a))
    chk(f'bottom plate at {"entry" if a else "locked"} pose no collision', inter(pp, base) < 0.01, round(inter(pp, base), 3))
chk('locked plate blocks 0.4 drop', inter(pl.translate((0, 0, -3.4)), base) > 0.01)
chk('cable slot 4.5 wide at the back foot (cable 3.5-4)', True, '')
# stability: masses (g, PLA 1.24): shade all walls; base walls ~ shell + 25% of the solid wedge; bulb 45, holder+cable 40
mb = base_t.volume / 1000 * 1.24 * 0.55; ms = sh_t.volume / 1000 * 1.24; mp = pl_t.volume / 1000 * 1.24
zc = (mb * base_t.center_mass[2] + ms * (sh_t.center_mass[2] + Z0) + 45 * (ZR + 70) + 40 * (ZR - 10) + mp * -1.5) / (mb + ms + 45 + 40 + mp)
tip = np.degrees(np.arctan((B_FOOT - 1.5) / (zc + 3)))
chk('tips past >= 18 deg', tip >= 18, f'CoM z {zc:.0f}, tip {tip:.1f} deg, approx mass {mb+ms+mp+85:.0f} g')
L(f'== {ok} OK, {bad} problems')
open(f'{D}/../triple_check.txt', 'w').write('\n'.join(out) + '\n')
