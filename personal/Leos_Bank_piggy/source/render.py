import sys, math, numpy as np, bpy, mathutils
sys.path.insert(0, "/home/claude/piggy")
import pb
from manifold3d import Manifold

GRILLE_T = pb.P["grille_t"]
def grille_world(m):
    return m.rotate((90, 0, 0)).translate((0, -47.0, pb.P["H"] / 2))

def assembly(th):
    parts = {}
    parts["body"] = (pb.body(), "cream")
    parts["module"] = (pb.top_module() - pb.box(-100, 100, -60, 60, pb.ZPLATE_BOT, 200), "cream")
    parts["plate"] = (pb.top_module() ^ pb.box(-100, 100, -60, 60, pb.ZPLATE_BOT, 200), "gold")
    parts["floor"] = (pb.module_floor(), "cream")
    parts["knob"] = (pb.knob_at(th), "gold")
    parts["cam"] = (pb.cam_at(th), "grey")
    parts["link"] = (pb.linkage(th), "grey")
    parts["shutter"] = (pb.shutter(th), "gold")
    parts["plug"] = (pb.channel_plug(), "cream")
    g = pb.grille_parts()
    parts["g_rim"] = (grille_world(g["rim"]), "gold")
    parts["g_base"] = (grille_world(g["base"]), "black")
    parts["g_weave"] = (grille_world(g["weave"]), "weave")
    n, _ = pb.nameplate()
    parts["name"] = (grille_world(n.translate((0, 0, GRILLE_T))), "gold")
    parts["base"] = (pb.base_plate(), "cream")
    parts["hatch"] = (pb.hatch(), "cream")
    for i, (fx, fy) in enumerate([(-1, -1), (-1, 1), (1, -1), (1, 1)]):
        parts[f"foot{i}"] = (pb.foot().translate((fx * (90 - 15), fy * (50 - 15), 0)), "black")
    return parts

MATS = {}
def mat(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    col = dict(cream=(0.80, 0.72, 0.58), gold=(0.78, 0.55, 0.22), black=(0.02, 0.02, 0.02),
               weave=(0.55, 0.52, 0.47), grey=(0.35, 0.37, 0.40), glass=(0.8, 0.9, 1.0))[name]
    bsdf.inputs["Base Color"].default_value = (*col, 1)
    if name == "gold":
        bsdf.inputs["Metallic"].default_value = 0.85; bsdf.inputs["Roughness"].default_value = 0.32
    elif name == "cream":
        bsdf.inputs["Roughness"].default_value = 0.6
        # pebble grain bump
        nt = m.node_tree; tex = nt.nodes.new("ShaderNodeTexVoronoi"); tex.inputs["Scale"].default_value = 1.4
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.3
        nt.links.new(tex.outputs["Distance"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.7
    MATS[name] = m
    return m

def add_mesh(name, man, matname, loc=(0, 0, 0)):
    me = man.to_mesh()
    v = np.asarray(me.vert_properties)[:, :3]; f = np.asarray(me.tri_verts)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(v)); mesh.vertices.foreach_set("co", v.astype(np.float32).ravel())
    mesh.loops.add(f.size); mesh.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    mesh.polygons.add(len(f)); mesh.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32))
    mesh.polygons.foreach_set("loop_total", np.full(len(f), 3, np.int32))
    mesh.update(); mesh.validate()
    ob = bpy.data.objects.new(name, mesh); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat(matname)); ob.location = loc
    for p in mesh.polygons: p.use_smooth = False
    mod = ob.modifiers.new("ws", "WEIGHTED_NORMAL") if hasattr(bpy.types, "WeightedNormalModifier") else None
    return ob

def scene_setup(res=(1600, 1100)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.unit_settings.scale_length = 0.001
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.93, 0.93, 0.93, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    # floor
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -8))
    fl = bpy.context.object; m = bpy.data.materials.new("floor"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.9, 0.9, 0.9, 1)
    fl.data.materials.append(m)
    for loc, en, sz in (((300, -400, 500), 3.0e6, 300), ((-500, -200, 300), 1.2e6, 400), ((0, 400, 400), 1.0e6, 400)):
        L = bpy.data.lights.new("l", "AREA"); L.energy = en; L.size = sz
        o = bpy.data.objects.new("l", L); bpy.context.collection.objects.link(o); o.location = loc
        d = mathutils.Vector((0, 0, 50)) - mathutils.Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def camera(loc, target, lens=50, ortho=None):
    c = bpy.data.cameras.new("c"); c.lens = lens; c.clip_end = 10000
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o); o.location = loc
    d = mathutils.Vector(target) - mathutils.Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o

def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    shot = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "hero"
    out = "/home/claude/piggy/out"
    import os; os.makedirs(out, exist_ok=True)
    if shot == "hero":
        scene_setup()
        for k, (m, c) in assembly(pb.TH_OFF).items(): add_mesh(k, m, c)
        camera((260, -430, 260), (0, 0, 52), lens=50)
        render(f"{out}/hero.png")
    elif shot in ("top_off", "top_on"):
        scene_setup((1400, 700))
        th = pb.TH_OFF if shot == "top_off" else pb.TH_ON
        for k, (m, c) in assembly(th).items(): add_mesh(k, m, c)
        camera((0, -60, 420), (0, 0, 110), lens=85)
        render(f"{out}/{shot}.png")
    elif shot == "cutaway":
        scene_setup()
        cut = pb.box(-200, 200, -200, 0.0, -50, 200)   # remove front half (y<0)
        for k, (m, c) in assembly(pb.TH_ON).items():
            if k in ("body", "base", "hatch", "module", "floor", "plate", "plug") or k.startswith("g_"):
                m = m - cut
            if k.startswith("g_") or k == "name": continue
            add_mesh(k, m, c)
        camera((150, -430, 210), (0, 20, 70), lens=45)
        render(f"{out}/cutaway.png")
    elif shot == "mech":
        scene_setup()
        A = assembly(pb.TH_ON)
        ex = dict(plate=40, module=40, knob=75, shutter=22, cam=0, link=-14, floor=-34, plug=22)
        for k in ex:
            m, c = A[k]; add_mesh(k, m.translate((0, 0, ex[k])), c)
        camera((60, -330, -60), (-10, -5, 100), lens=50)
        render(f"{out}/mech_below.png")
