"""D Cove v4 ("?" outer curve) based on v3 (outer = ONE smooth ellipse loft; silhouette only cuts the cove, so no tangent seam at the back): side silhouette (smooth spline C-shape) lofted in X with a rounded, waisted cross-section."""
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

# v4: the outer back + dome is ONE analytic "?" curve (Maruthi 2026-12-19), fitted to the old height/depth:
#   dome = ellipse about the orb centre (0, 136): back semi-axis 110, top 123, front semi-axis easing to 74 at the hood tip
#   stem = Y(z) = 110 - 34 (1 - z/136)^2.56 below the orb centre (vertical tangent + matching curvature at the join)
def q_outer(n_dome=90, n_stem=50):
    zc, b = 136.0, 123.0
    th_tip = np.pi - np.arcsin((194.8 - zc) / b)
    th = np.linspace(th_tip, 0, n_dome)
    a = 91.0 + 19.0 * np.cos(th)
    dome = np.c_[a * np.cos(th), zc + b * np.sin(th)]
    dome[0] = (-67.9, 194.8)                                   # exact old hood-tip point
    z = np.linspace(zc, 0, n_stem)[1:]
    stem = np.c_[110 - 34 * (1 - z / zc)**2.56, z]
    return np.vstack([dome, stem])
def px(yz): return (670 - yz[0] / S, 1400 - yz[1] / S)
outer_px = [px(p) for p in q_outer()] + [(790, 1400), (812, 1380), (826, 1320), (838, 1255), (836, 1200), (815, 1162), (780, 1150)]
inner_px = [(720, 1148), (640, 1150), (575, 1128), (535, 1080), (518, 1010), (522, 930), (552, 872), (620, 838),
            (720, 822), (810, 820), (850, 826)]
sil = [im(*p) for p in outer_px] + [im(*p) for p in inner_px]
B = cr(sil, 20)
path = Path(B); tree = cKDTree(np.vstack([B, (B + np.roll(B, -1, 0)) / 2]))

xs, X, Y, Z = grid([-90.05, -80.05, -2.05], [90, 120, 270], H)
tb = np.clip((Z - 140) / 60, 0, 1); bend = 18 * (X / 80)**2 * tb**3 * (10 - 15 * tb + 6 * tb**2)   # v3: C2 smootherstep (was a linear ramp with kinks at z150/190 = the C-turn band + shoulder dents)                              # lip and hood sweep back toward the sides (curved in plan)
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
from scipy.interpolate import LSQUnivariateSpline, make_smoothing_spline
ok_ = inside.any(0); ztop = zz[ok_].max()
yf[~ok_] = np.nan; yb[~ok_] = np.nan
k0 = int(np.argmax(zz >= 0.5)); yf[:k0] = yf[k0]; yb[:k0] = yb[k0]
v = (zz <= ztop - 1.5) & ~np.isnan(yf)
def spl(z, y, lam):
    return make_smoothing_spline(z, y, lam=lam)
# v3: penalised smoothing splines (C2, no wiggles); the mouth-line jump in yf at z~88 is smoothed away (it sits inside the cut cove)
fyf, fyb = spl(zz[v], yf[v], 3e4), spl(zz[v], yb[v], 4e3)
yfs, ybs = fyf(zz), fyb(zz)
# dome top (last few mm): close smoothly to the traced top point
tz = np.clip((zz - (ztop - 8)) / 8, 0, 1); mid = (yfs + ybs) / 2; half = np.maximum((ybs - yfs) / 2, 0) * np.sqrt(np.clip(1 - tz**2, 0, 1)) ** 0.5
yf, yb = np.where(zz > ztop, mid, mid - half), np.where(zz > ztop, mid, mid + half)
yc = ((yf + yb) / 2)[None, None, :]; hy = np.maximum((yb - yf) / 2, 1)[None, None, :]
Wx = make_smoothing_spline(np.array([0, 40, 80, 120, 170, 215, 262.]), np.array([62, 66, 70, 72, 78, 78, 66.]), lam=2e4)(np.clip(Z, 0, 262))   # v3: C2 smoothing spline (pchip was only C1 -> bands)   # v2: smooth C1 (was piecewise linear = kinks)
tt = np.clip((Z - 178) / 86, 0, 1); Wx = Wx * np.clip(1 - tt**2.5, 0.0004, 1)**(1 / 2.5)   # v3: superellipse dome, zero curvature jump where it starts (was a sqrt step at z196 = shoulder dents)
dxy = (np.sqrt((X / Wx)**2 + ((Ye - yc) / hy)**2) - 1) * np.minimum(Wx, hy)
tO = cKDTree(np.vstack([OP, (OP + np.roll(OP, -1, 0)) / 2])); dO, _ = tO.query(pts2, workers=-1)
dOP = np.where(opath.contains_points(pts2), -dO, dO).reshape(X.shape)   # signed distance to the OUTER silhouette (extruded in X)
cove = np.maximum(dOP, -d2)                                            # the C cavity = inside the outer silhouette but outside the body silhouette
a_, b_ = dxy, -cove
k = 4.0; d = np.maximum(a_, b_); d = np.where(np.abs(a_ - b_) < k, d + (k - np.abs(a_ - b_))**2 / (4 * k), d)   # rounded cove edges
cz_ = np.exp(-((Z - 88.0) / 14.0)**2) * np.clip((-Ye - 15.0) / 15.0, 0, 1)   # front chin under the cove mouth: cap to the traced silhouette (the smoothed loft bulged ~6 mm forward there)
cap = dOP - 6.0 * (1 - cz_)
k2 = 3.0; d = np.where(np.abs(d - cap) < k2, np.maximum(d, cap) + (k2 - np.abs(d - cap))**2 / (4 * k2), np.maximum(d, cap))
d = np.maximum(d, -Z)
d = d.astype(np.float32)
from scipy.ndimage import gaussian_filter
w_ = np.clip((Z - 12.0) / 20.0, 0, 1).astype(np.float32)   # no blur in the bottom 12 mm (keeps the v1 foot), full blur above 32
d = np.maximum(w_ * gaussian_filter(d, 3.0 / H) + (1 - w_) * d, -Z).astype(np.float32)
np.savez_compressed('/home/claude/cove/D4_sdf.npz', d=d.astype(np.float32), x=xs[0], y=xs[1], z=xs[2])
m = mesh(d, xs, H); m = max(m.split(only_watertight=False), key=lambda q: len(q.faces))
m.export(OUT + 'D4_body.glb'); m.export('/home/claude/cove/D4_body_raw.stl'); print('body', m.extents.round(1), m.bounds.round(1))
o = orb(C, R); o.export(OUT + 'D4_orb.glb')
seat = trimesh.creation.annulus(r_min=24, r_max=36, height=4, sections=96); seat.apply_translation([0, C[1], C[2] - R - 1])
print('orb bottom', C[2] - R, 'top', C[2] + R)
