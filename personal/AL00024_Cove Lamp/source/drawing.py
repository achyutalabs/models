import trimesh, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P=np.load('out/params.npy',allow_pickle=True).item(); ZC,CZ,R=P['ZC'],P['CZ'],P['R_ORB']
fig,axs=plt.subplots(1,2,figsize=(16,10),gridspec_kw={'width_ratios':[1.15,1]})
def sec(path,ax,col,fc,plane=[1,0,0],dz=0,flip=False):
    m=trimesh.load(path)
    if flip: m.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); m.apply_translation([0,0,dz-m.bounds[0,2]])
    s=m.section(plane_origin=[0,0,0],plane_normal=plane)
    if s is None: return
    for e in s.discrete:
        h=e[:,1] if plane==[1,0,0] else e[:,0]
        ax.fill(h,e[:,2],fc=fc,ec=col,lw=1)
ax=axs[0]
sec('out/Body.stl',ax,'#2b6f99','#cfe6f5')
sec('out/Orb_shade.stl',ax,'#c0505a','#f6c2c6')
sec('out/Spacer.stl',ax,'#2b6f99','#9fcbe8')
sec('out/B22_cup_wide.stl',ax,'#1f4f70','#7fb5da',flip=True,dz=ZC-9.6)
# holder (Goldmedal, measured): sleeve Ø32 x27 above ring, ring Ø35.4 x1.5, body Ø32 x23 below ring
ax.add_patch(plt.Rectangle((-16,ZC),32,27,fc='none',ec='k',ls='--',lw=1))
ax.add_patch(plt.Rectangle((-17.7,ZC-1.5),35.4,1.5,fc='#d33',ec='k',lw=.6))
ax.add_patch(plt.Rectangle((-16,ZC-24.5),32,23,fc='none',ec='k',ls='--',lw=1))
# bulb A60 (measured Ø59 widest, 119 ring top -> glass top)
bt=ZC-0.1+119; ce=bt-104.2
t=np.linspace(-np.pi/2-0.0,np.pi/2,60); ax.plot(29.5*np.cos(t),bt-29.5+29.5*np.sin(t),c='orange',ls='--',lw=1.3); ax.plot(-29.5*np.cos(t),bt-29.5+29.5*np.sin(t),c='orange',ls='--',lw=1.3)
for sg in (1,-1): ax.plot([sg*11.5,sg*11.5,sg*15,sg*29.5],[ce,ce+25,ce+25,ce+75],c='orange',ls='--',lw=1)
ax.plot([-11.5,11.5],[ce,ce],c='orange',ls='--',lw=1)
ax.plot([-100,0],[0,0],c='k',lw=.5)
def dim(ax,y,z0,z1,txt,dx=0):
    ax.annotate('',(y,z0),(y,z1),arrowprops=dict(arrowstyle='<->',lw=.8)); ax.text(y+2+dx,(z0+z1)/2,txt,fontsize=8,va='center')
dim(ax,-95,0,248.4,'248.4 total',-30)
dim(ax,-80,0,ZC,f'{ZC:.0f} cup top / lip',-38)
dim(ax,-70,0,CZ,f'{CZ:.1f} orb centre',-40)
dim(ax,40,ZC,bt,'119 ring top -> bulb top (measured)',2)
ax.text(-62,8,'chamber Ø66.4: bulb + holder\n+ cup go in from below',fontsize=7.5); ax.text(-30,ZC+4,'lip Ø63',fontsize=7.5)
ax.text(-62,P['z_rec']+2,'skirt Ø68/Ø63 in\nrecess Ø69, 5 deep',fontsize=7.5); ax.text(20,CZ+R+4,'top opening Ø64',fontsize=7.5)
ax.text(-62,-12,'spacer 41.8 tall stands on the table and holds the cup up; cable slot + 5x5 underside groove to the back',fontsize=7.5)
ax.text(70,30,'BACK',fontsize=9,color='#555'); ax.text(-75,200,'FRONT',fontsize=9,color='#555')
ax.set_aspect('equal'); ax.set_xlim(-110,115); ax.set_ylim(-18,258); ax.set_title('Side section through the centre (mm, final 97% size)',fontsize=11)
ax.invert_xaxis()
ax2=axs[1]
sec('out/Body.stl',ax2,'#2b6f99','#cfe6f5',plane=[0,1,0]); sec('out/Orb_shade.stl',ax2,'#c0505a','#f6c2c6',plane=[0,1,0])
sec('out/Spacer.stl',ax2,'#2b6f99','#9fcbe8',plane=[0,1,0]); sec('out/B22_cup_wide.stl',ax2,'#1f4f70','#7fb5da',plane=[0,1,0],flip=True,dz=ZC-9.6)
ax2.set_aspect('equal'); ax2.set_xlim(-90,90); ax2.set_ylim(-18,258); ax2.set_title('Front section through the centre',fontsize=11)
dim(ax2,82,0,248.4,''); ax2.annotate('',(-75.6,-8),(75.6,-8),arrowprops=dict(arrowstyle='<->',lw=.8)); ax2.text(-20,-15,'151.3 wide (hood)',fontsize=8)
fig.suptitle('AL00024 Cove Lamp: 151 W x 170 D x 248 mm, orb Ø106.7, Goldmedal B22 holder + A60 bulb (dashed)',fontsize=13)
plt.tight_layout(); plt.savefig('out/AL00024_section_drawing.png',dpi=110)
