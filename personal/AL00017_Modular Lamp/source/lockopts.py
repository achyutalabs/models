import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle, FancyArrowPatch
G='#3fbf5a';B='#8ec5e8';W='#d9d9d9';K='#333';M='#9aa0a6';R='#e05a4f'
def collar(ax,notch=False,thread=False,insert=False):
    # right half section of collar: wall r29-35, z0-22, ledge r26-29 at z14-19, chamfer top
    ax.add_patch(Polygon([(29,0),(35,0),(35,20),(33,22),(29,22)],fc=G,ec=K,lw=.8))
    ax.add_patch(Polygon([(26,16),(29,13),(29,19),(26,19)],fc=G,ec=K,lw=.8))
    if notch: ax.add_patch(Rectangle((26,17),3,2,fc='white',ec=K,lw=.6,ls='--'))
    if thread:
        for z in range(19,22): ax.add_patch(Polygon([(29,z),(28.2,z+0.5),(29,z+1)],fc=G,ec=K,lw=.5))
    if insert: ax.add_patch(Rectangle((26.8,15),1.6,4,fc='#c8a24a',ec=K,lw=.6))
def disc(ax,z=19,tab=False,thread=False):
    ax.add_patch(Rectangle((18,z),10.6,1.6,fc=B,ec=K,lw=.8))
    ax.add_patch(Rectangle((18,z-12),1.6,12,fc=B,ec=K,lw=.8))
    if tab: ax.add_patch(Rectangle((26.5,z-1.7),2,1.7,fc=B,ec=K,lw=.8))
    if thread:
        for zz in range(int(z)+1,22): ax.add_patch(Polygon([(28.6,zz),(29.3,zz+0.5),(28.6,zz+1)],fc=B,ec=K,lw=.5))
def shade(ax,dz=0,col=W):
    ax.add_patch(Polygon([(31,24+dz),(46,9+dz),(46,10.6+dz),(31,25.6+dz)],fc=col,ec=K,lw=.8))
    ax.add_patch(Rectangle((35.4,12+dz),1.8,8,fc=col,ec=K,lw=.8))
fig,axs=plt.subplots(2,3,figsize=(18,12),dpi=130)
opts=[
 ('A  Anti-twist keys (built)','3 tabs under the cup/disc drop into 3 notches\nin the collar ledge. Stops spinning when you\ntwist the bulb in. No extra parts.\nShade still lifts off.','#1a7f37'),
 ('B  Nut + bolt','2 M3 screws go through the cup/disc into\nheat-set inserts in the collar ledge.\nVery solid, but you need a screwdriver to swap,\nand the ledge needs 2 small bosses.','#333'),
 ('C  Screw-in cup (like a jar lid)','The cup/disc has an outer thread and screws\ninto a matching thread in the collar bore.\nNo loose parts, tool-free, tight.\nThreads print fine at 2 mm pitch.','#333'),
 ('D  Twist-lock shade (bayonet)','3 lugs inside the shade seat hook under\n3 lugs on the collar, quarter turn to lock.\nShade can\'t fall off if the lamp tips.','#333'),
 ('E  Magnets in shade','3 magnets (6x2 mm) glued in the collar top\nand 3 in the shade seat. Shade snaps on\nand centres. Needs 6 magnets + glue.','#333'),
 ('F  Thumb screw on shade','1 M3 thumb screw through the shade skirt\npresses on the collar. Simple, but the\nscrew head shows on the outside.','#333'),
]
for i,ax in enumerate(axs.flat):
    t,txt,c=opts[i]
    collar(ax,notch=(i==0),thread=(i==2),insert=(i==1))
    disc(ax,tab=(i==0),thread=(i==2))
    shade(ax)
    if i==1:
        ax.add_patch(Rectangle((27.1,19),1.0,3,fc=M,ec=K,lw=.6)); ax.add_patch(Rectangle((26.3,20.6),2.6,1.2,fc=M,ec=K,lw=.6))
        ax.text(23,23,'M3 screw',fontsize=10)
    if i==2:
        ax.annotate('',(24,23),(20,23),arrowprops=dict(arrowstyle='->',connectionstyle='arc3,rad=-.6',lw=1.5)); ax.text(17,24,'screw in',fontsize=10)
    if i==3:
        ax.add_patch(Rectangle((35,16),1.6,2,fc=G,ec=K,lw=.6)); ax.add_patch(Rectangle((36.6,13.5),1.4,2,fc=W,ec=K,lw=.6))
        ax.text(38.5,13.5,'shade lug hooks\nunder collar lug',fontsize=10)
    if i==4:
        ax.add_patch(Rectangle((31,20.4),3,1.6,fc=R,ec=K,lw=.6)); ax.add_patch(Rectangle((31.5,22.6),3,1.4,fc=R,ec=K,lw=.6))
        ax.text(37,25,'magnets',fontsize=10,color=R)
    if i==5:
        ax.add_patch(Rectangle((37.2,15),7,1.6,fc=M,ec=K,lw=.6)); ax.add_patch(Rectangle((44,13.5),2.5,4.6,fc=M,ec=K,lw=.6))
        ax.text(40,18.5,'thumb screw',fontsize=10)
    ax.text(16,-6,txt,fontsize=11,va='top')
    ax.set_title(t,fontsize=15,color=c,loc='left',fontweight='bold')
    ax.plot([16,16],[0,26],ls='-.',color='#aaa',lw=.8); ax.text(16.3,-1.5,'centre',fontsize=8,color='#999')
    ax.set_xlim(15,50); ax.set_ylim(-17,28); ax.set_aspect('equal'); ax.axis('off')
fig.suptitle('AL00017 locking options (half section: green = base collar, blue = B22 cup / COB disc, grey = shade seat)',fontsize=16)
plt.tight_layout(rect=(0,0,1,.96)); plt.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_locking_options.png',facecolor='white')
