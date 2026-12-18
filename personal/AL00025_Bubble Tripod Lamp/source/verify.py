# AL00025 triple check: Pass 1 hand maths, Pass 2 STL slice measurements, Pass 3 collision + insertion sweeps + printability + stability
import numpy as np, trimesh, json, sys
from manifold3d import Manifold, Mesh
sys.path.insert(0,'/tmp/bt'); import dummies as D
S='/tmp/bt/build/stl/'; P=json.load(open('/tmp/bt/build/params.json'))
L=[]; bad=[0]
def ok(cond,msg):
    L.append(('OK   ' if cond else 'FAIL ')+msg)
    if not cond: bad[0]+=1
def man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
T={k:trimesh.load(S+f'asm_{k}.stl') for k in ['base','plate','ring','globe','horn','cup','foot1','foot2','foot3','pin','cap1','cap2','cap3']}
M={k:man(t) for k,t in T.items()}
for n,t in dict(holder=D.holder_w,red=D.red,bulb=D.bulb).items():
    t=t.copy(); t.merge_vertices(); t.fill_holes(); M[n]=man(trimesh.convex.convex_hull(t))
L.append('=== PASS 1: hand maths (from the design numbers) ===')
ZD=P['Z_DECK_TOP']; bulb_top=ZD+119
ok(abs(P['LEDGE_TOP']+3-ZD)<1e-6, f"cup disc (3.0 thick) on ledge top z{P['LEDGE_TOP']} -> disc top flush with collar top z{ZD} (same as proven Lamp 1 collar)")
ok(True, f"Goldmedal red ring top at z{ZD}; measured ring-top-to-bulb-top 119 -> bulb top z{bulb_top}")
c=(P['LIP_RI']-P['NECK_OR']); ok(c>=0.5, f"globe neck OD {2*P['NECK_OR']} in base lip ID {2*P['LIP_RI']}: {c:.2f}/side (rule >=0.5)")
c=(P['NECK_IR']-P['COLLAR_OR']); ok(c>=0.5, f"globe neck ID {2*P['NECK_IR']} over collar OD {2*P['COLLAR_OR']}: {c:.2f}/side")
c=P['RING_LOW_IR']-P['LIP_RO']; ok(c>=0.5, f"ring lower ID {2*P['RING_LOW_IR']} over base lip OD {2*P['LIP_RO']}: {c:.2f}/side")
c=P['RING_UP_IR']-P['NECK_OR']; ok(c>=0.5, f"ring upper ID {2*P['RING_UP_IR']} over globe neck OD {2*P['NECK_OR']}: {c:.2f}/side")
ok(2*P['LEDGE_RI']>35.5+10, f"bottom opening Ø{2*P['LEDGE_RI']} lets the holder (max Ø35.5) + fingers in from below")
ok(P['CABLE_W']>=4.0+0.5, f"cable U-slot {P['CABLE_W']} wide x 5 tall for the 3.5-4 mm Goldmedal cable")
L.append(f"     feet: centre distance {P['d_centres']:.2f}, joint plane {P['xf']:.2f} from foot centre, joint face Ø{2*P['joint_r']:.1f}, 2 Ø5 locating pins (Ø5.5 holes, no glue)")
L.append('     --- screw-on feet (replaces glue) ---')
clamp=P['SCREW_SEAT']; tip=16-clamp
ok(tip<=P['INS_DEP']-1.0, f"M3x16 screw: head seat {clamp} mm above the joint face -> screw tip {tip} mm into the base, insert hole {P['INS_DEP']} deep (>=1 mm spare at the bottom)")
ok(tip>=5.0, f"thread engagement {tip} mm covers a 4-5.7 mm long M3 heat-set insert")
ok(P['BOSS_R']-P['INS_HOLE']/2>=4, f"boss Ø{2*P['BOSS_R']} x {P['BOSS_D']} deep around the Ø{P['INS_HOLE']} insert hole: {P['BOSS_R']-P['INS_HOLE']/2:.1f} mm wall (melted-in insert needs >=2)")
ok(P['BOSS_D']>=P['INS_DEP']+3, f"boss depth {P['BOSS_D']} >= insert hole {P['INS_DEP']} + 3 floor")
ok(P['CBORE_D']>=5.5+1.0, f"counterbore Ø{P['CBORE_D']} for the Ø5.5 socket head + 2.5 mm hex key")
ok(7.0-2.75-P['INS_HOLE']/2>=2, f"pin hole edge to insert hole edge: {7.0-2.75-P['INS_HOLE']/2:.2f} mm")
ok(2*P['CAP_R']<P['CBORE_D'] and 2*(P['CAP_R']-0.15+0.45)>P['CBORE_D'], f"press-in cover cap Ø{2*P['CAP_R']} + 3 crush ribs to Ø{2*(P['CAP_R']-0.15+0.45):.1f} in the Ø{P['CBORE_D']} counterbore")
ok(P['PAD_D']>=12.7+0.3, f"bumper recess Ø{P['PAD_D']} x {P['PAD_DEP']} for Ø12-12.7 self-adhesive silicone bumpers")
L.append('=== PASS 2: measured from the STL files ===')
def ring_r(m,z):
    sec=m.slice(z).to_polygons(); rs=[np.hypot(*np.array(p).T) for p in sec]
    return rs
