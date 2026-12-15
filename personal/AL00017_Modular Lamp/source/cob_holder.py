import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,rev
from cob_bases import save
from manifold3d import Manifold
d=cyl(3,28.5)-cyl(2,15.3,1.2)-cyl(5,3,-1)-Manifold.cube((32,6,5)).translate((0,-3,-1))
d-=rev([(28.1,-1),(29.5,-1),(29.5,1.4),(28.5,0.4),(28.1,-0.01)])
save(d,'COB_holder_disc_30mm_optional')
