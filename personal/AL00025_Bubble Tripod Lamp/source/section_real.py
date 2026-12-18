import numpy as np, trimesh, json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'/tmp/bt'); import dummies as D
S='/tmp/bt/build/stl/'; P=json.load(open('/tmp/bt/build/params.json'))
A=np.radians(P['CABLE_A']); d=np.array([np.cos(A),np.sin(A),0]); n=np.array([-np.sin(A),np.cos(A),0])
col=dict(base='#7fb9dc',plate='#7fb9dc',ring='#9aa0a8',globe='#d9cfb8',horn='#d9cfb8',cup='#4f8fb8',foot1='#7fb9dc',foot2='#7fb9dc',foot3='#7fb9dc')
fig,ax=plt.subplots(figsize=(11,13),dpi=130); ax.set_aspect('equal'); ax.axis('off')
from shapely.geometry import Polygon
from shapely.ops import unary_union
def draw(mesh,c,alpha=1,z=1,hatch=None):
    sec=mesh.section(plane_origin=[0,0,0],plane_normal=n)
    if sec is None: return
    polys=[]
    for e in sec.discrete:
        p=np.c_[e@d,e[:,2]]
        if len(p)>2: polys.append(Polygon(p).buffer(0))
    g=None
    for p in polys: g=p if g is None else g.symmetric_difference(p)
    if g is None: return
    for p in getattr(g,'geoms',[g]):
        if p.is_empty: continue
        x,y=p.exterior.xy; ax.fill(x,y,color=c,alpha=alpha,zorder=z,lw=0)
        for h in p.interiors: x,y=h.xy; ax.fill(x,y,color='white',zorder=z+0.1,lw=0)
for k,c in col.items(): draw(trimesh.load(S+f'asm_{k}.stl'),c)
ZD=130
def prof(pts,c,z=3):
    p=np.array(pts,float); x=np.r_[p[:,0],-p[::-1,0]]; y=np.r_[p[:,1],p[::-1,1]]; ax.fill(x,y,color=c,zorder=z,lw=0.6,ec='#888')
prof([(0,ZD+12),(11,ZD+12),(11,ZD+26),(15,ZD+38),(29.5,ZD+80),(27,ZD+100),(16,ZD+115),(0,ZD+119)],'#ffe9a8')
prof([(0,ZD+27),(16,ZD+27),(16,ZD-10.5),(9,ZD-24.5),(0,ZD-24.5)],'#f2f2f2',z=3.2)
ax.fill([-17.7,17.7,17.7,-17.7],[ZD-1.5,ZD-1.5,ZD,ZD],color='#d33',zorder=3.3)
cp=D.cable_path(); ax.plot(cp[:,:2]@d[:2],cp[:,2],color='#222',lw=3.2,zorder=4,solid_capstyle='round')
def dim(x0,z0,x1,z1,t,off=(0,0),**k):
    ax.annotate('',(x0,z0),(x1,z1),arrowprops=dict(arrowstyle='<->',lw=.8),zorder=6); ax.text((x0+x1)/2+off[0],(z0+z1)/2+off[1],t,fontsize=9,ha='center',zorder=6,**k)
top=P['HORN_FLANGE_TOP']
dim(-120,0,-120,top,f'{top:.0f}',(-7,0),rotation=90)
ax.text(62,262,f"open Ø60 throat + 36 slits\n(hot air out)",fontsize=9)
ax.text(70,205,"white globe, 1.2 mm wall\nlifts straight off",fontsize=9)
ax.text(55,138,"ring sleeve over base lip\n+ globe neck (0.5/side)",fontsize=9)
ax.text(40,118,"B22 cup (proven Lamp 1 part)\nsits in Ø58 collar, top flush z130",fontsize=8.5)
ax.text(-135,215,"A60 B22 LED ≤9 W\nbulb top z249,\n13 mm from horn",fontsize=9)
ax.text(-135,95,"Goldmedal holder\npushed up from below,\ncable in the cup's 4 mm slot",fontsize=8.5)
ax.text(30,40,"cable drops through\nthe hollow base",fontsize=9)
ax.text(95,22,"S-posts grip the cable,\nexits a 4.5 mm slot\nat the back-left (150°)",fontsize=8.5)
ax.text(-135,40,"twist-lock bottom plate\n(25° turn, Lamp 1 design)\nlogo underneath",fontsize=8.5)
ax.annotate('',(cp[-1,:2]@d[:2],2),(cp[-3,:2]@d[:2],8),arrowprops=dict(arrowstyle='->',lw=1.5))
ax.plot([-140,160],[0,0],color='#999',lw=1)
ax.set_title('AL00025 Bubble Tripod - section through the cable exit (real parts, mm)',fontsize=12)
ax.set_xlim(-140,170); ax.set_ylim(-12,300)
plt.savefig('/tmp/bt/build/section_real.png',bbox_inches='tight',facecolor='white')
