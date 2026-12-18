# AL00025 Bubble Tripod lamp - real parts (assembly frame, mm). Run: python3 build.py OUTDIR
import numpy as np, trimesh, sys, os, json
from manifold3d import Manifold, Mesh, CrossSection
sys.path.insert(0,'/tmp/bt'); from logo2 import logo_cs
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/bt/build'; os.makedirs(OUT+'/stl',exist_ok=True)
SEG=256
def to_man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def to_tri(m): me=m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts))
def cyl(h,r,z=0,seg=SEG): return Manifold.cylinder(h,r,r,seg).translate((0,0,z))
def tube(h,ro,ri,z=0): return cyl(h,ro,z)-cyl(h+2,ri,z-1)
def rev(pts,seg=SEG):
    p=np.array(pts,float); a=0.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
    if a<0: p=p[::-1]
    return CrossSection([p.tolist()]).revolve(seg)
def sector_box(r0,r1,z0,z1,a0,a1,step=3):
    angs=np.arange(a0,a1+1e-6,step) if a1-a0>step else np.array([a0,a1])
    o=[(r1*np.cos(np.radians(a)),r1*np.sin(np.radians(a))) for a in angs]
    i=[(r0*np.cos(np.radians(a)),r0*np.sin(np.radians(a))) for a in angs[::-1]]
    return CrossSection([o+i]).extrude(z1-z0).translate((0,0,z0))
P={}   # every parameter, dumped for the checks
# ---------------- key heights ----------------
P.update(Z_DECK_TOP=130.0, Z_RIM=133.0, Z_LIP_TOP=136.0, Z_NECK_TOP=149.0)   # ring 16 tall (Maruthi 2026-12-18)
# ---------------- BASE ----------------
RB,ZB=72.0,76.0; NRIB,RIBD=72,2.2; RB_IN=RB-1.41-2.0     # groove floor R70.59, inner R68.59 -> min wall 2.0
ZBOT=18.3; WALL_MIN=2.0
P.update(RB=RB,ZB=ZB,RB_IN=RB_IN,ZBOT=ZBOT,NRIB=NRIB,RIBD=RIBD)
def ribbed_ball(R,n,dep,zc,nphi=180,nt=None,taper=True):
    nt=nt or n*8
    ph=np.linspace(-np.pi/2,np.pi/2,nphi)[1:-1]; th=np.linspace(0,2*np.pi,nt,endpoint=False)
    Pp,T=np.meshgrid(ph,th,indexing='ij')
    rib=dep*(np.abs(np.cos(n*T/2))-0.64)*(np.clip(np.cos(Pp)*1.8,0,1) if taper else 1)
    rr=R+rib; V=np.stack([rr*np.cos(Pp)*np.cos(T),rr*np.cos(Pp)*np.sin(T),zc+rr*np.sin(Pp)],-1).reshape(-1,3)
    V=np.vstack([V,[0,0,zc-R],[0,0,zc+R]]); s,nn=len(V)-2,len(V)-1; F=[]
    idx=lambda i,j:i*nt+j%nt
    for i in range(len(ph)-1):
        for j in range(nt): a,b,c,d=idx(i,j),idx(i,j+1),idx(i+1,j+1),idx(i+1,j); F+=[[a,b,c],[a,c,d]]
    for j in range(nt): F.append([s,idx(0,j+1),idx(0,j)]); F.append([nn,idx(len(ph)-1,j),idx(len(ph)-1,j+1)])
    t=trimesh.Trimesh(V,np.array(F)); t.fix_normals(); return t
