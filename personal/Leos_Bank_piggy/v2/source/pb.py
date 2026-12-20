"""Marshall-style kids piggy bank (Leo's Bank) - parametric geometry (manifold3d).
Axes: X = width (180), Y = depth (front face at -Y), Z = up. Body bottom at z=0, feet below.
"""
import math, numpy as np, trimesh
import manifold3d as m3
from manifold3d import Manifold, CrossSection, JoinType
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

FONT_SCRIPT = "/home/claude/fonts/Yellowtail-Regular.ttf"
FONT_LABEL = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

P = dict(
    W=180.0, H=115.0, D=100.0, wall=4.0, front_inner=-43.6,  # front bezel wall 6.4 (3.4 behind grille)
    R_y=10.0, R_rim=5.0,
    well_w=120.0, well_d=36.0, well_depth=4.0,
    plate_w=118.8, plate_d=34.8, plate_t=3.0,
    grille_w=162.0, grille_h=95.0, grille_rec=3.0, grille_t=2.5,
    knob_x_from_plate_left=20.0, knob_d=22.0, knob_h=14.0, shaft_d=8.0, shaft_hole=8.6,
    crank_r=28.0, link_L=42.0, slot_w=34.0, slot_d=6.0, shutter_overlap=3.0,
    shutter_d=18.2, shutter_t=2.8, channel_w=19.0, pin_d=5.0, pin_hole=5.6, spin_d=6.0, spin_hole=6.6,
    slide_clr=0.4, press_clr=0.1,
    hatch_d=48.0, feet_top=16.0, feet_bot=12.0, feet_h=8.0, feet_inset=15.0,
)

# ---------------------------------------------------------------- helpers
def tm2m(t):
    return Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                            tri_verts=np.asarray(t.faces, np.uint32)))

def m2tm(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)

def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))

def cyl(r, z0, z1, x=0, y=0, seg=96, r2=None):
    return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, seg).translate((x, y, z0))

def rrect(w, d, r):
    r = min(r, w / 2 - 1e-3, d / 2 - 1e-3)
    return CrossSection.square((w - 2 * r, d - 2 * r), center=True).offset(r, JoinType.Round, 2.0, 64)

def stadium(w, d):
    r = d / 2
    return CrossSection.batch_hull([CrossSection.circle(r, 96).translate((-(w / 2 - r), 0)),
                                    CrossSection.circle(r, 96).translate(((w / 2 - r), 0))])

def ext(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))

def rot_xz(m):
    """map an object built in XY (y = height) to XZ: rotate +90 about X (y->z)."""
    return m.rotate((90, 0, 0))

def torus_y(R, r, c):
    t = trimesh.creation.torus(major_radius=R, minor_radius=r, major_sections=48, minor_sections=24)
    t.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
    t.apply_translation(c)
    return tm2m(t)

def text_cs(s, font, height=None, width=None):
    fp = FontProperties(fname=font)
    tp = TextPath((0, 0), s, size=100, prop=fp)
    polys = [p for p in tp.to_polygons(closed_only=True) if len(p) > 2]
    cs = CrossSection.even_odd([np.asarray(p, np.float64) for p in polys])
    (x0, y0), (x1, y1) = cs.bounds()[:2], cs.bounds()[2:]
    sc = (height / (y1 - y0)) if height else (width / (x1 - x0))
    cs = cs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2)).scale((sc, sc))
    return cs

# ---------------------------------------------------------------- derived layout
ZTOP = P["H"]                      # 115
ZPLATE_BOT = ZTOP - P["well_depth"]  # 111 : plate 111-114, 1 mm below body top
ZPLATE_TOP = ZPLATE_BOT + P["plate_t"]
FLANGE = (109.0, 111.0)
FLOOR = (96.0, 98.0)
CH_Z = (107.4, 111.0)              # shutter channel (plate underside down to lip tops)
LIP_Z = (106.4, 107.4)
SHUT_Z = (107.8, 107.8 + P["shutter_t"])
LINK_Z = (98.3, 101.6)
CAM_Z = (102.6, 106.0)             # arm (top flush with hub top -> cam prints hub-top-down, pin up)
HUB_Z = (102.0, 106.0)
SLEEVE_Z = (106.4, 109.0)
DET_Z = (102.4, 105.6)              # detent blade contact band on cam hub