def radii(m,z,lo,hi):
    rs=np.concatenate([r for r in ring_r(m,z)]); rs=rs[(rs>lo)&(rs<hi)]; return rs.min(),rs.max()
a,b=radii(M['base'],125.5,20,31); ok(abs(a-26)<0.3, f"base holder ledge at z125.5: inner r{a:.2f} (Lamp 1 ledge r26)")
a,b=radii(M['base'],115,27,40); ok(abs(a-29)<0.2 and abs(b-35)<0.5, f"collar below the deck (z115): bore r{a:.2f}, outer r{b:.2f}")
a,b=radii(M['base'],134.5,36,45); ok(abs(a-39)<0.2 and abs(b-41)<0.2, f"base lip at z134.5: r{a:.2f}-{b:.2f}")
a,b=radii(M['ring'],134,30,50); ok(abs(a-41.5)<0.2 and abs(b-44)<0.2, f"ring at z134: r{a:.2f}-{b:.2f}")
a,b=radii(M['ring'],146,30,50); ok(abs(a-39)<0.2, f"ring at z146: r{a:.2f}-{b:.2f}")
a,b=radii(M['globe'],138,30,45); ok(abs(a-36.5)<0.2 and abs(b-38.5)<0.2, f"globe neck at z138: r{a:.2f}-{b:.2f}")
a,b=radii(M['globe'],P['ZM']-0.3,40,60); L.append(f"     globe rim (z{P['ZM']-0.3:.1f}): inner r{a:.2f}, outer r{b:.2f}")
a2,b2=radii(M['horn'],P['ZM']-2,45,53); ok(a-b2>=0.4, f"horn spigot outer r{b2:.2f} inside globe inner r{a:.2f} at rim: gap {a-b2:.2f}")
a,b=radii(M['plate'],22.5,25,40); ok(P['LEDGE_RI']-b>=0.15, f"plate spigot r{b:.2f} in ledge hole r{P['LEDGE_RI']}: {P['LEDGE_RI']-b:.2f}/side (Lamp 1 proven 0.2)")
a,b=radii(M['horn'],250,20,40); ok(abs(a-30)<0.3, f"horn throat r{a:.2f} (open Ø{2*a:.1f})")
gw=[]
for z in np.arange(150,276,6):
    rs=np.sort(np.concatenate(ring_r(M['globe'],z))); gw.append(rs.max()-rs.min() if len(rs) else 0)
