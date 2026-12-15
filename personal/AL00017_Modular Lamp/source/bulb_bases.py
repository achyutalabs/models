# AL00017 B22 BULB base family (same shell/collar as COB, taller; 4.5 mm cable U-slot + strain-relief posts): ribbed shell + Ø70 twist-lock collar + bottom plate
import numpy as np, trimesh, os, sys
from manifold3d import Manifold, CrossSection, Mesh
sys.path.insert(0,os.path.dirname(__file__))
from shapes import revolve, cr
from bases3 import N, H
from coupon import cyl, tube, rev, sector_box, female_bayonet, lugs, SEG
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
CW=4.5; PIN_A=(90,210,330); TURN=25; WALL=2.4; LEDGE_W=7; LEDGE_T=5; COLLAR=22
def to_man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def to_tri(m):
    me=m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts))
def save(m,name):
    t=to_tri(m); t.export(f'{OUT}/{name}.stl'); print(name,np.round(t.extents,1),'wt',t.is_watertight,'vol',round(t.volume/1000,1),'cm3'); return t
def base(shape,h):
    pts=[(min(r,43) if z*h>h-15 and r>0 else r,z*h) for r,z in N[shape]]
    prof=cr(pts); foot=max(r for r,z in pts if z==0)
    outer=to_man(revolve(pts))
    poly=[(r,z) for r,z in prof]
    inner=CrossSection([poly]).offset(-WALL,join_type=CrossSection.JoinType if False else None) if False else None
    cs=CrossSection([poly]).offset(-WALL)
    inner=cs.revolve(SEG)
    body=outer-inner
    body-=cyl(h+2,12,-1)   # remove offset core on the axis
    # open the bottom, keep a screw ledge
    body-=cyl(LEDGE_T+3,foot-WALL-LEDGE_W,-1)
    body+=tube(LEDGE_T,foot-1.2,foot-WALL-LEDGE_W,0)^outer
    # 45 deg support cone under the top deck, then the collar bore
    rin=max(r for r,z in prof if z>h-WALL-1)
    fil=rev([(29,h-WALL),(foot+6,h-WALL-(foot+6-29)),(foot+6,h),(29,h)])^outer   # 45 deg cone grows INWARD from the shell wall up to the deck (old one started as a floating ring at r29)
    body+=fil
    body-=cyl(h+5,29,h-60)
    # collar
    col=tube(COLLAR,35,29,h)-rev([(35.01,h+COLLAR-2),(36,h+COLLAR-2),(36,h+COLLAR+1),(33,h+COLLAR+1),(33,h+COLLAR+.01)])
    L=h+COLLAR-5   # holder ledge: top 3 mm below collar top, 45 deg underside
    col+=rev([(26,L),(29,L-3),(29,L+2),(26,L+2)])
    body+=col
    from keys import ledge_notches
    body-=ledge_notches(h+COLLAR-3)   # anti-twist key notches
    from keys import bayonet_slots
    sl,bump=bayonet_slots(h+COLLAR); body=body-sl+bump   # twist-lock L-slots for the shade pins
    # USB cable U-slot at the rear (-y) foot
    body-=Manifold.cube((CW,40,7)).translate((-CW/2,-foot-10,-1))   # cable U-slot, open at the bottom edge
    body-=cyl(9,3.5,-1).translate((0,0,0)) if False else Manifold()
    # TWIST-LOCK bottom plate (no screws): 3 L-slots in the inner wall of the foot ledge, 3 pins on spigot segments of the plate.
    # assembled frame: base foot at z=0, plate disc z -3..0. Locked pins at 90/210/330 deg; insert at +25 deg, turn -25 (same sense as the shade).
    ri=foot-WALL-LEDGE_W            # ledge inner radius
    for a in PIN_A:
        body-=sector_box(ri-0.2,ri+1.8,-1,3.4,a+TURN-6,a+TURN+6)        # vertical entry, open at the bottom
        body-=sector_box(ri-0.2,ri+1.8,1.2,3.4,a-6,a+TURN+6)            # horizontal leg (pin turns from a+TURN to a)
        body+=sector_box(ri+1.1,ri+1.9,1.2,3.4,a+11.5,a+13)              # click bump: pin (outer r ri+1.4) presses 0.3 past it
    # bottom plate (plate frame: disc z0..3, its top = base z0)
    pl=cyl(3,foot-1.5,0)
    for a in PIN_A:
        pl+=sector_box(ri-2.4,ri-0.2,3,3+4.6,a-15,a+15)                  # spigot segment inside the ledge hole (0.2/side, proven gap)
        pl+=sector_box(ri-0.6,ri+1.4,3+1.5,3+3.0,a-4,a+4)                # pin
    pl-=Manifold.cube((CW,20,5)).translate((-CW/2,-foot-5,-1))   # cable notch at -y (locked pose)
    # strain relief: cable weaves round 3 posts (S-path) before reaching the slot
    yb=-(foot-WALL-LEDGE_W-8)
    for x,y in ((-6,yb),(6,yb+14),(-6,yb+28)):
        pl+=cyl(9,3.0,3).translate((x,y,0))
    pl+= tube(1.2,22,20.5,3)                                                  # locating ring for steel washers (Ø40)
    body=body.trim_by_plane((0,0,1),0.0)   # flat foot: trim spline undershoot below z=0
    return body,pl,foot
if __name__=='__main__':
    for k in ['Bun','Column','Flare','Twin']:
        h=H['bulb'][k]; b,p,foot=base(k,h)
        save(b,f'B22_base_{k}'); save(p,f'B22_bottom_plate_{k}')
