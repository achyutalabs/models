"""Leo's Bank v2 - 'how you use it' animation.
1-40 closed | 40-80 knob ON | 85-215 six coins drop in (body see-through) | 215-250 knob OFF
250-290 lift bank | 290-320 twist hatch open, it drops | 320-400 coins fall out | 400-450 hatch back + lock | 450-480 set down
"""
import sys, math, random, numpy as np, bpy
sys.path.insert(0, "/home/claude/piggy")
import pb, render as R, anim as A1
from manifold3d import Manifold

KX, KY = pb.KX, pb.KY
P0 = pb.crank_pin(pb.TH_OFF); S0 = (pb.SP_OFF, 0.0)
END = 480

def knob_u(f):
    if f < 40: return 0
    if f < 80: return (f - 40) / 40
    if f < 215: return 1
    if f < 250: return 1 - (f - 215) / 35
    return 0

def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

def lerp(a, b, u): return tuple(np.array(a) + (np.array(b) - np.array(a)) * u)

def build(outfile):
    R.scene_setup((1280, 720))
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, END; sc.render.fps = 30
    M = dict(cream=A1.mat("cream", (0.80, 0.72, 0.58), rough=0.6),
             ghost=A1.mat("body see-through", (0.80, 0.72, 0.58), rough=0.4, alpha=0.22),
             gold=A1.mat("gold", (0.78, 0.55, 0.22), metal=0.85, rough=0.32),
             black=A1.mat("black", (0.02, 0.02, 0.02), rough=0.6),
             weave=A1.mat("weave", (0.55, 0.52, 0.47), rough=0.8),
             grey=A1.mat("mechanism", (0.35, 0.37, 0.40), rough=0.5),
             coin=A1.mat("coin", (0.80, 0.78, 0.70), metal=1.0, rough=0.25),
             cap=A1.mat("caption", (0.05, 0.05, 0.05), rough=1.0))
    rig = bpy.data.objects.new("Bank (lift)", None); sc.collection.objects.link(rig)
    As = R.assembly(pb.TH_OFF)
    mod = pb.top_module(); cut = pb.box(-100, 100, -60, 60, pb.ZPLATE_BOT, 200)
    O = {}
    def add(key, name, man, mat, origin=(0, 0, 0)):
        ob = A1.add(name, man, M[mat], origin=origin); ob.parent = rig; ob.rotation_mode = "XYZ"; O[key] = ob; return ob
    add("body", "Body", As["body"][0], "cream"); add("body_g", "Body (see-through)", As["body"][0], "ghost")
    add("module", "Top module", mod - cut, "cream"); add("plate", "Top plate", mod ^ cut, "gold")
    add("plug", "Channel plug", pb.channel_plug(), "cream"); add("floor", "Mechanism floor", pb.module_floor(), "grey")
    add("knob", "Knob", pb.knob(), "gold", (KX, KY, 0)); add("cam", "Cam", pb.cam(), "grey", (KX, KY, 0))
    add("link", "Linkage", pb.linkage(pb.TH_OFF), "grey", (P0[0], P0[1], 0)); add("shutter", "Shutter", pb.shutter(pb.TH_OFF), "gold")
    for k, m in (("g_rim", "gold"), ("g_base", "black"), ("g_weave", "weave"), ("name", "gold")):
        add(k, k, As[k][0], m)
    add("base", "Base plate", As["base"][0], "cream")
    add("hatch", "Bottom hatch", pb.hatch(locked=False), "cream")
    for i in range(4): add(f"foot{i}", f"Foot {i+1}", As[f"foot{i}"][0], "black")
    # coins (Rs 20 / Rs 10 size: 27 x 2 mm)
    coin = Manifold.cylinder(2.0, 13.5, 13.5, 96).rotate((90, 0, 0)).translate((0, 1, 0))
    flat = Manifold.cylinder(2.0, 13.5, 13.5, 96)
    random.seed(4)
    slot_x = (pb.SLOT_X0 + pb.SLOT_X1) / 2
    rest = [(slot_x + dx, dy, 4.0) for dx, dy in ((-6, -8), (8, 10), (-14, 14), (14, -14), (0, 22), (-20, -20))]
    coins = []
    for i in range(6):
        cv = A1.add(f"Coin {i+1} (falling)", coin, M["coin"]); cv.parent = rig
        cf = A1.add(f"Coin {i+1} (resting)", flat, M["coin"]); cf.parent = rig
        coins.append((cv, cf))

    def vis(ob, f, show):
        ob.hide_render = not show; ob.hide_viewport = not show
        ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)

    for f in range(1, END + 1):
        u = knob_u(f); th = pb.TH_OFF + (pb.TH_ON - pb.TH_OFF) * ease(u)
        rz = th - pb.TH_OFF; P = pb.crank_pin(th); sx = pb.shutter_pin_x(th)
        phi = math.atan2(-P[1], sx - P[0]) - math.atan2(-P0[1], S0[0] - P0[0])
        for n in ("knob", "cam"):
            O[n].rotation_euler = (0, 0, rz); O[n].keyframe_insert("rotation_euler", frame=f)
        O["link"].location = (P[0], P[1], 0); O["link"].rotation_euler = (0, 0, phi)
        O["link"].keyframe_insert("location", frame=f); O["link"].keyframe_insert("rotation_euler", frame=f)
        O["shutter"].location = (sx - pb.SP_OFF, 0, 0); O["shutter"].keyframe_insert("location", frame=f)
        # lift the whole bank 250-290 and set it down 450-480
        lift = 70 * (ease((f - 250) / 40) if f < 450 else 1 - ease((f - 450) / 30))
        rig.location = (0, 0, lift); rig.keyframe_insert("location", frame=f)
        # hatch: twist 290-305 (45 -> 0 = unlocked), drop 305-320, back 400-425, twist lock 425-440
        if f < 290: hz, hr = 0, 45
        elif f < 305: hz, hr = 0, 45 * (1 - ease((f - 290) / 15))
        elif f < 320: hz, hr = -60 * ease((f - 305) / 15), 0
        elif f < 400: hz, hr = -60, 0
        elif f < 425: hz, hr = -60 * (1 - ease((f - 400) / 25)), 0
        elif f < 440: hz, hr = 0, 45 * ease((f - 425) / 15)
        else: hz, hr = 0, 45
        O["hatch"].location = (0, 0, hz); O["hatch"].rotation_euler = (0, 0, math.radians(hr))
        O["hatch"].keyframe_insert("location", frame=f); O["hatch"].keyframe_insert("rotation_euler", frame=f)
        # coins
        for i, (cv, cf) in enumerate(coins):
            t0 = 90 + i * 20                     # drop start
            if f < t0 or f >= 330 + i * 9 + 25:
                pass
            # falling edge-on through the slot
            if t0 <= f < t0 + 16:
                z = 175 - (175 - 8) * ((f - t0) / 16) ** 2
                cv.location = (slot_x, 0, z)
            cv.keyframe_insert("location", frame=f)
            # resting flat on the base plate, then sliding to the hatch and falling out
            rx, ry, rzz = rest[i]
            out0 = 325 + i * 9
            if f < out0: loc = (rx, ry, rzz + 0.5 * i)
            elif f < out0 + 10: loc = lerp((rx, ry, rzz), (0, 0, 2), ease((f - out0) / 10))
            else:
                t = (f - out0 - 10) / 30.0
                loc = (0 + 8 * (i - 2.5) * t, 4 * (i % 3 - 1) * t, 2 - 0.5 * 9810 * t * t * 0.02)
                loc = (loc[0], loc[1], max(loc[2], -lift - 8 + 1.0 + 2.0 * i * 0.0))
            cf.location = loc; cf.keyframe_insert("location", frame=f)
        if f in (1,) or f % 1 == 0:
            for i, (cv, cf) in enumerate(coins):
                t0 = 90 + i * 20
                falling = t0 <= f < t0 + 16
                vis(cv, f, falling); vis(cf, f, f >= t0 + 16 and f < 450)
            seethru = 85 <= f < 445
            vis(O["body"], f, not seethru); vis(O["body_g"], f, seethru)
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if not (ad and ad.action): continue
        act = ad.action; fcs = getattr(act, "fcurves", None)
        if fcs is None:
            try: fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
            except Exception: fcs = []
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if "hide" in fc.data_path else "LINEAR"

    # camera
    cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 50; cam_d.clip_end = 5000
    cam = bpy.data.objects.new("Camera", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new("CamTarget", None); sc.collection.objects.link(tgt)
    con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    shots = [(1, (260, -430, 260), (0, 0, 55)), (35, (260, -430, 260), (0, 0, 55)),
             (55, (60, -190, 300), (0, 0, 112)), (85, (60, -190, 300), (0, 0, 112)),
             (110, (380, -170, 170), (5, 0, 55)), (250, (380, -170, 170), (5, 0, 55)),
             (290, (300, -380, 60), (0, 0, 90)), (320, (260, -330, 0), (0, 0, 50)),
             (400, (260, -330, 0), (0, 0, 45)), (450, (300, -400, 120), (0, 0, 80)), (480, (260, -430, 260), (0, 0, 55))]
    for f, cl, tg in shots:
        cam.location = cl; cam.keyframe_insert("location", frame=f); tgt.location = tg; tgt.keyframe_insert("location", frame=f)
    caps = [(1, 39, "Knob at OFF: the slot is closed"),
            (40, 84, "Turn the knob to ON: the shutter slides away"),
            (85, 214, "Drop coins or folded notes into the slot: they fall into the vault"),
            (215, 249, "Turn back to OFF: the slot closes and the knob clicks"),
            (250, 319, "To empty: lift the bank, twist the bottom hatch 45 deg and it drops out"),
            (320, 399, "Your savings come out through the hatch"),
            (400, 480, "Push the hatch back in and twist to lock")]
    for i, (f0, f1, txt) in enumerate(caps):
        cu = bpy.data.curves.new(f"cap{i}", "FONT"); cu.body = txt; cu.size = 0.0078; cu.align_x = "CENTER"
        ob = bpy.data.objects.new(f"Caption {i+1}", cu); sc.collection.objects.link(ob)
        ob.data.materials.append(M["cap"]); ob.parent = cam; ob.location = (0, -0.088, -0.5)
        for fr, h in ((1, f0 != 1), (f0, False), (f1 + 1, True)):
            ob.hide_render = h; ob.hide_viewport = h
            ob.keyframe_insert("hide_render", frame=fr); ob.keyframe_insert("hide_viewport", frame=fr)
    sc.frame_set(1)
    sc.unit_settings.system = "METRIC"; sc.unit_settings.length_unit = "MILLIMETERS"
    bpy.ops.wm.save_as_mainfile(filepath=outfile, compress=True)

if __name__ == "__main__":
    build("/home/claude/piggy/out/LeosBank_v2_how_it_works.blend")
