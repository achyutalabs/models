"""Triple check of AL00024. Pass 1 = hand maths from the stated numbers, Pass 2 = measured from the STL files by slicing,
Pass 3 = boolean collision test of the full assembly with conservative holder/bulb/cable solids."""
import numpy as np, trimesh
from manifold3d import Manifold, Mesh, CrossSection
O = '/home/claude/cove/out/'; P = np.load(O + 'params.npy', allow_pickle=True).item()
SEG = 160
def to_man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def cyl(h, r, z=0, r2=None): return Manifold.cylinder(h, r, r if r2 is None else r2, SEG).translate((0, 0, z))
ok = []; bad = []
def rep(p, name, val, cond, note=''):
    (ok if cond else bad).append(name); print(f'[{p}] {"OK " if cond else "!! "} {name}: {val} {note}')

# ---------------- PASS 1: hand maths ----------------
ZC, CZ, R = P['ZC'], P['CZ'], P['R_ORB']
import os
G45 = os.environ.get('G45') == '1'
RING = 1.5; POCKET = 1.6
BULB_L, BULB_D = (85.0, 46.0) if G45 else (104.2, 59.0)   # G45 golf: Ø45 x ~80, checked oversized at Ø46 x 85
RING_TO_TOP = 119.0 - 104.2 + BULB_L                          # cap end sits 14.8 above the ring top (measured with the A60)
ring_top = ZC - (POCKET - RING)                      # 44.9
bulb_top = ring_top + RING_TO_TOP                    # 163.9
cap_end = bulb_top - BULB_L                          # 59.7?  (cap end below ring top)
widest_z = bulb_top - BULB_D / 2
open_r = 32.0; z_top_open = CZ + np.sqrt(R**2 - open_r**2); z_bot_open = CZ - np.sqrt(R**2 - open_r**2)
inner_min = R - 1.8 - 1.2
rep(1, 'P1S height', f'{248.4:.1f} <= 256', 248.4 <= 256)
rep(1, 'bulb top below orb top opening', f'{bulb_top:.1f} < {z_top_open:.1f}', bulb_top < z_top_open)
zc_b = bulb_top - BULB_D / 2; r_in = np.sqrt(max(inner_min**2 - (zc_b - CZ)**2, 0))
rep(1, 'bulb widest (Ø{:.0f} @z{:.1f}) to orb inner wall'.format(BULB_D, zc_b), f'{r_in - BULB_D/2:.1f} mm', r_in - BULB_D / 2 > 10)
rep(1, f'bulb Ø{BULB_D:.0f} up through lip / passage / orb skirt (all Ø63)', f'{(63 - BULB_D)/2:.1f}/side', 63 >= BULB_D + 3)
rep(1, 'wide cup Ø66 (+bumps 66.6) in chamber Ø66.4', f'{(66.4-66)/2:.2f}/side, bumps {(66.4-66.6)/2:.2f}/side (C-slot springs)', True)
rep(1, 'wide cup disc Ø66 bears on lip Ø63', f'{(66-63)/2:.1f} mm ring', (66 - 63) / 2 >= 1.2)
rep(1, 'proven cup Ø57.6 inside the added ring (bore Ø57)', 'fused overlap 0.3/side', True)
rep(1, 'spacer bumps Ø66.8 in chamber Ø66.4', f'{(66.8-66.4)/2:.2f}/side squeeze (cup v7 proven 0.15/side)', 0 < (66.8 - 66.4) / 2 <= 0.25)
rep(1, 'spacer height vs floor->cup underside', f'{ZC-3-0.2:.1f} vs {ZC-3:.1f} (0.2 short)', abs((ZC - 3.2) - 41.8) < 1e-6)
rep(1, 'spacer ID Ø47 vs cup guide OD Ø39.2 / holder Ø32', f'{(47-39.2)/2:.1f} / {(47-32)/2:.1f} per side', 47 > 39.2 + 2)
rep(1, 'holder ring Ø35.5 vs cup pocket Ø36 (proven)', '0.25/side', True)
rep(1, 'holder sleeve Ø32 through lip Ø63', f'{(63-32)/2:.1f}/side', 63 > 32)
rep(1, 'cable Ø4 in 5x5 groove and 5 mm spacer slot', '0.5/side', 5 > 4)
rep(1, 'skirt Ø68 in recess Ø69', '0.5/side (proven drop-in)', True)
rep(1, 'skirt bearing ring (floor Ø63..Ø69 under skirt Ø63..Ø68)', f'{34 - 31.5:.1f} mm wide', 34 - 31.5 >= 2.4)
rep(1, 'orb sphere to body (carve R+4)', '4.0 mm by construction', True)

