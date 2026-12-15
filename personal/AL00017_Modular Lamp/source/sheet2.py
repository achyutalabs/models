import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.image as im
from matplotlib.patches import Rectangle, Polygon, FancyArrow, Circle
R='/tmp/render/'
def crop(a,t,b): h=a.shape[0]; return a[int(h*t):int(h*b)]
fig=plt.figure(figsize=(16,24),dpi=120,facecolor='#faf8f4')
def ax_img(rect,img,title):
    ax=fig.add_axes(rect); ax.imshow(img); ax.axis('off'); ax.set_title(title,loc='left',fontsize=17,fontweight='bold',color='#333')
    return ax
fig.text(0.04,0.975,'AL00017  Modular Ribbed Lamp, ideation v2 (drop-over shades)',fontsize=26,fontweight='bold',color='#222')
fig.text(0.04,0.962,'4 shades x 4 bases = 16 lamps. Shades are open-bottom ribbed bells that lift on/off; every base has the same Ø70 seat post with the light on top.',fontsize=13,color='#555')
a=ax_img([0.02,0.80,0.96,0.15],crop(im.imread(R+'v2_tops.png'),0.22,0.78),'TOPS (shades)')
for x,t in zip([0.215,0.405,0.59,0.775],['S1 Bloom  Ø183 x 110','S2 Stack  Ø124 x 168','S3 Tier  Ø178 x 145','S4 Dome  Ø183 x 134']):
    fig.text(x,0.805,t,ha='center',fontsize=13,color='#444')
a=ax_img([0.02,0.655,0.96,0.12],crop(im.imread(R+'v2_bases.png'),0.25,0.80),'BOTTOMS (bases, grey = shared seat post with LED)')
for x,t in zip([0.24,0.415,0.585,0.76],['B1 Bun  Ø114 x 64','B2 Column  Ø101 x 106','B3 Flare  Ø167 x 54','B4 Twin  Ø99 x 110']):
    fig.text(x,0.66,t,ha='center',fontsize=13,color='#444')
ax_img([0.02,0.47,0.96,0.165],crop(im.imread(R+'v2_combos.png'),0.15,0.80),'SAMPLE PAIRINGS (any top fits any bottom)')
ax_img([0.02,0.285,0.96,0.165],crop(im.imread(R+'v2_combos_lit.png'),0.20,0.86),'LIT (warm 2700-3000K, white or clear PLA shades)')
ax=fig.add_axes([0.04,0.03,0.42,0.23]); ax.set_xlim(-100,100); ax.set_ylim(-70,110); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('HOW IT JOINS (section)',loc='left',fontsize=17,fontweight='bold',color='#333')
ax.add_patch(Polygon([(-50,-70),(-56,-40),(-40,0),(40,0),(56,-40),(50,-70)],fc='#1fa84f',ec='k',lw=.6))
ax.add_patch(Rectangle((-35,0),70,22,fc='#cfcfcf',ec='k',lw=.6))
ax.add_patch(Rectangle((-16,22),32,3,fc='#ffd27a',ec='k',lw=.6))
import numpy as np
t=np.linspace(0,np.pi,60); x=88*np.cos(t); y=-12+95*np.sin(t)**0.8
ax.plot(x,y,color='#999',lw=3)
ax.plot([-87,-37,-37],[30,23,23],color='#999',lw=2); ax.plot([87,37,37],[30,23,23],color='#999',lw=2)
ax.add_patch(Rectangle((-8,-70),16,8,fc='w',ec='k',lw=.6))
for xy,t_,tx in [((0,24),'31 mm 5 V LED disc',(-95,60)),((60,27),'45° seat cone inside the shade\n(prints with no supports)',(30,100)),
                 ((35,8),'Ø70 seat post, same on all bases',(45,-10)),((-80,-10),'shade rim drops 12 mm\nover the base',(-100,-30)),((0,-66),'USB-C cable notch at the foot',(-60,-85))]:
    ax.annotate(t_,xy,tx,fontsize=9,arrowprops=dict(arrowstyle='-',lw=.6))
txt='''PLAN v2 (to confirm)
Join: shade just sits on the base's Ø70 seat post via
  a 45° cone inside the bell. Lift to swap. Optional
  3 small magnets if you want it to click in place.
Light: 5 V USB-C, 31 mm warm LED disc on the post
  (same parts as papermoon v2). Cable exits a notch
  at the foot. No mains/E14 in PLA.
Shades: print open end down, 2 walls, 0 infill,
  0.2 mm, white PLA glows best (or clear for the
  papermoon look). Each in 2 sizes, e.g. M and L.
Bases: any colour, 3 walls, washer weight pocket,
  felt pads. Each in 2 heights.
Ribs: 96 rounded ribs, 1.8 mm deep, every part.
Biggest shade Ø183: one per plate on the P1S.
Output: AL00017, one plate per part in the 3MF.'''
fig.text(0.52,0.04,txt,fontsize=11.5,family='monospace',color='#333',va='bottom')
fig.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_ideation_v2.png',facecolor=fig.get_facecolor())
