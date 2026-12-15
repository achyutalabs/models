import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.image as im
from matplotlib.patches import Rectangle, Polygon, FancyArrow, Circle
R='/tmp/render/'
def crop(a,t,b): h=a.shape[0]; return a[int(h*t):int(h*b)]
fig=plt.figure(figsize=(16,24),dpi=120,facecolor='#faf8f4')
def ax_img(rect,img,title):
    ax=fig.add_axes(rect); ax.imshow(img); ax.axis('off'); ax.set_title(title,loc='left',fontsize=17,fontweight='bold',color='#333')
    return ax
fig.text(0.04,0.975,'AL00017  Modular Ribbed Lamp, ideation v1',fontsize=26,fontweight='bold',color='#222')
fig.text(0.04,0.962,'4 shades x 4 bases = 16 lamps. One twist-lock collar, light engine lives in the base, 96 ribs on every part so ribs line up at the joint.',fontsize=13,color='#555')
a=ax_img([0.02,0.80,0.96,0.15],crop(im.imread(R+'out_tops.png'),0.22,0.78),'TOPS (shades)')
for x,t in zip([0.215,0.405,0.59,0.775],['T1 Cap  Ø182 x 89','T2 Lantern  Ø122 x 183','T3 Pagoda  Ø163 x 144','T4 Moon  Ø151 x 153']):
    fig.text(x,0.805,t,ha='center',fontsize=13,color='#444')
a=ax_img([0.02,0.655,0.96,0.12],crop(im.imread(R+'out_bases.png'),0.25,0.80),'BOTTOMS (bases)')
for x,t in zip([0.24,0.415,0.585,0.76],['B1 Stalk  Ø102 x 130','B2 Pebble  Ø108 x 64','B3 Drum  Ø89 x 55','B4 Halo  Ø155 x 42']):
    fig.text(x,0.66,t,ha='center',fontsize=13,color='#444')
ax_img([0.02,0.47,0.96,0.165],crop(im.imread(R+'out_combos.png'),0.25,0.78),'SAMPLE PAIRINGS (any top fits any bottom)')
ax_img([0.02,0.285,0.96,0.165],crop(im.imread(R+'out_combos_lit.png'),0.24,0.80),'LIT (warm 2700-3000K, white or clear PLA shades)')
# connector section
ax=fig.add_axes([0.04,0.03,0.42,0.23]); ax.set_xlim(-60,60); ax.set_ylim(-45,55); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('SHARED CONNECTOR (section)',loc='left',fontsize=17,fontweight='bold',color='#333')
base='#2a2a2c'; sh='#f0a3b8'
ax.add_patch(Polygon([(-45,-45),(-45,0),(-36,0),(-36,-8),(-33,-8),(-33,-40),(33,-40),(33,-8),(36,-8),(36,0),(45,0),(45,-45)],fc='#bbb',ec='k',lw=.6))
for s in(-1,1):
    ax.add_patch(Polygon([(s*31.6,-1),(s*31.6,12),(s*30,12),(s*30,-1)],fc=sh,ec='k',lw=.6))
    ax.add_patch(Rectangle((s*33.4-(1.8 if s>0 else 0),-6.5),1.8,3,fc=sh,ec='k',lw=.6))
    ax.plot([s*31.6,s*31.6+s*20,s*60],[12,25,50],color=sh,lw=3)
ax.add_patch(Rectangle((-5,-40),10,26,fc='#ddd',ec='k',lw=.6))
ax.add_patch(Rectangle((-16,-14),32,4,fc='#ffd27a',ec='k',lw=.6))
ax.add_patch(Rectangle((-20,-40),40,8,fc='#888',ec='k',lw=.6,hatch='///'))
ax.annotate('USB-C panel socket\n(rear, at floor)',(45,-38),(48,-30),fontsize=9)
for x,y,t,tx,ty in [(0,-12,'31 mm 5 V LED disc on post\n(light stays in the base)',-58,22),(33,-5,'3 bayonet lugs, 30° twist\n+ click detent',36,6),
                    (-36,-4,'Ø72 collar, same on all 4 bases',-60,-20),(0,-36,'steel-washer weight pocket',-58,-44)]:
    ax.annotate(t,(x,y),(tx,ty),fontsize=9,arrowprops=dict(arrowstyle='-',lw=.6))
txt='''PLAN (to confirm)
Connector: twist-lock bayonet, Ø64 shade neck into Ø72
  base collar, 3 lugs at 120°. Neck gets 3 extra solid
  wall loops so lugs are strong.
Light: 5 V USB-C, 31 mm warm LED disc (same parts as the
  papermoon v2) on a post in the base. Shades are passive
  shells, so swapping a top never touches wiring.
  No mains/E14: PLA + bulb heat is not safe.
Shades: "fake vase" print, 2 walls, 0 infill, no top
  layers on open areas; 0.2 mm; white or clear PLA,
  colour PLA glows tinted. Moon and Cap print crown-
  down on a small flat; Lantern/Pagoda neck-down.
Bases: solid colour, 3 walls, weight pocket, cable
  groove, felt-pad recess underneath.
Ribs: 96 rounded ribs, 1.8 mm deep, on every part.
Max size Ø182: fits the P1S 256 bed one per plate.
Output: AL00017, one plate per part in the 3MF.'''
fig.text(0.52,0.04,txt,fontsize=11.5,family='monospace',color='#333',va='bottom')
fig.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_ideation_v1.png',facecolor=fig.get_facecolor())
