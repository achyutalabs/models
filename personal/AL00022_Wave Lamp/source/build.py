# AL00022 Wave lamp: add Achyuta Labs logo inlay to base front + lotus inlay in top cover
import sys, numpy as np, trimesh, manifold3d as mf
sys.path.insert(0,'/tmp/wave/src'); from logo2 import logo_cs
L='/mnt/project-files/logos/achyuta-labs/'
OUT=sys.argv[1]; VAR=sys.argv[2]  # 'A' original 16 mm base, 'B' base +RAISE skirt
RAISE=float(sys.argv[3]) if len(sys.argv)>3 else 10.0
LOGO_W=float(sys.argv[4]) if len(sys.argv)>4 else (56.0 if VAR=='A' else 90.0)
LOTUS_W=float(sys.argv[5]) if len(sys.argv)>5 else 44.0
INLAY=0.6  # depth of the base logo inlay
LABS_BOLD=float(sys.argv[6]) if len(sys.argv)>6 else 0.25  # per side, keeps the small LABS strokes printable with a 0.4 nozzle
def tm2mf(m):
    m=trimesh.Trimesh(m.vertices,m.faces); m.merge_vertices(); 
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
def mf2tm(M):
    me=M.to_mesh(); return trimesh.Trimesh(me.vert_properties[:,:3],me.tri_verts)
base=tm2mf(trimesh.load('/tmp/wave/base_lower.stl')); print('base status',base.status(),base.volume())
boss=trimesh.load('/tmp/wave/base_upper.stl')  # original boss above z=15.5, kept untouched as its own part
cover=tm2mf(trimesh.load('/tmp/wave/rot_obj_1.stl')).rotate([0,0,90]); print('cover status',cover.status())
dz=0.0
if VAR=='B':
    dz=RAISE
    # skirt footprint = base section at z=3: keeps the bottom cable groove + Ø24 lamp-kit hole open (they reach the back face)
    _s=trimesh.load('/tmp/wave/base_lower.stl').section([0,0,1],[0,0,3.0])
    out=mf.CrossSection.even_odd([np.asarray(e)[:,:2] for e in _s.discrete])
    sk=out.extrude(RAISE+0.5)   # 0.5 mm overlap into the old base bottom (old underside text is shallower than that)
    # taller base-cover cup so it still reaches its original seat
    cap=trimesh.load('/tmp/wave/rot_obj_2.stl'); v=cap.vertices.copy(); v[v[:,2]>3,2]+=RAISE; cap.vertices=v
    cap.export(f'{OUT}/base_cover.stl'); print('cap',cap.bounds.round(2).tolist(),cap.is_watertight)
    base=base.translate([0,0,dz])+sk
H=16.0+dz   # height of outer wall
# --- front logo inlay (front = +Y face, cable slot exits at -Y face)
lg=logo_cs(L+'achyuta-labs-horizontal.svg',width=LOGO_W)
# print tweak: LABS strokes are ~0.4 mm at 90 mm wide; embolden LABS only by 0.12 mm per side so the 0.4 nozzle keeps them
_b=lg.bounds(); _box=mf.CrossSection.square([LOGO_W*0.3,(_b[3]-_b[1])*0.22]).translate([_b[2]-LOGO_W*0.3,_b[1]])
lg=(lg-_box)+((lg^_box).offset(LABS_BOLD,mf.JoinType.Round))
lg=lg.mirror([1,0])  # rotate([90,0,0]) mirrors x as seen from +Y
b=lg.bounds(); lh=b[3]-b[1]; print('logo',LOGO_W,'x',round(lh,2),'on wall',H)
zc=H/2
# extrude along +Z then rotate so the 2D (x,y) -> world (x,z), depth along -Y into the wall
ex=lg.extrude(INLAY+0.5)            # z in [0, INLAY+0.5]
ex=ex.rotate([90,0,0])              # (x,y,z)->(x,-z,y): depth now along -Y, logo up = +Z
ex=ex.translate([0,40+0.5,zc])      # front face at y=40; inlay occupies y in [40-INLAY, 40+0.5]
ex=ex*mf.Manifold.cube([300,300,300],center=True).translate([0,40-INLAY+150-0.0,0]) if False else ex
inlay=ex - mf.Manifold.cube([300,10,300],center=True).translate([0,40+5,0])  # trim to flush face
if VAR=='U':
    # logo with text on the UNDERSIDE of the base: stacked lockup in the free left half (groove + Ø24 hole at centre, designer marks at +X)
    UX=float(sys.argv[7]) if len(sys.argv)>7 else -50.0
    st=logo_cs(L+'achyuta-labs-stacked.svg',width=LOGO_W)
    _b=st.bounds(); _box=mf.CrossSection.square([LOGO_W*0.35,(_b[3]-_b[1])*0.12]).translate([_b[2]-LOGO_W*0.35,_b[1]])
    st=(st-_box)+((st^_box).offset(LABS_BOLD,mf.JoinType.Round))
    st=st.mirror([0,1]).translate([UX,0])   # mirrored so it reads upright from below when the lamp is tipped back onto its cable side
    print('underside logo bounds',[round(v,2) for v in st.bounds()])
    inlay=st.extrude(INLAY+0.5).translate([0,0,-0.5]) ^ mf.Manifold.cube([400,200,INLAY]).translate([-200,-100,0])
if VAR=='U':
    # fill the original designer's 0.2 mm underside mark (text + square at +X) so only our logo remains
    base=base+mf.Manifold.cube([42,56,0.6]).translate([26,-25,0])
base_cut=base-inlay
# --- top cover lotus: visible face = cover z=0 (cover is printed rim-up, installed rim-down)
lo=logo_cs(L+'achyuta-labs-icon.svg',width=LOTUS_W)
lot=lo.extrude(0.8)   # full plate thickness (0..0.8)
cover_cut=cover-lot
lot_in=lot^cover
boss.apply_translation([0,0,dz]); boss.export(f'{OUT}/base_boss.stl')
for n,M in [('base',base_cut),('base_logo',inlay),('top_cover',cover_cut),('top_lotus',lot_in)]:
    t=mf2tm(M); t.export(f'{OUT}/{n}.stl'); print(n,t.bounds.round(2).tolist(),'wt',t.is_watertight,'vol',round(t.volume/1000,2))
open(f'{OUT}/dz.txt','w').write(str(H))
