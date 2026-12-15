import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from shapes import revolve, cr
# normalized profiles (r mm, z 0..1); top 12% kept <= R45 for shade-rim clearance
N={
 'Bun':   [(0,0),(40,0),(50,.12),(56,.40),(53,.66),(45,.86),(37,.97),(35,1),(0,1)],
 'Column':[(0,0),(46,0),(47,.03),(44,.40),(40,.92),(37,.98),(35,1),(0,1)],
 'Flare': [(0,0),(76,0),(77,.04),(62,.42),(46,.82),(38,.96),(35,1),(0,1)],
 'Twin':  [(0,0),(36,0),(47,.10),(49,.28),(40,.48),(38,.52),(46,.66),(45,.84),(38,.96),(35,1),(0,1)],
}
H={'bulb':{'Bun':95,'Column':125,'Flare':88,'Twin':125},'cob':{'Bun':58,'Column':78,'Flare':52,'Twin':78}}
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for fam,hs in H.items():
        for k,h in hs.items():
            pts=[(min(r,43) if z*h>h-15 and r>0 else r,z*h) for r,z in N[k]]
            p=cr(pts); top=p[p[:,1]>h-12][:,0].max()
            revolve(pts).export(f'{out}/{fam}_{k}.glb'); print(fam,k,h,'top12 rmax',round(top,1))