outerB=to_man(ribbed_ball(RB,NRIB,RIBD,ZB))
slab=lambda z0,z1,r=200: cyl(z1-z0,r,z0)
base=outerB ^ slab(ZBOT,P['Z_RIM'])
inner=Manifold.sphere(RB_IN,SEG).translate((0,0,ZB))
base=base-inner
emb=Manifold.sphere(RB_IN+1.0,SEG).translate((0,0,ZB))   # embed helpers in the wall, never on the outer skin
# top deck (z127.6-130) from the collar out to the wall, collar r29-35 down to z108, 45deg cone from collar bottom to the wall (supports everything when printed upright)
ZD=P['Z_DECK_TOP']; DT=2.4
CB=108.0; P.update(COLLAR_BORE_R=29.0,COLLAR_OR=35.0,COLLAR_BOT=CB,LEDGE_TOP=ZD-3)
deck=tube(DT,80,34,ZD-DT)^emb
CB=114.0; P['COLLAR_BOT']=CB
col=tube(ZD-CB,35,29,CB)
L=ZD-5; col+=rev([(26,L),(29,L-3),(29,L+2),(26,L+2)])          # proven Lamp 1 ledge: top 3 below collar top, 45deg underside
cone=rev([(29,CB),(32.6,CB),(32.6+58,CB-58),(29+60,CB-60)])^emb   # starts AT the bore: no flat ceiling under the collar   # 45 deg conical web from inside the collar wall down-out to the shell
base=base+deck+col+cone
# lip ring on the rim: locates the ring sleeve and the globe neck
P.update(LIP_RI=39.0,LIP_RO=41.0)
base+=tube(P['Z_LIP_TOP']-P['Z_RIM']+0.4,41.0,39.0,P['Z_RIM']-0.4)
base-=cyl(12,P['LIP_RI'],ZD)    # clear bore r39 from the deck top up, so the globe neck drops onto the deck
# bottom twist-lock ledge (Lamp 1 pattern, ri=33) + cable U-slot at 150deg
RI=33.0; LT=5.0; PIN_A=(90,210,330); TURN=25; CABLE_A=150; CW=4.5
P.update(LEDGE_RI=RI,PIN_A=PIN_A,CABLE_A=CABLE_A,CABLE_W=CW)
base+=(tube(LT,60,RI,ZBOT)^emb)
for a in PIN_A:
    base-=sector_box(RI-0.2,RI+1.8,ZBOT-1,ZBOT+3.4,a+TURN-6,a+TURN+6)
    base-=sector_box(RI-0.2,RI+1.8,ZBOT+1.2,ZBOT+3.4,a-6,a+TURN+6)
    base+=sector_box(RI+1.1,RI+1.9,ZBOT+1.2,ZBOT+3.4,a+11.5,a+13)