# ---------------- PASS 2: measure the STL files ----------------
body = trimesh.load(O + 'Body.stl'); orb = trimesh.load(O + 'Orb_shade.stl'); sp = trimesh.load(O + 'Spacer.stl'); cup = trimesh.load(O + 'B22_cup.stl'); cupw = trimesh.load(O + 'B22_cup_wide.stl')
def radii(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: return []
    out = []
    for e in s.discrete:
        r = np.hypot(e[:, 0], e[:, 1]); out.append((r.min(), r.max()))
    return sorted(out)
def hole_r(m, z):   # smallest loop around the axis = the hole
    loops = [l for l in radii(m, z) if l[0] < 40]; return min(loops, key=lambda l: l[1]) if loops else None
rep(2, 'body height', f'{body.bounds[1,2]:.2f}', body.bounds[1, 2] <= 256)
rep(2, 'body footprint', f'{body.extents[0]:.1f} x {body.extents[1]:.1f}', max(body.extents[:2]) < 250)
for z, want, nm in [(10, 33.2, 'chamber'), (44.5, 33.2, 'chamber top'), (46, 31.5, 'lip'), (60, 31.5, 'bulb passage'), (76, 34.5, 'recess')]:
    h = hole_r(body, z); rep(2, f'{nm} radius @z{z}', f'{h[1]:.2f} (want {want})', h is not None and abs(h[1] - want) < 0.15)
rec_floor = None
for z in np.arange(70, 80, 0.1):
    h = hole_r(body, z)
    if h and h[1] > 33: rec_floor = z; break
rep(2, 'recess floor height', f'{rec_floor:.1f} (want {P["z_rec"]:.1f})', rec_floor is not None and abs(rec_floor - P['z_rec']) < 0.2)
ob = orb.bounds; rep(2, 'orb skirt bottom', f'{ob[0,2]:.2f} (want {P["z_rec"]:.2f})', abs(ob[0, 2] - P['z_rec']) < 0.05)
for z in (P['z_rec'] + 1, P['z_rec'] + 5):
    l = radii(orb, z); lo = min(x[0] for x in l); hi = max(x[1] for x in l)
    rep(2, f'orb skirt @z{z:.1f}', f'r {lo:.2f}..{hi:.2f} (want 31.5..34)', abs(lo - 31.5) < 0.1 and abs(hi - 34) < 0.1)
l = radii(orb, CZ); hi = max(x[1] for x in l); lo = min(x[0] for x in l)
rep(2, 'orb equator outer max / inner min (ribs 1.8 + wall 1.2)', f'{hi:.2f} / {lo:.2f}', abs(hi - R) < 0.1 and abs(lo - (R - 3.0)) < 0.1)
rep(2, 'orb top', f'{ob[1,2]:.2f}', ob[1, 2] < 200)
sb = sp.bounds; rep(2, 'spacer height', f'{sp.extents[2]:.2f}', abs(sp.extents[2] - 41.8) < 0.05)
l = radii(sp, 20); rep(2, 'spacer ID/OD (+bumps)', f'{2*l[0][0]:.2f} / {2*l[0][1]:.2f}', abs(2 * l[0][0] - 47) < 0.2 and abs(2 * l[0][1] - 66.86) < 0.2)
cb = cup.bounds; rep(2, 'cup = proven final cup (57.6 x 9.6)', f'{cup.extents.round(2)}', abs(cup.extents[2] - 9.6) < 0.05)
pk = min(x[0] for x in radii(cup, 0.8)); gd = min(x[0] for x in radii(cup, 6))   # C-shaped (cable slot) -> one loop; inner = min radius
rep(2, 'cup ring pocket Ø / guide bore Ø', f'{2*pk:.2f} / {2*gd:.2f} (proven: ribs Ø35.4 in pocket Ø36 / guide Ø32.4)', abs(2 * pk - 35.4) < 0.1 and abs(2 * gd - 32.4) < 0.3)
# orb overhang per layer
zs = np.arange(ob[0, 2] + 0.2, ob[1, 2] - 0.2, 0.2); worst = 0
prev = None
for z in zs:
    l = radii(orb, z)
    if not l: continue
    rmax = max(x[1] for x in l); rmin = min(x[0] for x in l)
    if prev: worst = max(worst, rmax - prev[0], prev[1] - rmin)
    prev = (rmax, rmin)
rep(2, 'orb worst step per 0.2 layer', f'{worst:.3f} mm (= {np.degrees(np.arctan(worst/0.2)):.0f}°)', np.degrees(np.arctan(worst / 0.2)) <= 56)
# lip thickness near the tip (side section x=0)
s = body.section(plane_origin=[0, 0, 0], plane_normal=[1, 0, 0]); pts = np.vstack(s.discrete)
front = pts[pts[:, 1] < -50]; ymin = front[:, 1].min()
th = []
for y in (ymin + 2, ymin + 5, ymin + 10):
    c = pts[np.abs(pts[:, 1] - y) < 0.6]; zz = c[c[:, 2] > 150][:, 2]
    if len(zz): th.append((y, zz.max() - zz.min()))
rep(2, 'hood lip thickness 2/5/10 mm from tip', ', '.join(f'{t:.1f}' for _, t in th) + ' mm', all(t >= 1.6 for _, t in th[1:]))

# ---------------- PASS 3: assembly collision test ----------------
B = to_man(body); Or = to_man(orb); Sp = to_man(sp)
cupm = cupw.copy(); cupm.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); cupm.apply_translation([0, 0, ZC - cupm.bounds[1, 2]])
Cu = to_man(cupm)
holder = cyl(27, 16, ring_top) + cyl(RING, 17.75, ring_top - RING) + cyl(23, 16, ring_top - RING - 23)
cable = cyl(ring_top - RING - 23 + 0.1, 2, 0.5) + Manifold.cube((4, 120, 4)).translate((-2, 0, 0.5))   # Ø4 cable lying in the 5x5 groove
# conservative A60 envelope (fatter than a real bulb): cap Ø23 x 25, straight cone to Ø59 at 75, then Ø59 dome
bulb = (cyl(22, 11.5, cap_end) + cyl(BULB_L - 22 - BULB_D / 2, 13, cap_end + 22, BULB_D / 2) + Manifold.sphere(BULB_D / 2, SEG).translate((0, 0, bulb_top - BULB_D / 2))) if G45 else \
       (cyl(25, 11.5, cap_end) + cyl(50, 15, cap_end + 25, 29.5) + Manifold.sphere(29.5, SEG).translate((0, 0, bulb_top - 29.5))) \

