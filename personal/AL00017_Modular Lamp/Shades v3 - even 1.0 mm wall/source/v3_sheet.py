# AL00017 shades v3 drawing sheet: old (v2) vs new (v3) wall, per-layer width, sections + dims
import sys,os,numpy as np,trimesh,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from manifold3d import Manifold,Mesh
from shapely.geometry import Polygon,LinearRing,Point
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
k,oldf,newf,out=sys.argv[1:5]
def L(f):
    t=trimesh.load(f); return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32))),t
def widths(M,top,step=1.0):
    R=[]
    for z in np.arange(42.1,top-0.5,step):
        ps=[np.array(p) for p in M.slice(z).to_polygons() if len(p)>50]
        r=[np.hypot(p[:,0],p[:,1]).mean() for p in ps]; o=ps[int(np.argmax(r))]; i=ps[int(np.argmin(r))]
        LO=LinearRing(o); d=np.array([LO.distance(Point(q)) for q in i[::5]])
        R.append((z,np.percentile(d,2),np.median(d),np.percentile(d,98)))
    return np.array(R)
Mo,to=L(oldf); Mn,tn=L(newf); top=tn.bounds[1,2]
Wo=widths(Mo,top); Wn=widths(Mn,top)
def xsec(M):  # half section in XZ plane at y=0 (cut a thin slab and slice along x)
    return M.slice_plane if False else None
fig=plt.figure(figsize=(17,11),dpi=110)
fig.suptitle(f'AL00017 Modular Lamp - {k} shade v3: even 1.0 mm wall in every layer   (v2 = 1.3 mm normal wall, for comparison)',fontsize=15,weight='bold')
# --- 1. half section old vs new (slice the solids by the XZ plane)
ax=fig.add_subplot(1,3,1)
def sect(M,col,lab,alpha):
    S=M.rotate((90,0,0)).slice(0.0)   # plane y=0 -> after rotate, original z becomes y
    first=True
    for p in S.to_polygons():
        p=np.array(p)
        if p[:,0].max()<0: continue
        if alpha<0: ax.plot(np.r_[p[:,0],p[0,0]],-np.r_[p[:,1],p[0,1]],color=col,lw=1.6,label=lab if first else None)
        else: ax.fill(p[:,0],-p[:,1],color=col,alpha=alpha,lw=0,label=lab if first else None)
        first=False
sect(Mo,'#d9534f','v2 (1.3 normal)',0.45); sect(Mn,'#1f6fb2','v3 (1.0 per layer)',0.8)
ax.set_aspect('equal'); ax.set_xlim(0,110); ax.set_ylim(-5,top+8); ax.grid(alpha=.25)
ax.axhline(34,color='k',ls=':',lw=.8); ax.text(2,35,'collar top z34 (seat unchanged)',fontsize=8)
ax.set_title('Half section through a rib ridge (mm)'); ax.legend(loc='lower left',fontsize=8)
ax.set_xlabel('radius'); ax.set_ylabel('height above rim')
# --- 2. detail: 45 deg curve, layer lines
ax=fig.add_subplot(2,3,2)
from shapes import cr; from shades4 import SH
P=cr(SH[k]); d=np.diff(P,axis=0); a=np.degrees(np.arctan2(np.abs(d[:,0]),d[:,1])); i0=int(np.argmax(a*(P[:-1,1]>40)))
zc=P[i0,1]; rc=P[i0,0]
sect(Mn,'#1f6fb2','v3',0.75); sect(Mo,'#d9534f','v2 outline',-1)
def hw(M,z):
    S=M.rotate((90,0,0)).slice(0.0); xs=[]
    for p in S.to_polygons():
        p=np.array(p); y=-p[:,1]
        for q in range(len(p)):
            a,b=q,(q+1)%len(p)
            if (y[a]-z)*(y[b]-z)<0: xs.append(p[a,0]+(z-y[a])*(p[b,0]-p[a,0])/(y[b]-y[a]))
    xs=sorted(x for x in xs if abs(x-rc)<5); return xs
for M,col,dy in ((Mo,'#d9534f',-0.5),(Mn,'#1f6fb2',0.5)):
    xs=hw(M,zc+dy)
    if len(xs)>=2:
        ax.annotate('',(xs[0],zc+dy),(xs[-1],zc+dy),arrowprops=dict(arrowstyle='<->',color='k',lw=1))
        ax.text(xs[-1]+0.2,zc+dy,f'{xs[-1]-xs[0]:.2f}',fontsize=9,color=col,weight='bold',va='center')
