"""Leo's Bank: animated Blender file.
Part A (1-200): how the knob mechanism works (body + housing ghosted).
Part B (201-560): how every part goes together, then a final knob turn.
"""
import sys, math, numpy as np, bpy, mathutils
sys.path.insert(0, "/home/claude/piggy")
import pb, render as R
from manifold3d import Manifold

KX, KY = pb.KX, pb.KY
P0 = pb.crank_pin(pb.TH_OFF); S0 = (pb.SP_OFF, 0.0)
FPS = 30

def th_of(u):           # u 0..1 OFF->ON, eased
    u = max(0, min(1, u)); u = u * u * (3 - 2 * u)
    return pb.TH_OFF + (pb.TH_ON - pb.TH_OFF) * u

def knob_u(f):
    """knob position 0=OFF 1=ON over the whole timeline"""
    if f < 25: return 0
    if f < 75: return (f - 25) / 50
    if f < 125: return 1
    if f < 175: return 1 - (f - 125) / 50
    if f < 520: return 0
    if f < 550: return (f - 520) / 30
    return 1

# ---------------------------------------------------------------- materials
def mat(name, col, metal=0.0, rough=0.5, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough; b.inputs["Alpha"].default_value = alpha
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        if alpha < 1 and hasattr(m, attr):
            try: setattr(m, attr, val)
            except Exception: pass
    m.diffuse_color = (*col, alpha)
    return m

def add(name, man, material, origin=(0, 0, 0), coll=None):
    ob = R.add_mesh(name, man.translate((-origin[0], -origin[1], -origin[2])), "cream")
    ob.data.materials.clear(); ob.data.materials.append(material)
    ob.location = origin
    if coll:
        for u in ob.users_collection: u.objects.unlink(ob)
        coll.objects.link(ob)
    return ob

def key(ob, f, loc=None, rz=None, rx=None, hide=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rz is not None or rx is not None:
        e = ob.rotation_euler
        ob.rotation_euler = (math.radians(rx) if rx is not None else e[0], e[1], rz if rz is not None else e[2])
        ob.keyframe_insert("rotation_euler", frame=f)
    if hide is not None:
        ob.hide_render = hide; ob.hide_viewport = hide
        ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)

def build(outfile, do_render=None):
    R.scene_setup((1280, 720))
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 580; sc.render.fps = FPS
    cream = mat("cream", (0.80, 0.72, 0.58), rough=0.6)
    ghost = mat("ghost body", (0.80, 0.72, 0.58), rough=0.4, alpha=0.08)
    ghost2 = mat("ghost housing", (0.85, 0.85, 0.85), rough=0.3, alpha=0.12)
    gold = mat("gold", (0.78, 0.55, 0.22), metal=0.85, rough=0.32)
    ghostgold = mat("ghost plate", (0.78, 0.55, 0.22), metal=0.5, rough=0.3, alpha=0.30)
    ghostgreen = mat("ghost floor", (0.0, 0.62, 0.26), rough=0.4, alpha=0.25)
    blue = mat("cam (blue)", (0.10, 0.35, 0.75), rough=0.4)
    orange = mat("linkage (orange)", (0.95, 0.45, 0.08), rough=0.4)
    green = mat("detent floor (green)", (0.0, 0.62, 0.26), rough=0.5)
    black = mat("black", (0.02, 0.02, 0.02), rough=0.6)
    weave = mat("weave", (0.55, 0.52, 0.47), rough=0.8)
    coinm = mat("coin", (0.75, 0.75, 0.72), metal=1.0, rough=0.25)
    red = mat("filament pin", (0.85, 0.1, 0.1), rough=0.5)

    A = R.assembly(pb.TH_OFF)
    mod_full = pb.top_module()
    plate_cut = pb.box(-100, 100, -60, 60, pb.ZPLATE_BOT, 200)
    O = {}
    O["body"] = add("Body", A["body"][0], cream)
    O["body_ghost"] = add("Body (ghost)", A["body"][0], ghost)
    O["module"] = add("Top module housing", mod_full - plate_cut, cream)
    O["module_ghost"] = add("Top module housing (ghost)", mod_full - plate_cut, ghost2)
    O["plate"] = add("Top plate (gold)", mod_full ^ plate_cut, gold)
    O["plate_ghost"] = add("Top plate (ghost)", mod_full ^ plate_cut, ghostgold)
    O["plug"] = add("Channel plug", pb.channel_plug(), cream)
    O["floor"] = add("Mechanism floor + detent leaf", pb.module_floor(), green)
    O["floor_ghost"] = add("Mechanism floor (ghost)", pb.module_floor(), ghostgreen)
    O["knob"] = add("Knob", pb.knob(), gold, origin=(KX, KY, 0))
    O["cam"] = add("Rotary cam", pb.cam(), blue, origin=(KX, KY, 0))
    O["pin"] = add("Filament pin 1.75", pb.rot_xz(pb.cyl(0.87, -8, 8)).rotate((0, 0, 45)).translate((KX, KY, (pb.HUB_Z[0] + pb.HUB_Z[1]) / 2 - 0.6)), red, origin=(KX, KY, 0))
    O["link"] = add("Linkage arm", pb.linkage(pb.TH_OFF), orange, origin=(P0[0], P0[1], 0))
    O["shutter"] = add("Sliding shutter", pb.shutter(pb.TH_OFF), gold)
    O["g_rim"] = add("Grille rim (gold)", A["g_rim"][0], gold)
    O["g_base"] = add("Grille base (black)", A["g_base"][0], black)
    O["g_weave"] = add("Grille weave", A["g_weave"][0], weave)
    O["name"] = add("Nameplate", A["name"][0], gold)
    O["base"] = add("Base plate", A["base"][0], cream)
    O["hatch"] = add("Bottom hatch", pb.hatch(locked=False), cream)
    for i in range(4): O[f"foot{i}"] = add(f"Foot {i+1}", A[f"foot{i}"][0], black, origin=tuple(np.array(A[f"foot{i}"][0].bounding_box()[:3]) * [0, 0, 0] + [(-1 if i < 2 else 1) * 75, (-1 if i % 2 == 0 else 1) * 35, 0]))
    coin = Manifold.cylinder(2.0, 13.5, 13.5, 96).rotate((90, 0, 0)).translate((0, 1, 0))
    O["coin"] = add("Coin (Rs 20)", coin, coinm, origin=(0, 0, 0))
    for o in O.values(): o.rotation_mode = "XYZ"

    def mech_pose(f, dz=0.0):
        th = th_of(knob_u(f))
        rz = th - pb.TH_OFF
        for n in ("knob", "cam", "pin"):
            pass
        P = pb.crank_pin(th); sx = pb.shutter_pin_x(th)
        phi = math.atan2(-P[1], sx - P[0]) - math.atan2(-P0[1], S0[0] - P0[0])
        return rz, (P[0], P[1]), phi, sx - pb.SP_OFF

    # ---------------- keyframes
    cx = (pb.SLOT_X0 + pb.SLOT_X1) / 2
    # assembly offsets (part B) : start positions, and the frame each part arrives
    steps = [  # name, start offset, move start, move end
        ("shutter", (90, 0, 0), 215, 245), ("plug", (70, 0, 0), 245, 262),
        ("knob", (0, 0, 70), 262, 285), ("cam", (0, 0, -60), 285, 308), ("pin", (0, -60, 0), 308, 322),
        ("link", (0, 0, -50), 322, 342), ("floor", (0, 0, -70), 342, 365),
        ("BODY", (0, 0, 200), 375, 410),
        ("g_base", (0, -120, 0), 415, 435), ("g_rim", (0, -120, 0), 415, 435), ("g_weave", (0, -120, 0), 415, 435),
        ("name", (0, -170, 0), 435, 455),
        ("base", (0, 0, -120), 458, 478), ("hatch", (0, 0, -150), 478, 496),
        ("foot0", (0, 0, -60), 496, 508), ("foot1", (0, 0, -60), 498, 510), ("foot2", (0, 0, -60), 500, 512), ("foot3", (0, 0, -60), 502, 514),
    ]
    module_group = ("module", "plate", "plug", "floor", "knob", "cam", "pin", "link", "shutter")
    base_loc = {n: tuple(O[n].location) for n in O}
    def offset_for(n, f):
        off = np.zeros(3)
        for (name, o, f0, f1) in steps:
            hit = (name == n) or (name == "BODY" and n == "body")
            if not hit: continue
            if f <= f0: u = 0.0
            elif f >= f1: u = 1.0
            else: u = (f - f0) / (f1 - f0); u = u * u * (3 - 2 * u)
            off += np.array(o) * (1 - u)
        return off
    for f in range(1, 581):
        partB = f > 200
        rz, P, phi, sdx = mech_pose(f)
        for n, o in O.items():
            if n == "coin": continue
            loc = np.array(base_loc[n], float)
            if n == "shutter": loc = loc + [sdx, 0, 0]
            if n == "link": loc = np.array([P[0], P[1], 0.0])
            if partB: loc = loc + offset_for(n, f)
            o.location = tuple(loc); o.keyframe_insert("location", frame=f)
            if n in ("knob", "cam", "pin"):
                o.rotation_euler = (0, 0, rz); o.keyframe_insert("rotation_euler", frame=f)
            if n == "link":
                o.rotation_euler = (0, 0, phi); o.keyframe_insert("rotation_euler", frame=f)
            if n == "hatch":
                u = 0 if f < 496 else min(1, (f - 496) / 12)
                o.rotation_euler = (0, 0, math.radians(45 * u)); o.keyframe_insert("rotation_euler", frame=f)
        # coin: drop through the open slot in part A (frames 80-120) and part B (553-578)
        def coin_z(f0):
            t = (f - f0) / FPS
            return 150 - 0.5 * 9810 * t * t * 0.25
        if 80 <= f <= 115: z = max(20, coin_z(80)); vis = True
        elif 553 <= f <= 580: z = max(20, coin_z(553)); vis = True
        else: z = 150; vis = False
        O["coin"].location = (cx, 0, z); O["coin"].keyframe_insert("location", frame=f)
        O["coin"].hide_render = not vis; O["coin"].hide_viewport = not vis
        O["coin"].keyframe_insert("hide_render", frame=f); O["coin"].keyframe_insert("hide_viewport", frame=f)
        # visibility: part A ghosts on, solid body/module/plate/grille/base off ; part B the reverse
        for n in ("body_ghost", "module_ghost", "plate_ghost", "floor_ghost"):
            O[n].hide_render = partB; O[n].hide_viewport = partB
        O["floor"].hide_render = not partB; O["floor"].hide_viewport = not partB
        for n in ("body", "module", "plate", "plug", "g_rim", "g_base", "g_weave", "name", "base", "hatch", "foot0", "foot1", "foot2", "foot3"):
            h = (not partB)
            if n == "body" and partB and f < 372: h = True        # body appears when the module goes in
            O[n].hide_render = h; O[n].hide_viewport = h
        if partB:
            for (name, o_, f0, f1) in steps:
                if name in O and name != "BODY":
                    h = f < f0 - 8
                    O[name].hide_render = h; O[name].hide_viewport = h
        if True:
            for n in O:
                if n == "coin": continue
                O[n].keyframe_insert("hide_render", frame=f); O[n].keyframe_insert("hide_viewport", frame=f)
    for ob in bpy.data.objects:
        if ob.animation_data and ob.animation_data.action:
            act = ob.animation_data.action
            fcs = getattr(act, "fcurves", None)
            if fcs is None:
                try: fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
                except Exception: fcs = []
            for fc in fcs:
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if "hide" in fc.data_path else "LINEAR"

    # ---------------- camera path
    cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 50; cam_d.clip_end = 5000
    cam = bpy.data.objects.new("Camera", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new("CamTarget", None); sc.collection.objects.link(tgt)
    con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    shots = [  # frame, cam loc, target
        (1, (10, -150, 260), (5, 0, 108)), (70, (10, -150, 260), (5, 0, 108)),
        (110, (40, -190, 20), (-10, -5, 102)), (200, (40, -190, 20), (-10, -5, 102)),
        (210, (150, -230, 230), (0, 0, 100)), (365, (170, -250, 200), (0, 0, 100)),
        (380, (300, -430, 260), (0, 0, 110)), (410, (300, -430, 230), (0, 0, 60)),
        (420, (300, -420, 230), (0, 0, 40)), (460, (300, -420, 230), (0, 0, 40)),
        (490, (220, -260, -170), (0, 0, 20)), (515, (220, -260, -170), (0, 0, 20)),
        (540, (260, -430, 280), (0, 0, 60)), (580, (60, -250, 380), (10, 0, 90)),
    ]
    for f, cl, tg in shots:
        cam.location = cl; cam.keyframe_insert("location", frame=f)
        tgt.location = tg; tgt.keyframe_insert("location", frame=f)
    caps = [(1, 24, "Knob at OFF: the gold shutter covers the coin slot"),
            (25, 74, "Turn the knob 90 deg clockwise: the cam swings, the linkage pulls the shutter left"),
            (75, 124, "Slot open (34 x 12 mm): the coin drops through the chute into the vault"),
            (125, 200, "Turn back to OFF: the shutter closes. A spring leaf clicks into the cam at OFF and ON"),
            (201, 261, "Assembly 1: shutter slides into its channel from the right, plug closes the end"),
            (262, 321, "Assembly 2: knob in from the top, cam onto the D-shaft, 1.75 mm filament pin locks it"),
            (322, 370, "Assembly 3: linkage onto both pins, mechanism floor clips on (detent leaf + chute)"),
            (371, 412, "Assembly 4: the top module snaps into the body from underneath (shown as body lowered on)"),
            (413, 457, "Assembly 5: grille presses into the front, nameplate pins into the grille"),
            (458, 519, "Assembly 6: base plate snaps in, hatch twists 45 deg to lock, feet press in"),
            (520, 580, "Done: turn the knob and save!")]
    tmat = mat("caption", (0.05, 0.05, 0.05), rough=1.0)
    for i, (f0, f1, txt) in enumerate(caps):
        cu = bpy.data.curves.new(f"cap{i}", "FONT"); cu.body = txt; cu.size = 0.0078; cu.align_x = "CENTER"
        ob = bpy.data.objects.new(f"Caption {i+1}", cu); sc.collection.objects.link(ob)
        ob.data.materials.append(tmat); ob.parent = cam; ob.location = (0, -0.088, -0.5)
        for fr, h in ((1, True), (f0, False), (f1 + 1, True)):
            if fr < 1: continue
            ob.hide_render = h; ob.hide_viewport = h
            ob.keyframe_insert("hide_render", frame=fr); ob.keyframe_insert("hide_viewport", frame=fr)
        if f0 == 1:
            ob.hide_render = False; ob.hide_viewport = False
            ob.keyframe_insert("hide_render", frame=1); ob.keyframe_insert("hide_viewport", frame=1)
    sc.frame_set(1)
    bpy.context.scene.unit_settings.system = "METRIC"; bpy.context.scene.unit_settings.length_unit = "MILLIMETERS"
    bpy.ops.wm.save_as_mainfile(filepath=outfile, compress=True)
    return O

if __name__ == "__main__":
    build("/home/claude/piggy/out/LeosBank_v2_animated.blend")