KX = -P["plate_w"] / 2 + P["knob_x_from_plate_left"]   # -39.7
KY = 0.0
r = P["crank_r"]; L = P["link_L"]
TH_OFF, TH_ON = math.radians(315), math.radians(225)     # crank pin angle (from +X, CCW seen from top). OFF->ON = 90 deg clockwise
def crank_pin(th):
    return (KX + r * math.cos(th), KY + r * math.sin(th))
def shutter_pin_x(th):
    px, py = crank_pin(th)
    return px + math.sqrt(L * L - py * py)          # shutter pin on y = 0
SP_OFF, SP_ON = shutter_pin_x(TH_OFF), shutter_pin_x(TH_ON)
STROKE = SP_OFF - SP_ON
SLOT_X0 = SP_OFF + 5.0 - P["shutter_overlap"] + P["shutter_overlap"]  # pin is 5 mm from shutter left edge
SHUT_L0 = SP_OFF - 5.0                                    # shutter left edge at OFF
SLOT_X0 = SHUT_L0 + P["shutter_overlap"]
SLOT_X1 = SLOT_X0 + P["slot_w"]
SHUT_R0 = SLOT_X1 + P["shutter_overlap"]
SHUT_LEN = SHUT_R0 - SHUT_L0
CH_X0 = SHUT_L0 - STROKE - 0.6
CH_X1 = 79.0                                              # channel runs out through housing end (shutter is inserted from here, then plugged)
HOUS = (-68.0, 58.0, -37.0, 16.0)                         # housing outer x0,x1,y0,y1
HW = 2.0
FL_X = 78.0; FL_Y0 = P["front_inner"] + 0.4; FL_Y1 = P["D"] / 2 - P["wall"] - 0.4  # flange extents

def report():
    print(f"knob x {KX:.2f}  crank r {r}  link {L}")
    print(f"shutter pin OFF {SP_OFF:.2f}  ON {SP_ON:.2f}  stroke {STROKE:.2f}")
    print(f"slot x {SLOT_X0:.2f}..{SLOT_X1:.2f}  shutter OFF {SHUT_L0:.2f}..{SHUT_R0:.2f} (len {SHUT_LEN:.2f})")
    print(f"shutter ON right edge {SHUT_R0-STROKE:.2f} -> clears slot by {SLOT_X0-(SHUT_R0-STROKE):.2f}")
    xs = [shutter_pin_x(math.radians(a)) for a in np.linspace(315, 225, 91)]
    print("monotonic:", all(np.diff(xs) < 0))

# ---------------------------------------------------------------- BODY
def body():
    W, H, D = P["W"], P["H"], P["D"]
    cx, czb, czt = W / 2 - P["R_y"], P["R_y"], H - P["R_y"]       # 80, 10, 105
    ro = P["R_y"] - P["R_rim"]                                     # 5
    outer = Manifold.batch_hull([torus_y(ro, P["R_rim"], (sx * cx, sy * (D / 2 - P["R_rim"]), z))
                                 for sx in (-1, 1) for sy in (-1, 1) for z in (czb, czt)])
    yf, yb = P["front_inner"], D / 2 - P["wall"]
    ri = 1.0
    inner = Manifold.batch_hull([torus_y(P["R_y"] - P["wall"] - ri, ri, (sx * cx, y, z))
                                 for sx in (-1, 1) for y in (yf + ri, yb - ri) for z in (czb, czt)])
    b = outer - inner
    # control well (through the 4 mm top wall: plate drops in from inside)
    b -= ext(stadium(P["well_w"], P["well_d"]), ZTOP - 6, ZTOP + 1)
    # front grille recess
    rec = rot_xz(ext(rrect(P["grille_w"], P["grille_h"], 4.0), 0, 10)).translate((0, -D / 2 + P["grille_rec"], H / 2))
    b -= rec
    # grille locating pins (4x d3.0 x 1.9) standing out of the recess floor
    for gx in (-70, 70):
        for gz in (-38, 38):
            b += rot_xz(cyl(1.5, 0, 1.9)).translate((gx, -D / 2 + P["grille_rec"], H / 2 + gz))
    # open bottom (base plate fills it)
    b -= ext(rrect(160.0, yb - yf, 1.0).translate((0, (yb + yf) / 2)), -1, 5.5)
    # snap pockets: module arms (front/back, z 93-95.8) and base-plate arms (z 16.7-19.9)
    for xs, (z0, z1) in (((-45.0, 45.0), (92.8, 95.8)), ((-55.0, 0.0, 55.0), (16.7, 19.9))):
        for x in xs:
            b -= box(x - 8, x + 8, yf - 1.8, yf + 0.5, z0, z1)
            b -= box(x - 8, x + 8, yb - 0.5, yb + 1.8, z0, z1)
    return b

