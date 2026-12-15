import trimesh, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from manifold3d import Manifold, Mesh
D='/mnt/project-files/modular-lamp/fit-test/stl_min/'
def man(n,dz):
    m=trimesh.load(D+n+'.stl'); m.apply_translation((0,0,dz))
    return Manifold(Mesh(vert_properties=m.vertices.astype(np.float32),tri_verts=m.faces.astype(np.uint32)))
def sec(M):  # slice on XZ plane (y=0)
    return M.rotate((-90,0,0)).slice(0).to_polygons()
col={'M1':'#3fbf5a','M2':'#d9d9d9','M3':'#8ec5e8','M4':'#f2a7c3'}
fig,axs=plt.subplots(1,2,figsize=(16,5),dpi=150)
for ax,mid,mn,title in [(axs[0],'M4','M4_COB_disc_30mm','COB: M1 + M4 + M2'),(axs[1],'M3','M3_B22_grip_32mm','B22: M1 + M3 + M2')]:
    parts=[('M1',man('M1_collar_top',0)),(mid,man(mn,7)),('M2',man('M2_shade_seat_cone',-17))]
    for k,M in parts:
        for p in sec(M):
            p=np.array(p); p[:,0]*=-1
            ax.add_patch(Polygon(p,closed=True,fc=col[k],ec='#333',lw=0.8))
    ax.set_xlim(-6,47); ax.set_ylim(-4,22); ax.axvline(0,color='#999',ls='-.',lw=0.8); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title+'  (half section, centre line at left)',fontsize=14)
    ax.annotate('M2 cone sits on\nM1 45° chamfer',(34,9),(37,16),fontsize=10,arrowprops=dict(arrowstyle='->'))
    ax.annotate('disc rests on ledge,\n3 mm below M1 top',(27.5,7.1),(7,1.5),fontsize=10,arrowprops=dict(arrowstyle='->'))
    ax.annotate('M1 stands on table',(30,-0.3),(28,-3.5),fontsize=10)
    ax.annotate('cable / holder\ngoes down here',(5,-3.5),(1,-3.5),fontsize=10)
plt.tight_layout(); plt.savefig('/tmp/render/min_section.png',facecolor='white')