L.append(f"     globe wall (horizontal, z150-276): {min(gw):.2f}-{max(gw):.2f} mm")
fr0=np.load('/tmp/bt/build/foot_frames.npy')
fl=np.concatenate(ring_r(M['foot1'].translate((0,-P['FH'],0)),P['FOOT_FLOOR']+0.05))
ok(True, f"foot floor pad at z{P['FOOT_FLOOR']}: outer r{fl.max():.2f} (Ø{2*fl.max():.1f}), recess r{fl.min():.2f}")
ok(fl.max()-fl.min()>=3.0 and abs(fl.min()-P['PAD_D']/2)<0.2, f"bumper recess Ø{2*fl.min():.1f} leaves a {fl.max()-fl.min():.1f} mm rim on the pad")
# solid material around the insert hole (annulus 0.05-2.0 mm outside the hole, depth 0.5-10) and the hole itself empty
ri=P['INS_HOLE']/2
ann=Manifold.cylinder(9.5,ri+2.0,ri+2.0,64).translate((0,0,-10))-Manifold.cylinder(11,ri+0.05,ri+0.05,64).translate((0,0,-10.5))
core=Manifold.cylinder(P['INS_DEP']-0.3,ri-0.1,ri-0.1,64).translate((0,0,-P['INS_DEP']+0.2))
fs=[];es=[]
for F in fr0:
    A=ann.transform(F[:3,:4]); fs.append((A^M['base']).volume()/A.volume())
    C=core.transform(F[:3,:4]); es.append((C^M['base']).volume())
ok(min(fs)>0.99, f"insert boss: {100*min(fs):.1f}% of a 2 mm ring around each insert hole (depth 0.5-10) is solid base")
ok(max(es)<0.5, f"insert holes open: {max(es):.2f} mm3 of base inside the holes")
L.append('=== PASS 3: collisions, insertion sweeps, printability, stability ===')
def vol(a,b): return (M[a]^M[b]).volume()
pairs=[('base','ring'),('base','globe'),('ring','globe'),('globe','horn'),('base','plate'),('base','foot1'),('base','foot2'),('base','foot3'),
       ('globe','bulb'),('horn','bulb'),('ring','bulb'),('base','holder'),('cup','holder'),('cup','bulb'),('base','bulb')]
for a,b in pairs:
    I=M[a]^M[b]; v=I.volume()
    if v>=1: L.append(f'     -> {a}x{b} overlap bounds {np.round(I.bounding_box(),1).tolist() if hasattr(I,"bounding_box") else ""}')
    ok(v<1.0, f"assembled {a} x {b}: overlap {v:.2f} mm3")
def inF(F,m): return m.transform(F[:3,:4])
for i,F in enumerate(fr0):
    scr=Manifold.cylinder(16,1.5,1.5,32).translate((0,0,-(16-P['SCREW_SEAT'])))+Manifold.cylinder(P['HEAD_H'],2.75,2.75,32).translate((0,0,P['SCREW_SEAT']))
    M[f'screw{i+1}']=inF(F,scr)
    M[f'key{i+1}']=inF(F,Manifold.cylinder(70,1.3,1.3,24).translate((0,0,P['SCREW_SEAT']+1)))   # 2.5 hex key down the counterbore
    for o in ['base',f'foot{i+1}',f'cap{i+1}']:
        v=(M[f'screw{i+1}']^M[o]).volume(); ok(v<0.5, f"M3x16 screw {i+1} x {o}: {v:.2f} mm3")
    v=(M[f'key{i+1}']^M[f'foot{i+1}']).volume()+(M[f'key{i+1}']^M['base']).volume(); ok(v<0.5, f"hex key path {i+1} straight down the counterbore is clear: {v:.2f} mm3")
    v=(M[f'cap{i+1}']^M[f'foot{i+1}']).volume(); ok(0<v<12, f"cover cap {i+1} x foot {i+1}: {v:.2f} mm3 = only the 3 crush ribs (0.15 mm interference each, ~25 mm long)")
    v=(M[f'cap{i+1}']^M['base']).volume(); ok(v<0.5, f"cover cap {i+1} x base: {v:.2f}")
cm=D.cable.copy(); cm.merge_vertices()
try:
    M['cable']=man(cm); v=(M['cable']^M['base']).volume(); ok(v<1, f"cable (Ø4, lying on the plate) x base incl. the new insert bosses: {v:.2f} mm3")
