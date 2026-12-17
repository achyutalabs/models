# Build Achyuta Labs "Swoop" MacBook riser bodies (one per MacBook model) with manifold3d.
# Output STL in PRINT orientation: profile on the bed (XY), width along Z. No supports needed.
import sys, json, re, subprocess, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

UNIVERSAL_T = 16.8   # thickest current MacBook (Pro 16). One cradle fits every Air/Pro; thinner ones just have headroom.
MODELS = {  # Apple-published thickness (mm), width, depth, weight kg  (apple.com/macbook-air/compare)
  'air13': (11.3, 304.1, 215.0, 1.24), 'air15': (11.5, 340.4, 237.6, 1.51),
  'pro14': (15.5, 312.6, 221.2, 1.62), 'pro16': (16.8, 355.7, 248.1, 2.16)}
FRONT_LOGO_X, FRONT_LOGO_D, FOOT_T = 207.0, 0.8, 7.0
W, EDGE, LOGO_D, BUMP_D, BUMP_H = 150.0, 2.0, 0.6, 10.4, 1.5

def profile(model):
    out = f'swoop_profile_{model}.scad'
    subprocess.run(['python3', 'swoop_profile.py', f't={UNIVERSAL_T if model == "universal" else MODELS[model][0]}', f'out={out}'], check=True, capture_output=True)
    txt = open(out).read()
    pts = json.loads(re.search(r'swoop_pts = (.*);', txt).group(1))
    lap = json.loads(re.search(r'swoop_laptop = (.*);', txt).group(1))
    return Polygon(pts).simplify(0.02), lap

def xs(poly):
    poly = orient(poly, 1.0)
    return mf.CrossSection([np.array(poly.exterior.coords)[:-1].tolist()])

def body(model):
    poly, lap = profile(model)
    parts = [mf.Manifold.extrude(xs(poly), W - 2 * EDGE).translate([0, 0, EDGE])]
    steps = 5
    for i in range(steps):
        o = -EDGE * (1 - np.cos(np.pi / 2 * (i + 1) / steps))
        z = EDGE * (1 - np.sin(np.pi / 2 * (i + 1) / steps))
        zz = EDGE * (1 - np.sin(np.pi / 2 * i / steps))
        h = zz - z + 0.01
        p = poly.buffer(o, join_style=1)
        parts.append(mf.Manifold.extrude(xs(p), h).translate([0, 0, z]))
        parts.append(mf.Manifold.extrude(xs(p), h).translate([0, 0, W - z - h]))
    m = parts[0]
    for p in parts[1:]: m = m + p
    # Achyuta icon debossed into the top of the foot (y = 8), behind the neck
    lg = trimesh.load('logo28.stl')
    lm = mf.Manifold(mf.Mesh(vert_properties=np.array(lg.vertices, np.float32), tri_verts=np.array(lg.faces, np.uint32)))
    lm = lm.rotate([-90, 0, 0]).rotate([0, 90, 0])     # icon in XZ plane, extruded along +y
    b = lm.bounding_box(); lm = lm.translate([70 - (b[0] + b[3]) / 2, 7 - LOGO_D - b[1], W / 2 - (b[2] + b[5]) / 2])
    m = m - lm
    # FULL Achyuta Labs horizontal logo (120 x 25.4 mm) debossed into the top of the front foot,
    # reading from the user's seat. Free foot top there: x 168..250 (neck ends at 165).
    lh = trimesh.load('logoH.stl')
    R = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)      # logo x -> -z, logo y -> -x, extrude -> +y
    V = np.asarray(lh.vertices) @ R.T
    hm = mf.Manifold(mf.Mesh(vert_properties=V.astype(np.float32), tri_verts=np.array(lh.faces, np.uint32)))
    b = hm.bounding_box()
    hm = hm.translate([FRONT_LOGO_X - (b[0] + b[3]) / 2, FOOT_T - FRONT_LOGO_D - b[1], W / 2 - (b[2] + b[5]) / 2])
    m = m - hm
    # recesses for 4 self-adhesive 10 mm bumpers on the desk face (y = 0)
    for x in (14, 236):
        for z in (16, W - 16):
            m = m - mf.Manifold.cylinder(BUMP_H + 0.01, BUMP_D / 2, BUMP_D / 2, 64).rotate([-90, 0, 0]).translate([x, -0.01, z])
    mesh = m.to_mesh()
    t = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)
    return t, lap

if __name__ == '__main__':
    for model in (sys.argv[1:] or ['universal']):
        t, lap = body(model)
        t.export(f'swoop_{model}.stl')
        print(model, 'extents', t.extents.round(1), 'vol cm3', round(t.volume / 1000, 1), 'watertight', t.is_watertight)
