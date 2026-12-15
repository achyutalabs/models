import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev
from cob_bases import save
from manifold3d import Manifold
# collar top only: 10 mm tall, 1.6 wall at outside, 45 chamfer + holder ledge, small flange to stand on
C=10
col=tube(1.2,40,29,0)+tube(C,35,33.4,0)+tube(C,30.6,29,0)        # outer + inner skins
col+=tube(1.2,35,29,C-1.2)                                          # top cap joins skins
col-=rev([(35.01,C-2),(36,C-2),(36,C+1),(33,C+1),(33,C+.01)])       # 45 chamfer
L=C-5; col+=rev([(26,L),(29,L-3),(29,L+2),(26,L+2)])               # ledge 3 mm below top
save(col,'M1_collar_top')
# shade seat: cone band only
t=1.6
save(rev([(31,29),(35,25),(42,18),(42,18+t),(35,25+t),(31,29+t)]),'M2_shade_seat_cone')
# B22 grip: ring disc + finger sleeve
g=tube(1.6,28.8,15.6,0)+tube(9.5,17.6,15.9,0)
for a in range(0,360,60): g-=Manifold.cube((1.6,6,8)).translate((-0.8,14,3.5)).rotate((0,0,a))
g+=tube(1.2,16.3,15.6,8.3); g-=cyl(14,15.6,-1)
save(g,'M3_B22_grip_32mm')
# COB: thin ring disc with pocket lip
d=tube(1.6,28.8,15.3,0)+tube(0.8,15.3,14,0)-Manifold.cube((32,6,5)).translate((0,-3,-1))
save(d,'M4_COB_disc_30mm')
