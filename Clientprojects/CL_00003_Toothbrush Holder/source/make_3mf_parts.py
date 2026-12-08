# Write a 3MF plate where multi-colour pieces are one object made of parts.
# usage: python3 -I make_3mf_parts.py out.3mf spec.json
# spec: [{"name":..., "parts":[{"name":..., "stl":..., "color":"#RRGGBB"}], "at":[x,y]}, ...]
import sys, json, zipfile, io, numpy as np, trimesh
out, spec = sys.argv[1], json.load(open(sys.argv[2]))
objs, comps, items, oid = [], [], [], 1
def mesh_xml(m, i, name, mat):
    v = '\n'.join(f'<vertex x="{a:.6f}" y="{b:.6f}" z="{c:.6f}"/>' for a, b, c in m.vertices)
    t = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'<object id="{i}" name="{name}" type="model" pid="1" pindex="{mat}"><mesh><vertices>\n{v}\n</vertices><triangles>\n{t}\n</triangles></mesh></object>'
colors = []
for o in spec:
    meshes = [trimesh.load(p['stl']) for p in o['parts']]
    lo = np.min([m.bounds[0] for m in meshes], 0); hi = np.max([m.bounds[1] for m in meshes], 0)
    shift = np.array([o['at'][0] - (lo[0] + hi[0]) / 2, o['at'][1] - (lo[1] + hi[1]) / 2, -lo[2]])
    ids = []
    for p, m in zip(o['parts'], meshes):
        m.apply_translation(shift)
        if p['color'] not in colors: colors.append(p['color'])
        oid += 1; objs.append(mesh_xml(m, oid, p['name'], colors.index(p['color']))); ids.append(oid)
    if len(ids) == 1:
        items.append(f'<item objectid="{ids[0]}"/>')
    else:
        oid += 1
        comps.append(f'<object id="{oid}" name="{o["name"]}" type="model"><components>' +
                     ''.join(f'<component objectid="{i}"/>' for i in ids) + '</components></object>')
        items.append(f'<item objectid="{oid}"/>')
mats = ''.join(f'<base name="{c}" displaycolor="{c}FF"/>' for c in colors)
model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
         'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
         '<metadata name="Title">Zigzag toothbrush holder - Achyuta Labs</metadata><resources>'
         f'<basematerials id="1">{mats}</basematerials>' + '\n'.join(objs) + '\n'.join(comps) +
         '</resources><build>' + ''.join(items) + '</build></model>')
ct = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels); z.writestr('3D/3dmodel.model', model)
print(out, 'objects', len(items))
