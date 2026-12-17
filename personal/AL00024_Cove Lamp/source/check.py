import numpy as np, trimesh
O='/home/claude/cove/out/'; P=np.load(O+'params.npy',allow_pickle=True).item()
body=trimesh.load(O+'Body.stl'); orb=trimesh.load(O+'Orb_shade.stl'); sp=trimesh.load(O+'Spacer.stl'); cup=trimesh.load(O+'B22_cup.stl')
print('body bounds', body.bounds.round(1)); print('P1S limit 256: ok' if body.extents.max()<=256 else 'TOO BIG')
# orb clearance to body (sphere part only, above skirt)
v=orb.vertices[orb.vertices[:,2]>P['z_rec']+P['R_ORB']*0+12]
idx=np.random.default_rng(0).choice(len(v),6000,replace=False)
from scipy.spatial import cKDTree
dist,_=cKDTree(body.vertices).query(v[idx])
print('orb sphere -> body min gap %.1f mm (at z %.1f)'%(dist.min(), v[idx][dist.argmin()][2]))
# skirt in recess
sk=orb.vertices[orb.vertices[:,2]<P['z_rec']+6]; r=np.hypot(sk[:,0],sk[:,1]); print('skirt r %.2f..%.2f, z min %.2f (recess floor %.2f)'%(r.min(),r.max(),sk[:,2].min(),P['z_rec']))
# wall thickness at chamber front / sides
for ang,lab in [(np.pi/2*3,'front -Y'),(0,'side +X'),(np.pi/2,'back +Y')]:
  for z in (5,25,45):
    o=np.array([0,0,z]); dvec=np.array([np.cos(ang),np.sin(ang),0])
    loc,_,_=body.ray.intersects_location([o],[dvec]); dd=np.sort(np.linalg.norm(loc-o,axis=1))
    print(f'  wall {lab} z{z}: hits {np.round(dd,1)}')
# stability: solid body uniform density + orb; footprint
m_body=body.volume; cg=body.center_mass
sl=body.section(plane_origin=[0,0,0.3],plane_normal=[0,0,1]); pts=sl.vertices[:,:2]
from scipy.spatial import ConvexHull; h=ConvexHull(pts); hp=pts[h.vertices]
print('CG body', cg.round(1), 'footprint y %.1f..%.1f x %.1f..%.1f'%(hp[:,1].min(),hp[:,1].max(),hp[:,0].min(),hp[:,0].max()))
for name,yy in [('front',hp[:,1].min()),('back',hp[:,1].max())]:
  print(f'  tip angle to {name}: %.1f deg'%np.degrees(np.arctan2(abs(yy-cg[1]),cg[2])))
print('  tip angle to side: %.1f deg'%np.degrees(np.arctan2(hp[:,0].max()-abs(cg[0]),cg[2])))
