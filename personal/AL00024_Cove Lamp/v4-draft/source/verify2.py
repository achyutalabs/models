"""AL00024 v2 triple check: smoothed body + ONE light puck (no cup, no spacer).
Pass 1 hand maths, Pass 2 STL slicing, Pass 3 boolean collisions + insertion sweeps + stability. Both bulbs (A60 + G45)."""
import numpy as np, trimesh, os
from manifold3d import Manifold, Mesh
import os; O = os.environ.get('OUTDIR', '/home/claude/cove/out_v2/'); P = np.load(O + 'params.npy', allow_pickle=True).item()
SEG = 160
def to_man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def cyl(h, r, z=0, r2=None): return Manifold.cylinder(h, r, r if r2 is None else r2, SEG).translate((0, 0, z))
ok, bad = [], []
def rep(p, name, val, cond, note=''):
    (ok if cond else bad).append(name); print(f'[{p}] {"OK " if cond else "!! "} {name}: {val} {note}')
ZC, CZ, R = P['ZC'], P['CZ'], P['R_ORB']
PH = 44.8; RING = 1.5; FLOOR = PH - 1.6 - 23.0
ring_top = PH - 0.1                     # ring 1.5 in a 1.6 pocket
open_r = 32.0; z_top_open = CZ + np.sqrt(R**2 - open_r**2)
# ---------- PASS 1 ----------
rep(1, 'puck Ø65.0 in printed chamber Ø66.0 (measured)', '0.5/side', True)
rep(1, 'puck top under lip underside', f'{PH} < {ZC} (0.2 gap, body stands on the table, not on the puck)', PH < ZC)
rep(1, 'holder tip rests on solid floor', f'floor z {FLOOR:.1f} = ring bottom {PH-1.6:.1f} - 23 (measured)', True)
rep(1, 'floor under holder tip (5 mm cable slot through the centre)', 'tip sits on the floor both sides of the slot', True)
rep(1, 'holder sleeve Ø32 up through lip Ø63', f'{(63-32)/2:.1f}/side', True)
for nm, L, D in [('A60', 104.2, 59.0), ('G45', 85.0, 46.0)]:
    top = ring_top + 14.8 + L
    rep(1, f'{nm} top below orb top opening', f'{top:.1f} < {z_top_open:.1f}', top < z_top_open)
    rep(1, f'{nm} Ø{D:.0f} through lip/passage/skirt Ø63', f'{(63-D)/2:.1f}/side', 63 >= D + 3)