slot=Manifold.cube((60,CW,6)).translate((0,-CW/2,ZBOT-1)).rotate((0,0,CABLE_A))
base-=slot
# feet: R30 ribbed balls, centres 78 out, z30. Flat land on the base on the radical plane + 2 pin holes
RF,FH,ZF=30.0,78.0,30.0; FEET=(90,210,330); PIN_D=5.0; PIN_HOLE=5.5; PIN_SP=8.5
d=np.hypot(FH,ZB-ZF); xf=(d**2+RF**2-RB**2)/(2*d); rcut=np.sqrt(RF**2-xf**2)
P.update(RF=RF,FH=FH,ZF=ZF,FEET=FEET,d_centres=d,xf=xf,joint_r=rcut)
footT=ribbed_ball(RF,36,1.6,0)
feet=[];lands=Manifold(); holes=Manifold(); cuts=[]; bosses=Manifold(); nut_slots=[]; caps=[]; holes_foot=[]
BOSS_R,BOSS_D=12.5,13.0; NUT_AF,NUT_T,NUT_Z=5.5,2.4,-7.0; SLOT_W,SLOT_T=5.75,2.9; BCLR_DEP=12.0; SCREW_L=20.0; CLR,SEAT,CB_D,HEAD_H,CAP_R=3.4,10.0,6.6,3.0,3.15; FLOOR=2.0; OR_ID,OR_CS=10.0,2.0; GR_RI,GR_W,GR_DEP=5.0,1.85,1.4
P.update(BOSS_R=BOSS_R,BOSS_D=BOSS_D,NUT_AF=NUT_AF,NUT_T=NUT_T,NUT_Z=NUT_Z,SLOT_W=SLOT_W,SLOT_T=SLOT_T,BCLR_DEP=BCLR_DEP,PIN_SP=PIN_SP,SCREW_CLR=CLR,SCREW_SEAT=SEAT,CBORE_D=CB_D,HEAD_H=HEAD_H,CAP_R=CAP_R,FOOT_FLOOR=FLOOR,OR_ID=OR_ID,OR_CS=OR_CS,GR_RI=GR_RI,GR_W=GR_W,GR_DEP=GR_DEP,SCREW="M3x20 socket head",SCREW_L=SCREW_L)
for a in FEET:
    ar=np.radians(a); cF=np.array([FH*np.cos(ar),FH*np.sin(ar),ZF]); cB=np.array([0,0,ZB])
    u=(cB-cF)/d                                   # from foot centre toward base centre
    pp=cF+u*xf                                    # point on joint plane
    # rotation taking +z to -u (so the joint face is z=0 facing down in foot-local frame)
    def frame(zv):
        zv=zv/np.linalg.norm(zv); h=np.array([-np.sin(ar),np.cos(ar),0])  # horizontal tangent
        yv=np.cross(zv,h); return np.c_[h,yv,zv]
    Rm=frame(-u)          # local z = away from base (foot body side)
    M4=np.eye(4); M4[:3,:3]=Rm; M4[:3,3]=pp
    # foot = ball cut at the plane, flat bottom at floor z=1
    f=to_man(footT).translate(tuple(cF))
    half=Manifold.cube((200,200,200),True).translate((0,0,100)).transform(M4[:3,:4])    # foot side of plane
    f=f^half
    f=f-slab(-50,FLOOR)                           # flat floor pad (2 mm cut -> ~O21 pad for the bumper)
    # land on base: fill base outer solid on the base side of the plane, 4 mm deep, within the joint circle
    land=Manifold.cylinder(5.5,rcut-0.3,rcut-0.3,96).translate((0,0,-5)).transform(M4[:3,:4])   # solid pad behind the joint face
    lands+=land
    cuts.append(Manifold.cylinder(20,rcut+4,rcut+4,96).transform(M4[:3,:4]))                       # remove the base bulge past the joint plane
    for s in (-1,1):
        hp=pp+Rm[:,1]*s*PIN_SP      # pins above/below the screw (the nut slot runs sideways)
        hole=Manifold.cylinder(24,PIN_HOLE/2,PIN_HOLE/2,48).translate((0,0,-12))
        M5=M4.copy(); M5[:3,3]=hp; holes+=hole.transform(M5[:3,:4])
    # SCREW joint (no glue, no insert): captive M3 hex nut in a sideways slot in a solid boss, M3x20 socket screw from the foot outside
    T=lambda m: m.transform(M4[:3,:4])
    boss=T(Manifold.cylinder(BOSS_D,BOSS_R,BOSS_R,96).translate((0,0,-BOSS_D)))
    boss=Manifold.batch_hull([boss,boss.translate((0,0,-45))])^emb      # vertical walls down to the shell: no overhang printed upright
    bosses+=boss
    holes+=T(Manifold.cylinder(BCLR_DEP+0.01,CLR/2,CLR/2,48).translate((0,0,-BCLR_DEP)))            # screw clearance through the boss
    nut_slots.append(T(Manifold.cube((20,SLOT_W,SLOT_T)).translate((-3.4,-SLOT_W/2,NUT_Z-SLOT_T/2))))   # nut slides in sideways (+x), flats held by the slot walls
    holes+=T(Manifold.cylinder(SEAT+0.02,CLR/2,CLR/2,48).translate((0,0,-0.01)))                      # clearance (foot)
    holes+=T(Manifold.cylinder(80,CB_D/2,CB_D/2,64).translate((0,0,SEAT)))                           # counterbore to the outside
    capc=T(Manifold.cylinder(80,CAP_R,CAP_R,64).translate((0,0,SEAT+HEAD_H+1.0)))
    for k in range(3):
        an=np.radians(k*120); capc+=T(Manifold.cylinder(80,0.45,0.45,16).translate(((CAP_R-0.15)*np.cos(an),(CAP_R-0.15)*np.sin(an),SEAT+HEAD_H+1.0)))
    caps.append(to_man(footT).translate(tuple(cF))^capc)
    # anti-slip: groove for a 10x2 rubber O-ring under the floor pad (pinched 0.15, sticks out 0.6, no adhesive)
    c2=cF[:2]; holes_foot.append(tube(GR_DEP+FLOOR,GR_RI+GR_W,GR_RI,0).translate((c2[0],c2[1],0)))
    feet.append((a,f,M4))
