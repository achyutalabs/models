# AL00026 Bubble Pill Lamp

Maruthi's own concept (made with ChatGPT), converted into a printable B22 table lamp: a matte capsule shade,
a thin ring, and a squat, vertically ribbed dome base. **v2 (2026-12-19):** the top is the same Open Horn insert as the
AL00025 Bubble Tripod (identical part), the shade wall is 1.6 mm, and the bottom plate has a stand under the B22 holder. Everything for this lamp is in this folder.

**Size:** Ø143 × 310 mm overall. Shade Ø140 × 212.5 (cut at the Ø108 horn rim), horn flange 2.1, base Ø143 × 80, ring Ø81 × 12, bottom plate 3 mm.

## Print (PLA+ at 220-225 °C, no supports, 0.2 mm layers)
| File | Plate | Filament |
|---|---|---|
| `AL00026_Bubble Pill Lamp_base + plate + cup.3mf` | 1: base, 2 parts: body (slot 1) + ring band (slot 2) | base colour, then ONE change to the ring colour at z = 80 mm |
| | 2: twist-lock bottom plate with holder stand + B22 cup | base colour |
| `AL00026_Bubble Pill Lamp_shade + horn top (white).3mf` | 3: shade, 4: horn top (flange on the bed) | white |
| `AL00026_Bubble Pill Lamp (all plates).3mf` | all 4 plates in one file | |

The horn top is the same STL as the Bubble Tripod's, so one horn fits either lamp.

The 3MFs load as geometry only, so set these in Bambu Studio (X1C process profile is fine):
- **Base:** 3 walls, 15 % infill. The ring band is a separate part of the same object. Give it your ring filament. It is whole layers, so there's only one AMS swap. The collar above the ring is hidden under the shade.
- **Shade:** 4 walls (the wall is 1.6 mm per layer), 0 % infill. For the matte stucco look, turn on Fuzzy Skin with *Outside walls* only, thickness 0.2 and point distance 0.4. Using *Outside walls* keeps the skirt and pins inside it exact. The steepest overhang is 50°. The rim is cut flat at Ø108 for the horn.
- **Horn top:** print it flange down, with 3 walls. It needs no supports (same settings as AL00025).
- **Plate + cup:** standard settings. The cup is already upside down (its top face is on the bed).

Colourways from the concept, using your filaments: **Bubble Gum** pink base, **Sky Blue** base, **Forest Green** (Bambu green) base,
all with a white shade. Choco Butter needs brown filament, and a cream shade needs cream. The default ring filament is black. White works too,
and silk silver would get closest to the metal look in the concept.

## Bought parts (same as AL00017 Lamp 1)
- Goldmedal B22 pendant holder, pre-wired, with a 3.5-4 mm cable
- B22 LED bulb, 9 W or less (yours: Ø59 × 104.2, top 119 mm above the red ring). The bulb top sits 49 mm below the horn's tube, with 39 mm of side clearance. Air leaves through the Ø60 open throat and 36 slits (about 4,700 mm²).
- Optional: steel washers on the plate's Ø40 ring for extra weight

## Assembly (no screws, and the plug never goes through a hole)
1. With the bottom plate off, push the holder up from inside the base and out through the collar.
2. Slide the B22 cup onto the cable sideways (4 mm slot), drop it into the collar and pull the holder down into it. Its red ring sits flush with the collar top.
3. Lay the cable into the 4.5 mm slot at the back of the foot from below, and weave it round the 3 posts on the plate.
4. Fit the plate (pins into the 3 gaps) with the cable in the stand's 5 mm slot, and turn it 25° until it clicks. The stand stops 0.2 mm under the holder tip, so pushing the bulb in can't slide the holder down (the fix for the Cove print).
5. Fit the bulb. Lower the shade straight over the bulb, then turn it 25° clockwise until it clicks. Drop the horn into the top.

The interfaces are the proven AL00017 parts: collar M1 v3 (Ø70, bore Ø58, twist-lock slots), the B22 cup (final),
the Ø70.4 shade skirt with 3 pins, and the twist-lock bottom plate. The shade's weight rests on the 45° collar chamfer, and the shade floor
sits 0.5 mm above the ring.

## Checks
`AL00026_Bubble Pill Lamp_triple_check.txt` has 38 OK and 0 problems: hand maths, measurements sliced from the STLs, and assembly collision and
insertion sweeps (shade drop and twist, horn drop and seat, bulb clearance, holder through the deck, holder blocked by the stand, plate lock and twist with the stand, tip angle about 25°).
The holder-tip height uses your caliper reading (23 mm below the red ring, including the taper). The v1 open-top files are in `old/`. A floating-layer scan
(`source/check_floating.py`) found only the small proven slot and pin bridges.

`drawings/` has a cut-through sliced from the print files, an exploded view, a render and the mockup sheet. `source/` holds the scripts
(`python3 build.py <out>` rebuilds all the STLs, and `verify.py <stl dir>` re-runs the checks).
