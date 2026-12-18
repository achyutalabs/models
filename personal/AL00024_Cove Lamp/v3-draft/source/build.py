"""AL00024 Cove lamp (D, matched to Vesse Studios' Cove, personal use only) at 97 %: body + orb shade + spacer; reuses the proven B22 cup."""
import numpy as np, trimesh, os, sys
from manifold3d import Manifold, Mesh, CrossSection
SHELL = os.environ.get('SHELL_BODY') == '1'
OUT = sys.argv[1] if len(sys.argv) > 1 else ('/home/claude/cove/out_shell' if SHELL else '/home/claude/cove/out'); os.makedirs(OUT, exist_ok=True)
SEG = 192; K = 0.97
def to_man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def to_tri(m):
    me = m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts))
def cyl(h, r, z=0, x=0, y=0): return Manifold.cylinder(h, r, r, SEG).translate((x, y, z))
def rev(pts): return CrossSection([pts]).revolve(SEG)
def save(m, name):
    t = to_tri(m); t.export(f'{OUT}/{name}.stl')
    print(f'{name:12s}', np.round(t.extents, 1), 'wt', t.is_watertight, 'vol', round(t.volume / 1000, 1), 'cm3'); return t

# ---------- key dimensions (all mm, final size) ----------
R_ORB = 55.0 * K                 # 53.35 orb outer radius (Ø106.7)
CZ = 136.0 * K - 4.0             # 127.9 orb centre height (after the 4 mm bottom trim)
ZC = 45.0                        # collar top = top of the B22 cup disc = top of the holder's red ring
BULB_TOP = ZC + 119.0            # measured: red ring top -> bulb glass top 119 (Maruthi)
R_CH = 33.2                      # chamber Ø66.4: bulb (Ø59) + holder + wide cup (Ø66, bumps Ø66.6) go in together from below
R_LIP = 31.5                     # lip opening Ø63: bulb Ø59 passes 2/side, cup disc Ø66 stops on it (1.5 bearing)
R_BULB = 31.5                    # bulb passage Ø62: only the bulb cap/neck (≤Ø45) is ever this low; leaves a 3.5 mm floor under the skirt
OPEN = 32.0                      # orb openings Ø64 top + bottom (bulb Ø59 passes; keeps overhang ≤ 53°)
SK_O, SK_I, SK_H = 34.0, 31.5, 6.0   # orb skirt Ø68 x Ø62 (3 wall): bulb Ø59 passes 1.5/side, sits on a 3 mm floor ring
R_REC = 34.5                     # seat recess Ø69 (0.5/side, proven drop-in clearance)
GROOVE_W, GROOVE_H = 5.0, 5.0    # underside cable groove (cable 3.5-4)
SLOT = 5.0                       # spacer cable slot

# ---------- body ----------
raw = trimesh.load(os.environ.get('BODY_RAW', '/home/claude/cove/D_body_raw.stl')); raw.apply_scale(K)
if raw.volume < 0: raw.invert()
body = to_man(raw)
TRIM = 4.0                                               # cut the rounded bottom edge: flat footprint ~125 x 120
body = (body ^ Manifold.cube((400, 400, 400)).translate((-200, -200, TRIM))).translate((0, 0, -TRIM))
raw = to_tri(body)
if SHELL:                                                # hollow 2.0 mm shell, self-supporting inside (hollow.py)
    cav = trimesh.load('/home/claude/cove/D_cavity_raw.stl'); cav.apply_scale(K)
    body -= to_man(cav).translate((0, 0, -TRIM))
    print('shell: cavity removed', round(cav.volume / 1000, 1), 'cm3')
zs_orb_open = CZ - np.sqrt(R_ORB**2 - OPEN**2)        # where the sphere meets the Ø64 opening
# seat: find body surface height at the centre (ray down from orb centre)
loc, _, _ = raw.ray.intersects_location([[0, 0, CZ]], [[0, 0, -1]])
seat_z = loc[:, 2].max(); print('seat surface at centre z', round(seat_z, 1), ' orb opening ring z', round(zs_orb_open, 1))
REC_D = 5.0
z_rec = min(seat_z, zs_orb_open - 1.0) - REC_D           # recess floor
body -= cyl(CZ - z_rec, R_REC, z_rec)
body -= Manifold.sphere(R_ORB + 4.0, SEG).translate((0, 0, CZ))   # orb nests in the cushion with a 3.5 mm air gap                     # flat landing + recess for the skirt (open above, inside the cove)
body -= cyl(z_rec - ZC + 0.01, R_BULB, ZC + 2.0 - 0.0) if False else Manifold()
body -= cyl(z_rec - (ZC + 2.0) + 0.5, R_BULB, ZC + 2.0)  # bulb passage Ø66 from the lip top up to the recess
# lip at ZC..ZC+2: flat underside r26..27.6, then 45° out to the chamber wall
body -= cyl(2.6, R_LIP, ZC - 0.3)
body -= cyl(ZC + 0.5, R_CH, -0.5)                         # chamber Ø58.4 from the floor up to the cup top
body -= rev([(R_LIP + 1.6, ZC - 0.01), (R_CH, ZC - 0.01), (R_CH, ZC), (R_LIP + 1.6, ZC + 1.6)]) if False else Manifold()
body -= rev([(R_CH - 0.01, ZC - 0.01), (R_CH, ZC - 0.01), (R_LIP + 1.6, ZC + 1.6), (R_LIP + 1.6, ZC + 1.6)]) if False else Manifold()
body -= CrossSection([[(R_LIP + 1.6, ZC), (R_CH, ZC), (R_LIP + 1.6, ZC + R_CH - R_LIP - 1.6)]]).revolve(SEG)  # 45° shoulder
# underside cable groove to the back (+Y)
body -= Manifold.cube((GROOVE_W, 200, GROOVE_H + 1)).translate((-GROOVE_W / 2, 0, -1))   # real 5 x 5 above the bed
body_t = save(body, 'Body')

