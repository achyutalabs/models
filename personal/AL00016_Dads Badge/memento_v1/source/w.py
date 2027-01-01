# Write a Bambu Studio *native-format* multi-plate 3MF (production extension, one
# /3D/Objects/object_N.model per object), taking project_settings from a template 3MF.
# usage: python3 -I make_bambu_native_3mf.py out.3mf spec.json template.3mf
from xml.sax.saxutils import escape as _e
import sys, json, zipfile, uuid, numpy as np, trimesh
out, spec, tpl = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
BED = 256.0; STRIDE = BED * 1.2
T = zipfile.ZipFile(tpl)
ps = json.loads(T.read('Metadata/project_settings.config'))
fil = spec['filaments']
ps['filament_colour'] = fil
ps['filament_multi_colour'] = fil
ps['print_settings_id'] = 'AL00016 badge 0.16mm'
ps['layer_height'] = '0.16'
for k in ('wipe_tower_x', 'wipe_tower_y'):          # one entry per plate
    ps[k] = [ps[k][0]] * len(spec['plates'])
# Template has 2 filaments. Pad every per-filament list to len(fil), else Bambu
# rejects the project settings when a part uses filament 3+ (loads geometry only).
N = len(fil); N0 = len(ps['filament_settings_id'])
PRINTER = ('extruder_ams_count', 'start_end_points', 'wipe_tower_x', 'wipe_tower_y')
for k in list(ps):
    v = ps[k]
    if not isinstance(v, list) or k in ('filament_colour', 'filament_multi_colour') or k.startswith('machine_') or k in PRINTER:
        continue
    if len(v) == N0 and N > N0:
        ps[k] = v + [v[0]] * (N - N0)
    elif k == 'filament_dev_ams_drying_ams_limitations' and len(v) == 2 * N0:
        ps[k] = v + v[:2] * (N - N0)
    elif k in ('filament_dev_ams_drying_temperature', 'filament_dev_ams_drying_time') and len(v) == 4 * N0:
        ps[k] = v + v[:4] * (N - N0)
if N < N0:
    for k in list(ps):
        v = ps[k]
        if not isinstance(v, list) or k in ('filament_colour', 'filament_multi_colour') or k.startswith('machine_') or k in PRINTER: continue
        if len(v) == N0: ps[k] = v[:N]
        elif k == 'filament_dev_ams_drying_ams_limitations' and len(v) == 2 * N0: ps[k] = v[:2 * N]
        elif k in ('filament_dev_ams_drying_temperature', 'filament_dev_ams_drying_time') and len(v) == 4 * N0: ps[k] = v[:4 * N]
    d = ps['different_settings_to_system']; ps['different_settings_to_system'] = d[:1 + N] + d[1 + N0:]
    g = ps['inherits_group']; ps['inherits_group'] = g[:1 + N] + g[1 + N0:]
    ps['filament_self_index'] = [str(i + 1) for i in range(N)]
    ps['flush_volumes_matrix'] = [('0' if i == j else '280') for i in range(N) for j in range(N)]
    ps['flush_volumes_vector'] = ['140'] * (2 * N)
if N > N0:
    d = ps['different_settings_to_system']  # [process, filament 1..N0, printer]
    ps['different_settings_to_system'] = d[:1 + N0] + [''] * (N - N0) + d[1 + N0:]
    g = ps['inherits_group']               # same layout: process, filaments, printer
    ps['inherits_group'] = g[:1 + N0] + [''] * (N - N0) + g[1 + N0:]
    ps['filament_self_index'] = [str(i + 1) for i in range(N)]
    ps['flush_volumes_matrix'] = [('0' if i == j else '280') for i in range(N) for j in range(N)]
    ps['flush_volumes_vector'] = ['140'] * (2 * N)
