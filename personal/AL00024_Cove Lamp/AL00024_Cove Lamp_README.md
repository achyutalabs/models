# AL00024 Cove Lamp

A shell-shaped table lamp: a sculpted body curls over a ribbed, glowing orb shade.

> **Design credit and use:** the shape copies **"The Cove Lamp" by Vesse Studios** (vesse.studios). This model is for **personal use only**. Do not sell it, or prints of it.

## Size
- 151 W x 170 D x 248 mm tall. This is the traced reference at 97%, so it fits the P1S's 256 mm height limit.
- Orb shade is Ø106.7, with a Ø64 top opening and a Ø68/Ø63 skirt at the bottom.

## Parts (one 3MF with 3 plates: `AL00024_Cove Lamp.3mf`)
| Plate | Part | Colour | Approx. filament | Notes |
|---|---|---|---|---|
| 1 | Body | Sky blue | ~620 g | **Tree supports** under the hood and cove roof only. 3 walls, 10-15 % gyroid. Fuzzy Skin = Contour (thickness 0.3, point distance 0.8) for the sand look. |
| 2 | Orb shade | Pink | ~48 g | Prints upright on its skirt, **no supports**. The steepest overhang is 50°, at the openings. Use 0.12-0.16 mm layers and slow overhangs. |
| 3 | Wide B22 cup + spacer | Sky blue | ~95 g | This is the proven "B22 cup (final)" from AL00017 (ribs Ø35.4, guide Ø32.4, 4 mm cable slot), with its key tabs removed and a Ø66 rim added. It prints disc-down. The spacer prints upright. No supports. |

PLA+: set 220-225 °C, or use a PLA+ profile. Don't use Generic PLA temps.

## Bought parts (same as AL00017, already measured)
- Goldmedal B22 pendant holder, pre-wired 5 m cable. Measured: sleeve Ø32 x 27, red ring Ø35.3-35.5 x 1.5, body Ø32 x 23.
- B22 A60 LED bulb, 104.2 long, Ø59. Ring top to bulb top is 119 mm.
- **Use an LED bulb of 7 W or less, warm white. Never use incandescent.** The bulb top sits 22 mm under the PLA hood.

## How it goes together (everything goes in from underneath; the plug never passes a hole)
The hood is directly over the orb, so neither the bulb nor the orb can be lifted straight up. That's why the light goes in from below.
1. Put the orb in first: tilt it in from the front and drop its skirt into the Ø69 recess. To take it out, lift it about 6 mm and slide it forward, with the bulb removed.
2. Outside the lamp, slide the cable sideways into the cup's slot. Seat the holder in the cup with the red ring in the pocket, then push and twist the bulb into the holder.
3. Lay the lamp on its back. Push the bulb, holder and cup up through the Ø66.4 chamber, the Ø63 lip and the orb's Ø63 skirt. The bulb has 2 mm per side of clearance. Stop when the cup rim hits the lip.
4. Lay the cable in the 5 x 5 underside groove, which runs out the back.
5. Push the spacer in, with its slot over the cable. It stands on the table and holds the cup up. Stand the lamp up.
6. To change the bulb, tip the lamp, pull out the spacer, then slide the bulb, holder and cup down and out.

## Triple check (2026-12-17): `AL00024_triple_check.txt`, made by `source/verify.py`
- Pass 1 checks the numbers by hand. Pass 2 measures every hole, skirt, height and overhang in the STL files by slicing. Pass 3 is a collision test of the full assembly, with oversized bulb and holder shapes, insertion from below and orb removal.
- Result: 61 checks, 0 problems. The only overlaps are the intended crush bumps: 0.1 mm on the cup, 0.2 mm on the spacer.
- Stability, using estimated printed mass: front 33°, back 26°, side 29°. The flat footprint is 121 x 123 mm.

## Source
- `source/cove_d.py` traces the side silhouette from the reference photo and builds the body with an SDF and marching cubes.
- `source/build.py` scales it to 97% and cuts the chamber, lip, recess and groove. It also builds the orb, the spacer and the wide cup.
- `make_3mf_plates.py` (from dads-badge/source) builds the plates from `spec.json`.

## Fit test first (about 1.5 h, ~80 g): `fit-test/AL00024_Cove Lamp_fit test.3mf`
- **T1, body coupon (blue):** the real chamber Ø66.4, lip Ø63, passage, Ø69 recess and 5 x 5 groove, cut at the same sizes as the body.
- **T2, orb skirt ring (pink):** the bottom 10 mm of the orb.
- **T3, short spacer (blue):** the first 12 mm of the spacer.
- **Wide B22 cup:** the real part, which you can keep and use.

Check these:
1. The holder sits in the cup with the red ring in the pocket.
2. With the bulb in the holder, the cup slides up into T1 from below and stops on the lip, and the bulb passes through the lip.
3. T3 pushes into T1 snugly.
4. T2 drops into T1's recess from the top.
5. The cable lies flat in the groove.

If all five pass, print the full body.
