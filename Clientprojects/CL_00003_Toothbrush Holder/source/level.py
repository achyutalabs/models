import trimesh,numpy as np
m=trimesh.load('src.ply'); n=m.face_normals; a=m.area_faces
k=np.abs(n[:,2])<0.6
C=(n[k]*a[k,None]).T@n[k]; w,v=np.linalg.eigh(C); d=v[:,0]; d*=np.sign(d[2])
print('axis',d, 'tilt deg',np.degrees(np.arccos(d[2])))
R=trimesh.geometry.align_vectors(d,[0,0,1]); m.apply_transform(R)
m.apply_translation(-m.bounds[0]*[0,0,1]); print(m.bounds)
for z in [0.5,1,2,3,4,6]:
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    print(z, 0 if s is None else round(sum(p.area for p in s.to_2D()[0].polygons_full)))
m.export('lev.ply')
