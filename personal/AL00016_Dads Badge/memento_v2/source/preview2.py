import numpy as np, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
B='/mnt/project-files/dads-badge/stl_v10/AL00016_Dads Badge_'
def Tr(x,y,z): return trimesh.transformations.translation_matrix([x,y,z])
Rx=trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])
def sub(m):
    if len(m.faces)<30000:
        v,f=trimesh.remesh.subdivide_to_size(m.vertices,m.faces,max_edge=2.0); m=trimesh.Trimesh(v,f)
    return m
def draw(ax,parts,L=np.array([-0.4,-0.8,0.6])):
    L=L/np.linalg.norm(L);FF=[];FC=[]
    for m,cc in parts:
        m=sub(m);sh=np.clip(m.face_normals@L,0,1)*0.6+0.4
        FF.append(m.triangles);FC.append(np.clip(np.array(cc)[None]*sh[:,None],0,1))
    ax.add_collection3d(Poly3DCollection(np.concatenate(FF),facecolors=np.concatenate(FC),edgecolor='none'))
blk=(0.3,0.3,0.32)
cols={'yellow':(0.97,0.78,0.1),'red':(0.78,0.13,0.16),'white':(0.93,0.91,0.85),'green':(0.0,0.6,0.3)}
fig=plt.figure(figsize=(18,8),dpi=100)
# 1 assembly
ax=fig.add_subplot(131,projection='3d')
rim=trimesh.load('AL00016_Memento_v2_rim_black.stl');rim.apply_transform(Tr(0,2,120)@Rx)
parts=[(rim,blk)]
for k,cc in cols.items():
    m=trimesh.load(B+k+'.stl');m.apply_transform(Tr(0,2,120)@Rx@Tr(0,0,1.2));parts.append((m,cc))
st=trimesh.load('AL00016_Memento_v2_stand_black.stl');parts.append((st,blk))
s=trimesh.load('AL00016_Memento_v2_strip_black.stl');s.apply_transform(Tr(0,-28.4,23)@Rx);parts.append((s,(0.15,0.15,0.16)))
draw(ax,parts);ax.set_xlim(-90,90);ax.set_ylim(-90,90);ax.set_zlim(0,180);ax.set_box_aspect((1,1,1));ax.view_init(12,-62);ax.axis('off');ax.set_title('Assembled, 180 mm',fontsize=16)
# 2 rim foot close-up (print frame)
ax=fig.add_subplot(132,projection='3d')
r=trimesh.load('AL00016_Memento_v2_rim_black.stl');draw(ax,[(r,blk)],np.array([0.3,0.5,0.8]))
ax.set_xlim(-30,30);ax.set_ylim(-85,-25);ax.set_zlim(-20,40);ax.set_box_aspect((1,1,1));ax.view_init(35,-120);ax.axis('off');ax.set_title('Rim foot + D-stem + lugs (one piece, as printed)',fontsize=14)
# 3 socket
ax=fig.add_subplot(133,projection='3d')
draw(ax,[(st,blk)],np.array([0.3,-0.5,0.9]))
ax.set_xlim(-25,25);ax.set_ylim(-25,25);ax.set_zlim(30,80);ax.set_box_aspect((1,1,1));ax.view_init(55,-60);ax.axis('off');ax.set_title('Socket in the neck',fontsize=16)
plt.tight_layout();plt.savefig('/tmp/mem2.png',facecolor='white')