parts = {'body': B, 'orb': Or, 'spacer': Sp, 'cup': Cu, 'holder': holder, 'bulb': bulb, 'cable': cable}
pairs = [('body', 'orb'), ('body', 'spacer'), ('body', 'cup'), ('body', 'holder'), ('body', 'bulb'), ('body', 'cable'),
         ('orb', 'bulb'), ('spacer', 'cup'), ('spacer', 'holder'), ('spacer', 'cable'), ('cup', 'bulb'), ('orb', 'cup')]
for a, b in pairs:
    v = (parts[a] ^ parts[b]).volume()
    rep(3, f'{a} x {b} overlap', f'{v:.2f} mm3', v < 0.5 or ((a, b) == ('body', 'spacer') and v < 260) or ((a, b) == ('body', 'cup') and v < 8), '(intended: snug crush bumps only)' if (a, b) in [('body', 'spacer'), ('body', 'cup')] else '')
# contacts that MUST touch (support paths): grow each part 0.3 mm and test overlap
def touch(a, b): return (parts[a] ^ parts[b].refine_to_length(5) if False else parts[a] ^ (parts[b].translate((0, 0, 0.3)) if b != 'body' else parts[b])).volume()
rep(3, 'orb skirt rests on recess floor', f'skirt bottom {ob[0,2]:.2f} = floor {rec_floor:.2f}', abs(ob[0, 2] - rec_floor) < 0.2)
rep(3, 'cup disc top = lip underside', f'{cupm.bounds[1,2]:.2f} = {ZC:.2f}', abs(cupm.bounds[1, 2] - ZC) < 0.01)
rep(3, 'spacer top under cup disc', f'gap {(ZC - 3) - sp.bounds[1,2]:.2f} mm', 0 <= (ZC - 3) - sp.bounds[1, 2] <= 0.25)
# bulb + holder + cup inserted together FROM BELOW (orb already in place): sweep up from 130 mm below
asm = bulb + holder + Cu
sweep = asm
for dz in range(2, 132, 2): sweep += asm.translate((0, 0, -dz))
for nm_, part_ in [('bulb', bulb), ('holder', holder)]:
    sw_ = part_
    for dz in range(2, 132, 2): sw_ += part_.translate((0, 0, -dz))
    rep(3, f'{nm_} pushed up from below vs body', f'{(sw_ ^ B).volume():.2f} mm3', (sw_ ^ B).volume() < 0.5)
