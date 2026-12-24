import numpy as np, trimesh
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity
fp=FontProperties(fname='/home/claude/stu2/AriBlk.TTF')
def glyph(ch):
    tp=TextPath((0,0),ch,size=100,prop=fp)
    polys=[np.array(p) for p in tp.to_polygons() if len(p)>2]
    shells=[];holes=[]
    for p in polys:
        P=Polygon(p).buffer(0)
        (shells if Polygon(p).exterior.is_ccw==False else holes).append(P)
    g=unary_union(shells)
    for h in holes: g=g.difference(h)
    return g
gs=[glyph(c) for c in 'STU']
# place with overlap so they fuse
x=0; parts=[]
OV=3.0
prev=None
for g in gs:
    b=g.bounds; g=affinity.translate(g,-b[0],0)
    if prev is None: parts.append(g); prev=g; continue
    lo,hi=prev.bounds[0],prev.bounds[2]+5
    for _ in range(40):
        mid=(lo+hi)/2
        if affinity.translate(g,mid,0).distance(prev)>0: hi=mid
        else: lo=mid
    g=affinity.translate(g,hi-OV,0); parts.append(g); prev=g
txt=unary_union(parts)
b=txt.bounds; H=25.0; LUG_OD=9.0; HOLE=4.0; L=65.0
s=H/(b[3]-b[1])
txt=affinity.scale(txt,s,s,origin=(b[0],b[1])); txt=affinity.translate(txt,-b[0],-b[1])
tw=txt.bounds[2]
# lug at upper-left of S, overlapping S by 2.5mm; total length L -> scale x of text if needed
lug_over=2.5
need_tw=L-(LUG_OD-lug_over)
sx=need_tw/tw
txt=affinity.scale(txt,sx,1,origin=(0,0))
cy=H-6.0
lug=Point(-(LUG_OD/2-lug_over),cy).buffer(LUG_OD/2,resolution=64)
shape=unary_union([txt,lug]).buffer(1.0,join_style=1).buffer(-1.0,join_style=1).buffer(-0.7,join_style=1).buffer(0.7,join_style=1)
shape=shape.difference(Point(-(LUG_OD/2-lug_over),cy).buffer(HOLE/2,resolution=64))
mb=shape.bounds; print('sx',round(sx,3),'size',round(mb[2]-mb[0],2),round(mb[3]-mb[1],2),'pieces',getattr(shape,'geoms',[shape]).__len__() if hasattr(shape,'geoms') else 1)
[print('piece',[round(v,1) for v in g.bounds],round(g.area,1)) for g in getattr(shape,'geoms',[shape])]
shape=affinity.translate(shape,-mb[0],-mb[1])
m=trimesh.creation.extrude_polygon(shape,5.0)
print(m.is_watertight,m.bounds)
m.export('AL00020_STU Keychain_red.stl')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(10,4.5))
for g in getattr(shape,'geoms',[shape]):
    ax.fill(*g.exterior.xy,color='#D0201C'); [ax.fill(*i.xy,color='white') for i in g.interiors]
ax.set_aspect('equal'); ax.set_title('STU keychain, Arial Black rounded, 65 x 25 x 5 mm, 4 mm hole'); ax.grid(alpha=.3)
plt.savefig('top.png',dpi=150,bbox_inches='tight')
