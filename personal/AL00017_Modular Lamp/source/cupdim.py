exec(open('fitsec.py').read().split('col={')[0])
from matplotlib.patches import Polygon as P
import trimesh,numpy as np
from manifold3d import Manifold,Mesh
def ld(f,rot=False,dz=0):
    m=trimesh.load(f); M=Manifold(Mesh(vert_properties=m.vertices.astype(np.float32),tri_verts=m.faces.astype(np.uint32)))
    if rot: M=M.rotate((180,0,0))
    return M.translate((0,0,dz))
fig,ax=plt.subplots(figsize=(13,10),dpi=150)
Z=0  # collar top / cup top
hol=[('#ffffff',[(0,0),(16,0),(16,27),(0,27)]),('#e8463c',[(0,-1.5),(17.75,-1.5),(17.75,0),(0,0)]),('#ffffff',[(0,-10.5),(16,-10.5),(16,-1.5),(0,-1.5)]),('#ffffff',[(0,-24.5),(5,-24.5),(16,-10.5),(0,-10.5)])]
for c,pts in hol:
    for sgn in (1,-1): ax.add_patch(P([(sgn*x,y) for x,y in pts],fc=c,ec='#777',lw=1,ls='--',zorder=1))
cup=ld('minout7/M3_B22_cup_v6.stl',True,0)
for p in cup.rotate((-90,0,0)).slice(0).to_polygons(): ax.add_patch(P(np.array(p),fc='#4a90e2',ec='#222',lw=.9,zorder=3,alpha=.9))
def dim(x1,x2,y,t,off=0):
    ax.annotate('',(x1,y),(x2,y),arrowprops=dict(arrowstyle='<->',lw=1)); ax.text((x1+x2)/2,y+0.6+off,t,ha='center',fontsize=11,fontweight='bold')
def vdim(x,y1,y2,t,ha='left'):
    ax.annotate('',(x,y1),(x,y2),arrowprops=dict(arrowstyle='<->',lw=1)); ax.text(x+(1 if ha=='left' else -1),(y1+y2)/2,t,ha=ha,va='center',fontsize=11,fontweight='bold')
dim(-17.7,17.7,3.5,'ring pocket Ø35.4 at ribs (Ø36.0 between)')
dim(-16.05,16.05,-9,'body guide Ø32.1 at ribs (Ø32.9 between)')
dim(-28.8,28.8,6.5,'disc Ø57.6, bumps to Ø58.3 (collar bore Ø58)')
dim(-19.6,19.6,-18.5,'guide outside Ø39.2')
vdim(31,0,-3,'disc 3.0 thick\n(sits on the collar ledge,\ntop flush with collar top)')
vdim(-22,0,-1.6,'pocket 1.6 deep\n(ring 1.5)',ha='right')
vdim(-22,-1.6,-9.6,'guide 8.0\n(grips the straight part;\n23 below ring incl. taper)',ha='right')
ax.text(0,14,'HOLDER (dashed, your measurements)\nwhite sleeve Ø32 x 27\nred ring Ø35.5 x 1.5\nwhite body Ø32, 23 below ring incl. taper',ha='center',fontsize=11,color='#555')
ax.text(30,-12,'9 mm cable slot runs the\nfull height at the back\n(not in this cut)',fontsize=11,color='#1a5fb4')
ax.set_xlim(-50,52); ax.set_ylim(-28,30); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('AL00017 B22 cup v6: dimensions (cut through the middle, mm)',fontsize=15)
plt.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_B22_cup_v6_dimensions.png',facecolor='white',bbox_inches='tight')