# ---------- orb shade ----------
def orb_mesh(R, ribs=40, amp=1.8, wall=1.2, nt=160):
    nl = ribs * 12
    t0 = np.arcsin(OPEN / R); t = np.linspace(t0, np.pi - t0, nt)
    l = np.linspace(0, 2 * np.pi, nl, endpoint=False)
    T, L = np.meshgrid(t, l, indexing='ij')
    rib = 0.5 + 0.5 * np.cos(ribs * L)                    # smooth flutes
    fade = np.clip((np.sin(T) - np.sin(t0)) / 0.08, 0, 1)
    ro = R - amp + amp * rib * fade + amp * (1 - fade)       # rims stay round, ribs fade in
    ri = ro - wall
    def pts(r): return np.stack([r * np.sin(T) * np.cos(L), r * np.sin(T) * np.sin(L), r * np.cos(T)], -1).reshape(-1, 3)
    V = np.vstack([pts(ro), pts(ri)]); n = nt * nl; F = []
    for i in range(nt - 1):
        for j in range(nl):
            a = i * nl + j; b = i * nl + (j + 1) % nl
            F += [[a, a + nl, b], [b, a + nl, b + nl]]
            F += [[n + a, n + b, n + a + nl], [n + b, n + b + nl, n + a + nl]]
    for i in (0, nt - 1):                                  # rims
        for j in range(nl):
            a = i * nl + j; b = i * nl + (j + 1) % nl
            f = [[a, b, n + a], [b, n + b, n + a]]
            F += f if i == nt - 1 else [x[::-1] for x in f]
    m = trimesh.Trimesh(V, np.array(F), process=True)
    print('orb raw wt', m.is_watertight); trimesh.repair.fix_normals(m)
    if m.volume < 0: m.invert()
    return m
o = to_man(orb_mesh(R_ORB)).translate((0, 0, CZ))
# skirt from the bottom opening ring down into the recess
z_open = CZ - np.sqrt(R_ORB**2 - OPEN**2)
skirt_bot = z_rec + 0.0
o += cyl(z_open - skirt_bot + 1.5, SK_O, skirt_bot) - cyl(80, SK_I, skirt_bot - 1)
o -= cyl(5, 60, skirt_bot - 5)
orb_t = save(o, 'Orb_shade')

# ---------- spacer (holds the cup up from below, stands on the table) ----------
H_SP = ZC - 3.0 - 0.2                                     # 0.2 short of the floor so the lamp never rocks on it
sp = cyl(H_SP, 33.0) - cyl(H_SP + 2, 23.5, -1)
for a in range(30, 360, 60):
    sp += Manifold.cube((3, 1.4, H_SP - 6)).translate((-1.5, 32.0, 3)).rotate((0, 0, a))   # 6 bumps to Ø66.8: 0.2/side squeeze in the Ø66.4 chamber
sp -= Manifold.cube((SLOT, 40, H_SP + 4)).translate((-SLOT / 2, 0, -2))                       # cable slot (faces the groove at +Y)
sp -= rev([(28.3, -0.01), (29.5, -0.01), (29.5, 1.2), (28.3, 0)]) if False else Manifold()
sp_t = save(sp, 'Spacer')

# ---------- proven B22 cup (Lamp 1 B22_cup_final, no tabs) placed for checks ----------
cup = trimesh.load('/mnt/project-files/modular-lamp/Lamp 1 - Column B22 (blue base, white shade)/stl/B22_cup_final.stl')
print('cup extents', np.round(cup.extents, 2), 'bounds z', np.round(cup.bounds[:, 2], 2))
cupM = to_man(cup)                                         # printed orientation: disc top on the bed (z 0..3)
cupM -= cyl(8, 40, 3.0) - cyl(10, 20.5, 2)                  # remove the 3 anti-twist tabs of the Lamp 1 cup (no key notches here)
ring = cyl(3.0, 33.0, 0) - cyl(5, 28.5, -1)
for a in range(30, 360, 60):
    ring += Manifold.cube((3, 0.7, 3.0)).translate((-1.5, 32.6, 0)).rotate((0, 0, a))   # bumps to Ø66.6 in the Ø66.4 chamber (slides, C-slot springs)
ring -= Manifold.cube((4.0, 40, 10)).translate((-2.0, 0, -2))                          # extend the proven 4 mm cable slot (+Y) through the ring
ring -= CrossSection([[(32.6, -0.01), (34, -0.01), (34, 1.4), (32.6, 0)]]).revolve(SEG)  # 0.4 chamfer on the bed edge (elephant foot)
cupW = cupM + ring
save(cupW, 'B22_cup_wide')
np.save(f'{OUT}/params.npy', dict(ZC=ZC, CZ=CZ, R_ORB=R_ORB, z_rec=z_rec, BULB_TOP=BULB_TOP, seat_z=seat_z))
print('ZC', ZC, 'bulb top', BULB_TOP, 'orb top opening z', round(CZ + np.sqrt(R_ORB**2 - OPEN**2), 1), 'z_rec', round(z_rec, 1))
