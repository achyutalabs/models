# Bubble Pill lamp: printable parts. Reuses the proven AL00017 B22 interfaces
# (collar M1 v3 Ø70 + twist-lock slots, B22 cup final, shade skirt Ø70.4 + pins, twist-lock bottom plate).
import sys, os, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manifold3d import Manifold, Mesh, CrossSection
from pill_shapes import *
from coupon import cyl, tube, rev, sector_box, SEG
from keys import ledge_notches, bayonet_slots, bayonet_pins
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
WALL = 2.6; COLLAR = 22; LEDGE_W = 7; LEDGE_T = 5; CW = 4.5; PIN_A = (90, 210, 330); TURN = 25
SH_WALL = 1.6                     # horizontal (per-layer) wall of the shade (v2: 1.2 -> 1.6, stiffer after the Cove print flexed)
RM = 54.0                         # v2: shade cut where its outer radius is 54 = the Bubble Tripod horn rim (same horn part)
ZC = COLLAR - RING_H - GAP        # collar top in the shade frame = 9.5
def to_man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def to_tri(m):
    me = m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts))
def save(m, name):
    t = to_tri(m); t.export(f'{OUT}/{name}.stl')
    print(f'{name:28s}', np.round(t.extents, 1), 'watertight', t.is_watertight, 'vol', round(t.volume / 1000, 1), 'cm3', 'tris', len(t.faces)); return t
def rv(p):
    a = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    return rev(p if a > 0 else p[::-1])

def base():
    h = B_H; bp = base_profile()
    outer = to_man(revolve(np.vstack([[[0.01, 0]], bp, [[0.01, h]]]), base_ribs, nt=N_RIB * 6))
    # inner cavity: smooth profile moved in by WALL horizontally, up to the deck underside
    q = bp.copy(); q[:, 0] -= WALL; q = q[q[:, 1] <= h - WALL]
    inner = rv([(0, -1), (q[0, 0], -1)] + [tuple(p) for p in q] + [(q[-1, 0], h - WALL), (0, h - WALL)])
    body = outer - inner
    # 45 deg support cone under the deck, growing inward from the wall (no floating ring)
    K = 45
    body += rv([(29, h - WALL), (29 + K, h - WALL - K), (29 + K, h), (29, h)]) ^ outer
    body -= cyl(h + 5, 29, h - 70)                          # holder bore through the deck
    foot = B_FOOT
    body -= cyl(LEDGE_T + 3, foot - WALL - LEDGE_W, -1)     # open bottom inside the ledge
    body += tube(LEDGE_T, foot - 1.2, foot - WALL - LEDGE_W, 0) ^ outer
    # ring band (metal-look) on the deck, fused to the collar
    body += tube(RING_H, RING_R, 34.9, h)
    # collar = AL00017 M1 v3 (Ø70, bore Ø58, 45 deg top chamfer, holder ledge, key notches, twist-lock L-slots)
    col = tube(COLLAR, 35, 29, h) - rev([(35.01, h + COLLAR - 2), (36, h + COLLAR - 2), (36, h + COLLAR + 1), (33, h + COLLAR + 1), (33, h + COLLAR + .01)])
    L = h + COLLAR - 5
    col += rev([(26, L), (29, L - 3), (29, L + 2), (26, L + 2)])
    body += col
    body -= ledge_notches(h + COLLAR - 3)
    sl, bump = bayonet_slots(h + COLLAR); body = body - sl + bump
    # cable U-slot at the back (-y) of the foot, open at the bottom edge
    body -= Manifold.cube((CW, 40, 7)).translate((-CW / 2, -foot - 10, -1))
    # twist-lock bottom plate slots in the ledge (same as AL00017 bulb bases)
    ri = foot - WALL - LEDGE_W
    for a in PIN_A:
        body -= sector_box(ri - 0.2, ri + 1.8, -1, 3.4, a + TURN - 6, a + TURN + 6)
        body -= sector_box(ri - 0.2, ri + 1.8, 1.2, 3.4, a - 6, a + TURN + 6)
        body += sector_box(ri + 1.1, ri + 1.9, 1.2, 3.4, a + 11.5, a + 13)
    body = body.trim_by_plane((0, 0, 1), 0.0)
    pl = cyl(3, foot - 1.5, 0)
    for a in PIN_A:
        pl += sector_box(ri - 2.4, ri - 0.2, 3, 3 + 4.6, a - 15, a + 15)
        pl += sector_box(ri - 0.6, ri + 1.4, 3 + 1.5, 3 + 3.0, a - 4, a + 4)
    pl -= Manifold.cube((CW, 20, 5)).translate((-CW / 2, -foot - 5, -1))
    yb = -(ri - 8)
    for x, y in ((-6, yb), (6, yb + 14), (-6, yb + 28)): pl += cyl(9, 3.0, 3).translate((x, y, 0))
    pl += tube(1.2, 22, 20.5, 3)
    # colour split: everything above the deck (ring + hidden collar) is the ring colour -> ONE filament change
    lower = body.trim_by_plane((0, 0, -1), -h); upper = body.trim_by_plane((0, 0, 1), h)
    return body, lower, upper, pl