base=base+lands+bosses
for ns in nut_slots: base=base-ns
for c in cuts: base=base-c
base=(base-holes)^slab(ZBOT,200)
base=base-inner.translate((0,0,0))^slab(0,0) if False else base
feet=[(a,f-holes-hf,M4) for (a,f,M4),hf in zip(feet,holes_foot)]
caps=[c for c in caps]
# ---------------- BOTTOM PLATE ----------------
plate=cyl(3,42.0,ZBOT-3)
for a in PIN_A:
    plate+=sector_box(RI-2.4,RI-0.2,ZBOT,ZBOT+4.6,a-15,a+15)
    plate+=sector_box(RI-0.6,RI+1.4,ZBOT+1.5,ZBOT+3.0,a-4,a+4)
# strain relief posts along the path to the cable slot
ca=np.radians(CABLE_A); dirv=np.array([np.cos(ca),np.sin(ca)]); nrm=np.array([-dirv[1],dirv[0]])
for k,(s,o) in enumerate(((8,-5.5),(16,5.5),(24,-5.5))):
    c=dirv*(RI-30+s) if False else dirv*(s)+nrm*o
    plate+=cyl(9,3.0,ZBOT,48).translate((c[0],c[1],0))
# underside branding: stacked logo debossed 0.6 for a colour inlay
LOGO_W=62
lg=logo_cs('/mnt/project-files/logos/achyuta-labs/achyuta-labs-stacked.svg',width=LOGO_W).offset(0.12)
inl=lg.extrude(0.6).mirror((1,0,0)).translate((0,0,ZBOT-3))     # mirrored: reads right when you look at the underside
plate_logo=inl^cyl(3,40,ZBOT-3); plate=plate-plate_logo
P.update(PLATE_R=42.0,LOGO_W=LOGO_W,logo_bounds=list(map(float,lg.bounds())))
# ---------------- RING SLEEVE ----------------
RING_OR=44.0
ring=rev([(41.5,P['Z_RIM']),(RING_OR,P['Z_RIM']),(RING_OR,P['Z_NECK_TOP']),(39.0,P['Z_NECK_TOP']),(39.0,P['Z_LIP_TOP']+2.5),(41.5,P['Z_LIP_TOP'])])
P.update(RING_OR=RING_OR,RING_LOW_IR=41.5,RING_UP_IR=39.0)
# ---------------- GLOBE ----------------
RG,CG=78.0,90.0; GW=1.2; RNO,RNI=38.5,36.5; CONE=np.radians(52); ZNT=P['Z_NECK_TOP']
r_t=RG*np.cos(CONE); zl=(r_t-RNO)/np.tan(CONE); ZG=ZNT+zl+RG*np.sin(CONE)
RM=54.0; ZM=ZG+CG*np.sqrt(1-(RM/RG)**2)
P.update(RG=RG,CG=CG,GW=GW,ZG=float(ZG),RM=RM,ZM=float(ZM),NECK_OR=RNO,NECK_IR=RNI)
def gprof(a,c,ro):   # closed region under the outer surface down to the axis
    pts=[(0,ZD),(ro,ZD),(ro,ZNT),(r_t*(a/RG),ZNT+zl)]
    for an in np.linspace(-CONE,0,60)[1:]: pts.append((a*np.cos(an),ZG+a*np.sin(an)))
    for tt in np.linspace(0,np.pi/2,120)[1:]: pts.append((a*np.cos(tt),ZG+c*np.sin(tt)))
    return pts
