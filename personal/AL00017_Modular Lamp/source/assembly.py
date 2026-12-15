import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Rectangle as R, Polygon as P, Ellipse as E, Circle as C
from shapes import cr
from shapes2 import SHADES
BG='#faf8f4'; RED='#d0312d'
fig=plt.figure(figsize=(18,13),dpi=110,facecolor=BG)
fig.text(0.03,0.955,'AL00017  How it fits together + cable path',fontsize=24,fontweight='bold',color='#222')
fig.text(0.03,0.932,'Section through the middle. Red = cable. Same base shell for both versions; only the drop-in light cartridge (2) changes.',fontsize=12.5,color='#555')
def n(ax,x,y,k): ax.add_patch(C((x,y),5,fc='#222',zorder=9)); ax.text(x,y,str(k),color='w',ha='center',va='center',fontsize=9,fontweight='bold',zorder=10)
def lab(ax,xy,t,txy): ax.annotate(t,xy,txy,fontsize=9.5,arrowprops=dict(arrowstyle='-',lw=.6),zorder=11)
def common(ax,col,shname):
    ax.set_xlim(-125,125); ax.set_ylim(-95,175); ax.set_aspect('equal'); ax.axis('off')
    # base shell outer + cavity
    ax.add_patch(P([(-50,-70),(-56,-40),(-42,-2),(-42,0),(42,0),(42,-2),(56,-40),(50,-70)],fc=col,ec='k',lw=.7))
    ax.add_patch(P([(-46,-67),(-52,-40),(-39,-4),(39,-4),(52,-40),(46,-67)],fc=BG,ec='k',lw=.5))
    # seat post with socket bore
    ax.add_patch(P([(-35,0),(-35,20),(-33,22),(-29,22),(-29,-4),(-39,-4),(-39,0)],fc=col,ec='k',lw=.6))
    ax.add_patch(P([(35,0),(35,20),(33,22),(29,22),(29,-4),(39,-4),(39,0)],fc=col,ec='k',lw=.6))
    # bottom plate
    ax.add_patch(R((-49,-73),98,4,fc='#bbb',ec='k',lw=.6))
    for x in (-38,38): ax.add_patch(R((x-3,-69),6,10,fc=col,ec='k',lw=.5)); ax.add_patch(R((x-1.2,-73),2.4,12,fc='#777',ec='none'))
    ax.add_patch(R((-30,-69),30,6,fc='#888',ec='k',lw=.5,hatch='///'))
    for x in (-40,40): ax.add_patch(R((x-7,-75),14,2,fc='#6b5',ec='none'))
    # shade
    p=cr(SHADES[shname]); r,z=p[:,0],p[:,1]-12
    ax.plot(r,z,color='#9a9a9a',lw=3); ax.plot(-r,z,color='#9a9a9a',lw=3)
    for s in(-1,1): ax.plot([s*35.5,s*35.5,s*58],[18,22.5,45],color='#9a9a9a',lw=2.2)
    n(ax,-r.max()+4,60,1); n(ax,-46,-30,3); n(ax,-20,-80,4)
def cobpanel(ax):
    common(ax,'#1fa84f','S1_Bloom')
    ax.add_patch(P([(-28,22),(-28,-6),(-8,-6),(-8,-20),(8,-20),(8,-6),(28,-6),(28,22),(26,22),(26,-3),(-26,-3),(-26,22)],fc='#e0e0e0',ec='k',lw=.6))
    ax.add_patch(R((-30,22),60,3,fc='#b8c2cc',ec='k',lw=.6)); ax.add_patch(R((-13,25),26,1.6,fc='#ffd27a',ec='k',lw=.6))
    ax.add_patch(R((-5,-18),10,6,fc='#333',ec='k',lw=.5))
    ax.add_patch(R((-8,-67),16,47,fc=BG,ec='k',lw=.5,ls='--'))
    ax.add_patch(R((42,-62),10,9,fc='#555',ec='k',lw=.6)); ax.add_patch(R((52,-60),3,5,fc='#222',ec='none'))
    ax.plot([0,0,0,6,30,44],[24,-12,-62,-64,-64,-58],color=RED,lw=2.2,zorder=8)
    n(ax,-20,8,2); n(ax,62,-58,5)
    ax.set_title('A  COB LED version',loc='left',fontsize=17,fontweight='bold')
    lab(ax,(0,26),'COB on Ø60 aluminium disc (heatsink)',(-122,110))
    lab(ax,(0,-15),'2-pin plug (JST/Wago) so the\ncartridge unplugs and lifts out',(-122,-20))
    lab(ax,(52,-58),'USB-C (or DC jack) panel socket\nscrewed into the foot, port faces back.\nNo cable fixed to the lamp.',(60,-95))
    lab(ax,(29,10),'twist-lock: 2 lugs, 20° turn',(48,30))
