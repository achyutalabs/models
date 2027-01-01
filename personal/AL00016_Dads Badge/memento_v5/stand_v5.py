# AL00016 memento v5 stand: tapered hollow block (open bottom), strip on the sloped front, flat bridged top, step + neck + twist socket (unchanged)
import numpy as np, trimesh, manifold3d as mf, json, sys
CS=mf.CrossSection; Mf=mf.Manifold
def T(m):
    g=m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts))
def box(x0,y0,z0,x1,y1,z1): return Mf.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rslab(w,d,r,z,t=0.01,yc=0):
    return Mf.extrude(CS.square([w-2*r,d-2*r],center=True).offset(r,mf.JoinType.Round,quality=48),t).translate([0,yc,z])
P=dict(BW0=124,BD0=50,BW1=112,BD1=36,H=40,W=1.3,TOP=1.2,R=3,SW=70,SD=36,NS=34,ST=1.2,PLINTH=0)
P.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {}); out=sys.argv[2] if len(sys.argv)>2 else 't'
BW0,BD0,BW1,BD1,H,W=[P[k] for k in ('BW0','BD0','BW1','BD1','H','W')]
# back face vertical: bottom y range [-BD0/2, BD0/2]; top shifted so back stays at y=BD0/2
yc0=0; yc1=P.get('TY',0.0); yt0=yc1-BD1/2
outer=Mf.batch_hull([rslab(BW0,BD0,P['R'],0,yc=yc0),rslab(BW1,BD1,P['R'],H-0.01,yc=yc1)])
# cavity: same frustum shrunk by W (horizontal), top at H-TOP, open bottom
WF=W+P['ST']          # front wall keeps W behind the strip recess
cav=Mf.batch_hull([rslab(BW0-2*W,BD0-W-WF,max(P['R']-W,0.5),-1,yc=yc0+(WF-W)/2),rslab(BW1-2*W,BD1-W-WF,max(P['R']-W,0.5),H-P['TOP']-0.01,yc=yc1+(WF-W)/2)])
st=outer-cav
# stiffening: vertical ribs (front-top-back) at x=+-RX, and a bottom frame lip on the bed
inner=cav^box(-200,-200,0,200,200,H)
for rx in P.get('RIBS',[]):
    st=st+(inner^box(rx-P.get('RT',0.9)/2,-100,0,rx+P.get('RT',0.9)/2,100,H))
if P.get('LIP',0):
    lip=inner^box(-200,-200,0,200,200,P.get('LT',1.2))
    lip=lip-Mf.extrude(CS.square([BW0-2*W-2*P['LIP'],BD0-W-WF-2*P['LIP']],center=True),5).translate([0,yc0+(WF-W)/2,-1])
    st=st+lip
# step + neck: centred on the neck axis x=0,y=0  -> neck must sit on the top; top spans y [yt0, yb]
SW,SD,NS=P['SW'],P['SD'],P['NS']
STEP=4 if P.get('STEP',1) else 0
if STEP: st=st+Mf.extrude(CS.square([SW-4,SD-4],center=True).offset(2,mf.JoinType.Round,quality=32),4).translate([0,yc1,H])
NH=P.get('NH',14)
neck2=CS.circle(NS/2,128) if P.get('ROUND',0) else CS.square([NS-4,NS-4],center=True).offset(2,mf.JoinType.Round,quality=32)
st=st+Mf.extrude(neck2,NH-STEP).translate([0,0,H+STEP])
# strip recess on the sloped front: plane through front bottom edge (y=-BD0/2,z=0) and front top edge (y=yt0,z=H)
ang=np.degrees(np.arctan2(yt0-(-BD0/2),H))   # lean back angle from vertical
ST=P['ST']; CL=0.2
# recess box in the face frame: u along slope from the bottom edge; centre the 30 mm strip on the slope (slope length L)
L=H/np.cos(np.radians(ang)); u0=(L-30)/2
rec=box(-53-CL,-ST,u0-CL,53+CL,0.01,u0+30+CL)        # in face frame: y=0 is the face, -y outward... cut inward +y
SWD=P.get("SWID",106)/2
rec=box(-SWD-CL,-0.01,u0-CL,SWD+CL,ST,u0+30+CL)
rec=rec.rotate([-ang,0,0]).translate([0,-BD0/2,0])
st=st-rec
# socket (identical to v2-v4): neck top at H+14
SR=8.0; NT=H+P.get('NH',14); BR=SR+0.25; GR=SR+3+0.4
bore=Mf.cylinder(10.6,BR,BR,128).translate([0,0,NT-10.5])
gz0=NT-10.0+0.5+1.0-0.3; gz1=gz0+4.6
def sector(r0,r1,a0,a1,z0,z1):
    a=np.radians(np.linspace(a0,a1,48))
    pts=[(r1*np.cos(t),r1*np.sin(t)) for t in a]+[(r0*np.cos(t),r0*np.sin(t)) for t in a[::-1]]
    return Mf.extrude(CS([pts]),z1-z0).translate([0,0,z0])
half=np.degrees(np.arctan2(2.3,SR))+2
st=st-(bore+sector(BR-0.5,GR,-half,90+half,gz0,gz1)+sector(BR-0.5,GR,180-half,270+half,gz0,gz1)
       +sector(BR-0.5,GR,90-half,90+half,gz0,NT+1)+sector(BR-0.5,GR,270-half,270+half,gz0,NT+1))
for a in (half+6,180+half+6):
    rib=Mf.cylinder(gz1-gz0,0.7,0.7,24).translate([GR*np.cos(np.radians(a)),GR*np.sin(np.radians(a)),gz0])
    st=st+(rib^Mf.cylinder(gz1-gz0,GR,GR,128).translate([0,0,gz0]))
# feet: thin corner tabs that push the tipping line out front and back (no ballast needed)
if P.get('FO',0):
    FO,FW,FT=P['FO'],P.get('FW',24),P.get('FT',1.0)
    for sx in (-1,1):
        for sy in (-1,1):
            tab=Mf.extrude(CS.square([FW-6,FO-2],center=True).offset(3,mf.JoinType.Round,quality=32),FT)
            st=st+tab.translate([sx*(BW0/2-FW/2),sy*(BD0/2+FO/2-2),0])
# coin pockets: 2 stacks of two Rs10 coins (27 mm) lying on the table inside the open base; 4 arc clips each, tied to the front/back walls
if P.get('COINS',0):
    CR=27.6/2; CH=P.get('CH',3.0); yc=(-BD0/2+WF+BD0/2-W)/2
    for cx in P['COINS']:
        ring=Mf.cylinder(CH,CR+0.9,CR+0.9,96)-Mf.cylinder(CH+1,CR,CR,96).translate([0,0,-0.5])
        cut=box(-3,-100,-1,3,100,CH+1).rotate([0,0,45])+box(-3,-100,-1,3,100,CH+1).rotate([0,0,-45])
        arcs=ring   # full ring, tied to the front and back walls
        ties=box(-0.45,-BD0/2,0,0.45,BD0/2,CH)-Mf.cylinder(CH+1,CR,CR,96).translate([0,0,-0.5])
        st=st+((arcs+ties).translate([cx,yc,0])^outer)
t=T(st); t.export(f'{out}_stand.stl')
print('stand',t.is_watertight,round(t.volume/1000,2),'cm3',np.round(t.bounds,1).tolist(),'lean',round(ang,1),'top span y',round(BD1-2*W,1),'slope len',round(L,1))
