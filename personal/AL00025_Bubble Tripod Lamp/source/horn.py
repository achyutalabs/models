# v5 horn cavity top (Harman Kardon Aura idea, wider): globe c=90 cut at r54, trumpet dives 25 mm to an open Ø60 throat
import numpy as np, trimesh
OUT='/tmp/render/m/'
ns={}; exec(open('/tmp/bt/concepts.py').read().split('# ---- dimensions')[0],ns); ribbed_sphere,revolve=ns['ribbed_sphere'],ns['revolve']
RG,C,RNECK=78,90,38.5; CONE=np.radians(52)
r_t=RG*np.cos(CONE); dz_t=RG*np.sin(CONE); zl=(r_t-RNECK)/np.tan(CONE); ZG=145+zl+dz_t
ze=lambda r: ZG+C*np.sqrt(np.clip(1-(r/RG)**2,0,1))
RM=54; ZM=ze(RM); RT=30; ZT=258; ZTUBE=254
p=[(RNECK,135),(RNECK,145),(r_t,145+zl)]+[(RG*np.cos(a),ZG+RG*np.sin(a)) for a in np.linspace(-CONE,0,50)[1:]]
p+=[(RG*np.cos(t),ZG+C*np.sin(t)) for t in np.linspace(0,np.arccos(RM/RG),80)[1:]]
globe=revolve(p); globe.export(OUT+'g5_globe.glb')
# horn: rolled lip then trumpet (exponential-ish) down to the throat, then a short tube
P0,P1,P2,P3=np.array([RM,ZM]),np.array([RM-9,ZM+3.5]),np.array([RT+3,ZT+8]),np.array([RT,ZT])
t=np.linspace(0,1,90)[:,None]; B=(1-t)**3*P0+3*(1-t)**2*t*P1+3*(1-t)*t**2*P2+t**3*P3
hp=np.r_[B,[[RT,ZTUBE]]]
def horn(nslit, frac, name, extra=()):
    nt=720; th=np.linspace(0,2*np.pi,nt,endpoint=False); n=len(hp)
    V=np.array([[r*np.cos(a),r*np.sin(a),z] for r,z in hp for a in th]); F=[]; G=[]
    for i in range(n-1):
        r,z=hp[i]
        for j in range(nt):
            a,b,c,d=i*nt+j,i*nt+(j+1)%nt,(i+1)*nt+(j+1)%nt,(i+1)*nt+j
            slit= nslit and (ZT+2<z<ZM-3) and ((th[j]*nslit/(2*np.pi))%1<frac)
            (G if slit else F).extend([[a,b,c],[a,c,d]])
    m=trimesh.Trimesh(V,np.array(F)); sl=trimesh.Trimesh(V,np.array(G)).area if G else 0
    throat=np.pi*RT**2 - sum(np.pi*e[1]**2 for e in extra if isinstance(e,tuple))
    ms=[m]+[e[0] for e in extra if isinstance(e,tuple)]
    trimesh.util.concatenate(ms).export(OUT+'h5_'+name+'.glb'); print(name,'slits %.0f + throat %.0f = %.0f mm2'%(sl,throat,sl+throat))
print('mouth z %.1f depth %.1f'%(ZM,ZM-ZT))
horn(36,0.38,'A')   # open throat + 36 rib slits
bub=ribbed_sphere(16,28,1.0,ZT+3); spokes=[]
for k in range(3):
    a=k*2*np.pi/3; s=trimesh.creation.box([16,2,2]); s.apply_translation([23*np.cos(a),23*np.sin(a),ZT+2]); s.apply_transform(trimesh.transformations.rotation_matrix(0,[0,0,1])); 
    R=trimesh.transformations.rotation_matrix(a,[0,0,1]); s=trimesh.creation.box([16,2,2]); s.apply_translation([23,0,ZT+2]); s.apply_transform(R); spokes.append(s)
horn(36,0.38,'B',extra=[(trimesh.util.concatenate([bub]+spokes),16)])
