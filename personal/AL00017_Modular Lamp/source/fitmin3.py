import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev
from cob_bases import save
from manifold3d import Manifold
R=28.75   # Ø57.5 in the Ø58 bore: 0.25 mm per side (v2 Ø57.0 was loose, v1 Ø57.6 jammed)
ch=rev([(R-0.4,-1),(R+1,-1),(R+1,1.4),(R,0.4),(R-0.4,-0.01)])
BI=16.6   # Ø33.2 open bore: the holder slides in freely from either end, no stop lip
g=tube(1.6,R,BI,0)+tube(12,18.4,BI,0)
# grip bumps near the finger tips: Ø31.6, 45 deg lead-in both sides
g+=rev([(BI+0.1,8.0),(BI+0.1,11.6),(15.8,10.8),(15.8,8.8)])
for a in range(0,360,60): g-=Manifold.cube((1.6,6,10)).translate((-0.8,14,3.0)).rotate((0,0,a))
g-=ch
save(g,'M3_B22_grip_32mm_v3')
d=tube(1.6,R,15.3,0)+tube(0.8,15.3,14,0)-Manifold.cube((32,6,5)).translate((0,-3,-1)); d-=ch
save(d,'M4_COB_disc_30mm_v3')
# hole gauge: Ø32.4 / 32.8 / 33.2 / 33.6, 1-4 notches on the edge mark which is which
from manifold3d import Manifold as Mn
gz=Mn.cube((4*40,44,3)).translate((0,-22,0))
for i,dd in enumerate([32.4,32.8,33.2,33.6]):
    gz-=cyl(5,dd/2,-1).translate((20+40*i,0,0))
    for n in range(i+1): gz-=Mn.cube((1.5,3,5)).translate((20+40*i-6+n*3.5,19.5,-1))
save(gz.translate((-80,0,0)),'Gauge_holder_holes_32.4-33.6')
