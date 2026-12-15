import numpy as np, trimesh, sys, os
N_RIB=96; RIB_D=1.8
def cr(pts, n=24):
    P=np.array(pts,float); P=np.vstack([P[0],P,P[-1]]); out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for t in np.linspace(0,1,n,endpoint=False):
            t2,t3=t*t,t*t*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-2]); return np.array(out)
def sphere_pts(R,zc,a0,a1,n=9):
    return [(R*np.cos(a),zc+R*np.sin(a)) for a in np.radians(np.linspace(a0,a1,n))]
SHADES={
 'T1_Cap':[(0,0),(32,0),(32,12),(46,15),(72,22),(88,30),(90,38),(84,48),(72,64),(54,80),(40,88),(0,89)],
 'T2_Lantern':[(0,0),(32,0),(32,10),(46,14),(58,30),(60,42),(52,62),(48,66),(58,82),(60,96),(52,118),(48,122),(58,138),(60,152),(54,170),(40,181),(0,183)],
 'T3_Pagoda':[(0,0),(32,0),(32,10),(60,12),(78,22),(80,36),(70,50),(58,56),(66,64),(68,80),(58,94),(48,98),(52,106),(54,120),(44,134),(28,142),(0,144)],
 'T4_Moon':[(0,0),(32,0),(32,8)]+sphere_pts(75,78,-64,80,12)+[(0,153)],
}
BASES={
 'B1_Stalk':[(0,0),(46,0),(48,3),(46,8),(42,50),(38,100),(36,126),(34,130),(0,130)],
 'B2_Pebble':[(0,0),(34,0),(46,8),(53,26),(51,46),(43,60),(36,64),(0,64)],
 'B3_Drum':[(0,0),(40,0),(42,2),(42,52),(40,55),(0,55)],
 'B4_Halo':[(0,0),(64,0),(73,6),(77,18),(74,30),(60,39),(40,42),(0,42)],
}
def revolve(pts, ribs=True, nseg=None):
    prof=cr(pts); r=prof[:,0]; z=prof[:,1]
    T=N_RIB*6; th=np.linspace(0,2*np.pi,T,endpoint=False)
    rib=np.sqrt(np.abs(np.cos(N_RIB*th/2))) if ribs else np.zeros(T)
    fade=np.clip((r-8)/16,0,1)
    R=r[:,None]+RIB_D*fade[:,None]*(rib[None,:]-0.5)
    R=np.maximum(R,0)
    X=R*np.cos(th)[None,:]; Y=R*np.sin(th)[None,:]; Z=np.repeat(z[:,None],T,1)
    V=np.stack([X,Y,Z],-1).reshape(-1,3); M=len(prof); F=[]
    i=np.arange(M-1)[:,None]; j=np.arange(T)[None,:]; jn=(j+1)%T
    a=i*T+j; b=i*T+jn; c=(i+1)*T+j; d=(i+1)*T+jn
    F=np.concatenate([np.stack([a,b,d],-1).reshape(-1,3),np.stack([a,d,c],-1).reshape(-1,3)])
    m=trimesh.Trimesh(V,F,process=True); m.merge_vertices(); return m
def height(pts): return max(p[1] for p in pts)
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for k,v in {**SHADES,**BASES}.items():
        m=revolve(v); m.export(f'{out}/{k}.glb'); print(k, m.bounds[1]*2, height(v), len(m.faces))
