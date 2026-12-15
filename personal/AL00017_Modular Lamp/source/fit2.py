import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev
from cob_bases import save
from manifold3d import Manifold
h=3; C=22
col=cyl(3,40)+tube(C,35,29,h)-rev([(35.01,h+C-2),(36,h+C-2),(36,h+C+1),(33,h+C+1),(33,h+C+.01)])
L=h+C-5; col+=rev([(26,L),(29,L-3),(29,L+2),(26,L+2)])
save(col,'F1_base_top_collar_test')
t=2.3
save(rev([(31,29),(35,25),(50,10),(50,5),(51.6,5),(51.6,32),(50,32),(50,10+t),(35,25+t),(31,29+t)]),'F2_shade_seat_test')
g=cyl(3,28.8)+tube(9.5,18.6,15.9,0)-cyl(14,15.9,-1)
for a in range(0,360,60): g-=Manifold.cube((1.6,6,8)).translate((-0.8,14,3.5)).rotate((0,0,a))
g+=tube(1.2,16.3,15.6,8.3); g-=cyl(14,15.6,-1)
save(g,'F3_B22_grip_disc_32mm')
