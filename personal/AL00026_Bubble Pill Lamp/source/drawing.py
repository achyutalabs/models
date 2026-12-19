# Cut-through drawing sliced from the real STLs (assembled, locked), with bulb/holder overlay and key dims
import sys, os, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pill_shapes import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle
D, OUT = sys.argv[1], sys.argv[2]
Z0 = B_H + RING_H + GAP; ZR = B_H + 22
parts = [('base_body', 0, '#e79bb8'), ('base_ring_band', 0, '#444'), ('shade', Z0, '#f2f2f2'), ('bottom_plate', -3, '#e79bb8'), ('horn_assembled_shadeframe', Z0, '#dcdcdc')]
cup = trimesh.load(f'{D}/B22_cup.stl'); cup.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); cup.apply_translation([0, 0, ZR - cup.bounds[1, 2]])
fig, ax = plt.subplots(figsize=(8, 11), dpi=160); ax.set_aspect('equal'); ax.axis('off')
def draw(t, c):
    sec = t.section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0])
    if sec is None: return
    T = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)   # maps 3D (x,z) onto 2D (x,y)
    p2, _ = sec.to_2D(to_2D=T)
    for poly in p2.polygons_full:
        ax.add_patch(Polygon(np.asarray(poly.exterior.coords), fc=c, ec='k', lw=.4))
        for ring in poly.interiors: ax.add_patch(Polygon(np.asarray(ring.coords), fc='white', ec='k', lw=.4))
for n, dz, c in parts:
    t = trimesh.load(f'{D}/{n}.stl'); t.apply_translation([0, 0, dz])
    if n == 'shade': t.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-25), [0, 0, 1]))
    draw(t, c)
draw(cup, '#e79bb8')
# holder + bulb overlay (Goldmedal B22: ring flush with collar top, body 23 below, sleeve 27 above; bulb Ø59, top 119 above ring)
ax.add_patch(Rectangle((-16, ZR - 24.5), 32, 23, fc='none', ec='#c00', lw=.8, ls='--')); ax.add_patch(Rectangle((-17.75, ZR - 1.5), 35.5, 1.5, fc='#d33', ec='#c00', lw=.6))
ax.add_patch(Rectangle((-16, ZR), 32, 27, fc='none', ec='#c00', lw=.8, ls='--'))
zt = ZR + 119; ax.add_patch(Circle((0, zt - 29.5), 29.5, fc='#fff6cf', ec='#b80', lw=.8, alpha=.8))
ax.add_patch(Rectangle((-15, ZR + 27), 30, zt - 29.5 - ZR - 27, fc='#fff6cf', ec='#b80', lw=.8, alpha=.8))
ax.plot([0, 0], [ZR - 24.5, 10], 'k', lw=1.2); ax.plot([0, 0, 0], [10, 6, 6], 'k'); ax.plot([0, 0], [10, 3], 'k', lw=1.2)
def dim(x0, y0, x1, y1, t, rot=0):
    ax.annotate('', (x0, y0), (x1, y1), arrowprops=dict(arrowstyle='<->', lw=.7))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, t, fontsize=7, ha='center', va='center', rotation=rot, bbox=dict(fc='w', ec='none', pad=.6))
H = Z0 + 214.56
dim(-100, -3, -100, H, f'{H+3:.1f} overall (with plate)', 90)
dim(-SH_R, H + 10, SH_R, H + 10, 'shade Ø140'); dim(-54.3, H + 3, 54.3, H + 3, 'horn mouth Ø108.6 (same part as the Bubble Tripod)')
dim(-71.5, -12, 71.5, -12, 'base Ø143'); dim(-B_FOOT, -21, B_FOOT, -21, 'foot Ø110 / plate Ø107')
dim(90, 0, 90, B_H, 'base 80', 90); dim(90, B_H, 90, B_H + RING_H, ''); ax.text(96, B_H + 6, 'ring 12 (2nd colour)', fontsize=7, va='center')
dim(90, Z0, 90, Z0 + 212.46, 'shade 212.5', 90); dim(-31, ZR + 12, 31, ZR + 12, 'Ø62')
ax.text(-150, ZR + 10, 'collar Ø70 (bore Ø58) + twist-lock\nshade skirt Ø70.4 + 3 pins, turn 25°\n= proven AL00017 parts', fontsize=6.5)
ax.text(36, zt + 6, f'bulb top 49 mm below the horn tube,\nØ60 open throat + 36 slits (~4,700 mm² air)', fontsize=6.5)
ax.text(36, ZR - 20, 'Goldmedal B22 holder\nin the B22 cup (final)', fontsize=6.5, color='#a00')
ax.text(-150, 18, 'twist-lock bottom plate with a\nstand under the holder tip (0.2 gap):\nthe bulb push goes into the plate', fontsize=6.5)
ax.plot([-90, 90], [-3, -3], 'k', lw=.8)
ax.set_xlim(-155, 160); ax.set_ylim(-30, H + 20)
ax.set_title('AL00026 Bubble Pill Lamp: cut-through sliced from the print files (mm)', fontsize=9)
plt.savefig(OUT, bbox_inches='tight', facecolor='w'); print(OUT)
