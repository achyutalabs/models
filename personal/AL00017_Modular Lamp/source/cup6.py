# M3 v6 B22 cup, from Maruthi's photos: Goldmedal holder = white sleeve Ø32 x 27 (top), thin RED RING Ø35.3-35.5 (~3 tall),
# then white body ~Ø32 tapering to the cable (~25 long). The ring sits on a flat shoulder; ribs hold the ring and a lower guide holds the body.
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev,sector_box
from cob_bases import save
from keys import tabs
from manifold3d import Manifold
import numpy as np
R=28.8                     # disc Ø57.6 + 6 crush bumps to Ø58.3 (bore Ø58): snug, the C-slot lets it spring
T=3.0                      # disc 3 thick: fills the collar above the ledge, top flush with collar top (z=0)
RP=18.0                    # ring pocket Ø36.0, 3 ribs to Ø35.4
RG=16.45; GO=19.6; GL=6.6; RD=1.6   # ring 1.5 thick (measured) -> pocket 1.6 deep; body 23 below ring INCLUDING taper (straight ~9 from photo) -> guide grips 8 mm of the straight part   # lower guide bore Ø32.9 for the body, 10 long, its top = the flat shoulder for the ring
SLOT=9.0; SA=270           # full-height side slot for the cable, between the key tabs (90/210/330)
g=tube(T,R,RP,-T)
g+=tube(GL+T-RD,GO,RG,-T-GL)       # guide, its top face at -RD = flat ring shoulder
for a in range(0,360,60):
    g+=sector_box(R-0.2,29.15,-T,0,a+30-2,a+30+2)       # rim crush bumps (offset from the slot)
for a in (30,150,270+40):
    g+=sector_box(17.7,RP+0.2,-RD,0,a-3,a+3)              # ring crush ribs -> Ø35.4
for a in (60,180,330):
    g+=sector_box(16.05,RG+0.2,-T-GL,-RD,a-3,a+3)          # guide ribs -> Ø32.1 for the Ø32 body (snug)
g+=tabs(-T)
# full-height cable slot through disc + guide
g-=Manifold.cube((SLOT,40,40)).translate((-SLOT/2,0,-30)).rotate((0,0,SA-90))
# 0.4 chamfer on the top rim (prints on the bed)
g-=rev([(R-0.4,1),(29.6,1),(29.6,-1.4),(R,-0.4),(R-0.4,0.01)])
save(g.rotate((180,0,0)),'M3_B22_cup_v6')   # print upside down: disc top on the bed
# COB disc v5: same snug rim bumps
d=tube(1.6,R,15.3,0)+tube(0.8,15.3,14,0)
for a in range(0,360,60): d+=sector_box(R-0.2,29.15,0,1.6,a+30-2,a+30+2)
d-=Manifold.cube((32,6,5)).translate((0,-3,-1))
d+=tabs(0.0)
d-=rev([(R-0.4,-1),(29.6,-1),(29.6,1.4),(R,0.4),(R-0.4,-0.01)])
save(d.rotate((180,0,0)),'M4_COB_disc_v5')