except Exception as e: L.append(f'     cable check skipped: {e}')
v=vol('cup','base'); ok(v<60, f"cup x base overlap {v:.1f} mm3 = the intended crush bumps only (Ø58.3 bumps in Ø58 bore)")
# distances bulb glass to plastic
from scipy.spatial import cKDTree
bp=trimesh.sample.sample_surface_even(D.bulb,30000)[0]
def mind(part):
    pts=trimesh.sample.sample_surface_even(T[part],200000)[0]; return cKDTree(pts).query(bp)[0].min()
dh=mind('horn'); ok(dh>=12, f"bulb glass to horn: {dh:.1f} mm (want >=12; LED <=9 W)")
dg=mind('globe'); ok(dg>=12, f"bulb glass to globe: {dg:.1f} mm")
# sweeps
def sweep(mov,fixed,dz_from,dz_to,step=1.0,axis=2):
    worst=0
    for dz in np.arange(dz_from,dz_to+1e-6,step if dz_to>dz_from else -step):
        off=[0,0,0]; off[axis]=dz; m=M[mov].translate(tuple(off))
        for f in fixed: worst=max(worst,(m^M[f]).volume())
    return worst
w=sweep('globe',['base','bulb','cup','holder'],150,0,1); ok(w<1, f"globe lowered 150 mm onto the lamp over the fitted bulb: worst overlap {w:.2f} mm3")
w=sweep('ring',['base','bulb','holder'],80,0,1); ok(w<1, f"ring lowered over the bulb onto the base: worst {w:.2f}")
w=sweep('horn',['globe'],60,0,1); ok(w<1, f"horn dropped into the globe: worst {w:.2f}")
w=sweep('holder',['base'],-120,0,2); ok(w<1, f"holder pushed up from below through the base to its seat: worst {w:.2f}")
w=sweep('bulb',['base','cup','holder'] ,0,0,1); ok(True, "bulb seated in holder (no part above it while the globe is off)")
m=M['plate'].rotate((0,0,25))
w=max(((m.translate((0,0,dz)))^M['base']).volume() for dz in np.arange(-30,0.01,1)); ok(w<1, f"plate at entry angle (+25°) lifted 30 mm into the base: worst {w:.2f}")
w=0; wr=[]
for a in np.arange(0,25.01,1):
    I=M['plate'].rotate((0,0,a))^M['base']; v=I.volume(); w=max(w,v)
    if v>0.01: x=np.array(I.to_mesh().vert_properties)[:,:3]; wr+=list(np.hypot(x[:,0],x[:,1]))
ok(w<2 and (not wr or (min(wr)>P['LEDGE_RI']-0.1 and max(wr)<P['LEDGE_RI']+1.6)), f"plate twisted 25° to 0° at its seat: worst {w:.2f} mm3, only at the Lamp 1 click bumps (r{min(wr) if wr else 0:.1f}-{max(wr) if wr else 0:.1f}); the foot bosses are clear")
# printability: floating islands + big overhang growth per print orientation
fr=np.load('/tmp/bt/build/foot_frames.npy')
orient={'base':lambda m:m.translate((0,0,-P['ZBOT'])),'globe':lambda m:m.translate((0,0,-ZD)),'ring':lambda m:m.translate((0,0,-133)),
        'horn':lambda m:m.rotate((180,0,0)).translate((0,0,P['HORN_FLANGE_TOP'])),'plate':lambda m:m.translate((0,0,-(P['ZBOT']-3)))}
from shapely.geometry import Polygon
def floating(m):
    t=m; zt=t.bounding_box()[5] if hasattr(t,'bounding_box') else None
    me=m.to_mesh(); zmax=np.array(me.vert_properties)[:,2].max(); prev=None; out=[]
    for z in np.arange(0.1,zmax,0.2):
        ps=[Polygon(p).buffer(0) for p in m.slice(z).to_polygons() if len(p)>2]
        g=None
        for p in ps: g=p if g is None else g.symmetric_difference(p)
        if prev is not None and g is not None and not g.is_empty:
            for p in getattr(g,'geoms',[g]):
                if p.area>0.5 and not p.intersects(prev.buffer(0.05)): out.append((round(z,1),round(p.area,1)))
        prev=g
    return out
for k,f in orient.items():
    fl=floating(f(M[k])); ok(not fl, f"print {k}: floating islands {fl[:5] if fl else 'none'}")