def shade():
    sp = shade_profile()
    out = to_man(revolve(np.vstack([[[0.01, 0]], sp, [[0.01, SH_H]]]), nt=360))
    q = sp.copy(); q[:, 0] -= SH_WALL
    inn = rv([(0, -1), (q[0, 0], -1)] + [tuple(p) for p in q] + [(q[-1, 0], SH_H + 1), (0, SH_H + 1)])
    m = out - inn
    # floor ring + skirt (Ø70.4) + 45 deg seat cone that rests on the collar chamfer (cone surface z = ZC+33-r)
    m += tube(1.6, RING_R - 0.6, 35.2, 0)
    m += rv([(35.2, 0), (37.2, 0), (37.2, ZC + 33 - 37.2), (35.2, ZC + 33 - 35.2)])
    m += rv([(31, ZC + 2), (31, ZC + 2 + 1.6), (37.2, ZC + 33 - 37.2 + 1.6), (37.2, ZC + 33 - 37.2)])
    m += bayonet_pins(ZC)
    hi = sp[sp[:, 1] > SH_H / 2]; zc = float(np.interp(RM, hi[::-1, 0], hi[::-1, 1]))
    return m.trim_by_plane((0, 0, -1), -zc), zc

def horn(ZM):
    # SAME horn as AL00025 Bubble Tripod (Open Horn A), parameters copied relative to its rim ZM (tripod ZM 278.8)
    ZFL = ZM + 2.1; RFI = 47.5; RFO = 54.3; ZT = ZM - 26.8; ZTE = ZM - 30.8; RT = 30.0; HW = 2.4
    zz = np.linspace(ZM, ZT, 40); rr = RT + (RFI - RT) * ((zz - ZT) / (ZM - ZT)) ** 1.6
    h = rv([(RT, ZTE)] + [(r, z) for r, z in zip(rr[::-1], zz[::-1])] + [(r + HW, z) for r, z in zip(rr, zz)] + [(RT + HW, ZTE)])
    h += rv([(RFI, ZM), (RFO, ZM), (RFO, ZFL - 1), (RFO - 1, ZFL), (RFI, ZFL)]) + tube(5.05, 52.0, 50.8, ZM - 5)
    for k in range(36):
        a0 = k * 10; h -= sector_box(20, 70, ZT + 3, ZM - 3.5, a0, a0 + 10 * 0.38, step=1)
    return h
HOLDER_TIP = B_H + COLLAR - 1.5 - 23.0    # Goldmedal: red ring flush with collar top, 1.5 thick, 23 below the ring incl. taper (calipers)
def stand():
    # B22 fix (Cove print 2026-12-18: holder slid down when the bulb was pushed in): a solid column on the bottom plate
    # stops right under the holder tip, so the push goes into the plate, not the 1.5 mm ring ledge. 5 mm cable slot to the back.
    top = HOLDER_TIP - 0.2                 # 0.2 gap; plate frame: plate top = base z0
    c = Manifold.cylinder(top, 15, 15, 96).translate((0, 0, 3))   # plate-frame: disc z0..3, so column top = 3 + top = base z top
    c -= Manifold.cube((5, 40, 200)).translate((-2.5, -40, -1))   # slot from the centre to -y (cable side)
    c -= Manifold.cylinder(2, 15.5, 13.5, 96).translate((0, 0, 3 + top - 2)) - Manifold.cylinder(2, 13.49, 13.49, 96).translate((0, 0, 3 + top - 2)) if False else Manifold()
    return c
if __name__ == '__main__':
    body, lower, upper, pl = base()
    save(body, 'base_full'); save(lower, 'base_body'); save(upper, 'base_ring_band')
    sh, zc = shade(); save(sh, 'shade'); print('shade rim z', round(zc, 2))
    # the horn is the IDENTICAL part from AL00025 Bubble Tripod (final Open Horn A), not a copy of its code
    import shutil; src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'horn_AL00025.stl')
    shutil.copy(src, f'{OUT}/horn.stl')
    ht = trimesh.load(src); ht.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); ht.apply_translation([0, 0, zc + 2.1 - ht.bounds[1, 2]])
    ht.export(f'{OUT}/horn_assembled_shadeframe.stl'); print('horn (AL00025 part)', np.round(ht.extents, 2), 'flange top z', round(ht.bounds[1, 2], 2), 'tube end z', round(ht.bounds[0, 2], 2))
    pl2 = pl + stand(); save(pl2, 'bottom_plate')
    import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'B22_cup_final_AL00017.stl'), f'{OUT}/B22_cup.stl')
