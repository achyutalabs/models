# AL00017 dimension check (2026-12-15, from the STL models, script source/check_all.py)

| Interface | Design | Clearance / result |
|---|---|---|
| Collar bore / cup + disc OD | Ø58.0 / Ø57.5 | 0.25 mm per side (0.3 mm sideways shift collides) |
| Ledge | top 3 mm below collar top, opening Ø52 | cup/disc sits on it, disc top 1.4 mm below collar top |
| Anti-twist keys | 3 notches 6.4 wide x 2 deep / tabs 5.6 x 2 x 1.7 at 90/210/330° | 0.4 mm play, 1-2° rotation then blocked |
| Holder red body / cup pocket | Ø35.3-35.5 x 25 / Ø36.4 x 25.5, 3 ribs to Ø35.4 | ribs touch Ø35.5, Ø35.3 slides in; 0.5 mm under the red body |
| Holder white sleeve | Ø32 x 27 | sticks out of the cup, top 25.6 mm above collar top |
| Cable | Ø9 hole + 9 mm side slot in cup floor | cable slides in sideways |
| Shade skirt / collar OD | Ø70.8 / Ø70.0 | 0.4 mm per side |
| Seat cone / collar chamfer | both 45° | shade rests on cone, centred |
| Twist-lock pins / L-slots | 3 pins 8° x 1.6 tall x 1.2 deep / slot 12° entry, 2.2 tall, 25° turn, click bump at 18° | drops in free at 0°, clicks at ~18°, locked at 25°: lifting 0.4 mm is blocked |
| Fit-test M1 vs real base collars | top 10 mm | identical slices in all 4 COB bases |
| Shade vs COB bases (16 combos) | | no clash, rests on the collar only |
| Bed size 256 | largest Bloom Ø183 | all parts fit, all STLs watertight |

## Bulb headroom (B22, sleeve top 25.6 above collar top)
| Shade | A60 bulb (Ø60 x ~108) | G45 golf bulb (Ø45 x ~78) |
|---|---|---|
| Bloom | does NOT fit (hits the shade, pokes 26 mm out the vent) | fits, top 5 mm below vent |
| Stack | fits, 28 mm below vent, ≥10 mm side gap | fits |
| Tier | touches vent level: no | fits, 31 mm below vent |
| Dome | touches vent level: no | fits, 31 mm below vent |

## Open items
- B22 cup clashes inside the short COB Flare base: irrelevant for COB (uses the disc), but the bulb Flare base must leave room for the 27 mm cup.
- Bulb bases not built yet.
