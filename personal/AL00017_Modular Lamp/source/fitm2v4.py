# M2 v4: twist-lock shade seat, skirt tightened to Ø70.4 (0.2/side over the Ø70 collar; 0.2/side proved snug on the B22 cup guide)
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev
from cob_bases import save
from keys import bayonet_pins
t=1.6; Z=1.6; RS=35.2
cone=rev([(31,12),(35,8),(42,1),(42,1+t),(35,8+t),(31,12+t)])
cone=cone^cyl(30,50,Z)
skirt=tube(7.6-Z+0.6,37.2,RS,Z)-rev([(RS,8.2),(40,3.6),(40,20),(RS,20)])
m=cone+skirt+bayonet_pins(10)
# 0.5 x45 chamfer on the skirt's inner bottom edge (that edge is on the bed: elephant foot would shrink it)
m-=rev([(RS-0.01,Z-1),(RS+0.5+1,Z-1),(RS-0.01,Z+0.5+0.01)])
save(m.translate((0,0,-Z)),'M2_shade_seat_v4_twistlock')
