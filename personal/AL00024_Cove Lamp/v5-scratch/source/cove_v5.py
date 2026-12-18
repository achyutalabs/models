"""AL00024 v5, FROM SCRATCH after Maruthi's diagram (2026-12-19): round 'head' (circular plan), bulb front elevation,
big round back, hood tip ahead of the orb, cove wall concentric with the orb. Smooth splines in FINAL mm
(orb R53.35 at z127.9). Written in build.py's raw frame: raw = (final + [0,0,4]) / 0.97."""
import numpy as np, trimesh, sys
from matplotlib.path import Path
from scipy.spatial import cKDTree
from scipy.interpolate import splprep, splev, make_smoothing_spline
from scipy.ndimage import gaussian_filter
from sdf import grid, mesh
K, TRIM = 0.97, 4.0
R, CZ = 53.35, 127.9
H = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
def loop(P, n=4000, s=1.0):
    P = np.asarray(P, float); P = np.vstack([P, P[:1]])
    tck, _ = splprep(P.T, s=s, per=1, k=3); return np.array(splev(np.linspace(0, 1, n, endpoint=False), tck)).T
def sdist(P, pts):
    t = cKDTree(np.vstack([P, (P + np.roll(P, -1, 0)) / 2])); d, _ = t.query(pts, workers=-1)
    return np.where(Path(P).contains_points(pts), -d, d)
# ---- side elevation (Y: front -, Z up) ----
OUT = [(-74, 201), (-62, 218), (-40, 234), (-10, 246), (24, 249), (58, 243.5), (87, 226), (107, 197), (117, 160),
       (120, 120), (118, 80), (113, 42), (108, 12), (105, -4.5), (40, -4.5), (-20, -4.5), (-50, -4.5), (-53, 12), (-56, 36),
       (-56, 56), (-52, 68), (-44, 77)]
Rc = R + 9.0
arc = [(Rc * np.cos(np.radians(a)), CZ + Rc * np.sin(np.radians(a))) for a in (-52, -30, -8, 15, 38, 60, 82, 104, 124)]
COVE = [(-30, 78.5), (0, 79.5), (26, 81)] + arc + [(-48, 189.5), (-63, 194.5)]
OPm = loop(OUT, s=2.0)                       # outer silhouette (mouth closed by the spline from ledge to tip)
SIL = loop(OUT + COVE, s=2.0)                # C-shaped body silhouette
xs, X, Y, Z = grid([-95.05, -95.05, -6.05], [95, 130, 262], H)
tb = np.clip((Z - 150) / 60, 0, 1); bend = 14 * (X / 85)**2 * tb**3 * (10 - 15 * tb + 6 * tb**2)   # hood edge sweeps back at the sides (crescent from the top)
Ye = Y - bend
pts = np.stack([Ye.ravel(), Z.ravel()], 1)
dO = sdist(OPm, pts).reshape(X.shape); dS = sdist(SIL, pts).reshape(X.shape)
# ---- plan sections: ellipses from the outer silhouette, half-width from the FRONT elevation (bulb: base, neck, round head) ----
zz = xs[2]; yy = np.arange(-120, 140, 0.05); op = Path(OPm)
G = np.stack(np.meshgrid(yy, zz, indexing='ij'), -1).reshape(-1, 2); ins = op.contains_points(G).reshape(len(yy), len(zz))
ok = ins.any(0); ztop = zz[ok].max()
yf = np.array([yy[ins[:, k]].min() if ok[k] else np.nan for k in range(len(zz))]); yb = np.array([yy[ins[:, k]].max() if ok[k] else np.nan for k in range(len(zz))])
v = ok & (zz < ztop - 1)
yf = make_smoothing_spline(zz[v], yf[v], lam=2e3)(zz); yb = make_smoothing_spline(zz[v], yb[v], lam=2e2)(zz)
yc = ((yf + yb) / 2)[None, None, :]; hy = np.maximum((yb - yf) / 2, 1)[None, None, :]
Wz = [-6, 0, 30, 55, 75, 95, 115, 140, 162, 182, 205, 225]
Wv = [66, 67, 71, 73, 70, 62, 57, 62, 80, 88, 86, 78]      # bulb base, waist, NARROW spine behind the orb, mushroom head
Wf = make_smoothing_spline(np.array(Wz, float), np.array(Wv, float), lam=15)
tt = np.clip((Z - 200) / (ztop - 200), 0, 1)
Wx = np.maximum(Wf(np.clip(Z, -6, 225)) * np.clip(1 - tt**2.5, 1e-4, 1)**0.4, 0.5)   # superellipse dome closes exactly at the top (no nub)
dxy = (np.sqrt((X / Wx)**2 + ((Ye - yc) / hy)**2) - 1) * np.minimum(Wx, hy)
cove = np.maximum(dO, -dS)                   # the C cavity, cut through the full width (orb visible from the side)
k = 4.0; a_, b_ = dxy, -cove
d = np.maximum(a_, b_); d = np.where(np.abs(a_ - b_) < k, d + (k - np.abs(a_ - b_))**2 / (4 * k), d)
cap = dO - 5.0; d = np.where(np.abs(d - cap) < 3, np.maximum(d, cap) + (3 - np.abs(d - cap))**2 / 12, np.maximum(d, cap))
d = np.maximum(d, -(Z + 4.5)).astype(np.float32)
w_ = np.clip((Z - 8.0) / 20.0, 0, 1).astype(np.float32)
d = np.maximum(w_ * gaussian_filter(d, 2.5 / H) + (1 - w_) * d, -(Z + 4.5)).astype(np.float32)
m = mesh(d, xs, H); m = max(m.split(only_watertight=False), key=lambda q: len(q.faces))
print('final-frame body', m.extents.round(1), m.bounds.round(1))
m.export('/tmp/render/m/V5raw.glb')
m.apply_translation([0, 0, TRIM]); m.apply_scale(1 / K); m.export('/home/claude/cove/V5_body_raw.stl')
