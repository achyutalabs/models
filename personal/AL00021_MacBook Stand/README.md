# AL00021 MacBook Stand (own design) - v4 universal Swoop riser (lightened)

## v4 changes (2026-12-17)
- 130 mm wide (was 150). 4 slot windows in the rear foot, 3 in the rest arm; ends pointed at 45 deg in the print direction, so no bridges or supports. Solid side rails 24 mm carry the bumpers and felt.
- Full logo 110 x 23 mm on the front foot; rear icon removed.
- Solid volume 545 cm3 (v3 723). Expected ~280 g and ~4.5 h at 0.24 Draft, 3 walls, 15 % adaptive cubic (v3 sliced at 357 g / 5h39m).
- Re-verified (mockups/verify_v4.txt): fit and tilt unchanged, tipping 3.8-4.8 N, arm stress 5.4 MPa counting only the rails (PLA ~40).
- Felt: put the felt strips on the arm's two side rails.


Learned from: Yohann wood stand (web page), MakerWorld ergonomic riser, X laptop stand, Impossible laptop stand v2 (Maruthi's uploaded files).

## B "Swoop" riser v3, UNIVERSAL (recommended) - 3mf/Swoop_universal.3mf
- One stand for every MacBook Air and Pro. The laptop lies on a 205 mm rest arm (felt-covered) at 20 deg, front face against a padded front wall. Same tilt for every Mac.
- Why v3: v2 held the laptop only in a short cradle; the centre of mass (138-207 mm back from the front) sat far behind the 46 mm finger, so thin Macs rotated 7-16 deg and the top lip had to hold 25-53 N right next to the trackpad. v3 fixes both.
- Pocket fits up to 16.8 mm (Pro 16) + 1 mm felt top/bottom/front + 0.6 mm fit. Top lip reaches 2.5 mm (trackpad measured at 4.4-4.6 mm). Lip carries ~0 N in normal use (only a safety stop).
- 250 x 139 x 150 mm, ~450 g at 4 walls / 15 %. Print ON ITS SIDE as placed (fits the 256 mm bed), no supports. PLA+ 220-225 C.
- Verified in source/verify_swoop.py for 7 Mac families (output in mockups/verify_v3.txt): no contact, ~1 mm felt room, arm stress 1.7 MPa vs ~40 MPa PLA, the whole stand only tips back if the screen top is pushed with more than ~4-5 N (a laptop alone on a desk tips at ~6 N).
- Assumptions (Apple publishes none): lid is 30-40 % of laptop mass, lid opened 90-135 deg, rubber feet are outside the central 150 mm.
- Logo: FULL Achyuta Labs horizontal logo (icon + achyuta + LABS), 120 x 25 mm, debossed 0.8 mm into the top of the front foot, reads upright from your seat, visible under the laptop. Small icon also on the rear foot.
- Felt: 1 mm self-adhesive felt on the arm, front wall and under the lip. 4 recesses for 10 mm bumpers.
- Older versions: 3mf/old (v1 per-model, v2 short-cradle universal: do not print v2).

## A "Lean" (Yohann-style vertical)
- Upright print, 219 x 160 x 70 mm, 70 deg lean, 18 mm slot (fits up to 16.8 mm). Plate 2 = optional TPU pad strips (or use felt).
- Heavy (~1080 cm3 solid); needs lightening in v2.

Source: source/swoop_profile.py (profile, all parameters at the top) -> source/build_swoop.py (STL). Lean: source/macbook_stand.scad.
