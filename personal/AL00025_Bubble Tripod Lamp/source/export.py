import numpy as np, trimesh, json, os
S='/tmp/bt/build/stl/'; O='/tmp/bt/build/print/'; os.makedirs(O,exist_ok=True)
P=json.load(open('/tmp/bt/build/params.json')); fr=np.load('/tmp/bt/build/foot_frames.npy')
N='AL00025_Bubble Tripod Lamp_'
def lo(t): t.apply_translation([0,0,-t.bounds[0,2]]); return t
def put(k,t,name): t=lo(t); t.export(O+N+name+'.stl'); print(name,np.round(t.extents,1),len(t.faces),'tris')
put('globe',trimesh.load(S+'asm_globe.stl'),'globe (white)')
h=trimesh.load(S+'asm_horn.stl'); h.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); put('horn',h,'horn insert (white, flange down)')
put('base',trimesh.load(S+'asm_base.stl'),'base')
f=trimesh.load(S+'asm_foot1.stl'); f.apply_transform(np.linalg.inv(fr[0])); put('foot',f,'foot (joint face down, print 3)')
c=trimesh.load(S+'asm_cap1.stl'); c.apply_transform(np.linalg.inv(fr[0])); put('cap',c,'foot screw cover cap (print 3)')
put('pin',trimesh.load(S+'asm_pin.stl'),'pin 5mm (print 6)')
put('ring',trimesh.load(S+'asm_ring.stl'),'ring sleeve')
pl=trimesh.load(S+'asm_plate.stl'); lg=trimesh.load(S+'asm_plate_logo.stl'); z0=pl.bounds[0,2]
pl.apply_translation([0,0,-z0]); lg.apply_translation([0,0,-z0]); pl.export(O+N+'bottom plate.stl'); lg.export(O+N+'bottom plate logo inlay.stl'); print('plate',np.round(pl.extents,1))
c=trimesh.load('/tmp/bt/build/M3_B22_cup_v7_notabs.stl'); c.export(O+N+'B22 cup (Lamp 1 proven, no tabs).stl')
