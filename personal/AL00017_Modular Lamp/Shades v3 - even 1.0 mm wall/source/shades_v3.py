# AL00017 shades v3: wall is a constant 1.0 mm in every HORIZONTAL slice (what the slicer sees),
# ribbed inside and out, so Bambu Arachne lays exactly 2 lines (0.42 outer + ~0.6 inner) on every layer,
# including the ~45 deg bubble curves (v2 used a 1.3 mm NORMAL wall -> ~1.8-1.9 mm per layer there -> broken 3rd line).
# Outer surface, seat cone, Ø70.4 skirt, twist-lock pins and collar height (shade z=34) are IDENTICAL to v2.
# usage: python3 shades_v3.py OUTDIR [Cascade Duo Stack]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, trimesh
from shapely.geometry import Polygon
from shapes import cr, N_RIB, RIB_D
from shades4 import SH
from build_shades import seat, rev_prof, ZC
from keys import bayonet_pins
from cob_bases import to_man
W=1.0                        # horizontal (per-layer) wall width
T=N_RIB*6                    # 576 samples round, same as v2 outer
TH=np.linspace(0,2*np.pi,T,endpoint=False)
RIB=np.sqrt(np.abs(np.cos(N_RIB*TH/2)))
def outer_ring(r):
    return r+RIB_D*np.clip((r-8)/16,0,1)*(RIB-0.5)          # same formula as v2 rev_prof
def inner_ring(Ro):
    # in-plane inward offset of the outer contour by W (exact polygon buffer), resampled on the same angles
    poly=Polygon(np.c_[Ro*np.cos(TH),Ro*np.sin(TH)])
    ring=np.asarray(poly.buffer(-W,quad_segs=32,join_style='round').exterior.coords)[:-1]
    a=np.arctan2(ring[:,1],ring[:,0])%(2*np.pi); rr=np.hypot(ring[:,0],ring[:,1])
    o=np.argsort(a); a=a[o]; rr=rr[o]
    a=np.r_[a[-1]-2*np.pi,a,a[0]+2*np.pi]; rr=np.r_[rr[-1],rr,rr[0]]
    # star-shaped about the axis -> radius is single-valued in angle; the round-join ring is dense, so interpolate
    return np.interp(TH,a,rr)
def wall(k):
    P=cr(SH[k]); z=P[:,1]; r=P[:,0]
    keep=np.r_[True,np.diff(z)>1e-6]; z=z[keep]; r=r[keep]          # profile must rise monotonically
    assert np.all(np.diff(z)>0), k
    O=np.array([outer_ring(x) for x in r]); I=np.array([inner_ring(o) for o in O])
    M=len(z); c,s=np.cos(TH),np.sin(TH)
    def pts(R): return np.stack([R*c[None],R*s[None],np.repeat(z[:,None],T,1)],-1).reshape(-1,3)
    V=np.vstack([pts(O),pts(I)]); n=M*T
    i=np.arange(M-1)[:,None]; j=np.arange(T)[None]; jn=(j+1)%T
    a=i*T+j; b=i*T+jn; cc=(i+1)*T+j; d=(i+1)*T+jn
    Fo=np.concatenate([np.stack([a,b,d],-1).reshape(-1,3),np.stack([a,d,cc],-1).reshape(-1,3)])
    Fi=(Fo+n)[:,::-1]
    j=j[0]; jn=jn[0]; t0=(M-1)*T
    bot=np.concatenate([np.stack([jn,j,j+n],-1),np.stack([jn,j+n,jn+n],-1)])
    top=np.concatenate([np.stack([t0+j,t0+jn,t0+jn+n],-1),np.stack([t0+j,t0+jn+n,t0+j+n],-1)])
    tm=trimesh.Trimesh(V,np.concatenate([Fo,Fi,bot,top]),process=False)
    if tm.volume<0: tm.invert()
    return to_man(tm), (z,O,I)
def shade(k):
    P=cr(SH[k])
    w,_=wall(k)
    out=rev_prof(np.vstack([[P[0,0],0],P]))                         # v2 outer solid, only used to clip the seat (as v2)
    m=w+(seat(P[0,0])^out)+bayonet_pins(ZC)
    return m
if __name__=='__main__':
    OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
    for k in (sys.argv[2:] or ['Cascade','Duo','Stack']):
        m=shade(k); me=m.to_mesh()
        t=trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts))
        t.export(f'{OUT}/Shade_{k}_v3.stl')
        print(k,np.round(t.extents,1),'wt',t.is_watertight,'vol',round(t.volume/1000,1),'cm3')
