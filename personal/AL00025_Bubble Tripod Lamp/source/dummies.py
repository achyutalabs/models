# bought parts for drawings: Goldmedal B22 holder (measured), A60 bulb (measured 104.2 long, Ø59), 4 mm cable path
import numpy as np, trimesh
ZD=130.0
def rv(pts,n=96):
    pts=np.array(pts); th=np.linspace(0,2*np.pi,n,endpoint=False); V=[];F=[]
    for r,z in pts:
        for t in th: V.append([r*np.cos(t),r*np.sin(t),z])
    m=len(pts)
    for i in range(m-1):
        for j in range(n): a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; F+=[[a,b,c],[a,c,d]]
    return trimesh.Trimesh(np.array(V),np.array(F))
holder_w=rv([(0.1,ZD+27),(16,ZD+27),(16,ZD),(16,ZD-1.5),(16,ZD-10.5),(9,ZD-24.5),(2,ZD-24.5)])   # white sleeve + body
red=rv([(16,ZD-1.5),(17.7,ZD-1.5),(17.7,ZD),(16,ZD)])
bulb=rv([(0.1,ZD+12),(11,ZD+12),(11,ZD+26),(15,ZD+38),(29.5,ZD+80),(27,ZD+100),(16,ZD+115),(0.1,ZD+119)])
def cable_path(a=150):
    ca=np.radians(a); d=np.array([np.cos(ca),np.sin(ca)]); n=np.array([-d[1],d[0]])
    pts=[(0,0,ZD-24.5),(0,0,40),(0,0,20.6)]
    for s,o in ((4,0),(8,0),(12,3),(16,0),(20,-3),(24,0),(36,0),(48,0),(58,0)): p=d*s+n*o; pts.append((p[0],p[1],20.6))
    p=d*75; pts.append((p[0],p[1],8)); p=d*95; pts.append((p[0],p[1],2)); p=d*140; pts.append((p[0],p[1],2))
    return np.array(pts,float)
def tube_along(pts,r=2.0):
    ms=[]
    for a,b in zip(pts[:-1],pts[1:]):
        v=b-a; L=np.linalg.norm(v)
        if L<1e-6: continue
        c=trimesh.creation.cylinder(r,L,sections=16); T=trimesh.geometry.align_vectors([0,0,1],v/L); c.apply_transform(T); c.apply_translation((a+b)/2); ms.append(c)
        s=trimesh.creation.icosphere(1,r); s.apply_translation(b); ms.append(s)
    return trimesh.util.concatenate(ms)
cable=tube_along(cable_path())
if __name__=='__main__':
    O='/tmp/render/m/'
    for n,m in dict(holder=holder_w,red=red,bulb=bulb,cable=cable).items(): m.export(O+'d_'+n+'.glb')