# ---------------------------------------------------------------- TOP MODULE (plate + flange + housing + rails)
def top_module():
    m = ext(stadium(P["plate_w"], P["plate_d"]), ZPLATE_BOT, ZPLATE_TOP)
    m += ext(rrect(2 * FL_X, FL_Y1 - FL_Y0, 3.0).translate((0, (FL_Y0 + FL_Y1) / 2)), FLANGE[0], FLANGE[1] - 1.2)
    m += ext(rrect(2 * FL_X - 2.4, FL_Y1 - FL_Y0 - 2.4, 2.0).translate((0, (FL_Y0 + FL_Y1) / 2)), FLANGE[1] - 1.21, FLANGE[1])
    x0, x1, y0, y1 = HOUS
    hz = (FLOOR[1], FLANGE[0] + 0.01)
    m += ext(rrect(x1 - x0, y1 - y0, 3).translate(((x0 + x1) / 2, (y0 + y1) / 2)), *hz) - \
         ext(rrect(x1 - x0 - 2 * HW, y1 - y0 - 2 * HW, 1).translate(((x0 + x1) / 2, (y0 + y1) / 2)), hz[0] - 1, hz[1] + 0.5)
    # rails: walls |y| 9.5..11.1, lips |y| 7..9.5
    cw = P["channel_w"] / 2
    m += box(CH_X0, SHUT_R0 + 2.4, -cw - 1.6, cw + 1.6, LIP_Z[0], FLANGE[0] + 0.01)
    # sleeve boss around shaft
    m += cyl(7.0, SLEEVE_Z[0], FLANGE[0] + 0.01, KX, KY)
    # ---- cuts
    m -= box(CH_X0, CH_X1 + 1, -cw, cw, CH_Z[0], CH_Z[1])           # shutter channel (open at right end)
    m -= box(CH_X0 - 0.01, CH_X1 + 1, -7.0, 7.0, LIP_Z[0] - 1, CH_Z[0] + 0.01)  # gap between lips for the shutter pin
    m -= ext(stadium(P["slot_w"], P["slot_d"]).translate(((SLOT_X0 + SLOT_X1) / 2, 0)), LIP_Z[0] - 2, ZPLATE_TOP + 1)
    m -= cyl(P["shaft_hole"] / 2, SLEEVE_Z[0] - 1, ZPLATE_TOP + 1, KX, KY)
    # pin pass-through in the housing end wall (shutter is slid in from the right), filled by the plug keel
    m -= box(HOUS[1] - HW - 0.5, HOUS[1] + 0.5, -4.9, 4.9, FLOOR[1] - 0.5, CH_Z[0] + 0.1)
    # knob stop groove (90 deg + tab) on plate top, hidden under the knob: radius 7..10, 1.6 deep
    ann = CrossSection.circle(10.7, 96) - CrossSection.circle(6.3, 96)
    # tab sits under knob pointer+180 = crank direction? -> tab placed at knob angle (pointer) ; pointer OFF 135deg, ON 45deg
    tw = 2 * (math.degrees(math.asin(1.75 / 8.5)))  # tab angular width + 1.5deg each side; stop = groove end
    sector = CrossSection([np.array([[0, 0]] + [[14 * math.cos(math.radians(a)), 14 * math.sin(math.radians(a))]
                                                  for a in np.linspace(45 - tw / 2, 135 + tw / 2, 40)])])
    m -= ext((ann ^ sector).translate((KX, KY)), ZPLATE_TOP - 1.6, ZPLATE_TOP + 1)
    # OFF / ON labels + ticks (0.6 deep)
    for txt, ang in (("OFF", 135), ("ON", 45)):
        a = math.radians(ang)
        cs = text_cs(txt, FONT_LABEL, height=3.2).translate((KX + 16.5 * math.cos(a), KY + 15.0 * math.sin(a) - 1.0))
        m -= ext(cs, ZPLATE_TOP - 0.6, ZPLATE_TOP + 1)
    for ang in np.linspace(135, 45, 7):
        a = math.radians(ang)
        tick = CrossSection.square((2.2, 0.7), center=True).rotate(ang).translate((KX + 12.6 * math.cos(a), KY + 12.6 * math.sin(a)))
        m -= ext(tick, ZPLATE_TOP - 0.6, ZPLATE_TOP + 1)
    # floor-clip bumps on housing outer front/back walls (flat top at z 104.5, ramp below)
    for x in (-50.0, 30.0):
        for (y, s) in ((y0, -1), (y1, 1)):
            bump = Manifold.hull(box(x - 5, x + 5, y - 0.01 * s, y, 102.5, 104.5) +
                                 box(x - 5, x + 5, min(y, y + 0.9 * s), max(y, y + 0.9 * s), 104.0, 104.5))
            m += bump
    # snap arms to body (hang from flange front/back edge, hook at tip)
    for x in (-45.0, 45.0):
        for (y, s) in ((FL_Y0, -1), (FL_Y1, 1)):
            yi = y - 2.0 * s
            arm = box(x - 7, x + 7, min(y, yi), max(y, yi), 93.0, FLANGE[0] + 0.01)
            hook = Manifold.hull(box(x - 7, x + 7, min(y, y + 1.4 * s), max(y, y + 1.4 * s), 94.4, 95.5) +
                                 box(x - 7, x + 7, min(yi, y), max(yi, y), 93.0, 95.5))
            m += arm + hook
            m -= box(x - 7.5, x + 7.5, -60, 60, 0, 0) if False else Manifold()
    return m

