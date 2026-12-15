exec(open('fitsec.py').read().split('col={')[0])
from matplotlib.patches import Polygon as P
import trimesh,numpy as np
from manifold3d import Manifold,Mesh
def ld(f,rot=False,dz=0):
    m=trimesh.load(f); M=Manifold(Mesh(vert_properties=m.vertices.astype(np.float32),tri_verts=m.faces.astype(np.uint32)))
    if rot: M=M.rotate((180,0,0))
    return M.translate((0,0,dz))
hol=[('#ffffff',[(0,10),(16,10),(16,37),(0,37)]),('#e8463c',[(0,7),(17.75,7),(17.75,10),(0,10)]),('#ffffff',[(0,-1),(16,-1),(16,7),(0,7)]),('#ffffff',[(0,-18),(5,-18),(16,-1),(0,-1)])]
fig,ax=plt.subplots(figsize=(11,9),dpi=150)
for c,pts in hol:
    for sgn in (1,-1):
        ax.add_patch(P([(sgn*x,y) for x,y in pts],fc=c,ec='#555',lw=1,zorder=1))
ax.plot([0,0],[-18,-34],color='#c0302a',lw=4)
parts=[('#3fbf5a',ld('minout6/M1_collar_top_v3_twistlock.stl')),('#4a90e2',ld('minout7/M3_B22_cup_v6.stl',True,10)),('#d9d9d9',ld('minout6/M2_shade_seat_v3_twistlock.stl',False,1.6))]
for c,M in parts:
    for p in M.rotate((-90,0,0)).slice(0).to_polygons(): ax.add_patch(P(np.array(p),fc=c,ec='#333',lw=.8,zorder=3))
ax.text(0,24,'white sleeve Ø32 x 27\n(bulb goes in here)',ha='center',fontsize=11)
ax.annotate('red ring Ø35.5 sits FLAT on the cup shoulder,\n3 ribs hold it (no wobble)',(17,8.5),(24,26),fontsize=11,arrowprops=dict(arrowstyle='->'))
ax.annotate('guide holds the body\n(3 ribs, Ø32.4)',(-16.5,2),(-62,-6),fontsize=11,arrowprops=dict(arrowstyle='->'))
ax.annotate('disc 3 mm, flush with collar top,\n6 crush bumps = snug in Ø58',(-28,8.5),(-66,24),fontsize=11,arrowprops=dict(arrowstyle='->'))
ax.annotate('tapered end hangs free,\ncable straight down',(3,-20),(10,-32),fontsize=11,arrowprops=dict(arrowstyle='->'))
ax.set_xlim(-68,70); ax.set_ylim(-36,42); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('B22 cup v6 with the real Goldmedal holder shape (cut through the middle)\nfull 9 mm side slot (not in this cut): slide the cable in from the side, plug stays outside',fontsize=13)
plt.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_B22_cup_v6_section.png',facecolor='white',bbox_inches='tight')