go=rev(gprof(RG,CG,RNO))
gi=CrossSection([gprof(RG,CG,RNO)]).offset(-GW).revolve(SEG)
globe=(go-gi)
globe-=cyl(20,RNI,ZD-1)
globe-=cyl(200,4,ZD-1)   # offset of the axis edge leaves a 1.2 mm rod on the axis: remove it
globe+=tube(ZNT-ZD+3,RNO,RNI,ZD)^go
globe=globe^slab(ZD,ZM)
# ---------------- HORN INSERT ----------------
ZFL=ZM+2.1; RFI=47.5; RFO=54.3; ZT=252.0; ZTE=248.0; RT=30.0; HW=2.4
zz=np.linspace(ZM,ZT,40); rr=RT+(RFI-RT)*((zz-ZT)/(ZM-ZT))**1.6
hin=[(RT,ZTE)]+[(r,z) for r,z in zip(rr[::-1],zz[::-1])]
hout=[(r+HW,z) for r,z in zip(rr,zz)]+[(RT+HW,ZTE)]
horn=rev(hin+[(RFI,ZM)][:0]+hout[::-1][::-1] if False else [(RT,ZTE)]+[(r,z) for r,z in zip(rr[::-1],zz[::-1])]+[(r+HW,z) for r,z in zip(rr,zz)]+[(RT+HW,ZTE)])
fl=rev([(RFI,ZM),(RFO,ZM),(RFO,ZFL-1),(RFO-1,ZFL),(RFI,ZFL)])+tube(5.05,52.0,50.8,ZM-5)   # flange on the globe rim + locating spigot (0.5/side)
horn=horn+fl
NS=36; FR=0.38
horn_full=horn
for k in range(NS):
    a0=k*360/NS; horn-=sector_box(20,70,ZT+3,ZM-3.5,a0,a0+360/NS*FR,step=1)
rem=(horn_full-horn).volume(); P['HORN_SLIT_AREA_EST']=rem/(HW*0.8)
P.update(HORN_THROAT_R=RT,HORN_TUBE_END=ZTE,HORN_FLANGE_TOP=float(ZFL),HORN_SLITS=NS)
# ---------------- PINS ----------------
pin=cyl(16,PIN_D/2,0,48)-rev([(PIN_D/2-0.5,16.01),(PIN_D/2+0.1,16.01),(PIN_D/2+0.1,15.4)],48)
# ---------------- CUP (proven Lamp 1 part, unchanged) ----------------
cup=to_man(trimesh.load('/tmp/bt/build/M3_B22_cup_v7_notabs.stl')).rotate((180,0,0)).translate((0,0,ZD))
parts=dict(base=base,plate=plate,plate_logo=plate_logo,ring=ring,globe=globe,horn=horn,pin=pin,cup=cup)
for i,(a,f,M4) in enumerate(feet): parts[f'foot{i+1}']=f; parts[f'cap{i+1}']=caps[i]
for k,m in parts.items():
    t=to_tri(m); t.export(f'{OUT}/stl/asm_{k}.stl'); print(k,np.round(t.bounds,1).tolist(),'wt',t.is_watertight,'vol %.1f cm3'%(t.volume/1000))
json.dump({k:(v if not isinstance(v,np.generic) else float(v)) for k,v in P.items()},open(f'{OUT}/params.json','w'),indent=1,default=float)
np.save(f'{OUT}/foot_frames.npy',np.array([M4 for a,f,M4 in feet]))