def e27panel(ax):
    common(ax,'#2a2a2c','S3_Tier')
    ax.add_patch(P([(-28,22),(-28,-34),(28,-34),(28,22),(26,22),(26,-31),(-26,-31),(-26,22)],fc='#e0e0e0',ec='k',lw=.6))
    ax.add_patch(R((-20,-31),40,56,fc='#e8e2d8',ec='k',lw=.6))
    ax.add_patch(R((-13.5,0),27,25,fc='#d9d9d9',ec='k',lw=.5))
    ax.add_patch(E((0,25+50),60,84,fc='#fff6dd',ec='#c9a24a',lw=1)); ax.add_patch(P([(-13.5,25),(13.5,25),(22,42),(-22,42)],fc='#fff6dd',ec='none'))
    ax.add_patch(R((-5,-44),10,14,fc='#999',ec='k',lw=.5)); ax.add_patch(R((-9,-40),18,4,fc='#666',ec='k',lw=.5))
    ax.add_patch(R((-8,-67),16,23,fc=BG,ec='k',lw=.5,ls='--'))
    ax.add_patch(R((22,-67),12,5,fc='#777',ec='k',lw=.5))
    ax.add_patch(R((45,-66),7,8,fc='#444',ec='k',lw=.5))
    ax.plot([0,0,0,6,30,48,80],[-5,-40,-62,-64,-64,-62,-62],color=RED,lw=2.6,zorder=8)
    ax.text(80,-58,'to inline switch + plug',fontsize=9,color=RED)
    n(ax,-20,-10,2); n(ax,28,-80,6); n(ax,60,-72,5)
    ax.set_title('B  E27 version',loc='left',fontsize=17,fontweight='bold')
    lab(ax,(0,-38),'holder on M10x1 hollow lamp nipple\n+ nut through the cartridge floor',(-122,-30))
    lab(ax,(28,-64),'screw clamp = strain relief\n(cord can\'t be pulled off the terminals)',(55,-45))
    lab(ax,(48,-62),'rubber grommet in rear foot slot',(60,-15))
    lab(ax,(0,110),'LED bulb ≤9 W (G45 for Bloom)',(25,160))
fig_ax=fig.add_axes([0.0,0.30,0.5,0.58]); cobpanel(fig_ax)
fig_ax=fig.add_axes([0.5,0.30,0.5,0.58]); e27panel(fig_ax)
# seat detail
ax=fig.add_axes([0.02,0.02,0.33,0.27]); ax.set_xlim(20,62); ax.set_ylim(-6,30); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Shade on base: seat detail (right half)',loc='left',fontsize=14,fontweight='bold')
ax.add_patch(P([(35,-6),(35,20),(33,22),(29,22),(29,-6)],fc='#1fa84f',ec='k',lw=.6))
ax.add_patch(P([(35.5,22.6),(35.5,19),(36.5,19),(36.5,21.8),(58,43),(57,44)],fc='#ddd',ec='k',lw=.6))
ax.add_patch(R((31.5,19.5),3,2.5,fc='#888',ec='k',lw=.4)); ax.add_patch(R((31.5,22.7),3,2,fc='#888',ec='k',lw=.4))
ax.add_patch(P([(35,0),(48,0),(48,-6),(35,-6)],fc='#1fa84f',ec='k',lw=.6)); ax.plot([51,51],[-6,4],color='#9a9a9a',lw=3)
lab(ax,(35.8,21),'shade\'s 45° cone rests on the\npost shoulder; 0.5 mm side gap\ncentres it',(38,9))
lab(ax,(33,23.5),'optional 3 x (6x2 mm) magnets\nso it clicks into place',(22,27))
lab(ax,(51,2),'shade rim hangs 12 mm\nbelow base top, 3 mm clear',(53,14))
txt='''PARTS
1 Shade (prints open end down, seat cone built in)
2 Light cartridge, drops into the post and twist-locks:
  A COB: alu disc + COB + 2-pin plug
  B E27: holder on M10 nipple
3 Base shell with Ø16 centre cable tube
4 Bottom plate: 3x M3 screws into heat-set inserts,
  washer weight, cable groove, felt pads hide screws
5 Rear exit: A USB-C/DC panel socket, B grommet
6 B only: printed screw clamp (strain relief)

ASSEMBLY
a Wire cartridge (COB plug / E27 cord through nipple).
b Feed the cable down the centre tube, lay it in the
  floor groove, out the rear foot (clamp it on B).
c Screw on the bottom plate. Twist-lock cartridge.
d Drop the shade on. Lift it off to change bulb/COB.'''
fig.text(0.39,0.02,txt,fontsize=10.5,family='monospace',color='#333',va='bottom')
fig.text(0.72,0.02,'''Why this layout
- No wire is visible: it only shows
  at the back of the foot.
- Lamp sits flat: the cable runs in a
  groove, not under the foot.
- The cartridge is the only part
  that differs, so one base print
  works for both COB and E27.
- E27 mains: the clamp takes any
  pull before the terminals do.''',fontsize=10.5,color='#333',va='bottom')
fig.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_fit_and_cable_path.png',facecolor=BG)
