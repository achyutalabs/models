import numpy as np, trimesh, sys
from sdf import *
OUT = '/tmp/render/m/'
H = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
which = sys.argv[1]
R = 70.0           # orb radius (Ø140)
GAP = 7.0          # air gap orb -> shell

def finish(d, xs, name, Z):
    d = np.maximum(d, -Z)                     # flat bottom on the bed
    m = mesh(d, xs, H)
    m = max(m.split(only_watertight=False), key=lambda q: len(q.faces))
    m.export(OUT + f'{name}_body.glb'); print(name, 'body', m.bounds.round(1), 'wt', m.is_watertight)
    return m

if which == 'A':      # NAUTILUS COIL: polar shell coiling under, behind and over the orb
    C = np.array([0, 0, 108.0])
    xs, X, Y, Z = grid([-95, -150, 0], [95, 150, 300], H)
    y = Y - C[1]; z = Z - C[2]
    rho = np.sqrt(y**2 + z**2)
    phi = np.degrees(np.arctan2(z, y))        # 0 = back (+Y), 90 = top, +-180 = front
    # coil runs from -125 (below, slightly front) through back, top, to 150 (over the front)
    u = (phi + 125) % 360                      # 0 .. 275 inside the coil
    s = np.clip(u / 275, 0, 1)
    th = (18 + 30 * s**1.4) * (1 - 0.6 * np.clip((s - 0.8) / 0.2, 0, 1)**2)                      # wall grows like a shell
    w = 46 + 34 * s                             # half width grows too
    ridge = 1.4 * np.abs(np.sin(np.radians(u) * 9))**0.5   # growth ridges across the coil
    rin = R + GAP
    rm = rin + th / 2
    d = (np.sqrt(((rho - rm) / (th / 2))**2 + (X / w)**2) - 1) * np.minimum(th / 2, w) * 0.9
    d = np.maximum(d, rin - rho)
    # soften with rounded ends (planes at coil ends)
    endA = -(u - 1.5)  # cap where u < 0
    d = np.maximum(d, np.where(u > 275, (u - 275) * rho * np.pi / 180, -1e3))
    d = np.where(u > 300, 50, d)
    d += ridge * np.clip((rho - rin) / th, 0, 1) * 0.0
    d -= 1.1 * np.cos(np.radians(u) * 14) * np.clip((rho - rin - th * 0.6) / 4, 0, 1)  # growth bands on outside
    foot = rcyl(X, Y, Z, [0, 10, -10], 72, 36, 12)
    d = smin(d, foot, 14)
    d = smax(d, -(rho - rin), 3)               # keep orb pocket clean
    body = finish(d, xs, 'A', Z)
elif which == 'B':    # PEARL SCALLOP: ribbed lower bowl + fan lid opened at the back hinge
    C = np.array([0, 0, 112.0])
    xs, X, Y, Z = grid([-120, -140, 0], [120, 150, 290], H)
    # lower bowl: thick spherical shell below the equator line z < C-18
    rb = 92.0
    rr = sphere(X, Y, Z, C + [0, 0, 6], rb)
    az = np.arctan2(X, -(Y - 120))             # fan angle about the hinge (back)
    rib = 3.0 * np.abs(np.cos(az * 22))**0.7
    rho_b = np.sqrt(X**2 + (Y - 120)**2 + (Z - C[2])**2)
    bowl = np.maximum.reduce([rr - rib * np.clip((-Z + C[2]) / 30, 0, 1), -(rr + 9), Z - (C[2] - 22 + 4 * np.cos(az * 22))])
    foot = rcyl(X, Y, Z, [0, 0, 0], 52, 30, 8)
    low = smin(bowl, foot, 16)
    # lid: same shell, flipped, rotated open 32 deg about a hinge line at the back (y=+70, z=C-10)
    a = np.radians(-42); hy, hz = 78.0, C[2] - 14
    yr = (Y - hy) * np.cos(a) + (Z - hz) * np.sin(a) + hy
    zr = -(Y - hy) * np.sin(a) + (Z - hz) * np.cos(a) + hz
    rl = np.sqrt(X**2 + (yr - 0)**2 + (zr - C[2] + 12)**2) - rb
    azl = np.arctan2(X, -(yr - 120))
    ribl = 3.0 * np.abs(np.cos(azl * 22))**0.7
    lid = np.maximum.reduce([rl - ribl * np.clip((zr - C[2]) / 30, 0, 1), -(rl + 9), (C[2] - 14 + 4 * np.cos(azl * 22)) - zr])
    hinge = sweep(X, Y, Z, np.array([[0, 80, C[2] - 60], [0, 84, C[2] - 15], [0, 76, C[2] + 30]]), np.array([16, 13, 10.]))[0]
    d = smin(smin(low, lid, 4), hinge, 12)
    d = smax(d, -sphere(X, Y, Z, C, R + GAP), 3)
    body = finish(d, xs, 'B', Z)
elif which == 'C':    # TIDE: a breaking wave that twists from the back-left and curls over the front
    C = np.array([0, -6, 112.0])
    xs, X, Y, Z = grid([-120, -150, 0], [120, 140, 300], H)
    pts = np.array([[-10, 40, 10], [-22, 70, 60], [-26, 86, 120], [-14, 80, 185], [8, 45, 225], [22, -10, 232],
                    [26, -60, 212], [20, -86, 188]], float)
    rad = np.array([46, 34, 30, 32, 38, 42, 30, 14.])
    d, t = sweep(X, Y, Z, pts, rad)
    base = rcyl(X, Y, Z, [0, 0, 0], 80, 40, 18)
    pedestal = smin(base, sphere(X, Y, Z, [0, 0, 20], 62), 10)
    d = smin(d, pedestal, 22)
    d = smax(d, -sphere(X, Y, Z, C, R + GAP), 6)
    d -= 0.7 * np.cos(2 * np.pi * Z / 6.0)          # sand strata grooves
    body = finish(d, xs, 'C', Z)
if which in 'ABC':
    orb(C, R).export(OUT + f'{which}_orb.glb')


if which == 'D':      # COVE (close to the reference form): pedestal + back column + domed hood with a sharp lip
    C = np.array([0, -8, 128.0])
    xs, X, Y, Z = grid([-110, -160, 0], [110, 140, 300], H)
    foot = ellipsoid(X, Y, Z, [0, 4, 22], [74, 80, 50])
    waist = ellipsoid(X, Y, Z, [0, 10, 64], [58, 66, 30])
    col = sweep(X, Y, Z, np.array([[0, 34, 70], [0, 46, 130], [0, 40, 190]]), np.array([52, 50, 52.]))[0]
    hood = ellipsoid(X, Y, Z, [0, -6, 212], [80, 104, 56])
    d = smin(smin(foot, waist, 18), col, 26)
    d = smin(d, hood, 30)
    # mouth: sphere pocket + horizontal scoop to the front, lip edge kept sharp
    pocket = sphere(X, Y, Z, C, R + GAP)
    q = np.sqrt((Y - C[1])**2 + (Z - C[2])**2) - (R + GAP)       # cylinder along X: opens front AND sides
    cav = smin(pocket, smax(q, Y - C[1] - 6, 24), 10)
    d = smax(d, -cav, 2)
    # sculpted thinning of the hood lip toward the front
    d = smax(d, (Z - 160) * 0 + (-(Y + 120)), 4)
    body = finish(d, xs, 'D', Z)
    orbm = orb(C, R); orbm.export(OUT + 'D_orb.glb'); print('orb', C)
