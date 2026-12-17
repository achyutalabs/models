import numpy as np, trimesh, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
m = trimesh.load(sys.argv[1]); LH = 0.2
zs = np.arange(LH / 2, m.bounds[1, 2], LH)
secs = m.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=list(zs))
def poly(s):
    if s is None: return Polygon()
    return unary_union([p.buffer(0) for p in s.polygons_full])
P = [poly(s) for s in secs]
res = {a: [] for a in (45, 55, 65)}
for i in range(1, len(P)):
    for a in res:
        un = P[i].difference(P[i - 1].buffer(LH * np.tan(np.radians(a))))
        ar = un.area
        if ar > 1.0: res[a].append((zs[i], ar, un.bounds))
for a, L in res.items():
    tot = sum(x[1] for x in L)
    zr = (min(x[0] for x in L), max(x[0] for x in L)) if L else None
    print(f'overhang steeper than {a} deg from vertical: total unsupported area {tot/100:.1f} cm2 over {len(L)} layers, z range {zr}')
L = res[55]
# group into bands
bands = []; 
for z, ar, b in L:
    if bands and z - bands[-1][1] < 2: bands[-1][1] = z; bands[-1][2] += ar; bands[-1][3].append(b)
    else: bands.append([z, z, ar, [b]])
for z0, z1, ar, bs in bands:
    bb = np.array(bs); print(f'  band z {z0:.1f}-{z1:.1f}: {ar/100:.1f} cm2, x {bb[:,0].min():.0f}..{bb[:,2].max():.0f} y {bb[:,1].min():.0f}..{bb[:,3].max():.0f}')
