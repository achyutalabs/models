import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import trimesh,numpy as np
from manifold3d import Manifold,Mesh
from cob_bases import save
from keys import ledge_notches, tabs
FT='/mnt/project-files/modular-lamp/fit-test/stl_min/'
def L(f):
    t=trimesh.load(f); return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
m1=L(FT+'M1_collar_top.stl')-ledge_notches(7.0)
save(m1,'M1_collar_top_v2_keyed')
cup=L('minout4/M3_B22_cup_v4.stl').rotate((180,0,0))   # disc top at z0, disc bottom at -1.6
cup=(cup+tabs(-1.6)).rotate((180,0,0))
save(cup,'M3_B22_cup_v5_keyed')
d=L(FT+'M4_COB_disc_30mm_v3.stl')      # disc z0..1.6, bottom at 0
d=(d+tabs(0.0)).rotate((180,0,0))       # print tabs up
save(d,'M4_COB_disc_v4_keyed')
