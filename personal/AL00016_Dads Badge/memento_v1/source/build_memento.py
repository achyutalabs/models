# AL00016 memento: black rim disc (holds the 100 mm badge), black stand, blank text strip.
import numpy as np, trimesh, manifold3d as mf
def M(m): return trimesh.Trimesh(*[np.asarray(a) for a in (m.to_mesh().vert_properties[:,:3], m.to_mesh().tri_verts)])
cyl=lambda r,h,n=256: mf.Manifold.cylinder(h,r,r,n)
def box(x0,y0,z0,x1,y1,z1): return mf.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rbox(w,d,h,r,z0=0):  # rounded vertical edges, centred in x/y
    cs=mf.CrossSection.square([w-2*r,d-2*r],center=True).offset(r,mf.JoinType.Round,quality=48)
    return mf.Manifold.extrude(cs,h).translate([0,0,z0])
CL=0.2
# ---- rim disc: 120 dia, 8 thick, pocket for the badge (100 dia, 2.0 base) ----
RD,T=60.0,8.0
rim=cyl(RD,T)
ch=mf.Manifold.cylinder(1.0,RD,RD+1.0,256).translate([0,0,T-1.0])     # 1 mm chamfer on front edge
rim=rim-(mf.Manifold.cylinder(1.01,RD+1.0,RD+1.0,256).translate([0,0,T-1.0])-mf.Manifold.cylinder(1.0,RD,RD-1.0,256).translate([0,0,T-1.0]))
rim=rim-cyl(50.0+CL,2.2).translate([0,0,T-2.2])                    # pocket: badge base sits 0.2 below face
lip=cyl(54.0,1.0)-cyl(51.6,1.0); rim=rim+lip.translate([0,0,T])       # raised frame ring
# ---- stand (z up, y = depth, front at -y) ----
st=rbox(130,70,10,3)+rbox(116,60,38,2,10)+rbox(70,40,8,2,48)+rbox(32,16,10,1.5,56)
# plaque recess on the front face of the main block: 106 x 30, 1.6 deep
st=st-box(-53-CL,-30-0.01,14-CL,53+CL,-30+1.6,44+CL)
# disc slot in the neck: disc profile (r 60 + clearance), 8.4 thick, disc bottom at z 60
DZ=60.0+RD
slot=mf.Manifold.cylinder(T+2*CL,RD+CL,RD+CL,512).rotate([90,0,0]).translate([0,(T+2*CL)/2,DZ])
st=st-slot
# ---- blank text strip: 106 x 30 x 1.6 (text goes on later) ----
strip=rbox(106,30,1.6,1.0)
for n,m in [('rim',rim),('stand',st),('strip',strip)]:
    t=M(m); t.export(f'AL00016_Memento_{n}_black.stl'); print(n,t.is_watertight,np.round(t.bounds,2).tolist(),round(t.volume/1000,1),'cm3')
