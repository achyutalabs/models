# AL00024 Cove Lamp

A shell-shaped table lamp: a sculpted body curls over a ribbed, glowing orb shade.

> **Design credit and use:** the shape copies **"The Cove Lamp" by Vesse Studios** (vesse.studios). This model is for **personal use only**. Do not sell it, or prints of it.

## Size
- 151 W x 170 D x 248 mm tall. This is the traced reference at 97%, so it fits the P1S's 256 mm height limit.
- Orb shade is Ø106.7, with Ø64 openings at the top and bottom.

## Parts (one 3MF with 3 plates: `AL00024_Cove Lamp.3mf`)
| Plate | Part | Colour | Approx. filament | Notes |
|---|---|---|---|---|
| 1 | Body | Sky blue | 500-650 g | **Tree supports** under the hood and cove roof only. 3 walls, 10-15 % gyroid. Fuzzy Skin = Contour (thickness 0.3, point distance 0.8) for the sand look. |
| 2 | Orb shade | Pink | ~47 g | Prints upright on its skirt, **no supports**. The steepest overhang is 53°, at the two openings. Use 0.12-0.16 mm layers and slow overhangs. |
| 3 | B22 cup + spacer | Sky blue | ~53 g | The cup is the proven "B22 cup (final)" from AL00017, printed disc-down. The spacer prints upright. No supports. |

PLA+: set 220-225 °C, or use a PLA+ profile. Don't use Generic PLA temps.

## Bought parts (same as AL00017, already measured)
- Goldmedal B22 pendant holder, pre-wired 5 m cable. Measured: sleeve Ø32 x 27, red ring Ø35.3-35.5 x 1.5, body Ø32 x 23.
- B22 A60 LED bulb, 104.2 long, Ø59. Ring top to bulb top is 119 mm.
- **Use an LED bulb of 7 W or less, warm white. Never use incandescent.** The bulb top sits about 20 mm under the PLA hood.

## How it goes together (the plug never has to pass through a hole)
1. Slide the cable sideways into the cup's 4 mm slot, then seat the holder in the cup with the red ring in the pocket.
2. Tip the body on its back. Push the cup and holder up into the Ø58.4 chamber from below until the cup stops against the Ø52 lip at 45 mm.
3. Lay the cable in the 5 x 5 underside groove, which runs out the back.
4. Push the spacer in, with its slot over the cable. It stands on the table and holds the cup up when you push and twist the bulb in.
5. Stand the lamp up. Fit the bulb through the cove, then drop the orb over it. Its skirt sits in the Ø69 recess.

## Key dimensions (checked in `source/check.py`)
- Chamber Ø58.4, lip Ø52 at z 45 to 47, bulb passage Ø66, seat recess Ø69 x 5 (orb skirt Ø68), cable groove 5 x 5.
- Orb to body gap is at least 4.0 mm everywhere. The bulb is about 21 mm from the orb wall.
- Flat footprint is 121 x 123 mm. Tip angles (solid body): front 34°, side 26°, back 19°.
- Drawing: `drawings/AL00024_section_drawing.png`

## Source
`source/cove_d.py` traces the side silhouette from the reference photo and builds the body as an SDF with marching cubes. `source/build.py` scales it to 97% and cuts the chamber, lip, recess and groove; it also builds the orb and spacer. `make_3mf_plates.py` (from dads-badge/source) builds the plates from `spec.json`.
