# M3 v4: B22 cup for Goldmedal holder. White sleeve Ø32 x 27 (up, takes the bulb), red body Ø35.3-35.5 x 25 (down, cable out of its bottom centre)
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev
from cob_bases import save
from manifold3d import Manifold
R=28.75                    # disc Ø57.5 on the M1 ledge
RI=18.2; RO=RI+1.6         # cup Ø36.4 inside for the Ø35.5 red body
D=25.5; F=1.6              # pocket depth, floor
g=tube(1.6,R,RI,-1.6)                       # disc, top at z=0 (= white/red joint level)
g+=tube(D,RO,RI,-D)                         # cup wall
g+=cyl(F,RO,-D-F)                           # floor
for a in (0,120,240):                       # 3 crush ribs -> Ø35.4 (red body 35.3-35.5), stop rattle and twisting when the bulb is pushed in
    g+=Manifold.cube((2,0.6,D)).translate((-1,RI-0.5,-D)).rotate((0,0,a+60))
g-=cyl(F+2,4.5,-D-F-1)                       # Ø9 cable hole
g-=Manifold.cube((9,RO+2,14)).translate((-4.5,0,-D-F-1))   # slot from the hole out through the floor and 12 mm up the wall: slide the cable in from the side
ch=rev([(R-0.4,1),(R+1,1),(R+1,-1.4),(R,-0.4),(R-0.4,0.01)])   # 0.4 chamfer on the disc top = bed side
g-=ch
g=g.rotate((180,0,0))   # print upside down: disc on the bed, floor bridges at the top
save(g,'M3_B22_cup_v4')