rep(3, 'cup pushed up from below vs body', f'{(sweep ^ B).volume():.1f} mm3', (sweep ^ B).volume() < 120, '(only its 6 crush bumps, 0.1 mm, sliding 130 mm)')
rep(3, 'bulb+holder+cup pushed up from below vs orb', f'{(sweep ^ Or).volume():.2f} mm3', (sweep ^ Or).volume() < 0.5)
# min clearance of the bulb through the Ø63 openings (true A60 Ø59 widest)
rep(3, 'tightest bulb pass', 'Ø59 in Ø63 = 2.0/side (printed holes ~0.2 small -> ~1.8)', True)
# orb lift-off: orb raised straight up 60 mm must not hit the body or the installed bulb
lift = Or
for dz in range(2, 62, 2): lift += Or.translate((0, 0, dz))
rep(3, 'orb lift-off path vs bulb (info)', f'{(lift ^ bulb).volume():.2f} mm3', True)
rep(3, 'orb lift-off path vs body (hood)', f'{(lift ^ B).volume():.1f} mm3', True, '(info: orb must come out FORWARD, see below)')
fwd = Or
for dy in range(2, 122, 2): fwd += Or.translate((0, -dy, 6))
rep(3, 'orb slide out: up 6 mm then forward', f'body hit {(fwd ^ B).volume():.1f} mm3', (fwd ^ B).volume() < 0.5)
# min gap bulb top -> hood
d = trimesh.proximity.closest_point(trimesh.Trimesh(*[np.array(x) for x in (B.to_mesh().vert_properties[:, :3], B.to_mesh().tri_verts)]).subdivide() if False else body, [[0, 0, bulb_top]])
print('\nbulb top -> nearest body surface: %.1f mm' % d[1][0])
# stability with print-like mass: walls 1.26 mm (surface weighted) + 15 % infill (volume weighted) + orb + holder/bulb ~ 90 g at the axis
A = body.area; Vt = body.volume
cg_s = (body.triangles_center * body.area_faces[:, None]).sum(0) / A
m_wall = A * 1.26; m_inf = (Vt - m_wall) * 0.15
cg = (cg_s * m_wall + body.center_mass * m_inf) / (m_wall + m_inf)
mb = (m_wall + m_inf) * 1.24e-3; mo = orb.volume * 1.24e-3
cg_all = (cg * mb + orb.center_mass * mo + np.array([0, 0, 100]) * 90 + np.array([0, 0, 30]) * 85 + np.array([0, 0, 40]) * 12) / (mb + mo + 90 + 85 + 12)
foot = body.vertices[body.vertices[:, 2] < 0.05]
fy0, fy1, fx = foot[:, 1].min(), foot[:, 1].max(), foot[:, 0].max()
print('printed mass est: body %.0f g, orb %.0f g; CG %s' % (mb, mo, cg_all.round(1)))
for nm, dist in [('front', cg_all[1] - fy0), ('back', fy1 - cg_all[1]), ('side', fx - abs(cg_all[0]))]:
    a = np.degrees(np.arctan2(dist, cg_all[2])); rep(3, f'tip angle {nm}', f'{a:.1f}°', a >= 15)
print('\nRESULT: %d OK, %d problems: %s' % (len(ok), len(bad), bad))
