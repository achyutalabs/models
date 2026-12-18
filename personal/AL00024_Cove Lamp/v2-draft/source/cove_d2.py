"""D Cove v2: side silhouette (smooth spline C-shape) lofted in X with a rounded, waisted cross-section."""
import numpy as np, trimesh, sys
from matplotlib.path import Path
from scipy.spatial import cKDTree
from sdf import grid, mesh, orb, rcyl
OUT = '/tmp/render/m/'
H = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
S = 0.343
def im(x, y): return (-(x - 670) * S, (1400 - y) * S)     # reference-photo pixels -> (Y mm, Z mm), front = -Y
R = 55.0; C = np.array([0, im(670, 0)[0], 136.0])
def cr(P, n=24, closed=True):
    P = np.asarray(P, float); m = len(P); out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t**3))
    return np.array(out)

outer_px = [(868, 832), (850, 760), (800, 690), (700, 645), (600, 648), (500, 682), (420, 742), (372, 822),
            (352, 920), (350, 1020), (360, 1120), (384, 1220), (412, 1310), (436, 1385), (450, 1400), (790, 1400),
            (812, 1380), (826, 1320), (838, 1255), (836, 1200), (815, 1162), (780, 1150)]
inner_px = [(720, 1148), (640, 1150), (575, 1128), (535, 1080), (518, 1010), (522, 930), (552, 872), (620, 838),
            (720, 822), (810, 820), (850, 826)]
sil = [im(*p) for p in outer_px] + [im(*p) for p in inner_px]
B = cr(sil, 20)
path = Path(B); tree = cKDTree(np.vstack([B, (B + np.roll(B, -1, 0)) / 2]))

xs, X, Y, Z = grid([-90.05, -80.05, -2.05], [90, 120, 270], H)
bend = 18 * (X / 80)**2 * np.clip((Z - 150) / 40, 0, 1)                              # lip and hood sweep back toward the sides (curved in plan)
Ye = Y - bend
pts2 = np.stack([Ye.ravel(), Z.ravel()], 1)
dd, _ = tree.query(pts2, workers=-1)
ins = path.contains_points(pts2)
d2 = np.where(ins, -dd, dd).reshape(X.shape)
# plan sections: ellipses spanning the OUTER silhouette's depth at each height
OP = cr([im(*p) for p in outer_px], 20); opath = Path(OP)
zz = xs[2]; yy = np.arange(-120, 140, 0.1)
G = np.stack(np.meshgrid(yy, zz, indexing='ij'), -1).reshape(-1, 2)
inside = opath.contains_points(G).reshape(len(yy), len(zz))
yf = np.array([yy[inside[:, k]].min() if inside[:, k].any() else 0 for k in range(len(zz))])
yb = np.array([yy[inside[:, k]].max() if inside[:, k].any() else 0 for k in range(len(zz))])
sm = lambda v: gaussian_filter1d(v, 7.0 / H, mode='nearest')   # v2: smooth (no box-filter steps)
k0 = int(np.argmax(zz >= 1.0))                   # rows at/below z~0 have no silhouette (0) -> copy the first real row so the blur keeps the foot
yf[:k0] = yf[k0]; yb[:k0] = yb[k0]
yf, yb = sm(yf), sm(yb)
yc = ((yf + yb) / 2)[None, None, :]; hy = np.maximum((yb - yf) / 2, 1)[None, None, :]
Wx = PchipInterpolator([0, 40, 80, 120, 170, 215, 262], [62, 66, 70, 72, 78, 78, 66])(np.clip(Z, 0, 262))   # v2: smooth C1 (was piecewise linear = kinks)
Wx = Wx * np.sqrt(np.clip(1 - (np.clip(Z - 196, 0, None) / 68)**2, 0.02, 1))
dxy = (np.sqrt((X / Wx)**2 + ((Ye - yc) / hy)**2) - 1) * np.minimum(Wx, hy)
d = np.maximum(d2, dxy)
k = 5.0; d = np.where(np.abs(d2 - dxy) < k, np.maximum(d2, dxy) + (k - np.abs(d2 - dxy))**2 / (4 * k), d)
d = np.maximum(d, -Z)
d = d.astype(np.float32)
from scipy.ndimage import gaussian_filter
w_ = np.clip((Z - 12.0) / 20.0, 0, 1).astype(np.float32)   # no blur in the bottom 12 mm (keeps the v1 foot), full blur above 32
d = np.maximum(w_ * gaussian_filter(d, 3.0 / H) + (1 - w_) * d, -Z).astype(np.float32)   # v2: blur the SDF ~3 mm so every crease rolls smoothly; keep the flat base
np.savez_compressed('/home/claude/cove/D2_sdf.npz', d=d.astype(np.float32), x=xs[0], y=xs[1], z=xs[2])
m = mesh(d, xs, H); m = max(m.split(only_watertight=False), key=lambda q: len(q.faces))
m.export(OUT + 'D2_body.glb'); m.export('/home/claude/cove/D2_body_raw.stl'); print('body', m.extents.round(1), m.bounds.round(1))
o = orb(C, R); o.export(OUT + 'D2_orb.glb')
seat = trimesh.creation.annulus(r_min=24, r_max=36, height=4, sections=96); seat.apply_translation([0, C[1], C[2] - R - 1])
print('orb bottom', C[2] - R, 'top', C[2] + R)