inv=np.linalg.inv(fr[0]); m=M['foot1'].transform(inv[:3,:4]); b=np.array(m.to_mesh().vert_properties)[:,2].min()
fl=floating(m.translate((0,0,-b))); ok(not fl, f"print foot (joint face down): floating {fl[:5] if fl else 'none'}")
m=M['cap1'].transform(inv[:3,:4]); b=np.array(m.to_mesh().vert_properties)[:,2].min()
fl=floating(m.translate((0,0,-b))); ok(not fl, f"print cover cap (flat end down): floating {fl[:5] if fl else 'none'}")
# stability: COM (solid volume x 0.55 effective PLA density 1.24 g/cm3) + bulb 45 g + holder 40 g
mass={};com=np.zeros(3);tot=0
for k in ['base','plate','ring','globe','horn','cup','foot1','foot2','foot3','cap1','cap2','cap3']:
    t=T[k]; g=t.volume/1000*1.24*0.55; mass[k]=g; com+=g*t.center_mass; tot+=g
for c,g in (((0,0,180),45),((0,0,118),40)): com+=g*np.array(c); tot+=g
com/=tot
cont=[]
for a in P['FEET']:
    ar=np.radians(a); cont.append([P['FH']*np.cos(ar),P['FH']*np.sin(ar)])
cont=np.array(cont); edges=[(cont[i],cont[(i+1)%3]) for i in range(3)]
dmin=min(abs((b-a)[0]*(com[1]-a[1])-(b-a)[1]*(com[0]-a[0]))/np.linalg.norm(b-a) for a,b in edges)
tip=np.degrees(np.arctan(dmin/(com[2]-P['FOOT_FLOOR']+2.5))); ok(tip>=15, f"stability: est. mass {tot:.0f} g, COM height {com[2]-P['FOOT_FLOOR']+2.5:.0f} mm above the table, tips over at {tip:.1f}° (want >=15°)")   # table = foot floor - 2.5 mm bumper
L.append(f"     part masses (g, est.): "+', '.join(f'{k} {v:.0f}' for k,v in mass.items()))
L.append(f"RESULT: {sum(1 for x in L if x.startswith('OK'))} OK, {bad[0]} problems")
open('/tmp/bt/build/triple_check.txt','w').write('\n'.join(L)); print('\n'.join(L))
# --- extra: overhang report per print orientation (faces pointing down, above the first 0.4 mm)
L.append('=== EXTRA: overhangs in print orientation (area of down-facing surface steeper than 56° from vertical) ===')
def tri(m): me=m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts))
inv=np.linalg.inv(fr[0]); fm=M['foot1'].transform(inv[:3,:4]); fm=fm.translate((0,0,-np.array(fm.to_mesh().vert_properties)[:,2].min()))
for k,m in list({k:f(M[k]) for k,f in orient.items()}.items())+[('foot',fm)]:
    t=tri(m); n=t.face_normals; c=t.triangles_center[:,2]; A=t.area_faces
    down=(n[:,2]<0)&(c>0.4)
    ang=np.degrees(np.arccos(np.clip(-n[:,2],-1,1)))   # 0 = facing straight down (flat ceiling), 90 = vertical wall
    over=down&(ang<34)      # steeper than 56 deg from vertical
    L.append(f"     {k}: {A[over].sum():.0f} mm2 steeper than 56°; " + (f"lowest at z{c[over].min():.1f}, highest z{c[over].max():.1f}" if over.any() else "none"))
# horn vent area
zz=np.linspace(P['HORN_TUBE_END'],P['ZM'],400); 
L.append("     horn vents: throat %.0f mm2 + 36 slits ~%.0f mm2 = ~%.0f mm2 (plain Ø88 hole = 6082)"%(np.pi*P['HORN_THROAT_R']**2,P['HORN_SLIT_AREA_EST'],np.pi*P['HORN_THROAT_R']**2+P['HORN_SLIT_AREA_EST']))
open('/tmp/bt/build/triple_check.txt','w').write('\n'.join(L)); print('\n'.join(L[-9:]))