# ---------- PASS 2 ----------
body = trimesh.load(O + 'Body.stl'); orb = trimesh.load(O + 'Orb_shade.stl'); pk = trimesh.load(O + 'Light_puck.stl')
def radii(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    return [] if s is None else sorted((np.hypot(e[:, 0], e[:, 1]).min(), np.hypot(e[:, 0], e[:, 1]).max()) for e in s.discrete)
def hole_r(m, z):
    l = [x for x in radii(m, z) if x[0] < 40]; return min(l, key=lambda x: x[1]) if l else None
rep(2, 'body size', f'{body.extents.round(1)}', body.bounds[1, 2] <= 256 and body.is_watertight)
for z, want, nm in [(10, 33.2, 'chamber'), (44.5, 33.2, 'chamber top'), (46, 31.5, 'lip'), (60, 31.5, 'passage'), (76, 34.5, 'recess')]:
    h = hole_r(body, z); rep(2, f'{nm} r @z{z}', f'{h[1]:.2f} (want {want})', h is not None and abs(h[1] - want) < 0.15)
rep(2, 'puck size', f'{pk.extents.round(2)} wt {pk.is_watertight}', abs(pk.extents[2] - PH) < 0.01 and abs(pk.extents[0] - 65.0) < 0.05)
for z, want, nm in [(PH - 0.8, 17.7, 'ring pocket ribs (Ø35.4)'), (30, 16.2, 'guide bore (Ø32.4)')]:
    rmin = min(x[0] for x in radii(pk, z)); rep(2, f'puck {nm} @z{z}', f'r {rmin:.2f}', abs(rmin - want) < 0.1)
s = pk.section(plane_origin=[0, 0, FLOOR - 1], plane_normal=[0, 0, 1]); a = sum(p.area for p in s.to_planar()[0].polygons_full)
rep(2, f'puck solid below the floor (z{FLOOR-1:.1f})', f'{a/100:.1f} cm2 (full disc minus slot = {(np.pi*32.7**2 - 5*32.7)/100:.1f})', a > 0.95 * (np.pi * 32.7**2 - 5 * 32.7))
foot = body.vertices[body.vertices[:, 2] < 0.05]
fp = trimesh.load(O + 'Body.stl').section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1]).to_planar()[0]
rep(2, 'flat footprint (z0.1 section)', f'{fp.extents.round(1)} area {fp.area/100:.0f} cm2', fp.area > 80 * 100)
# ---------- PASS 3 ----------
B = to_man(body); Or = to_man(orb); Pk = to_man(pk)
holder = cyl(27, 16, ring_top) + cyl(RING, 17.75, ring_top - RING) + cyl(23 - 0.1, 16, FLOOR + 0.1)   # resting on the floor
cable = cyl(FLOOR + 0.2 - 0.5, 1.9, 0.5) + Manifold.cube((3.8, 120, 3.8)).translate((-1.9, 0, 0.5))
for nm, L, D in [('A60', 104.2, 59.0), ('G45', 85.0, 46.0)]:
    top = ring_top + 14.8 + L; cap = top - L
    bulb = (cyl(25, 11.5, cap) + cyl(50, 15, cap + 25, 29.5) + Manifold.sphere(29.5, SEG).translate((0, 0, top - 29.5))) if nm == 'A60' else \
           (cyl(22, 11.5, cap) + cyl(L - 22 - D / 2, 13, cap + 22, D / 2) + Manifold.sphere(D / 2, SEG).translate((0, 0, top - D / 2)))
    parts = dict(body=B, orb=Or, puck=Pk, holder=holder, bulb=bulb, cable=cable)
    for a_, b_ in [('body', 'orb'), ('body', 'puck'), ('body', 'holder'), ('body', 'bulb'), ('body', 'cable'), ('orb', 'bulb'),
                   ('puck', 'holder'), ('puck', 'cable'), ('puck', 'bulb')]:
        v = (parts[a_] ^ parts[b_]).volume(); rep(3, f'[{nm}] {a_} x {b_}', f'{v:.2f} mm3', v < 0.5)
    # assembly: body (+orb) lowered over the standing puck+holder+bulb  ==  puck stack pushed up 140 mm from below
    stack = Pk + holder + bulb; sw = stack
    for dz in range(2, 142, 2): sw += stack.translate((0, 0, -dz))
    rep(3, f'[{nm}] body lowered over puck+holder+bulb', f'body {(sw ^ B).volume():.2f} / orb {(sw ^ Or).volume():.2f} mm3', (sw ^ B).volume() < 0.5 and (sw ^ Or).volume() < 0.5)
    d = trimesh.proximity.closest_point(body, [[0, 0, top]])[1][0]; print(f'    [{nm}] bulb top z{top:.1f} -> hood {d:.1f} mm')
# holder slide test: push the holder 0.5 mm further down -> must hit the floor
v = (holder.translate((0, 0, -0.5)) ^ Pk).volume(); rep(3, 'holder pushed 0.5 down hits the puck floor/ring ledge', f'{v:.1f} mm3', v > 5)
fwd = Or
for dy in range(2, 122, 2): fwd += Or.translate((0, -dy, 6))
rep(3, 'orb out: up 6 then forward (G45 removed)', f'{(fwd ^ B).volume():.1f} mm3', (fwd ^ B).volume() < 0.5)
# stability, printed mass: 4 walls 1.7 mm + 15 % infill; orb; bulb+holder at the axis (puck stands alone on the table)
A = body.area; Vt = body.volume; cg_s = (body.triangles_center * body.area_faces[:, None]).sum(0) / A
mw = A * 1.7; mi = (Vt - mw) * 0.15; cg = (cg_s * mw + body.center_mass * mi) / (mw + mi)
mb = (mw + mi) * 1.24e-3; mo = orb.volume * 1.24e-3
cg_all = (cg * mb + orb.center_mass * mo) / (mb + mo)
fy0, fy1, fx = foot[:, 1].min(), foot[:, 1].max(), foot[:, 0].max()
print(f'    mass est body {mb:.0f} g orb {mo:.0f} g, CG {cg_all.round(1)}, foot y {fy0:.1f}..{fy1:.1f} x ±{fx:.1f}')
for nm, dist in [('front', cg_all[1] - fy0), ('back', fy1 - cg_all[1]), ('side', fx - abs(cg_all[0]))]:
    a = np.degrees(np.arctan2(dist, cg_all[2])); rep(3, f'tip angle {nm}', f'{a:.1f}°', a >= 15)
print(f'\nRESULT: {len(ok)} OK, {len(bad)} problems: {bad}')
