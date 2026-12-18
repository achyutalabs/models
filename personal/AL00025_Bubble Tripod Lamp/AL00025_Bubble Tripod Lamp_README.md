# AL00025 Bubble Tripod Lamp

Maruthi's own concept (ChatGPT image, "Bubble Tripod - playful balance"), turned into a printable lamp.
A white globe with a wide horn-shaped vented top sits on a ribbed ball base that stands on 3 ribbed ball feet.

Size: 285 mm tall standing on its bumpers, 195 mm wide (feet), globe Ø156, base Ø146.

## Light
- Normal A60 B22 LED bulb, **9 W or less** (bulb glass is 13 mm from the horn).
- Goldmedal B22 pendant holder (the one already measured for Lamp 1) in the **proven Lamp 1 B22 cup** (no-tabs version).
- If you change the holder later, only the cup changes. The base collar is the same Ø58 Lamp 1 collar.

## Files
- `AL00025_Bubble Tripod Lamp.3mf`: 4 plates, already in print orientation.
  1. Globe (white)
  2. Base (colour)
  3. Feet x3 + pins x6 + screw cover caps x3 (colour)
  4. Horn insert (white) + ring sleeve (slot 3, black by default) + bottom plate with white logo inlay + B22 cup
- `stl/`: the same parts as single STLs, also in print orientation.
- `drawings/`: exploded view with assembly steps, a section through the cable exit, and the foot joint detail (screw, insert, cap, bumper).
- `AL00025_triple_check.txt`: 81 checks (hand maths, STL measurements, collision and insertion tests, floating layers, stability). All pass.
- `source/`: build.py (all geometry), verify.py (the checks), export.py, make_3mf_plates.py.

## Print notes (Bambu P1S, X1C process profile)
- PLA+ at 220-225 °C, or a PLA+ profile (Generic PLA bonds too weakly).
- No supports on any part.
- **Globe:** prints on its 2 mm neck ring, so add a brim (5 mm). Use 3 walls (1.2 mm), 0.16 mm layers, and slow outer walls for the 52° lower curve. Use white for an even glow.
- **Horn:** flange down on the bed. Its 36 slits and the open Ø60 throat let hot air out (about 5050 mm²).
- **Base:** prints upright from its bottom ring. There is one 8 mm bridge under the top deck, and normal bridging handles it.
- **Feet:** joint face down. Print 3. The screw counterbore is vertical in this position, so it needs no support.
- **Screw cover caps:** flat end down. Print 3. They are tiny, so use a brim or print them with the feet.
- **Base:** the 3 insert bosses inside have vertical walls down to the shell, so they print without supports.
- **Bottom plate:** the logo is a 0.6 mm inlay on the bed side. Print it in white (slot 1) for contrast.

## Assembly
1. Feet, no glue:
   - Melt an M3 heat-set insert into each of the 3 bosses on the base lands with a soldering iron (about 220 °C), straight along the hole, until it is flush.
   - Push 2 pins into each land. Put the foot on the pins (ribs vertical).
   - From the outside of the foot, put an M3x16 socket screw down the counterbore and tighten it with a 2.5 mm hex key. Snug only: do not crush the PLA.
   - Push the ribbed cover cap into the counterbore so it sits flush with the foot.
   - Stick a self-adhesive silicone bumper (Ø12-12.7, about 2.5-3.5 mm tall) into the round recess under each foot. This stops the lamp sliding.
2. Drop the B22 cup into the collar from the top.
3. From below, push the holder up into the cup and slide its cable into the cup's 4 mm slot. The plug never has to pass through a hole.
4. Lead the cable between the 3 posts on the plate and out through the 4.5 mm slot at the back-left (150°). Twist the bottom plate on (25° turn).
5. Fit the bulb and slide the ring sleeve over the base lip.
6. Lower the globe into the ring (its neck sits on the deck), then drop the horn into the globe top.

To change the bulb, lift the globe straight off. To change the holder, twist the plate off and pull the holder down.

## Key fits (all 0.5 mm per side unless noted)
- Globe neck Ø77 in the base lip (Ø78).
- Ring: lower part Ø83 over the base lip (Ø82), upper part Ø78 over the globe neck (Ø77). Ring sleeve is 16 mm tall (z133-149).
- Horn spigot Ø104 in the globe rim (inner Ø105.3), 0.64 mm per side.
- Bottom plate spigots: 0.2 mm per side, the same twist-lock as the Lamp 1 Column base.
- Feet: M3 heat-set insert hole Ø4.2 x 8 deep in a Ø22 boss. M3 clearance Ø3.4, then a Ø6.6 counterbore. The screw head sits 10 mm above the joint face, so an M3x16 screw goes 6 mm into the insert.
- Feet pins Ø5 in Ø5.5 holes stop the foot turning (no glue).
- Bumper recess Ø13 x 1 deep in a Ø24 flat pad under each foot.

## Hardware to buy
- 3x M3 brass heat-set inserts, 4-5.7 mm long, made for a Ø4.0-4.2 hole. Check your insert's hole size: the hole is the INS_HOLE value in source/build.py.
- 3x M3x16 socket head screws (Ø5.5 head).
- 3x self-adhesive silicone bumpers, Ø12-12.7.
- A 2.5 mm hex key, and a soldering iron for the inserts.

Stability: about 590 g. It tips only past about 23°. On the silicone bumpers it grips the table instead of sliding on bare PLA.