files = {}
main_objs, items, cfg_objs, plates = [], [], [], []
nid = 0; ident = 100
U = lambda: str(uuid.uuid4())
for pi, pl in enumerate(spec['plates']):
    import math; cols = math.ceil(math.sqrt(len(spec['plates'])))
    ox = (pi % cols) * STRIDE; oy = -(pi // cols) * STRIDE  # Bambu plate grid
    inst = []
    for o in pl['objects']:
        ms = [trimesh.load(p['stl']) for p in o['parts']]
        lo = np.min([m.bounds[0] for m in ms], 0); hi = np.max([m.bounds[1] for m in ms], 0)
        shift = np.array([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
        mesh_xml, comps, parts = [], [], []
        for p, m in zip(o['parts'], ms):
            m.apply_translation(shift); nid += 1; mid = nid
            vs = '\n'.join(f'<vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a, b, c in m.vertices)
            ts = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
            mesh_xml.append(f'<object id="{mid}" p:UUID="{U()}" type="model"><mesh><vertices>\n{vs}\n</vertices><triangles>\n{ts}\n</triangles></mesh></object>')
            parts.append((mid, p, len(m.faces)))
        nid += 1; wid = nid
        path = f'/3D/Objects/object_{wid}.model'
        files[path[1:]] = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
            'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
            'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
            '<metadata name="BambuStudio:3mfVersion">1</metadata>\n<resources>\n' + '\n'.join(mesh_xml) + '\n</resources>\n<build/>\n</model>\n')
        main_objs.append(f'<object id="{wid}" p:UUID="{U()}" type="model"><components>' +
            ''.join(f'<component p:path="{path}" objectid="{mid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for mid, _, _ in parts) +
            '</components></object>')
        tx, ty = ox + o['at'][0], oy + o['at'][1]
        items.append(f'<item objectid="{wid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {tx:.3f} {ty:.3f} 0" printable="1"/>')
        c = [f'  <object id="{wid}">', f'    <metadata key="name" value="{_e(o["name"], {chr(34): "&quot;"})}"/>',
             f'    <metadata key="extruder" value="{o["parts"][0]["slot"]}"/>']
        for mid, p, nf in parts:
            c += [f'    <part id="{mid}" subtype="normal_part">', f'      <metadata key="name" value="{_e(p["name"], {chr(34): "&quot;"})}"/>',
                  '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>',
                  f'      <metadata key="extruder" value="{p["slot"]}"/>', f'      <mesh_stat face_count="{nf}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>',
                  '    </part>']
        c.append('  </object>'); cfg_objs.append('\n'.join(c))
        ident += 1; inst.append((wid, ident))
    plates.append('\n'.join(['  <plate>', f'    <metadata key="plater_id" value="{pi + 1}"/>', f'    <metadata key="plater_name" value="{_e(pl["name"], {chr(34): "&quot;"})}"/>',
        '    <metadata key="locked" value="false"/>'] +
        [f'    <model_instance>\n      <metadata key="object_id" value="{w}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{i}"/>\n    </model_instance>' for w, i in inst] + ['  </plate>']))
main = ('<?xml version="1.0" encoding="UTF-8"?>\n<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
    'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" unit="millimeter" xml:lang="en-US" requiredextensions="p" '
    'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n <metadata name="Application">BambuStudio-02.09.02.65</metadata>\n'
    ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n' f' <metadata name="Title">{_e(spec["title"])}</metadata>\n <resources>\n' +
    '\n'.join(main_objs) + f'\n </resources>\n <build p:UUID="{U()}">\n' + '\n'.join(items) + '\n </build>\n</model>\n')
rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n' +
    ''.join(f' <Relationship Target="/{f}" Id="rel-{i + 1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' for i, f in enumerate(files)) + '</Relationships>\n')
cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + '\n'.join(cfg_objs) + '\n' + '\n'.join(plates) + '\n</config>\n'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', T.read('[Content_Types].xml'))
    z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    z.writestr('3D/3dmodel.model', main); z.writestr('3D/_rels/3dmodel.model.rels', rels)
    for f, s in files.items(): z.writestr(f, s)
    z.writestr('Metadata/model_settings.config', cfg)
    z.writestr('Metadata/project_settings.config', json.dumps(ps, indent=4))
print(out, 'plates', len(plates), 'objects', len(items))
