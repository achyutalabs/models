# Bubble Pill lamp: outer profiles (r,z) for shade, base, ring. Overhang-limited curves (max 50 deg from vertical).
import numpy as np, trimesh
from scipy.optimize import brentq
W=140.0                      # shade width (concept: shade H/W 1.58, base W ~1.0, base H ~0.57W, ring OD ~0.58W)
SH_H=221.0; SH_R=70.0; SH_TOP=45.0; RING_R=40.5
B_H=80.0; B_R=70.5; B_FOOT=55.0; B_DECK=44.0
RING_H=12.0; GAP=0.5        # ring band on base deck; shade floor sits 0.5 above ring top
N_RIB=110; RIB_D=2.0
TH0=np.radians(50)

def curve(r0,z0,r1,z1,n=60,th0=TH0):
    """from (r0,z0) leaning at th0 (from vertical) to (r1,z1) where it is vertical. Works for growing/shrinking r and z up/down."""
    dr=r1-r0; dz=abs(z1-z0)
    f=lambda p: np.trapezoid(np.tan(th0*(1-np.linspace(0,1,400))**p),np.linspace(0,1,400))*dz-abs(dr)
    p=brentq(f,1e-3,50)
    u=np.linspace(0,1,n); du=np.tan(th0*(1-np.linspace(0,1,2000))**p)
    cum=np.concatenate([[0],np.cumsum((du[1:]+du[:-1])/2)/1999])*dz
    s=np.interp(u,np.linspace(0,1,2000),cum)
    return np.stack([r0+np.sign(dr)*s, z0+np.sign(z1-z0)*u*dz],1)

def shade_profile():
    lo=curve(RING_R,0,SH_R,44)
    hi=curve(SH_TOP,SH_H,SH_R,SH_H-40)[::-1]
    return np.vstack([lo,hi])
def base_profile():
    lo=curve(B_FOOT,0,B_R,30)
    hi=curve(B_DECK,B_H,B_R,B_H-40)[::-1]
    return np.vstack([lo,hi])

def revolve(prof, rib_fn=None, nt=720, cap_bot=None, cap_top=None):
    r=prof[:,0]; z=prof[:,1]; th=np.linspace(0,2*np.pi,nt,endpoint=False)
    R=r[:,None]+ (rib_fn(r,z,th) if rib_fn else 0)
    V=np.stack([R*np.cos(th),R*np.sin(th),np.repeat(z[:,None],nt,1)],-1).reshape(-1,3)
    M=len(prof); i=np.arange(M-1)[:,None]; j=np.arange(nt)[None,:]; jn=(j+1)%nt
    a=i*nt+j; b=i*nt+jn; c=(i+1)*nt+j; d=(i+1)*nt+jn
    F=[np.stack([a,b,d],-1).reshape(-1,3),np.stack([a,d,c],-1).reshape(-1,3)]
    V=np.vstack([V,[0,0,z[0]],[0,0,z[-1]]]); c0=len(V)-2; c1=len(V)-1
    F.append(np.stack([np.full(nt,c0),jn[0],j[0]],-1)); F.append(np.stack([np.full(nt,c1),(M-1)*nt+j[0],(M-1)*nt+jn[0]],-1))
    t=trimesh.Trimesh(V,np.concatenate(F),process=True); t.merge_vertices(); trimesh.repair.fix_normals(t); return t

def base_ribs(r,z,th):
    rib=np.sqrt(np.abs(np.cos(N_RIB*th/2)))-0.5
    fade=np.clip((B_H-z)/5,0,1)*np.clip(z/1.5,0,1)   # flat at the deck and at the very foot (clean bed edge)
    return RIB_D*fade[:,None]*rib[None,:]
