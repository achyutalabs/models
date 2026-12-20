import math, numpy as np, pb
from manifold3d import Manifold
static = {"module": pb.top_module(), "floor": pb.module_floor(), "plug": pb.channel_plug(), "body": pb.body()}
def moving(th):
    return {"knob": pb.knob_at(th), "cam": pb.cam_at(th), "link": pb.linkage(th), "shutter": pb.shutter(th)}
worst = {}
for a in np.linspace(315, 225, 31):
    th = math.radians(a); mv = moving(th)
    names = list(mv) + list(static); allp = {**mv, **static}
    for i, n1 in enumerate(mv):
        for n2 in names:
            if n2 == n1 or (n2 in mv and names.index(n2) <= i): continue
            v = (allp[n1] ^ allp[n2]).volume()
            g = allp[n1].min_gap(allp[n2], 3.0)
            k = (n1, n2)
            if k not in worst or g < worst[k][1] or v > worst[k][2]:
                worst[k] = (a, min(g, worst.get(k, (0, 9, 0))[1]), max(v, worst.get(k, (0, 0, 0))[2]))
for k, (a, g, v) in sorted(worst.items()):
    flag = "COLLIDE" if v > 1e-3 else ("tight" if g < 0.3 else "")
    print(f"{k[0]:8s} vs {k[1]:8s}  min gap {g:5.2f} mm  overlap {v:8.3f} mm3  {flag}")
# kinematics
print("\nangle  crankpin        shutterpin  transmission  shutter covers slot?")
for a in np.linspace(315, 225, 7):
    th = math.radians(a); px, py = pb.crank_pin(th); sx = pb.shutter_pin_x(th)
    link = np.array([sx - px, -py]); link /= np.linalg.norm(link)
    tang = np.array([math.sin(th), -math.cos(th)])  # clockwise tangent
    trans = math.degrees(math.acos(abs(np.dot(link, tang))))
    # angle between linkage and slide axis (x)
    slide = math.degrees(math.atan2(abs(link[1]), abs(link[0])))
    sh_l = pb.SHUT_L0 + (sx - pb.SP_OFF); sh_r = sh_l + pb.SHUT_LEN
    open_w = max(0, min(pb.SLOT_X1, sh_l) - pb.SLOT_X0) if sh_r > pb.SLOT_X0 else pb.P['slot_w']
    open_w = pb.SLOT_X1 - max(pb.SLOT_X0, min(pb.SLOT_X1, sh_r)) if sh_l < pb.SLOT_X0 else 0
    print(f"{a:5.0f}  ({px:6.1f},{py:6.1f})  {sx:7.2f}   link-vs-crank-tangent {trans:4.1f}deg  link-vs-slide {slide:4.1f}deg  slot open {open_w:4.1f} mm")
