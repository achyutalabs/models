# AL00025 foot joint detail: section through foot 1 (at 90 deg) on its axis + joint-face view
import numpy as np, trimesh, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from manifold3d import Manifold, Mesh
from matplotlib.patches import Polygon as MP
S='/tmp/bt/build/stl/'; P=json.load(open('/tmp/bt/build/params.json')); fr=np.load('/tmp/bt/build/foot_frames.npy')
def man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
M={k:man(trimesh.load(S+f'asm_{k}.stl')) for k in ['base','foot1','cap1','plate']}
F=fr[0]
scr=Manifold.cylinder(P['SCREW_L'],1.5,1.5,32).translate((0,0,-(P['SCREW_L']-P['SCREW_SEAT'])))+Manifold.cylinder(P['HEAD_H'],2.75,2.75,32).translate((0,0,P['SCREW_SEAT']))
from manifold3d import CrossSection
Rh=5.5/np.sqrt(3); ins=CrossSection([[(Rh*np.cos(np.radians(60*k)),Rh*np.sin(np.radians(60*k))) for k in range(6)]]).extrude(2.4).translate((0,0,P['NUT_Z']-1.2))-Manifold.cylinder(30,1.5,1.5,32).translate((0,0,-15))
M['screw']=scr.transform(F[:3,:4]); M['insert']=ins.transform(F[:3,:4])
c=np.array([0,P['FH'],P['ZF']])
M['bumper']=Manifold.cylinder(P['OR_CS'],P['GR_RI']+P['OR_CS'],P['GR_RI']+P['OR_CS'],64).translate((0,P['FH'],P['FOOT_FLOOR']-(P['OR_CS']-P['GR_DEP'])))-Manifold.cylinder(10,P['GR_RI'],P['GR_RI'],64).translate((0,P['FH'],-3))
col=dict(base='#8CC6E6',foot1='#6FB3DA',cap1='#4F9CC8',plate='#8CC6E6',screw='#555',insert='#C9A43A',bumper='#333')
fig,ax=plt.subplots(1,2,figsize=(16,9),gridspec_kw=dict(width_ratios=[1.6,1]))
a=ax[0]
for k,m in M.items():
    s=m.rotate((0,90,0)).slice(0.0)    # plane x=0 -> after rotating about y the old x becomes -z
    for p in s.to_polygons():
        p=np.array(p); a.add_patch(MP(np.c_[p[:,1],-p[:,0]] if False else np.c_[p[:,1],p[:,0]],closed=True,fc=col[k],ec='k',lw=0.4,alpha=0.95))
a.set_aspect('equal'); a.set_xlim(20,118); a.set_ylim(-6,80); a.axhline(P['FOOT_FLOOR']-(P['OR_CS']-P['GR_DEP']),color='#a0522d',lw=2)
a.text(95,-4.5,'table',color='#a0522d')
def note(xy,txt,xyt): a.annotate(txt,xy,xyt,fontsize=10,arrowprops=dict(arrowstyle='->',lw=0.8))
# positions in section (y,z) using the foot frame
def lp(z,x=0): v=F@np.array([x,0,z,1.0]); return (v[1],v[2])
note(lp(P['NUT_Z']),'plain M3 hex nut, slid sideways\ninto a slot in the boss from inside',(22,64))
note(lp(-11),'solid boss Ø%.0f in the base'%(2*P['BOSS_R']),(25,50))
note(lp(5),'M3x20 socket screw',(60,72))
note(lp(28),'press-in cover cap\n(ribbed, flush with the foot)',(88,58))
note(lp(-4,P['PIN_SP']) if False else lp(6),'joint face; 2 Ø5 pins above/below the screw',(40,6))
note((P['FH']+6,P['FOOT_FLOOR']-0.3),'10x2 rubber O-ring pressed\ninto a groove (no adhesive)',(96,14))
a.set_title('Section through one foot on its screw axis (assembly mm)',fontsize=12); a.set_xlabel('distance from lamp centre'); a.set_ylabel('height')
# right: joint face of the foot, looking along the axis
b=ax[1]; Fi=np.linalg.inv(F)
fl=M['foot1'].transform(Fi[:3,:4]).slice(0.3)
for p in fl.to_polygons():
    p=np.array(p); b.add_patch(MP(p,closed=True,fc=col['foot1'],ec='k',lw=0.5))
b.set_aspect('equal'); b.set_xlim(-26,26); b.set_ylim(-26,26)
b.set_title('Foot joint face (sits on the base land)',fontsize=12)
b.text(0,-24,'centre: Ø3.4 screw hole   above/below: Ø5.5 pin holes',ha='center',fontsize=9)
fig.suptitle('AL00025 Bubble Tripod Lamp: screw-on feet (captive nut, no glue, no insert) + O-ring anti-slip',fontsize=14)
plt.tight_layout(); plt.savefig('/tmp/bt/build/AL00025_foot_joint_detail.png',dpi=110)
