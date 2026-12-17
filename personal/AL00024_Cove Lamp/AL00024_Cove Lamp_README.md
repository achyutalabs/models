# AL00024 Cove Lamp

A shell-shaped table lamp: a sculpted body curls over a ribbed, glowing orb shade.

> **Design credit and use:** the shape copies **"The Cove Lamp" by Vesse Studios** (vesse.studios). This model is for **personal use only**. Do not sell it, or prints of it.

## Size
- 151 W x 170 D x 248 mm tall. This is the traced reference at 97%, so it fits the P1S's 256 mm height limit.
- Orb shade is Ø106.7, with a Ø64 top opening and a Ø68/Ø63 skirt at the bottom.

## Parts (one 3MF with 3 plates: `AL00024_Cove Lamp.3mf`)
| Plate | Part | Colour | Approx. filament | Notes |
|---|---|---|---|---|
| 1 | Body | Sky blue | ~250-300 g (Lightning) | See *Body slicer settings* below. **Tree supports** under the hood only. |
| 2 | Orb shade | Pink | ~48 g | Prints upright on its skirt, **no supports**. The steepest overhang is 50°, at the openings. Use 0.12-0.16 mm layers and slow overhangs. |
| 3 | Wide B22 cup + spacer | Sky blue | ~95 g | This is the proven "B22 cup (final)" from AL00017 (ribs Ø35.4, guide Ø32.4, 4 mm cable slot), with its key tabs removed and a Ø66 rim added. It prints disc-down. The spacer prints upright. No supports. |

PLA+: set 220-225 °C, or use a PLA+ profile. Don't use Generic PLA temps.

## Bought parts (same as AL00017, already measured)
- Goldmedal B22 pendant holder, pre-wired 5 m cable. Measured: sleeve Ø32 x 27, red ring Ø35.3-35.5 x 1.5, body Ø32 x 23.
- B22 A60 LED bulb, 104.2 long, Ø59. Ring top to bulb top is 119 mm.
- **Bulb choice (2026-12-17): G45 golf B22 LED** (about Ø45 x 80), warm white, 5 W or less. It goes in the same way. The A60 still fits too: it sits 22 mm under the hood, so keep it to 7 W or less. Never use incandescent.
- G45 check, `AL00024_triple_check_G45.txt`: 61 OK, 0 problems. There is 8.5 mm per side through the Ø63 openings, 27 mm to the orb wall and 41 mm to the hood. The glass centre is 6 mm below the orb centre.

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

## Body slicer settings (Bambu Studio), updated 2026-12-17 after the prototype print
Process profile: "0.20mm Standard @BBL X1C" (Bambu Studio has no separate P1S profile here; it works on the P1S). For slicing, use **AL00024_Cove Lamp_LIGHT.3mf**: same dimensions, the body mesh is reduced to 150k triangles so Bambu does not hang. Your first slice came out at 640 g and 10 h; 454 g of that was 15 % sparse infill.
- Layer height **0.20 mm**. Add **Variable layer height > Adaptive > Smooth** on the body so the dome top gets thin layers. At 0.28 the dome showed stair-step rings.
- **Sparse infill: Lightning, 10 %.** Expect about 250-300 g and roughly 5.5-6 h (re-slice to confirm).
- Wall loops 3, top shell layers 5, bottom shell layers 4. Seam position **Back**.
- **Supports:** Tree (auto), threshold 30°, "On build plate only" **OFF** (some hood supports have to stand on the cove floor).
  - **Top interface layers 3**, interface spacing **0.2 mm**, top Z distance **0.2 mm**. The prototype used 0, and the hood underside came out droopy and stringy.
  - Supports and interface are both PLA (same filament as the body). No PETG interface: on this curved hood every layer would need an AMS swap, adding 1-2 h and purge waste.
  - Peel the supports slowly from the back of the cove toward the front lip, not by levering on the lip.
- Fuzzy Skin: Contour, thickness 0.3, point distance 0.8 (turn it off for quick test prints).
- Don't use 0 % infill: the inside ceiling of the dome would have nothing under it.
- The cove floor gets support marks, but the orb covers it once assembled.

## Overhang check (source/overhang.py, layer by layer at 0.2 mm)
- Hood underside (z 173-190): needs tree supports. This is the only big area.
- Lip under the cup (1.7 mm ring at z 45) and the roof of the cable groove (5 mm bridge): fine without supports.
- I also tried a hollow model (source/hollow.py: 2 mm shell with self-supporting 45° inside ceilings). It checked fine, but it would print at about 500 g, which is heavier than Lightning infill, so the solid file plus Lightning is the recommended way.

## 50 % shape prototype (prototype-50pct/)
- A body and orb at half size, with no hardware: 76 x 85 x 124 mm. It is about 320 cm³ modelled, so about 40-60 g with Lightning infill.
- Use the same settings as the body, with tree supports under the hood.
- It lets you check the look, the hood overhang and Fuzzy Skin before the full print. The orb wall stays 1.2 mm, so it is printable at this size.
