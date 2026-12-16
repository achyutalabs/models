# AL00017 Modular Lamp - Shades v3 (even 1.0 mm wall)

Same outside, same seat and twist-lock as the v2 shades. Only the inside surface moved:
the wall is now 1.0 mm wide in EVERY horizontal layer (v2 was 1.3 mm measured square to the surface,
which became 0.7-1.9 mm per layer: 1 line on rib flanks, a broken 3rd line on the 45° bubble curves).
1.0 mm = exactly 2 Arachne lines (0.42 outer + ~0.60 inner), so the slow inner-wall fill and most travel go away.

| File | Size | Plastic (v2) |
|---|---|---|
| AL00017_Modular Lamp_shade Cascade v3 even wall (white).3mf | Ø191.8 x 181 | 156 cm³ (173) |
| AL00017_Modular Lamp_shade Duo v3 even wall (white).3mf | Ø203.9 x 173 | 161 cm³ (185) |
| AL00017_Modular Lamp_shade Stack v3 even wall (white).3mf | Ø123.6 x 176 | 114 cm³ (107, v2 was thinner than 1 mm in many layers) |

## Checks done (source/)
- Wall per layer, every 1 mm: median 1.00, 2-98 % range 0.83-1.16 mm (check_width.py, drawings/)
- Seat cone, Ø70.4 skirt, pins, collar top at z34: same solid as v2 (Cascade/Duo diff 0.000 mm³; Stack 2.3 mm³, all of it in the wall at the rim, not the seat)
- Twist-lock on the Column B22 base: drops on, blocks 0.1 down, 0.4 lift blocked after the 25° turn, 0.25 shift blocked - same numbers as v2 (check_lock_v3.py)
- No floating layers / no new overhang islands (check_floating.py, every 0.2 mm)
- Overhangs unchanged (outer profile same): Cascade 46°, Duo 47°, Stack 49° near the top (as v2)
- Inside moved outward 0.1-0.9 mm, so bulb clearance is the same or more

## Slicer (Bambu P1S)
Arachne, wall loops 2, outer wall 0.42, inner wall 0.60, 0.24 layers (0.20 also fine),
0 top/bottom shells, 0 % infill, avoid crossing walls OFF, outer brim 5 mm, elephant foot 0.15,
PLA+ 220-225 °C. Rim down, no supports.

Rebuild: `python3 source/shades_v3.py OUTDIR Cascade Duo Stack`
