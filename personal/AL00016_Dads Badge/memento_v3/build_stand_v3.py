# AL00016 memento v2: one-piece rim (thin back + flared foot + D-stem + 2 lugs), stand with a quarter-turn bayonet socket, blank strip.
import numpy as np, trimesh, manifold3d as mf
CS=mf.CrossSection; Mf=mf.Manifold
def T(m):
    g=m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts))
def circ(r,n=256): return CS.circle(r,n)
def rect(x0,y0,x1,y1): return CS.square([x1-x0,y1-y0]).translate([x0,y0])
def box(x0,y0,z0,x1,y1,z1): return Mf.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rbox(w,d,h,r,z0=0): return Mf.extrude(CS.square([w-2*r,d-2*r],center=True).offset(r,mf.JoinType.Round,quality=48),h).translate([0,0,z0])
CL=0.2
# ================= RIM (print frame: back on bed z=0, face up, stem along -Y) =================
RO,RI,BACK,DEPTH=60.0,50.2,1.2,4.0        # badge pocket r 50.2 (badge 50.0), back 1.2, rim 4.0 deep
SR,SZ=8.0,2.0                              # stem radius, stem axis height (print z) -> D-stem, flat on bed
Y_NECK=-66.0                               # neck top (disc bottom is -60): 6 mm of stem/foot exposed
Y_END=-75.5                                # stem end (socket 10 deep + 0.5)
rim=Mf.extrude(circ(RO),DEPTH)-Mf.extrude(circ(RI),DEPTH).translate([0,0,BACK])
# foot: 2D fillet (closing R19) between the disc and the stem, only above the neck top
u=circ(RO)+rect(-SR,Y_END,SR,-50)
cl=u.offset(19,mf.JoinType.Round,quality=96).offset(-19,mf.JoinType.Round,quality=96)
foot2=(cl-circ(RO-0.01))^rect(-40,Y_NECK,40,-40)
# foot thickness: 10 at the stem, easing to the rim's 4 up the fillet
FT=10.0
foot=Mf.extrude(foot2,FT)
# chamfer the foot top: cut by a plane from z=FT at y=-62 to z=DEPTH at y=-50
pts=[(-62,FT),(-50,DEPTH),(-40,DEPTH),(-40,30),(-62,30)]   # in (y,z)
wedge=Mf.extrude(CS([pts]),100).rotate([90,0,90]).translate([-50,0,0])   # extrude along +X
foot=foot-wedge
# stem: cylinder axis along Y at z=SZ, from the disc (y=-55) to Y_END, clipped to z>=0 (flat on the bed)
stem=Mf.cylinder(Y_END*-1-55,SR,SR,128).rotate([90,0,0]).translate([0,-55,SZ])
stem=stem^box(-20,Y_END,0,20,-40,30)
# lugs on +-X, 3 mm out, 4 mm along the stem, sitting on the bed (z 0..4)
LUG_Y0,LUG_Y1=-74.5,-70.5
lugs=box(SR-1,LUG_Y0,0,SR+3,LUG_Y1,4)+box(-SR-3,LUG_Y0,0,-SR+1,LUG_Y1,4)
rimpart=rim+foot+stem+lugs
# ================= STAND (world: z up, front = -y) =================
import sys
PD,BD,SD=float(sys.argv[1]) if len(sys.argv)>1 else 70,float(sys.argv[2]) if len(sys.argv)>2 else 60,float(sys.argv[3]) if len(sys.argv)>3 else 40
st=rbox(130,PD,6,3)+rbox(116,BD,34,2,6)+rbox(70,SD,4,2,40)+rbox(34,34,10,2,44)   # plinth 0-6, block 6-40, step 40-44, neck 44-54
st=st-box(-53-CL,-BD/2-0.01,8-CL,53+CL,-BD/2+1.6,38+CL)                          # strip recess 106 x 30 on the block front
# hollow inside, open bottom, 45 deg hip roof so it prints without supports
W,WF,CEIL=2.0,3.6,38.0
x0,x1,y0,y1=-58+W,58-W,-BD/2+WF,BD/2-W
hw=(y1-y0)/2; ym=(y0+y1)/2; zw=CEIL-hw
low=box(x0,y0,-1,x1,y1,zw)
ridge=box(x0+hw,ym-0.05,CEIL-0.1,x1-hw,ym+0.05,CEIL)
cav=Mf.batch_hull([low,ridge])+rbox(130-2*W,PD-2*W,6-2.0+1,3-W,-1)   # plinth hollow too, 2 mm top
st=st-cav
NT=54.0                                   # neck top
BR=SR+0.25                                # bore
bore=Mf.cylinder(10.6,BR,BR,128).translate([0,0,NT-10.5])
GR=SR+3+0.4                               # groove outer radius
gz0,gz1=NT-10.0+0.3,NT-10.0+0.3+4.6      # groove z (lug sits at stem z 1..5 from the end) -> lugs world z: 44.5+1..5
# lug world z: stem end at NT-10 (+0.5 gap) ... lug from stem end +1.0 to +5.0
gz0=NT-10.0+0.5+1.0-0.3; gz1=gz0+4.6
def sector(r0,r1,a0,a1,z0,z1):
    a=np.radians(np.linspace(a0,a1,48))
    pts=[(r1*np.cos(t),r1*np.sin(t)) for t in a]+[(r0*np.cos(t),r0*np.sin(t)) for t in a[::-1]]
    return Mf.extrude(CS([pts]),z1-z0).translate([0,0,z0])
half=np.degrees(np.arctan2(2.3,SR))+2      # lug half-width in degrees + margin
groove=sector(BR-0.5,GR,-half,90+half,gz0,gz1)+sector(BR-0.5,GR,180-half,270+half,gz0,gz1)
notches=sector(BR-0.5,GR,90-half,90+half,gz0,NT+1)+sector(BR-0.5,GR,270-half,270+half,gz0,NT+1)
sock=bore+groove+notches
st=st-sock
# click bumps: small ribs on the groove's outer wall just before the locked position (0 and 180 deg)
for a in (0+half+6,180+half+6):
    rib=Mf.cylinder(gz1-gz0,0.7,0.7,24).translate([GR*np.cos(np.radians(a)),GR*np.sin(np.radians(a)),gz0])
    st=st+(rib^Mf.cylinder(gz1-gz0,GR,GR,128).translate([0,0,gz0]))
strip=rbox(106,30,1.6,1.0)
for n,m in [('stand',st)]:
    t=T(m); t.export(f'AL00016_Memento_v3_{n}_black.stl'); print(n,t.is_watertight,np.round(t.bounds,2).tolist(),round(t.volume/1000,1),'cm3')
