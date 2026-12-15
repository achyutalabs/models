import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, Polygon as P, Ellipse as E, FancyBboxPatch as FB
from shapes import cr
from shapes2 import SHADES,BASES
BG='#faf8f4'
fig=plt.figure(figsize=(18,14),dpi=110,facecolor=BG)
fig.text(0.03,0.96,'AL00017  Modular stack v3: 6 module types, 3 standard interfaces',fontsize=24,fontweight='bold')
fig.text(0.03,0.938,'Every module only touches its neighbours through interface A, B or C, so any part of a layer swaps for any other part of that layer.',fontsize=12.5,color='#555')
ax=fig.add_axes([0.02,0.03,0.40,0.88]); ax.set_xlim(-110,110); ax.set_ylim(-40,470); ax.set_aspect('equal'); ax.axis('off')
def lay(y,label,col,shape):
    pass
# 1 foot puck
y=0; ax.add_patch(FB((-42,y),84,16,boxstyle='round,pad=0,rounding_size=4',fc='#555',ec='k')); ax.text(55,y+5,'1 FOOT PUCK',fontsize=11,fontweight='bold')
ax.add_patch(R((-30,y+16),60,5,fc='#888',ec='k'))
ax.text(-105,y+25,'interface A\nØ60 twist-lock\n+ 2-pin plug',fontsize=8.5,color='#c33')
# 2 body skin
y=45; p=cr(BASES['B1_Bun']); ax.fill_betweenx(p[:,1]+y,-p[:,0],p[:,0],color='#1fa84f',ec='k'); ax.text(62,y+25,'2 BODY SKIN',fontsize=11,fontweight='bold')
ax.add_patch(R((-35,y+64),70,8,fc='#1fa84f',ec='k'))
ax.text(-105,y+80,'interface B\nØ70 seat collar\nØ58 bore, 2 lugs',fontsize=8.5,color='#c33')
# 3 cartridge
y=140; ax.add_patch(R((-28,y),56,30,fc='#e0e0e0',ec='k')); ax.add_patch(R((-14,y+30),28,2,fc='#ffd27a',ec='k')); ax.text(40,y+10,'3 LIGHT CARTRIDGE',fontsize=11,fontweight='bold')
# 4 riser
y=185; ax.add_patch(R((-10,y),20,30,fc='#cfcfcf',ec='k')); ax.text(25,y+10,'4 RISER STEM (optional)',fontsize=11,fontweight='bold')
# 5 shade
y=235; p=cr(SHADES['S3_Tier']); ax.plot(p[:,0],p[:,1]+y,color='#888',lw=3); ax.plot(-p[:,0],p[:,1]+y,color='#888',lw=3)
for s in(-1,1): ax.plot([s*35.5,s*58],[y+34,y+56],color='#888',lw=2)
ax.text(-105,y+20,'interface B\n(shade cone)',fontsize=8.5,color='#c33'); ax.text(62,y+70,'5 SHADE',fontsize=11,fontweight='bold')
# 6 crown cap
y=400; ax.add_patch(E((0,y+10),56,22,fc='#f2f0eb',ec='k')); ax.text(40,y+5,'6 CROWN CAP',fontsize=11,fontweight='bold')
ax.text(-105,y-10,'interface C\nØ44 crown ring',fontsize=8.5,color='#c33')
for yy in (30,125,180,225,385): ax.annotate('',(0,yy+8),(0,yy-6),arrowprops=dict(arrowstyle='<->',color='#c33'))
txt='''1 FOOT PUCK  (one design, 3 power variants)
  P1 USB-C 5 V panel socket   P2 DC 12 V jack
  P3 mains cord: clamp + grommet + inline switch
  Holds the weight (steel washers), felt pads, cable exit.
  The only part that ever touches the wall plug.

2 BODY SKIN  (4 shapes x 2 heights, pure decoration)
  Bun, Column, Flare, Twin. Hollow, no electronics.
  Bottom twist-locks onto the puck (A), top is the
  seat collar (B). Low voltage: a 2-pin plug inside
  lets a skin lift off with no rewiring. E27 mains:
  the cord runs unbroken, no plug in between.

3 LIGHT CARTRIDGE  (twist-locks into B)
  L1 COB 5 V   L2 COB 12 V   L3 E27 (mains, P3 only)
  later: L4 RGB/smart, L5 battery puck

4 RISER STEM  0 / 30 / 60 mm, lifts the light to the
  middle of tall shades (Stack, Tier) so they glow evenly.

5 SHADE  (4 shapes x 2 sizes, cone sits on B)

6 CROWN CAP  (sits in the shade's Ø44 top opening)
  closed diffuser, open ring, vented (required on E27)
  The opening also lets every shade print cleanly.'''
fig.text(0.44,0.40,txt,fontsize=11.5,family='monospace',va='bottom')
txt2='''COUNT
  1 puck design x 3 power variants
  4 skins x 2 heights   = 8
  3 cartridges (+2 later)
  4 shades x 2 sizes    = 8
  3 crown caps
  -> 8 x 8 = 64 looks from 16 printed shape files,
     and the electronics are designed only once.'''
fig.text(0.44,0.12,txt2,fontsize=11.5,family='monospace',va='bottom',color='#1a5')
fig.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_modular_stack_v3.png',facecolor=BG)
