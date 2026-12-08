# Write a Bambu Studio multi-plate 3MF: one plate per component group.
# usage: python3 -I make_3mf_plates.py out.3mf spec.json [bed=256]
# spec: {"title":..., "filaments":["#RRGGBB",...],   (index+1 = AMS slot / extruder)
#        "plates":[{"name":..., "objects":[{"name":..., "at":[x,y], "parts":[{"name":..., "stl":..., "slot":1}]}]}]}
from xml.sax.saxutils import escape as _e
import sys, json, zipfile, math, uuid, numpy as np, trimesh
out, spec = sys.argv[1], json.load(open(sys.argv[2]))
BED = float(sys.argv[3]) if len(sys.argv) > 3 else 256.0
STRIDE = BED * 1.2                                  # Bambu lays plates out with a 20% gap
n = len(spec['plates'])
v = math.sqrt(n); cols = int(round(v)) + (1 if v > round(v) else 0)
fil = spec['filaments']
mesh_objs, comp_objs, items, settings_objs, plates = [], [], [], [], []
oid = 1                                  # id 1 is the basematerials resource; 3MF ids must be unique
def mesh_xml(m, i, name, slot):
    vs = '\n'.join(f'<vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a, b, c in m.vertices)
    ts = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return (f'<object id="{i}" name="{name}" type="model" pid="1" pindex="{slot - 1}">'
            f'<mesh><vertices>\n{vs}\n</vertices><triangles>\n{ts}\n</triangles></mesh></object>')
ident = 100
for pi, pl in enumerate(spec['plates']):
    col, row = pi % cols, pi // cols
    ox, oy = col * STRIDE, -row * STRIDE
    inst = []
    for o in pl['objects']:
        ms = [trimesh.load(p['stl']) for p in o['parts']]
        lo = np.min([m.bounds[0] for m in ms], 0); hi = np.max([m.bounds[1] for m in ms], 0)
        shift = np.array([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
        pids = []
        for p, m in zip(o['parts'], ms):
            m.apply_translation(shift); oid += 1
            mesh_objs.append(mesh_xml(m, oid, p['name'], p['slot'])); pids.append((oid, p))
        oid += 1; cid = oid
        comp_objs.append(f'<object id="{cid}" name="{o["name"]}" type="model"><components>' +
                         ''.join(f'<component objectid="{i}"/>' for i, _ in pids) + '</components></object>')
        tx, ty = ox + o['at'][0], oy + o['at'][1]
        items.append(f'<item objectid="{cid}" transform="1 0 0 0 1 0 0 0 1 {tx:.3f} {ty:.3f} 0" printable="1"/>')
        so = [f'<object id="{cid}">', f'<metadata key="name" value="{_e(o["name"], {chr(34): "&quot;"})}"/>',
              f'<metadata key="extruder" value="{o["parts"][0]["slot"]}"/>']
        for i, p in pids:
            so += [f'<part id="{i}" subtype="normal_part">', f'<metadata key="name" value="{_e(p["name"], {chr(34): "&quot;"})}"/>',
                   f'<metadata key="extruder" value="{p["slot"]}"/>', '</part>']
        so.append('</object>'); settings_objs.append('\n'.join(so))
        ident += 1
        inst.append(f'<model_instance><metadata key="object_id" value="{cid}"/><metadata key="instance_id" value="0"/>'
                    f'<metadata key="identify_id" value="{ident}"/></model_instance>')
    plates.append(f'<plate><metadata key="plater_id" value="{pi + 1}"/><metadata key="plater_name" value="{_e(pl["name"], {chr(34): "&quot;"})}"/>'
                  '<metadata key="locked" value="false"/>' + ''.join(inst) + '</plate>')
mats = ''.join(f'<base name="slot{i + 1}" displaycolor="{c}FF"/>' for i, c in enumerate(fil))
model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
         'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
         'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
         '<metadata name="Application">BambuStudio-01.09.00.00</metadata>'
         '<metadata name="BambuStudio:3mfVersion">1</metadata>'
         f'<metadata name="Title">{_e(spec["title"])}</metadata><resources>'
         f'<basematerials id="1">{mats}</basematerials>' + '\n'.join(mesh_objs) + '\n'.join(comp_objs) +
         '</resources><build>' + ''.join(items) + '</build></model>')
cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + '\n'.join(settings_objs) + '\n' + '\n'.join(plates) + '\n</config>'
ct = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
      '<Default Extension="config" ContentType="text/xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels)
    z.writestr('3D/3dmodel.model', model); z.writestr('Metadata/model_settings.config', cfg)
print(out, 'plates', n, 'objects', len(items))