def channel_plug():
    """press-fit bar that fills the shutter insertion channel from the rail end-stop out to the flange edge"""
    cw = P["channel_w"] / 2
    bar = box(SHUT_R0 + 2.4 + 0.1, FL_X + 0.05, -cw + 0.05, cw - 0.05, CH_Z[0] + 0.05, CH_Z[1] - 0.05)
    end = box(FL_X + 0.05, FL_X + 1.65, -cw - 2.5, cw + 2.5, CH_Z[0] - 0.4, CH_Z[1] - 0.05)
    lips = Manifold()
    for s_ in (-1, 1):   # U-clip lips that slide under the flange beside the notch
        lips += box(FL_X - 8.0, FL_X + 1.65, s_ * (cw + 0.05), s_ * (cw + 2.5), CH_Z[0] - 0.4, FLANGE[0] - 0.05)
    keel = box(HOUS[1] - HW + 0.05, HOUS[1] - 0.05, -4.85, 4.85, FLOOR[1], CH_Z[0] + 0.1)
    return bar + end + lips + keel

def module_floor():
    x0, x1, y0, y1 = HOUS
    f = ext(rrect(x1 - x0, y1 - y0, 3).translate(((x0 + x1) / 2, (y0 + y1) / 2)), *FLOOR)
    ox0, ox1, oy = SLOT_X0 - 1.0, SLOT_X1 + 1.0, P["slot_d"] / 2 + 1.0
    f -= ext(rrect(ox1 - ox0, 2 * oy, 1).translate(((ox0 + ox1) / 2, 0)), FLOOR[0] - 11, FLOOR[1] + 1)
    # detent leaf: vertical blade standing in a slot through the floor, anchored at its left end
    bx0, bx1, by0, by1 = KX - 22.0, KX + 2.5, KY + 8.4, KY + 10.0
    f -= box(bx0 + 2.0, bx1 + 0.6, by0 - 0.6, by1 + 0.6, FLOOR[0] - 1, FLOOR[1] + 1)   # free the blade from the floor
    f += box(bx0, bx0 + 3.0, by0 - 0.6, by1 + 2.0, FLOOR[0], DET_Z[1])               # root post
    f += box(bx0, bx1, by0, by1, FLOOR[0], DET_Z[1])                                  # blade 1.6 thick
    f += Manifold.hull(box(KX - 1.6, KX + 1.6, by0 - 0.01, by0, DET_Z[0], DET_Z[1]) +
                       box(KX - 0.3, KX + 0.3, KY + 7.6, by0, DET_Z[0], DET_Z[1]))       # bump, 0.4 preload on hub
    # clip arms rising outside housing walls, windows engage bumps
    for x in (-50.0, 30.0):
        for (y, s) in ((y0, -1), (y1, 1)):
            ya, yb_ = y + 0.2 * s, y + 1.8 * s
            arm = box(x - 6, x + 6, min(ya, yb_), max(ya, yb_), FLOOR[0], 108.8)
            arm += box(x - 6, x + 6, y - 0.5 * s, yb_, FLOOR[0], FLOOR[1])          # tab joining the arm to the floor
            arm -= box(x - 5.3, x + 5.3, -60, 60, 102.3, 104.7)
            f += arm
    return f

