"""50 % shape prototype: body (no hardware) + ribbed orb with its skirt seat, to check the look and the hood overhang."""
import numpy as np, trimesh, os, sys
sys.argv = ['x', '/home/claude/cove/out_proto']
src = open('/home/claude/cove/build.py').read()
src = src.split('# ---------- body ----------')[0]           # helpers + dimensions only
exec(src)
S = 0.5
raw = trimesh.load('/home/claude/cove/D_body_raw.stl'); raw.apply_scale(K * S)
if raw.volume < 0: raw.invert()
b = to_man(raw)
b = (b ^ Manifold.cube((400, 400, 400)).translate((-200, -200, 4 * S))).translate((0, 0, -4 * S))
CZp, Rp = CZ * S, R_ORB * S
b -= Manifold.sphere(Rp + 4 * S, SEG).translate((0, 0, CZp))
zr = 73.9 * S
b -= cyl(CZp - zr, 34.5 * S, zr)                        # seat recess for the skirt
save(b, 'Proto50_body')
# orb at 50 %: same ribs/openings scaled, wall 1.2 kept printable (not scaled)
import importlib.util
exec(open('/home/claude/cove/build.py').read().split('# ---------- orb shade ----------')[1].split('o = to_man')[0].replace('OPEN', '(OPEN*S)'))
o = to_man(orb_mesh(Rp, amp=1.2, wall=1.2)).translate((0, 0, CZp))
z_open = CZp - np.sqrt(Rp**2 - (OPEN * S)**2)
o += cyl(z_open - zr + 0.8, 34.0 * S, zr) - cyl(80, 31.5 * S, zr - 1)
save(o.translate((0, 0, -zr)), 'Proto50_orb')
# single-piece version: orb fused into the body (skirt sunk 0.4 mm into the seat floor)
one = b + o.translate((0, 0, -0.4))
t = save(one, 'Proto50_single')
print('single parts', len(t.split(only_watertight=False)))
