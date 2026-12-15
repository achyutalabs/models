import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,lugs
from cob_bases import save
from manifold3d import Manifold
cart=tube(20,28.7,26.7,-20)+cyl(2,26.7,-20)-cyl(3,9,-21)      # Ø18 floor hole: USB-A plug passes
cart+=tube(2.5,32,24,0)-tube(1.6,30.3,24.5,0.9)
cart+=lugs(28.7,-8.6,3.0,14.4)
save(cart.rotate((180,0,0)),'COB_cartridge_body')
p=cyl(1.5,30.0)-cyl(1,15.3,0.8)-cyl(4,3,-1)-Manifold.cube((14,3,4)).translate((0,-1.5,-1))
save(p,'COB_plate_30mm_pocket')
save(cyl(1.5,30.0)-cyl(4,3,-1),'COB_plate_blank_for_your_holder')
