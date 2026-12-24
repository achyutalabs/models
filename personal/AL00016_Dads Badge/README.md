# AL00016 Dad's Badge (personal project 005)

A 4-colour relief badge traced from the emblem image of the Telugu teachers' association, Andhra Pradesh.

- Size: 100 mm diameter, 4.4 mm tall at the hand, flat back (2.0 mm yellow base).
- AMS slots: 1 yellow (base, rim, hand, rays), 2 red (top text, ground), 3 white (band, beads, hills), 4 green (ring, leaves, bottom text).
- Relief heights: ground 3.0, rays + hills 3.4, beads 3.6, text + leaves 3.7, ring + bead outlines 3.8, rim 4.2, hand 4.4 mm.
- The Telugu text and hand are traced from the image pixels, not retyped. Lines are at least 0.45 mm wide.

## Print (Bambu P1S + AMS)
- One plate, face up, no supports. 0.16 mm layers (0.2 mm first layer), 0.4 nozzle.
- PLA+ sliced as Generic PLA: set the nozzle to 220-225 °C.
- Use a prime tower. About 15 layers change colour (2.0 to 4.4 mm).
- Textured PEI gives the back a nice finish.

## Files
- 3mf/AL00016_Dads Badge_100mm_4colour.3mf: one object, four colour parts, slots preset.
- stl/: one STL per colour.
- source/: tracing + build scripts (rect -> cls -> clean2 -> heights -> mesh -> make_3mf_plates).

## v2 (2026-12-24)
- Thin red slivers (under 0.5 mm) along the outer edge of the cream band removed (source/fix_slivers.py), plus a few tiny yellow specks there. Everything else is unchanged.
- Files: 3mf/AL00016_Dads Badge_100mm_4colour_v2.3mf and stl_v2/. v1 files are kept beside them.

## v3 (2026-12-24), recommended
- v2 still left hairline red strips (~0.2 mm) at the band edge, lowered to the 3.0 mm ground rather than removed. v3 removes ANY colour region thinner than 0.42 mm anywhere and fills it from its neighbours (source/fix_slivers2.py). Same-colour height steps narrower than 0.3 mm take the neighbouring height (source/fix_heights.py).
- Files: 3mf/AL00016_Dads Badge_100mm_4colour_v3.3mf and stl_v3/. All 4 parts are watertight with 0 non-manifold edges.
