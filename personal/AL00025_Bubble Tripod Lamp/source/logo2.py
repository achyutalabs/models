# Achyuta Labs SVG -> manifold CrossSection (handles group transforms + rect clipPaths)
import svgelements as se, manifold3d as mf, numpy as np, re
def _loops(p, step=0.15):
    loops=[]
    for sp in p.as_subpaths():
        sp=se.Path(sp); L=sp.length(error=1e-3)
        if L<=0: continue
        n=max(12,int(L/step))
        pts=[sp.point(t) for t in np.linspace(0,1,n,endpoint=False)]
        loops.append([(q.x,-q.y) for q in pts])
    return loops
def logo_cs(path, width=None, height=None):
    svg=se.SVG.parse(path)
    raw=open(path).read()
    clips={}
    for cid,body in re.findall(r'<clipPath id="([^"]+)">(.*?)</clipPath>',raw,re.S):
        rs=[]
        for x,y,w,h in re.findall(r'<rect x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)"',body):
            x,y,w,h=map(float,(x,y,w,h)); rs.append(mf.CrossSection.even_odd([[(x,-y),(x+w,-y),(x+w,-y-h),(x,-y-h)]]))
        c=rs[0]
        for r in rs[1:]: c=c+r
        clips[cid]=c
    out=None
    for el in svg.elements():
        if not isinstance(el,se.Path): continue
        if el.fill is None or el.fill.value is None: continue
        el.reify()
        cs=mf.CrossSection.even_odd(_loops(el))
        cp=el.values.get('clip-path')
        if cp:
            cid=re.search(r'#([^)]+)',cp).group(1); cs=cs^clips[cid]
        out=cs if out is None else out+cs
    b=out.bounds(); w=b[2]-b[0]; h=b[3]-b[1]
    s=width/w if width else height/h
    return out.translate([-(b[0]+b[2])/2,-(b[1]+b[3])/2]).scale([s,s])
if __name__=='__main__':
    import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    c=logo_cs(sys.argv[1], float(sys.argv[2])); print(c.bounds(), c.area())
    fig=plt.figure(figsize=(12,4))
    for poly in c.to_polygons():
        p=np.array(poly); p=np.vstack([p,p[:1]]); plt.fill(p[:,0],p[:,1],'k',lw=0) if False else plt.plot(p[:,0],p[:,1],'k',lw=.5)
    plt.gca().set_aspect('equal'); plt.savefig(sys.argv[3],dpi=100)
