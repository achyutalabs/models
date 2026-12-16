import sys,numpy as np,trimesh
from manifold3d import Manifold,Mesh
def L(f):
    t=trimesh.load(f); return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
B=L('bulb-bases/stl/B22_base_Column.stl'); zt=B.bounding_box()[5]; print('Column collar top z',round(zt,2))
old='Lamp 1 - Column B22 (blue base, white shade)/stl/Shade_'
RC={'Cascade':63.8,'Duo':65.8,'Stack':49.8}
for k in sys.argv[1:]:
    O=L(old+k+'.stl'); N=L('/tmp/v3/Shade_%s_v3.stl'%k)
    C=Manifold.cylinder(60,RC[k],RC[k],256).translate((0,0,-1))
    a=O^C; b=N^C
    print(k,'seat region vol old/new',round(a.volume(),2),round(b.volume(),2),'sym diff',round((a-b).volume()+(b-a).volume(),3))
    for nm,S in (('old',O),('new',N)):
        S=S.translate((0,0,zt-34)); r=[]
        for ang in (0,-25):
            p=S.rotate((0,0,ang))
            r.append((ang,round((B^p).volume(),2),round((B^p.translate((0,0,-0.1))).volume(),2),round((B^p.translate((0,0,0.4))).volume(),2),round((B^p.translate((0.25,0,0))).volume(),2)))
        print(' ',nm,'(twist, seated overlap, down0.1, up0.4, shift0.25)',r)
