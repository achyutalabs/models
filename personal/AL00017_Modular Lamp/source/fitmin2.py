import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev
from cob_bases import save
from manifold3d import Manifold
R=28.5  # was 28.8: 0.5 mm per side clearance in the Ø58 bore
ch=rev([(R-0.4,-1),(R+1,-1),(R+1,1.4),(R,0.4),(R-0.4,-0.01)])  # 0.4 mm bottom chamfer vs elephant foot
g=tube(1.6,R,17.0,0)+tube(9.5,17.7,16.05,0)   # bore Ø32.1 all the way (disc hole was Ø31.2 = blocked the holder)
for a in range(0,360,60): g-=Manifold.cube((1.6,6,8)).translate((-0.8,14,3.5)).rotate((0,0,a))
g+=tube(1.2,16.3,15.0,8.3)   # top stop lip, Ø30 opening for the bulb; g-=ch
save(g,'M3_B22_grip_32mm_v2')
d=tube(1.6,R,15.3,0)+tube(0.8,15.3,14,0)-Manifold.cube((32,6,5)).translate((0,-3,-1)); d-=ch
save(d,'M4_COB_disc_30mm_v2')
