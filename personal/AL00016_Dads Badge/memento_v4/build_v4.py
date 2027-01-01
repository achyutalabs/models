# AL00016 memento v4 parametric builder (rim, stand, strip). usage: python3 build_v4.py '{"W":1.74,...}' outprefix
import numpy as np, trimesh, manifold3d as mf, json, sys
CS=mf.CrossSection; Mf=mf.Manifold
def T(m):
    g=m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts))
def circ(r,n=256): return CS.circle(r,n)
def rect(x0,y0,x1,y1): return CS.square([x1-x0,y1-y0]).translate([x0,y0])
def box(x0,y0,z0,x1,y1,z1): return Mf.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rbox(w,d,h,r,z0=0): return Mf.extrude(CS.square([w-2*r,d-2*r],center=True).offset(r,mf.JoinType.Round,quality=48),h).translate([0,0,z0])
P=dict(BACK=1.2,POCKET=2.8,W=2.0,WF=3.6,ROOF='hip',PD=60,BD=50,SD=36,PW=130,BW=116,SW=70,NS=34,PH=6,ST=1.6,CEIL=38.0)
P.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {})
out=sys.argv[2] if len(sys.argv)>2 else 'v4'
CL=0.2
# ---------- RIM (print frame: back on bed, face up, stem along -Y); stem/foot/lugs identical to v2/v3 ----------
RO,RI=60.0,50.2; BACK=P['BACK']; DEPTH=BACK+P['POCKET']
SR,SZ=8.0,2.0; Y_NECK=-66.0; Y_END=-75.5
rim=Mf.extrude(circ(RO),DEPTH)-Mf.extrude(circ(RI),DEPTH).translate([0,0,BACK])
u=circ(RO)+rect(-SR,Y_END,SR,-50)
cl=u.offset(19,mf.JoinType.Round,quality=96).offset(-19,mf.JoinType.Round,quality=96)
foot2=(cl-circ(RO-0.01))^rect(-40,Y_NECK,40,-40)
FT=10.0
foot=Mf.extrude(foot2,FT)
pts=[(-62,FT),(-50,DEPTH),(-40,DEPTH),(-40,30),(-62,30)]
foot=foot-Mf.extrude(CS([pts]),100).rotate([90,0,90]).translate([-50,0,0])
stem=Mf.cylinder(-Y_END-55,SR,SR,128).rotate([90,0,0]).translate([0,-55,SZ])^box(-20,Y_END,0,20,-40,30)
lugs=box(SR-1,-74.5,0,SR+3,-70.5,4)+box(-SR-3,-74.5,0,-SR+1,-70.5,4)
rimpart=rim+foot+stem+lugs
# ---------- STAND (world z up, front -y) ----------
PD,BD,SD,PW,BW,SW,NS,PH=[P[k] for k in ('PD','BD','SD','PW','BW','SW','NS','PH')]
BT=40.0; NT=54.0
st=rbox(PW,PD,PH,3)+rbox(BW,BD,BT-PH,2,PH)+rbox(SW,SD,4,2,BT)+rbox(NS,NS,NT-BT-4,2,BT+4)
RD=P['ST']  # strip recess depth = strip thickness
st=st-box(-53-CL,-BD/2-0.01,8-CL,53+CL,-BD/2+RD,38+CL)
W,WF,CEIL=P['W'],P['WF'],P['CEIL']
x0,x1,y0,y1=-BW/2+W,BW/2-W,-BD/2+RD+W if P.get('WFR') else -BD/2+WF,BD/2-W
hw=(y1-y0)/2; ym=(y0+y1)/2; zw=CEIL-hw
low=box(x0,y0,-1,x1,y1,zw)
if P['ROOF']=='hip': ridge=box(x0+hw,ym-0.05,CEIL-0.1,x1-hw,ym+0.05,CEIL)
else:                ridge=box(x0,ym-0.05,CEIL-0.1,x1,ym+0.05,CEIL)          # gable: vertical end walls
cav=Mf.batch_hull([low,ridge])
st=st-cav
BR=SR+0.25; GR=SR+3+0.4
bore=Mf.cylinder(10.6,BR,BR,128).translate([0,0,NT-10.5])
gz0=NT-10.0+0.5+1.0-0.3; gz1=gz0+4.6
def sector(r0,r1,a0,a1,z0,z1):
    a=np.radians(np.linspace(a0,a1,48))
    pts=[(r1*np.cos(t),r1*np.sin(t)) for t in a]+[(r0*np.cos(t),r0*np.sin(t)) for t in a[::-1]]
    return Mf.extrude(CS([pts]),z1-z0).translate([0,0,z0])
half=np.degrees(np.arctan2(2.3,SR))+2
sock=bore+sector(BR-0.5,GR,-half,90+half,gz0,gz1)+sector(BR-0.5,GR,180-half,270+half,gz0,gz1)\
    +sector(BR-0.5,GR,90-half,90+half,gz0,NT+1)+sector(BR-0.5,GR,270-half,270+half,gz0,NT+1)
st=st-sock
for a in (half+6,180+half+6):
    rib=Mf.cylinder(gz1-gz0,0.7,0.7,24).translate([GR*np.cos(np.radians(a)),GR*np.sin(np.radians(a)),gz0])
    st=st+(rib^Mf.cylinder(gz1-gz0,GR,GR,128).translate([0,0,gz0]))
strip=rbox(106,30,P['ST'],1.0)
for n,m in [('rim',rimpart),('stand',st),('strip',strip)]:
    t=T(m); t.export(f'{out}_{n}.stl'); print(n,t.is_watertight,round(t.volume/1000,2),'cm3',np.round(t.extents,1).tolist())