def knob():
    n, R, d = 40, P["knob_d"] / 2, 1.0
    pts = [((R - d / 2 + d / 2 * math.cos(n * t)) * math.cos(t), (R - d / 2 + d / 2 * math.cos(n * t)) * math.sin(t))
           for t in np.linspace(0, 2 * math.pi, 400, endpoint=False)]
    k = ext(CrossSection([np.array(pts)]), ZPLATE_TOP + 0.3, ZPLATE_TOP + P["knob_h"] - 1.0)
    k += cyl(R - 1.0, ZPLATE_TOP + P["knob_h"] - 1.0, ZPLATE_TOP + P["knob_h"], r2=R - 1.8)  # top chamfer cap
    k = k.translate((KX, KY, 0))
    # pointer groove on top (points to OFF=135deg at assembly)
    pt = CrossSection.square((7.5, 1.4), center=True).translate((5.0, 0)).rotate(135).translate((KX, KY))
    k -= ext(pt, ZPLATE_TOP + P["knob_h"] - 0.8, ZPLATE_TOP + P["knob_h"] + 1)
    # stop tab under knob (rides in plate groove) at pointer angle
    a = math.radians(135)
    k += cyl(1.75, ZPLATE_TOP - 1.3, ZPLATE_TOP + 0.31, KX + 8.5 * math.cos(a), KY + 8.5 * math.sin(a))
    # shaft
    k += cyl(P["shaft_d"] / 2, HUB_Z[0], ZPLATE_TOP + 0.31, KX, KY)
    # D-flat on the hub section (flat faces the crank direction +180 -> keep simple: flat on -X side rotated)
    flat = box(-10, -10 + 0.0, -10, 10, 0, 0)
    dcut = box(P["shaft_d"] / 2 - 1.5 - 0.0, 10, -10, 10, HUB_Z[0] - 1, HUB_Z[1] + 0.2).rotate((0, 0, 0))
    dcut = dcut.translate((0, 0, 0)).rotate((0, 0, math.degrees(TH_OFF)))
    k -= dcut.translate((KX, KY, 0)) if True else flat
    # cross hole for 1.75 mm filament retaining pin
    k -= rot_xz(cyl(1.0, -12, 12)).rotate((0, 0, 45)).translate((KX, KY, (HUB_Z[0] + HUB_Z[1]) / 2 - 0.6))
    return k

