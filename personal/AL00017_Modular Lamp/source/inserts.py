import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Rectangle, Polygon, Ellipse, FancyBboxPatch
from shapes import cr
from shapes2 import SHADES
fig=plt.figure(figsize=(16,11),dpi=120,facecolor='#faf8f4')
fig.text(0.04,0.95,'AL00017  Two base versions: COB LED and E27 bulb',fontsize=24,fontweight='bold',color='#222')
fig.text(0.04,0.925,'Same 4 base shapes and same Ø70 seat, so every shade fits both. Only the inside of the base changes. Sections at 1:1 scale (mm).',fontsize=12.5,color='#555')
def base(ax,col):
    ax.add_patch(Polygon([(-50,-64),(-56,-36),(-40,0),(40,0),(56,-36),(50,-64)],fc=col,ec='k',lw=.6,alpha=.9))
    ax.add_patch(Rectangle((-9,-64),18,9,fc='#faf8f4',ec='k',lw=.6))
def shade(ax,name,z0):
    p=cr(SHADES[name]); r,z=p[:,0],p[:,1]+z0
    ax.plot(r,z,color='#aaa',lw=2.5); ax.plot(-r,z,color='#aaa',lw=2.5)
    ax.plot([-37,-60],[22,45],color='#aaa',lw=1.8); ax.plot([37,60],[22,45],color='#aaa',lw=1.8)
def note(ax,xy,t,txy): ax.annotate(t,xy,txy,fontsize=9.5,arrowprops=dict(arrowstyle='-',lw=.6))
# COB
ax=fig.add_axes([0.02,0.06,0.46,0.82]); ax.set_xlim(-120,120); ax.set_ylim(-80,170); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('A  COB LED base',loc='left',fontsize=17,fontweight='bold')
base(ax,'#1fa84f'); shade(ax,'S1_Bloom',-12)
ax.add_patch(Rectangle((-35,0),70,22,fc='#cfcfcf',ec='k',lw=.6))
ax.add_patch(Rectangle((-30,19),60,3,fc='#b8c2cc',ec='k',lw=.6))
ax.add_patch(Rectangle((-14,22),28,1.6,fc='#ffd27a',ec='k',lw=.6))
for x in (-28,-20,20,28): ax.add_patch(Rectangle((x-1.5,4),3,10,fc='#faf8f4',ec='k',lw=.4))
ax.add_patch(Rectangle((-20,-40),40,8,fc='#888',ec='k',lw=.6,hatch='///'))
ax.add_patch(Rectangle((-14,-58),28,10,fc='#555',ec='k',lw=.6))
note(ax,(0,23.5),'COB chip (Ø28-50 round board), 3-7 W',(-115,95))
note(ax,(25,20.5),'Ø60 x 3 mm aluminium disc = heatsink,\nCOB stuck on with thermal pad',(40,70))
note(ax,(28,9),'vent slots in the post',(60,30))
note(ax,(0,-53),'driver / USB-C board in the base\n(12 V adapter or 5 V USB-C, matches COB)',(-118,-30))
note(ax,(0,-36),'steel-washer weight',(40,-50))
note(ax,(0,-60),'cable notch',(-40,-76))
# E27
ax=fig.add_axes([0.50,0.06,0.48,0.82]); ax.set_xlim(-120,120); ax.set_ylim(-80,170); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('B  E27 bulb base',loc='left',fontsize=17,fontweight='bold')
base(ax,'#2a2a2c'); shade(ax,'S3_Tier',-12)
ax.add_patch(Polygon([(-35,0),(-35,22),(-24,22),(-24,6),(24,6),(24,22),(35,22),(35,0)],fc='#cfcfcf',ec='k',lw=.6))
ax.add_patch(Rectangle((-20,-34),40,56,fc='#e8e2d8',ec='k',lw=.6))
ax.add_patch(Rectangle((-22,14),44,4,fc='#bbb',ec='k',lw=.6))
# A60 bulb: cap 25 in holder, glass above
ax.add_patch(Rectangle((-13.5,-3),27,25,fc='#d9d9d9',ec='k',lw=.5))
ax.add_patch(Ellipse((0,22+52),60,84,fc='#fff6dd',ec='#c9a24a',lw=1))
ax.add_patch(Polygon([(-13.5,22),(13.5,22),(22,40),(-22,40)],fc='#fff6dd',ec='none'))
ax.add_patch(Ellipse((0,22+33),45,50,fc='none',ec='#c96',lw=1,ls='--'))
ax.add_patch(Rectangle((-10,-50),20,10,fc='#777',ec='k',lw=.6))
note(ax,(20,-10),'E27 holder (skirt-thread type, Ø40 x 56)\nlocked by its ring nut on a printed shelf',(40,-20))
note(ax,(0,110),'A60 LED bulb, top ~85 mm above seat',(25,150))
note(ax,(-20,60),'G45 globe (dashed), ~55 mm',(-118,125))
note(ax,(0,-45),'cord grip + inline switch on the cable,\nearth/insulation per local rules',(-118,-30))
note(ax,(30,10),'seat post keeps holder fully inside',(40,40))
txt='''FIT CHECK, E27 (bulb top + 20 mm air gap vs shade headroom)
  S1 Bloom 96 mm : G45 only     S2 Stack 154 : A60 ok
  S3 Tier 131    : A60 ok       S4 Dome 120  : A60 ok
SAFETY for E27: LED bulbs only, 9 W max (no incandescent / CFL).
  Shade in PETG for E27 (softens ~80 °C vs PLA ~55 °C) and a
  small vent at the crown. Mains wiring done with a certified
  holder, cord switch and plug.'''
fig.text(0.52,0.03,txt,fontsize=10.5,family='monospace',color='#333',va='bottom',
         bbox=dict(fc='#fff',ec='#ddd'))
fig.text(0.04,0.03,'''COB: lowest heat and slimmest, runs from USB-C or 12 V.
Light is a flat spot, so shades glow brighter at the top.''',fontsize=11,color='#333',va='bottom')
fig.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_base_versions_COB_E27.png',facecolor=fig.get_facecolor())