ax.legend(fontsize=8,loc='upper right')
for z in np.arange(np.floor(zc)-6,zc+6,0.24): ax.axhline(z,color='k',lw=.3,alpha=.4)
wo=np.interp(zc,Wo[:,0],Wo[:,3]); 
ax.set_xlim(rc-5,rc+5); ax.set_ylim(zc-4,zc+4); ax.set_aspect('equal')
ax.set_title(f'Steepest curve ({a[i0]:.0f} deg at z{zc:.0f}), 0.24 mm layer lines\nv2 red = up to {wo:.2f} mm per layer (3rd line)   v3 blue = 1.00 mm (2 lines)',fontsize=9)
# --- 3. per-layer width
ax=fig.add_subplot(2,3,3)
ax.fill_between(Wo[:,0],Wo[:,1],Wo[:,3],color='#d9534f',alpha=.25,label='v2 range round the ribs')
ax.plot(Wo[:,0],Wo[:,2],color='#d9534f')
ax.fill_between(Wn[:,0],Wn[:,1],Wn[:,3],color='#1f6fb2',alpha=.35,label='v3 range round the ribs')
ax.plot(Wn[:,0],Wn[:,2],color='#1f6fb2')
ax.axhspan(0.84,1.2,color='g',alpha=.06); ax.text(45,0.78,'clean 2-line band (0.42 + 0.60)',fontsize=8,color='g')
ax.set_ylim(0.3,2.2); ax.set_xlabel('layer height z (mm)'); ax.set_ylabel('wall width in that layer (mm)')
ax.set_title('Wall width per layer, every 1 mm (2-98 %)'); ax.legend(fontsize=8); ax.grid(alpha=.3)
# --- 4. top view slice detail at the bubble waist
for n,(M,col,lab) in enumerate(((Mo,'#d9534f','v2'),(Mn,'#1f6fb2','v3'))):
    ax=fig.add_subplot(2,6,9+n)
    for p in M.slice(zc).to_polygons():
        p=np.array(p); ax.fill(p[:,0],-p[:,1],color=col,alpha=.15) if False else ax.plot(np.r_[p[:,0],p[0,0]],np.r_[p[:,1],p[0,1]],color=col,lw=1)
    rr=np.hypot(*np.array(M.slice(zc).to_polygons()[0]).T).mean()
    ax.set_xlim(-6,6); ax.set_ylim(rc-4,rc+3); ax.set_aspect('equal'); ax.set_title(f'{lab} layer z{zc:.0f}\n(top view, 2 ribs)',fontsize=9)
    ax.set_xticks([]); ax.set_yticks([])
# --- 5. numbers
ax=fig.add_subplot(2,3,6); ax.axis('off')
vo=to.volume/1000; vn=tn.volume/1000
txt=[f'{k} shade v3   Ø{tn.extents[0]:.1f} x {tn.extents[2]:.1f} mm (outside unchanged)',
 f'Plastic: {vn:.0f} cm3 (v2 {vo:.0f} cm3, {100*(vn-vo)/vo:+.0f} %)  ~{vn*1.24:.0f} g PLA',
 f'Wall per layer: median {np.median(Wn[:,2]):.2f} mm, 2-98 % {Wn[:,1].min():.2f}-{Wn[:,3].max():.2f}',
 f'   (v2: {Wo[:,1].min():.2f}-{Wo[:,3].max():.2f} mm, so 1 line on rib flanks, 3 lines on curves)',
 'Seat cone, Ø70.4 skirt, twist-lock pins, collar z34: identical to v2',
 '   (checked: same solid inside the wall, same lock test on Column base)',
 'Overhangs unchanged (outer profile same), no floating layers',
 'Inner surface moved out ~0.1-0.9 mm: bulb clearance same or more',
 '',
 'Slicer: Arachne, wall loops 2, outer 0.42, inner wall 0.60,',
 '0.24 layers, top/bottom shells 0, infill 0 %, avoid crossing walls OFF,',
 'PLA+ 220-225 C, outer brim 5 mm, elephant foot 0.15']
for i,s in enumerate(txt): ax.text(0,1-i*0.083,s,fontsize=10,transform=ax.transAxes,weight='bold' if i==0 else None)
plt.tight_layout(rect=(0,0,1,.95)); plt.savefig(out); print('saved',out)
