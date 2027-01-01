import numpy as np, trimesh, manifold3d as mf
def load(f):
    m=trimesh.load(f); return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
rim=load('AL00016_Memento_v5e_rim_black.stl'); st=load('AL00016_Memento_v5d_stand_black.stl')
# print frame -> world: x->x, y->z (+120), z->-y ; stem axis at print z=2 -> world y=-2; shift +2 to centre on socket
# rotation: world = (x, -(pz) , py) : rotate about X by +90 deg maps (x,y,z)->(x,-z,y)
R=rim.rotate([90,0,0]).translate([0,2,120])
def inter(a,b): return (a^b).volume()
print('bounds world',R.bounding_box())
print('locked overlap mm3',round(inter(R,st),2))
for dz in [0,2,4,6,8,10,12]:
    Ri=R.rotate([0,0,90]).translate([0,0,dz]) if False else R.translate([0,0,0])
# insertion: disc rotated 90 deg about the socket axis (z through 0,0), lifted by dz
for dz in [12,8,5,3,1.5,0.5,0]:
    Ri=R.rotate([0,0,90]).translate([0,0,dz])
    print('insert rot90 lift',dz,round(inter(Ri,st),2))
for ang in [90,70,50,30,15,8,4,0]:
    Ri=R.rotate([0,0,ang])
    print('turn at',ang,round(inter(Ri,st),2))
for ang in [-4,-8]: print('over-turn',ang,round(inter(R.rotate([0,0,ang]),st),2))
for dz in [0.5,1.0,2.0]: print('lift locked',dz,round(inter(R.translate([0,0,dz]),st),2))
print('rim bottom vs neck top gap (world z):', R.bounding_box())
