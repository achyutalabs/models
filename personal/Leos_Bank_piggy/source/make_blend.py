import sys, bpy
sys.path.insert(0, "/home/claude/piggy")
import render as R, pb
R.scene_setup()
def coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c
def put(c, ob):
    for u in ob.users_collection: u.objects.unlink(ob)
    c.objects.link(ob)
A = R.assembly(pb.TH_OFF)
c1 = coll("Assembled - knob OFF")
for k, (m, col) in A.items(): put(c1, R.add_mesh(k, m, col))
# exploded copy
c2 = coll("Exploded parts")
ex = dict(body=(0,0,0), module=(0,0,60), plate=(0,0,60), knob=(0,0,110), cam=(0,0,25), link=(0,0,10),
          shutter=(0,0,85), plug=(25,0,85), floor=(0,0,-15), base=(0,0,-60), hatch=(0,0,-85),
          g_rim=(0,-60,0), g_base=(0,-60,0), g_weave=(0,-60,0), name=(0,-90,0))
for k, (m, col) in A.items():
    d = ex.get(k, (0,0,-60))
    if k.startswith("foot"): d = (0,0,-75)
    put(c2, R.add_mesh(k+"_x", m.translate((260+d[0], d[1], d[2])), col))
# ON state mechanism copy (hidden) to compare
B = R.assembly(pb.TH_ON)
c3 = coll("Knob ON - mechanism only")
for k in ("knob","cam","link","shutter","plate","module"):
    m, col = B[k]; put(c3, R.add_mesh(k+"_on", m.translate((0, 200, 0)), col))
R.camera((260, -430, 260), (0, 0, 52), lens=50)
bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.unit_settings.length_unit = 'MILLIMETERS'
bpy.ops.wm.save_as_mainfile(filepath="/home/claude/piggy/out/LeosBank_v1.blend", compress=True)
