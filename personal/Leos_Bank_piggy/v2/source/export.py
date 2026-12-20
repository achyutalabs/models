import json, os, pb, numpy as np
from manifold3d import Manifold
OUT = "/home/claude/piggy/out/v2"; os.makedirs(f"{OUT}/stl", exist_ok=True)
N = "LeosBank"
def flip(m): return m.rotate((180, 0, 0))
def bed(m):
    b = m.bounding_box(); return m.translate((-(b[0]+b[3])/2, -(b[1]+b[4])/2, -b[2]))
def save(name, m):
    p = f"{OUT}/stl/{N}_{name}.stl"; pb.m2tm(m).export(p); return p
mod = pb.top_module(); cut = pb.box(-100, 100, -60, 60, pb.ZPLATE_BOT, 200)
# keep relative placement of multi-part objects: transform the union, then split
def multi(parts, f=lambda m: m):
    tot = Manifold.batch_boolean([p for p in parts], __import__("manifold3d").OpType.Add)
    tt = f(tot); b = tt.bounding_box(); sh = (-(b[0]+b[3])/2, -(b[1]+b[4])/2, -b[2])
    return [f(p).translate(sh) for p in parts]
g = pb.grille_parts()
mp, mw = multi([mod ^ cut, mod - cut], flip)
gb, gw, gr, gl = multi([g["base"], g["weave"], g["rim"], g["letters"]])
S = {
 "body": save("body (print upside down)", bed(flip(pb.body()))),
 "mod_plate": save("top module - gold plate", mp), "mod_body": save("top module - housing", mw),
 "g_base": save("grille - black base", gb), "g_weave": save("grille - weave", gw),
 "g_rim": save("grille - gold rim", gr), "g_letters": save("grille - gold nameplate letters", gl),
 "base": save("base plate", bed(pb.base_plate())), "hatch": save("bottom hatch", bed(pb.hatch())),
 "foot": save("foot (print 4)", bed(pb.foot())), "plug": save("channel plug (supports)", bed(flip(pb.channel_plug()))),
 "knob": save("knob (gold, top down)", bed(flip(pb.knob()))), "cam": save("rotary cam (100pct infill)", bed(flip(pb.cam()))),
 "link": save("linkage (100pct infill)", bed(pb.linkage())), "shutter": save("shutter (100pct infill)", bed(flip(pb.shutter()))),
 "floor": save("mechanism floor (PETG)", bed(pb.module_floor())),
}
def part(n, key, slot): return {"name": n, "stl": S[key], "slot": slot}
def obj(n, parts, at): return {"name": n, "at": [at[0] + 128, at[1] + 128], "parts": parts}
plates = [
 {"name": "1 Body (white PLA, upside down, fuzzy skin outer wall)", "objects": [obj("Body", [part("Body", "body", 1)], [0, 0])]},
 {"name": "2 Top module (gold plate + white housing)", "objects": [obj("Top module", [part("Gold plate", "mod_plate", 2), part("Housing", "mod_body", 1)], [0, 0])]},
 {"name": "3 Grille + Leo's Bank nameplate", "objects": [obj("Grille", [part("Black base", "g_base", 3), part("Weave", "g_weave", 1), part("Gold rim", "g_rim", 2), part("Gold letters", "g_letters", 2)], [0, 0])]},
 {"name": "4 Base plate, hatch, feet, plug", "objects": [obj("Base plate", [part("Base plate", "base", 1)], [0, -40]),
     obj("Hatch", [part("Hatch", "hatch", 1)], [-60, 70]), obj("Channel plug", [part("Plug", "plug", 1)], [20, 70])] +
     [obj(f"Foot {i+1}", [part("Foot", "foot", 3)], [60 + 20 * (i % 2), 60 + 20 * (i // 2)]) for i in range(4)]},
 {"name": "5 Mechanism PLA: knob, cam, linkage, shutter (100% infill)", "objects": [
     obj("Knob", [part("Knob", "knob", 2)], [-50, 30]), obj("Shutter", [part("Shutter", "shutter", 2)], [20, 30]),
     obj("Cam", [part("Cam", "cam", 1)], [-50, -30]), obj("Linkage", [part("Linkage", "link", 1)], [20, -30])]},
 {"name": "6 Mechanism floor (PETG)", "objects": [obj("Mechanism floor", [part("Floor", "floor", 4)], [0, 0])]},
]
spec = {"title": "AL Leo's Bank v2", "filaments": ["#E8DCC4", "#C9A14A", "#1A1A1A", "#4A90D9"], "plates": plates}
json.dump(spec, open(f"{OUT}/spec3mf.json", "w"), indent=1)
for i, pl in enumerate(plates):
    json.dump(dict(spec, plates=[pl]), open(f"{OUT}/spec_plate{i+1}.json", "w"), indent=1)
print({k: os.path.getsize(v) // 1024 for k, v in S.items()})