def cam():
    px, py = crank_pin(TH_OFF)
    hub = cyl(8.0, *HUB_Z, KX, KY)
    arm = Manifold.hull(cyl(6.0, *CAM_Z, KX, KY) + cyl(4.5, *CAM_Z, px, py))
    pin = cyl(P["pin_d"] / 2, LINK_Z[0] + 0.4, CAM_Z[0] + 0.01, px, py)
    c = hub + arm + pin
    hole = cyl(P["shaft_d"] / 2 + 0.2, HUB_Z[0] - 1, HUB_Z[1] + 1, KX, KY)
    dfill = box(P["shaft_d"] / 2 - 1.5 + 0.2, 10, -10, 10, HUB_Z[0] - 1, HUB_Z[1] + 1).rotate((0, 0, math.degrees(TH_OFF))).translate((KX, KY, 0))
    c -= (hole - dfill)
    for ang in (90, 180):
        a = math.radians(ang)
        notch = CrossSection([np.array([[0, 0], [1.6, -1.3], [1.6, 1.3]])]).translate((-1.0 + 8.0, 0)).rotate(0)
        notch = CrossSection([np.array([[8.0 - 1.0, 0], [8.6, -1.4], [8.6, 1.4]])]).rotate(ang).translate((KX, KY))
        c -= ext(notch, DET_Z[0] - 0.3, HUB_Z[1] + 0.1)
    c -= rot_xz(cyl(0.95, -12, 12)).rotate((0, 0, 45)).translate((KX, KY, (HUB_Z[0] + HUB_Z[1]) / 2 - 0.6))
    return c

def linkage(th=TH_OFF):
    px, py = crank_pin(th); sx = shutter_pin_x(th)
    l = Manifold.hull(cyl(5.0, *LINK_Z, px, py) + cyl(5.0, *LINK_Z, sx, 0)) - \
        (Manifold.hull(cyl(3.5, *LINK_Z, px, py) + cyl(3.5, *LINK_Z, sx, 0)) -
         cyl(5.0, *LINK_Z, px, py) - cyl(5.0, *LINK_Z, sx, 0)).translate((0, 0, 0)) * 0 if False else \
        Manifold.hull(cyl(5.0, *LINK_Z, px, py) + cyl(5.0, *LINK_Z, sx, 0))
    # slim the middle to 7 mm wide
    ang = math.atan2(0 - py, sx - px); Lc = math.hypot(sx - px, py)
    bar = box(0, Lc, -3.5, 3.5, *LINK_Z).rotate((0, 0, math.degrees(ang))).translate((px, py, 0))
    l = bar + cyl(5.0, *LINK_Z, px, py) + cyl(5.0, *LINK_Z, sx, 0)
    l -= cyl(P["pin_hole"] / 2, LINK_Z[0] - 1, LINK_Z[1] + 1, px, py)
    l -= cyl(P["spin_hole"] / 2, LINK_Z[0] - 1, LINK_Z[1] + 1, sx, 0)
    return l

