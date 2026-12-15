import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev
from cob_bases import save
from manifold3d import Manifold
t=1.6; Z=1.6   # assembled frame: M1 top z10, M1 outer wall r35 from z1.2 to 8, flange r40 z0-1.2
cone=rev([(31,12),(35,8),(42,1),(42,1+t),(35,8+t),(31,12+t)])
cone=cone^cyl(30,50,Z)
skirt=tube(7.6-Z+0.6,37.2,35.4,Z)-rev([(35.4,8.2),(40,3.6),(40,20),(35.4,20)])  # 0.4/side over Ø70, ends under the cone
m=(cone+skirt).translate((0,0,-Z))
save(m,'M2_shade_seat_cone_v2')
