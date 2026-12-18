# AL00017 fit-test coupon: interfaces A, B, C + cartridge holder plates
import numpy as np, trimesh, os, sys
from manifold3d import Manifold, CrossSection
SEG=128
def cyl(h,r,z=0): return Manifold.cylinder(h,r,r,SEG).translate((0,0,z))
def tube(h,ro,ri,z=0): return cyl(h,ro,z)-cyl(h+2,ri,z-1)
def rev(pts): return CrossSection([pts]).revolve(SEG)
def sector_box(r0,r1,z0,z1,a0,a1,step=3):
    # annular sector solid between angles a0..a1 (deg)
    angs=np.arange(a0,a1+1e-6,step) if a1-a0>step else np.array([a0,a1])
    outer=[(r1*np.cos(np.radians(a)),r1*np.sin(np.radians(a))) for a in angs]
    inner=[(r0*np.cos(np.radians(a)),r0*np.sin(np.radians(a))) for a in angs[::-1]]
    return CrossSection([outer+inner]).extrude(z1-z0).translate((0,0,z0))
def female_bayonet(body,r_bore,z_top,depth,lug_w_deg,turn=25,pocket_h=3.6,rad=2.6):
    for a in (0,180):
        body-=sector_box(r_bore-0.5,r_bore+rad,z_top-depth,z_top+1,a-lug_w_deg/2-1,a+lug_w_deg/2+1)
        body-=sector_box(r_bore-0.5,r_bore+rad,z_top-depth,z_top-depth+pocket_h,a-lug_w_deg/2-1,a+lug_w_deg/2+turn)
        # detent bump at end of turn
        body+=sector_box(r_bore+rad-0.8,r_bore+rad,z_top-depth,z_top-depth+pocket_h,a+lug_w_deg/2+turn-6,a+lug_w_deg/2+turn-4)
    return body
def lugs(r_out,z0,h,w_deg,rad=2.3):
    return sum((sector_box(r_out-0.5,r_out+rad,z0,z0+h,a-w_deg/2,a+w_deg/2) for a in (0,180)),Manifold())
def save(m,name):
    me=m.to_mesh(); t=trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts))
    t.export(f'{sys.argv[1]}/{name}.stl'); print(name,np.round(t.extents,1),'watertight',t.is_watertight)
if __name__=='__main__':
    OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
    # ---- Interface B collar (base top), coupon base disc
    collar=cyl(3,40)+tube(22,35,29,3)
    collar-=rev([(35.01,23),(36,23),(36,26),(33,26),(33,25.01)])          # 45 deg outer top chamfer
    collar=female_bayonet(collar,29,25,9,16)
    save(collar,'B1_collar_base_top')
    # ---- light cartridge: cup + flange with recess for swappable holder plates
    cart=tube(20,28.7,26.7,-20)+cyl(2,26.7,-20)-cyl(3,5,-21)               # cup with floor + wire hole
    cart+=tube(2.5,32,24,0)                                                 # flange sits on collar top
    cart-=tube(1.6,30.3,24.5,0.9)                                           # recess Ø60.6 x 1.6 for plates
    cart+=lugs(28.7,-8.6,3.0,16-0.8*2)
    save(cart.rotate((180,0,0)),'B2_cartridge_body')                        # print flange down
    def plate(hole=None,pocket=None,name=''):
        p=cyl(1.5,30.0)
        if hole: p-=cyl(4,hole/2,-1)
        if pocket: p-=cyl(1,pocket/2,0.8); p-=cyl(4,4,-1)
        save(p,name)
    plate(hole=40.5,name='B3_plate_E27_hole40.5')
    plate(hole=36.0,name='B4_plate_B22_hole36_CONFIRM')
    plate(pocket=30.6,name='B5_plate_COB30_pocket')
    # ---- shade seat ring: apex-up cone resting on collar chamfer, short wall
    t=2.3
    seat=rev([(31,29),(35,25),(50,10),(50,5),(51.6,5),(51.6,32),(50,32),(50,10+t),(35,25+t),(31,29+t)])
    save(seat,'B6_shade_seat_test')
    # ---- Interface A: puck socket + skin bottom ring
    puck=cyl(3,40)+tube(12,36,30,3); puck=female_bayonet(puck,30,15,9,16)
    save(puck,'A1_puck_socket')
    skin=tube(3,40,24,0)+tube(11,29.7,26,-11)+lugs(29.7,-8.6,3,14.4)
    save(skin.rotate((180,0,0)),'A2_skin_bottom_ring')
    # ---- Interface C: crown ring + cap
    crown=tube(2,32,22,0)+tube(3,23.5,22,-3)
    save(crown,'C1_crown_ring')
    cap=cyl(1.6,25)+tube(3,21.8,20.2,-3)
    save(cap.rotate((180,0,0)),'C2_crown_cap')