def shutter(th=TH_OFF):
    dx = shutter_pin_x(th) - SP_OFF
    s = box(SHUT_L0, SHUT_R0, -P["shutter_d"] / 2, P["shutter_d"] / 2, *SHUT_Z)
    # grip ridges on top (visible through the slot when closed)
    for i in range(int(P["slot_w"] // 3)):
        x = SLOT_X0 + 2.5 + i * 3.0
        s += box(x - 0.5, x + 0.5, -5, 5, SHUT_Z[1], SHUT_Z[1] + 0.0) if False else Manifold()
    s += cyl(P["spin_d"] / 2, LINK_Z[0] + 0.4, SHUT_Z[0] + 0.01, SP_OFF, 0)
    s += Manifold.cylinder(1.6, P["spin_d"] / 2, P["spin_d"] / 2 + 1.6, 64).translate((SP_OFF, 0, SHUT_Z[0] - 1.6))
    return s.translate((dx, 0, 0))

def cam_at(th):
    return cam().translate((-KX, -KY, 0)).rotate((0, 0, math.degrees(th - TH_OFF))).translate((KX, KY, 0))

def knob_at(th):
    return knob().translate((-KX, -KY, 0)).rotate((0, 0, math.degrees(th - TH_OFF))).translate((KX, KY, 0))

# ---------------------------------------------------------------- GRILLE, NAMEPLATE
def grille_parts():
    gw, gh, t = P["grille_w"] - 1.0, P["grille_h"] - 1.0, P["grille_t"]
    rim_w = 2.5
    outline = rrect(gw, gh, 3.8)
    inner = rrect(gw - 2 * rim_w, gh - 2 * rim_w, 1.5)
    rim = ext(outline - inner, 0, t)
    base = ext(inner, 0, t - 0.4)
    # woven lattice: two diagonal ridge sets, pitch 1.6, ridge 0.8, height 0.4
    pitch, rw = 1.6, 0.8
    ridges = []
    span = int((gw + gh) / pitch) + 4
    for i in range(-span // 2, span // 2):
        ridges.append(CrossSection.square((rw, 300), center=True).rotate(45).translate((i * pitch * math.sqrt(2), 0)))
    rs = CrossSection.batch_boolean(ridges, m3.OpType.Add) if hasattr(CrossSection, "batch_boolean") else ridges[0]
    weave2d = (rs + rs.mirror((1, 0))) ^ inner
    weave = ext(weave2d, t - 0.4, t)
    holes = Manifold()
    for gx in (-70, 70):
        for gz in (-38, 38):
            holes += cyl(1.55, -1, 2.0, gx, gz)          # blind holes from the back for the body's d3.0 pins
    letters = ext(text_cs(NAME, FONT_SCRIPT, width=NAME_W).offset(0.35, JoinType.Round), t - 0.4, t + 2.0)
    return dict(rim=rim - holes, base=base - holes - letters, weave=weave - letters, letters=letters)

NAME = "Leo's Bank"
NAME_W = 112.0
NAME_PINS = [(-30.0, 2.0), (2.0, -1.0), (34.0, 2.0)]   # grille-local xy (x across, y up) - updated by nameplate()
def nameplate():
    cs = text_cs(NAME, FONT_SCRIPT, width=95.0)
    # bridge any islands with a hidden backing bar (1 mm, behind letters, not visible from front)
    n = ext(cs, 0, 3.5)
    return n, cs

# ---------------------------------------------------------------- BASE, HATCH, FEET
def base_plate():
    yf, yb = P["front_inner"], P["D"] / 2 - P["wall"]
    b = ext(rrect(159.4, yb - yf - 0.8, 1.0).translate((0, (yb + yf) / 2)), 0, 4)
    # snap arms (rise along inner front/back walls, hook at tip into wall pockets)
    for x in (-55.0, 0.0, 55.0):
        for (y, s) in ((yf + 0.4, -1), (yb - 0.4, 1)):
            yi = y - 1.8 * s
            b += box(x - 7, x + 7, min(y, yi), max(y, yi), 4, 20.2)
            b += Manifold.hull(box(x - 7, x + 7, min(y, y + 1.4 * s), max(y, y + 1.4 * s), 17.0, 18.0) +
                               box(x - 7, x + 7, min(y, yi), max(y, yi), 17.0, 19.6))
    # bayonet hatch opening: d48.4 + 3 notches
    hole = CrossSection.circle(24.4, 128)
    for a in (90, 210, 330):
        hole += CrossSection.square((4.0, 7.0), center=True).translate((24.4 + 1.6, 0)).rotate(a)
    b -= ext(hole, -1, 5)
    # detent bumps on top of plate ring (hatch lugs click past them)
    for a in (90, 210, 330):
        aa = math.radians(a + 25)
        b += cyl(0.8, 4.0, 4.4, 25.6 * math.cos(aa), 25.6 * math.sin(aa), seg=24)
    # feet sockets
    for fx in (-1, 1):
        for fy in (-1, 1):
            b -= cyl(3.1, -1, 2.6, fx * (P["W"] / 2 - P["feet_inset"]), fy * (P["D"] / 2 - P["feet_inset"]))
    return b

def hatch(locked=True):
    h = cyl(24.0, 0.0, 4.0)
    for a in (90, 210, 330):
        aa = a + (45 if locked else 0)
        h += box(20.5, 27.0, -3.0, 3.0, 4.1, 5.6).rotate((0, 0, aa))
    h += cyl(22.0, 3.99, 5.6) - cyl(19.0, 3.9, 6)          # stiff rim carrying the lugs
    # coin / finger slot underneath
    h -= box(-14, 14, -1.6, 1.6, -1, 2.2)
    return h

def foot():
    f = cyl(P["feet_top"] / 2, -P["feet_h"], 0, r2=None)
    f = Manifold.cylinder(P["feet_h"], P["feet_bot"] / 2, P["feet_top"] / 2, 64).translate((0, 0, -P["feet_h"]))
    f += cyl(3.0, -0.01, 2.5)
    return f

if __name__ == "__main__":
    report()
