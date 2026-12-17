"""Hollow the Cove body (pre-scale frame of D_body_raw.stl): 2.7 mm wall (2.6 after 97 %), solid core around the light
parts and the orb cove, and the void ceiling made self-supporting (material grows down at 45 deg, no internal supports)."""
import numpy as np, trimesh
from scipy import ndimage
from skimage.measure import marching_cubes
K = 0.97
D = np.load('/home/claude/cove/D_sdf.npz'); d = D['d']; xs, ys, zs = D['x'], D['y'], D['z']; h = xs[1] - xs[0]
X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
T = 2.0 / K                                     # wall before scaling
void = d < -T
# keep solid where the hardware and the cove cuts are (pre-scale frame: z_final = z*K - 4 trim)
zf = Z * K - 4.0
r = np.hypot(X, Y) * K
void &= ~((r < 37.5) & (zf < 82.0))                       # chamber / lip / passage / recess + 6 mm of wall
CZ, RO = 127.9, 53.35 + 4.0                                       # orb carve sphere (final frame)
void &= np.sqrt((X * K)**2 + (Y * K)**2 + (zf - CZ)**2) > RO + 2.6  # 2.6 mm wall behind the carved cove
void &= zf > 4.0                                                  # 4 mm solid floor (bed, groove roof, ballast)
void &= ~((np.abs(X * K) < 2.5 + 2.6) & (Y > 0) & (zf < 5 + 2.6 + 1))   # roof over the 5x5 cable groove
# self-supporting ceiling, top-down: a void cell may only exist where the layer above has void within 1 cell
# (= ceiling slope >= 45 deg), or where the void is narrow enough to bridge (<= ~8 mm).
st = ndimage.generate_binary_structure(2, 1)
yy, xx = np.mgrid[-5:6, -5:6]; disc = (xx**2 + yy**2) <= 25
void2 = np.zeros_like(void)
for k in range(len(zs) - 2, -1, -1):
    vk = void[:, :, k]
    if not vk.any(): continue
    grow = ndimage.binary_dilation(void2[:, :, k + 1], st)
    thin = vk & ~ndimage.binary_opening(vk, disc)
    void2[:, :, k] = vk & (grow | thin)
print('void cells before/after support fill', int(void.sum()), int(void2.sum()))
# smooth void boundary slightly and mesh it
f = ndimage.gaussian_filter(void2.astype(np.float32), 0.8)
v, fc, _, _ = marching_cubes(f, 0.5, spacing=(h, h, h))
v += np.array([xs[0], ys[0], zs[0]])
cav = trimesh.Trimesh(v, fc[:, ::-1], process=True)
parts = cav.split(only_watertight=False)
cav = trimesh.util.concatenate([p for p in parts if abs(p.volume) > 500])
if cav.volume < 0: cav.invert()
print('cavity pieces', len(parts), 'kept vol cm3 (pre-scale)', round(cav.volume / 1000, 1), 'wt', cav.is_watertight)
cav.export('/home/claude/cove/D_cavity_raw.stl')
