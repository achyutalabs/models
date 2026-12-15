# AL00017 shades v1: ribbed shell, open vent top, seat cone + skirt + inner tube + floor ring at the rim
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from manifold3d import Manifold, CrossSection
from shapes import revolve, cr
from coupon import cyl, tube, rev, SEG
from cob_bases import to_man, save
from shades4 import SH
WALL=1.3
ZC=34   # collar top height in shade frame (rim sits 12 mm below the base deck, collar 22 tall)
def rv(p):
    a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
    return rev(p if a>0 else p[::-1])
def seat(rim):
    # main 45 deg seat cone (rests on the collar chamfer) runs down to the bed; a second cone under it
    # carries the locating skirt (Ø70.4, proven by M2 v4 print, drops over the collar wall). Both join a floor ring at the rim.
    t=1.6
    R=rim+5
    main=rv([(31,36),(31,36+t),(R,67+t-R),(R,67-R)])
    low=rv([(35.2,25.6),(37.2,25.4),(R,62.6-R),(R,61-R)])
    skirt=rv([(35.2,25.6),(37.2,25.4),(37.2,30.6),(35.2,32.4)])
    p=(main+low+skirt)^cyl(80,R,0)
    p+=tube(t,R,59,0)
    return p
import trimesh
from shapes import N_RIB, RIB_D
def rev_prof(prof, closed_axis=True):
    # ribbed revolve of a dense (r,z) profile, closed to the axis at both ends
    r=prof[:,0]; z=prof[:,1]; T=N_RIB*6; th=np.linspace(0,2*np.pi,T,endpoint=False)
    rib=np.sqrt(np.abs(np.cos(N_RIB*th/2)))
    fade=np.clip((r-8)/16,0,1)
    R=np.maximum(r[:,None]+RIB_D*fade[:,None]*(rib[None,:]-0.5),0)
    V=np.stack([R*np.cos(th),R*np.sin(th),np.repeat(z[:,None],T,1)],-1).reshape(-1,3)
    M=len(prof); i=np.arange(M-1)[:,None]; j=np.arange(T)[None,:]; jn=(j+1)%T
    a=i*T+j; b=i*T+jn; c=(i+1)*T+j; d=(i+1)*T+jn
    F=np.concatenate([np.stack([a,b,d],-1).reshape(-1,3),np.stack([a,d,c],-1).reshape(-1,3)])
    V=np.vstack([V,[0,0,z[0]],[0,0,z[-1]]]); c0=len(V)-2; c1=len(V)-1
    F=np.concatenate([F,np.stack([np.full(T,c0),jn[0],j[0]],-1),np.stack([np.full(T,c1),(M-1)*T+j[0],(M-1)*T+jn[0]],-1)])
    t=trimesh.Trimesh(V,F,process=True); t.merge_vertices(); trimesh.repair.fix_normals(t); return to_man(t)
def offset_in(P,w):
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    n=np.stack([-t[:,1],t[:,0]],1)   # left normal of (r,z) going up = inward
    return P+w*n
def shade(k):
    pts=SH[k]; top=pts[-1][1]
    P=cr(pts); Q=offset_in(P,WALL)
    Pe=np.vstack([[P[0,0],-0.0],P,[P[-1,0],top]])
    out=rev_prof(np.vstack([[P[0,0],0],P]))
    inn=rev_prof(np.vstack([[Q[0,0],-1],Q,[Q[-1,0],top+1]]))
    m=out-inn
    m+=seat(P[0,0])^out
    from keys import bayonet_pins
    m+=bayonet_pins(ZC)   # twist-lock pins inside the skirt
    return m
def shade_old(k):
    pts=SH[k]; top=pts[-1][1]; rt=pts[-1][0]
    outer=to_man(revolve([(0,0)]+pts+[(0,top)]))^cyl(top,200,0)
    poly=[(0,0)]+[tuple(p) for p in cr(pts)]+[(0,top)]
    inner=CrossSection([poly]).offset(-WALL).revolve(SEG)
    m=outer-inner
    m-=cyl(top+10,25,-1)                 # axis core
    m-=cyl(top-rt+20,rt,top-(rt*0+12))   # open vent top
    m-=cyl(3,45,-1)                      # open bottom inside the floor ring
    m+=seat()
    return m
if __name__=='__main__':
    for k in SH: save(shade(k),f'Shade_{k}')
