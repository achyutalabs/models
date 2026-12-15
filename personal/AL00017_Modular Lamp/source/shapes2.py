import sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
from shapes import revolve, cr
import numpy as np
def lobes(rim, spec, top):
    # spec: list of (r_max, z_peak, r_waist, z_waist)
    pts=[(rim,0)]
    for rm,zp,rw,zw in spec: pts+=[(rm,zp),(rw,zw)]
    pts=pts[:-1]+[(top[0],top[1]),(0,top[1]+4)]
    return pts
SHADES={
 'S1_Bloom': [(82,0),(90,14),(88,34),(72,50),(66,56),(70,70),(64,90),(44,106),(0,110)],
 'S2_Stack': [(52,0),(60,14),(60,34),(50,52),(48,56),(58,72),(58,92),(48,110),(46,114),(54,128),(52,148),(36,164),(0,168)],
 'S3_Tier':  [(80,0),(88,16),(84,36),(64,50),(60,54),(68,66),(64,86),(46,98),(44,102),(48,112),(42,132),(24,142),(0,145)],
 'S4_Dome':  [(62,0),(80,16),(90,44),(86,80),(66,112),(36,130),(0,134)],
}
BASES={
 'B1_Bun':    [(0,0),(40,0),(50,8),(56,28),(52,50),(40,62),(36,64),(0,64)],
 'B2_Column': [(0,0),(46,0),(47,3),(44,40),(40,100),(38,106),(0,106)],
 'B3_Flare':  [(0,0),(76,0),(77,2),(60,26),(44,48),(38,54),(0,54)],
 'B4_Twin':   [(0,0),(34,0),(46,10),(48,30),(38,52),(36,56),(46,72),(46,92),(38,108),(0,110)],
}
POST=('POST',[(0,0),(35,0),(35,22),(0,22)])
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for k,v in {**SHADES,**BASES}.items():
        m=revolve(v); m.export(f'{out}/{k}.glb'); print(k, np.round(m.extents), )
    revolve(POST[1],ribs=False).export(f'{out}/POST.glb')
