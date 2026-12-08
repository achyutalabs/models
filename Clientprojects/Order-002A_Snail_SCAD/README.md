# Order-002A Snail Tape Dispenser (OpenSCAD, hidden bolt)

Parametric OpenSCAD version of the snail tape dispenser, with:
- TAPESY text removed
- shell held by one printed M10x1.5 bolt hidden inside the hub (no glue)
- rigid hub with a quarter-turn twist-lock tape cap (no flexible tabs)
- full lotus logo as an inlay on the tape cap (no logo on the body)
- new fine blade (12 V teeth, 1.6 mm pitch)

## Print file
`3mf/AL_order002A_snail_hidden_bolt_v6_slots.3mf` (Bambu Studio, 2 plates). Backup if it says invalid config: `3mf/AL_order002A_snail_hidden_bolt_v6_2filaments.3mf` (black filament 1, yellow filament 2)
- Filament 5 yellow: body, C ring (eyes), lotus inlay
- Filament 1 black: shell, bolt, tape cap, fine blade, pointed blade

`3mf/old/` holds earlier versions (v3, v4 blue/yellow, v5 broken config).

## Folders
- `scad/` all 4 .scad files (keep them together). Render a part with
  `openscad -D 'PART="body"' -o body.stl scad/snail_dispenser.scad`
  (PART: body, shell, c_ring, cutter_fine, cutter_pointed, hub_cap, cap_lotus, bolt, assembly, exploded, all)
- `stl/` print-oriented STLs
- `tools/` 3MF writer (`make_bambu_native_3mf.py out.3mf plates_spec.json original.3mf`)
- `mockups/` sketches and section views
