import trimesh,numpy as np,glob,os
from manifold3d import Manifold,Mesh
from bases3 import H
def L(f):
    m=trimesh.load(f); return Manifold(Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32))),m
def rad(M,z):
    ps=M.slice(z).to_polygons(); out=[]
    for p in ps:
        r=np.hypot(*np.array(p).T); out.append((round(float(r.min()),2),round(float(r.max()),2)))
    return sorted(out)
FT='minout6/'; F5='minout5/'; FS='/mnt/project-files/modular-lamp/fit-test/stl_min/'
B='/mnt/project-files/modular-lamp/cob-bases/stl/'
m1,_=L(FT+'M1_collar_top_v3_twistlock.stl'); m2,_=L(FT+'M2_shade_seat_v3_twistlock.stl')
cup,_=L(F5+'M3_B22_cup_v5_keyed.stl'); disc,_=L(F5+'M4_COB_disc_v4_keyed.stl')
cup=cup.rotate((180,0,0)); disc=disc.rotate((180,0,0))   # assembled orientation (disc top at z0 / tabs down)
print('== M1 collar (fit test) radii by height')
for z in [0.6,3,6.0,7.5,9.0,9.9]: print(' z',z,rad(m1,z))
print('== Base collars match M1? (base z = collar top -10 + z)')
for b in ['Bun','Column','Flare','Twin']:
    M,_=L(B+f'COB_base_{b}.stl'); zt=H['cob'][b]+22
    diffs=[]
    for z in [3,6,7.5,9]:
        a=[x for x in rad(M,zt-10+z) if x[0]<40]; c=[x for x in rad(m1,z) if x[0]<40]
        # compare only collar region rings (r<=36.5)
        a=[x for x in a if x[1]<=36.6]; c=[x for x in c if x[1]<=36.6]
        diffs.append((z,a==c,a if a!=c else ''))
    print(' ',b,diffs)
print('== Disc / cup OD vs bore')
print(' cup disc z-0.8',rad(cup,-0.8)[-1],' COB disc',rad(disc,0.8)[-1])
print('== Seating: cup on ledge (disc bottom on ledge top z7 -> cup z0 at 8.6)')
c=cup.translate((0,0,8.6))
for a in [0,1,2,3]: print(' rot',a,'deg overlap',round((m1^c.rotate((0,0,a))).volume(),2))
print(' drop 0.1 overlap',round((m1^c.translate((0,0,-0.1))).volume(),2), '(>0 = sits on ledge)')
print(' lateral shift 0.2/0.3 overlap',round((m1^c.translate((0.2,0,0))).volume(),2),round((m1^c.translate((0.3,0,0))).volume(),2))
d=disc.translate((0,0,7)); print(' COB disc rot0',round((m1^d).volume(),2),'rot2',round((m1^d.rotate((0,0,2))).volume(),2),'top z',round(d.bounding_box()[5],2),'collar top 10')
print('== Shade seat on collar (M2 v3 at z+1.6)')
s=m2.translate((0,0,1.6))
for ang in [0,-25]:
    p=s.rotate((0,0,ang))
    print(' twist',ang,'overlap',round((m1^p).volume(),2),'down0.1',round((m1^p.translate((0,0,-0.1))).volume(),2),'up0.4',round((m1^p.translate((0,0,0.4))).volume(),2),'shift0.4',round((m1^p.translate((0.4,0,0))).volume(),2),'shift0.6',round((m1^p.translate((0.6,0,0))).volume(),2))
print(' skirt radii',rad(s,4.5))
print('== Holder in cup (red Ø35.5 x 25 below joint at cup z0, white Ø32 above)')
red=Manifold.cylinder(25,17.75,17.75,128).translate((0,0,-25)); white=Manifold.cylinder(27,16,16,128)
print(' red vs cup overlap',round((cup^red).volume(),2),' red Ø35.3 overlap',round((cup^Manifold.cylinder(25,17.65,17.65,128).translate((0,0,-25))).volume(),2),' white overlap',round((cup^white).volume(),2))
print(' cup pocket floor top z',-25.5,' red bottom z -25 -> 0.5 gap')
print('== Cup inside COB bases (cup assembled at collar top -1.4)')
for b in ['Bun','Column','Flare','Twin']:
    M,_=L(B+f'COB_base_{b}.stl'); zt=H['cob'][b]+22
    cc=cup.translate((0,0,zt-1.4)); print(' ',b,'overlap',round((M^cc).volume(),2),'drop0.1',round((M^cc.translate((0,0,-0.1))).volume(),2),'cup bottom above floor by',round(zt-1.4-27.1,1))
print('== Watertight + bed fit (256x256)')
for f in sorted(glob.glob(B+'*.stl')+glob.glob('shades_out/*.stl')+glob.glob(FT+'*.stl')+glob.glob(F5+'*.stl')):
    _,t=L(f); e=t.extents; print(' ',os.path.basename(f),np.round(e,1),'wt',t.is_watertight,'fits',bool(e[0]<=250 and e[1]<=250 and e[2]<=250))
