exec(open('fitsec.py').read().split('col={')[0])
from matplotlib.patches import Rectangle, Polygon as P
fig,ax=plt.subplots(figsize=(10,9),dpi=150)
ax.add_patch(Rectangle((-16,7),32,27,fc='#ffffff',ec='#666',lw=1.2,hatch='..',zorder=1))
ax.add_patch(Rectangle((-17.7,-18),35.4,25,fc='#e8463c',ec='#8a1c16',lw=1.2,alpha=.85,zorder=1))
ax.plot([0,0],[-18,-38],color='#c0302a',lw=4)
for c,M in [('#3fbf5a',man('M1_collar_top',0)),('#8ec5e8',man('../lamp/minout4/M3_B22_cup_v4',0) if False else None)]:
    pass
import trimesh,numpy as np
from manifold3d import Manifold,Mesh
def ld(f,rot=False,dz=0):
    m=trimesh.load(f); M=Manifold(Mesh(vert_properties=m.vertices.astype(np.float32),tri_verts=m.faces.astype(np.uint32)))
    if rot: M=M.rotate((180,0,0))
    return M.translate((0,0,dz))
parts=[('#3fbf5a',ld('/mnt/project-files/modular-lamp/fit-test/stl_min/M1_collar_top.stl')),('#8ec5e8',ld('minout4/M3_B22_cup_v4.stl',True,7)),('#d9d9d9',ld('/mnt/project-files/modular-lamp/fit-test/stl_min/M2_shade_seat_cone_v2.stl',False,1.6))]
for c,M in parts:
    for p in M.rotate((-90,0,0)).slice(0).to_polygons(): ax.add_patch(P(np.array(p),fc=c,ec='#333',lw=.8,zorder=3))
ax.text(0,22,'white sleeve\nØ32 x 27\n(bulb goes in here)',ha='center',fontsize=11)
ax.text(0,-6,'red body\nØ35.5 x 25',ha='center',color='white',fontsize=11,zorder=4)
ax.annotate('M3 v4 cup: Ø36.4 inside,\n3 crush ribs, holder just drops in',(19.5,-10),(30,-22),fontsize=11,arrowprops=dict(arrowstyle='->'))
ax.annotate('cable out the bottom,\nslides in through a side slot',(1,-30),(8,-42),fontsize=11,arrowprops=dict(arrowstyle='->'))
ax.annotate('disc rests on M1 ledge',(-27,7.5),(-60,22),fontsize=11,arrowprops=dict(arrowstyle='->'))
ax.annotate('M1',(-38,1),(-58,-6),fontsize=11,arrowprops=dict(arrowstyle='->'))
ax.annotate('M2 v2',(40,4),(46,12),fontsize=11)
ax.set_xlim(-62,72); ax.set_ylim(-46,40); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('B22 cup v4 with the Goldmedal holder (cut through the middle)',fontsize=14)
plt.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_fit_test_B22_cup_v4.png',facecolor='white',bbox_inches='tight')
