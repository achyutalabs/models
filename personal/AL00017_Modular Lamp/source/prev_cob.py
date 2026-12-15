import trimesh,numpy as np,sys
from manifold3d import Manifold,Mesh
def M(p):
    t=trimesh.load(p); t.merge_vertices(); return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def T(m):
    me=m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts))
for k in ['Bun','Column','Flare','Twin']:
    b=M(f'cobout/COB_base_{k}.stl'); p=M(f'cobout/COB_bottom_plate_{k}.stl').translate((0,0,-3.3))
    T(b).export(f'/tmp/render/m2/cobB_{k}.glb'); T(p).export(f'/tmp/render/m2/cobP_{k}.glb')
    cut=Manifold.cube((400,400,400)).translate((-200,-400,-50))
    T(b-cut).export(f'/tmp/render/m2/cobBcut_{k}.glb'); T(p-cut).export(f'/tmp/render/m2/cobPcut_{k}.glb')
