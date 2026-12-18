import numpy as np, trimesh
from skimage.measure import marching_cubes

def grid(lo, hi, h):
    xs = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]
    X, Y, Z = np.meshgrid(*xs, indexing='ij')
    return xs, X, Y, Z

def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def smax(a, b, k):
    return -smin(-a, -b, k)

def sphere(X, Y, Z, c, r):
    return np.sqrt((X - c[0])**2 + (Y - c[1])**2 + (Z - c[2])**2) - r

def ellipsoid(X, Y, Z, c, r):
    # approximate (bound) distance
    k0 = np.sqrt(((X - c[0]) / r[0])**2 + ((Y - c[1]) / r[1])**2 + ((Z - c[2]) / r[2])**2)
    return (k0 - 1) * min(r)

def rcyl(X, Y, Z, c, r, h, rr):
    """vertical rounded cylinder, base at c[2], height h, edge radius rr"""
    q = np.sqrt((X - c[0])**2 + (Y - c[1])**2)
    dx = q - (r - rr); dz = np.abs(Z - (c[2] + h / 2)) - (h / 2 - rr)
    return np.sqrt(np.maximum(dx, 0)**2 + np.maximum(dz, 0)**2) + np.minimum(np.maximum(dx, dz), 0) - rr

def sweep(X, Y, Z, pts, rad):
    """distance to a tube along polyline pts with per-vertex radius rad.
    returns (d, t) where t in [0,1] is arc-length param of the nearest point"""
    P = np.stack([X, Y, Z], -1)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    best = np.full(X.shape, 1e9); tb = np.zeros(X.shape)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ab = b - a; l2 = ab @ ab
        u = np.clip(((P - a) @ ab) / l2, 0, 1)
        dist = np.linalg.norm(P - (a + u[..., None] * ab), axis=-1) - (rad[i] + (rad[i + 1] - rad[i]) * u)
        m = dist < best
        best = np.where(m, dist, best); tb = np.where(m, (L[i] + u * (L[i + 1] - L[i])) / L[-1], tb)
    return best, tb

def mesh(d, xs, h):
    v, f, _, _ = marching_cubes(d, 0.0, spacing=(h, h, h))
    v += np.array([xs[0][0], xs[1][0], xs[2][0]])
    m = trimesh.Trimesh(v, f[:, ::-1], process=True)
    return m

def orb(c, R=75, ribs=40, amp=2.2, vent=22, open_=34):
    """ribbed globe shade, open bottom (radius open_) and top vent"""
    n_t, n_l = 200, ribs * 12
    t = np.linspace(np.arcsin(vent / R), np.pi - np.arcsin(open_ / R), n_t)
    l = np.linspace(0, 2 * np.pi, n_l, endpoint=False)
    T, Lg = np.meshgrid(t, l, indexing='ij')
    rib = np.abs(np.cos(ribs * Lg / 2))**0.6
    r = R + amp * rib * np.clip(np.sin(T) / 0.35, 0, 1)
    x = r * np.sin(T) * np.cos(Lg); y = r * np.sin(T) * np.sin(Lg); z = r * np.cos(T)
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    F = []
    for i in range(n_t - 1):
        for j in range(n_l):
            a = i * n_l + j; b = i * n_l + (j + 1) % n_l
            F += [[a, a + n_l, b], [b, a + n_l, b + n_l]]
    m = trimesh.Trimesh(V, np.array(F), process=False); m.apply_translation(c)
    return m
