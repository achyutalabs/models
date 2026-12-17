# Independent verification of the universal Swoop riser against every MacBook Air/Pro (Apple published dims).
import numpy as np, trimesh
from shapely.geometry import Polygon
from build_swoop import profile
poly,(C0,u,n,tl,pad)=profile('universal'); C0,u,n=map(np.array,(C0,u,n))
tt=tl+2*pad+0.6; g=9.81; ARM=205; TILT=np.degrees(np.arctan2(u[1],-u[0]))
c=lambda a,b: C0+u*a+n*b
st=trimesh.load('swoop_universal.stl')
W_STAND=st.extents[2]
shell=st.area*1.68/1000; stand_g=(shell+(st.volume/1000-shell)*0.15)*1.24; sx=st.center_mass[0]
x0,_,x1,_=poly.bounds
print(f"Stand {st.extents.round(1)} mm (P1S bed 256), est {stand_g:.0f} g at 4 walls/15%, foot x {x0:.0f}..{x1:.0f}, tilt {TILT:.1f} deg")
macs=[('Air 13 (M2-M5)',11.3,215.0,1.24),('Air 15',11.5,237.6,1.51),('Air M1 / Intel 2020',16.1,212.4,1.29),('Pro 13',15.6,212.4,1.40),('Pro 14',15.5,221.2,1.62),('Pro 16 Intel 2019',16.2,245.9,2.00),('Pro 16 (M1-M5)',16.8,248.1,2.16)]
for nm,t,ld,kg in macs:
    b0=-tt/2+pad
    L=Polygon([c(0,b0),c(ld,b0),c(ld,b0+t),c(0,b0+t)]).buffer(-1,join_style=2).buffer(1)
    coms=[];Ps=[];Fs=[]
    for frac in (0.30,0.40):
        for op in (90,100,120,135):
            a=np.radians(op); lid=(-u)*np.cos(a)+n*np.sin(a); hinge=c(ld,b0+t)
            com=(1-frac)*c(ld/2,b0+t/2)+frac*(hinge+lid*ld*0.48); ca=(com-C0)@u; coms.append(ca)
            top=hinge+lid*ld
            Ps.append(g*(kg*(com[0]-x0)+stand_g/1000*(sx-x0))/top[1]); Fs.append(max(0,kg*g*np.cos(np.radians(TILT))*(ca-ARM)/ARM))
    print(f"{nm:20s} hits stand: {'NO' if poly.intersection(L).area==0 else 'YES'} | clearance {poly.distance(L):.2f} mm | COM {min(coms):.0f}-{max(coms):.0f} mm back, arm {ARM} | lip load {max(Fs):.1f} N | stand tips back only above {min(Ps):.1f} N at screen top | hinge {c(ld,b0+t)[1]:.0f} mm up")
W=2.16*g; M=W*(ARM-105); Z=(W_STAND-2*24)*0+ (2*24 + (W_STAND-48)*0)*7*7/6  # v4: only the solid rails count at a window
print(f"Arm worst case (Pro 16 all weight at tip): {M/Z:.1f} MPa vs PLA ~40 MPa | slope load on front wall {W*np.sin(np.radians(TILT)):.1f} N")
P=np.array(poly.exterior.coords); rel=P-C0; print('Top lip reaches', round((rel@u)[(rel@n)>0].max(),1),'mm onto the laptop (trackpad at 4.4-4.6 mm)')
