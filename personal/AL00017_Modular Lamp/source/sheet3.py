import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.image as im
R='/tmp/render/v3_'
def crop(a,t,b): h=a.shape[0]; return a[int(h*t):int(h*b)]
fig=plt.figure(figsize=(16,20),dpi=120,facecolor='#faf8f4')
fig.text(0.04,0.975,'AL00017  Two base families: BULB (B22/E27) and COB',fontsize=24,fontweight='bold')
fig.text(0.04,0.962,'Same 4 shapes in both; the COB version is about 60% of the bulb version\'s height. Same Ø70 collar, so every shade fits every base.',fontsize=12.5,color='#555')
def put(rect,img,title):
    ax=fig.add_axes(rect); ax.imshow(img); ax.axis('off'); ax.set_title(title,loc='left',fontsize=16,fontweight='bold',color='#333')
put([0.02,0.72,0.96,0.22],crop(im.imread(R+'fam.png'),0.30,0.80),'BASES: each pair = BULB (left, tall) + COB (right, low)')
for x,t in zip([0.20,0.42,0.60,0.80],['Bun  bulb 95 / COB 58','Column  bulb 125 / COB 78','Flare  bulb 88 / COB 52','Twin  bulb 125 / COB 78']):
    fig.text(x,0.735,t,ha='center',fontsize=12,color='#444')
put([0.02,0.43,0.96,0.27],crop(im.imread(R+'pairs.png'),0.12,0.82),'PAIRINGS: Stack on Column (bulb), Tier on Bun (bulb), Bloom on Flare (COB), Dome on Twin (COB)')
put([0.02,0.14,0.96,0.27],crop(im.imread(R+'pairs_lit.png'),0.12,0.86),'LIT')
txt='''BULB BASE (B22 / E27)                          COB BASE
- holder on a swappable B22 or E27 plate          - 30 mm COB on Ø60 aluminium disc at the top
- ≥75 mm inside for the holder                    - USB cable out through a grommet at the foot
- pre-wired cord (e.g. Goldmedal) drops in a      - low and slim: suits wide shades (Bloom, Dome)
  side slot, clamped at the foot                  - bottom plate: weight + felt pads
- A60 bulb: Stack, Tier. G45: Dome. Bloom: COB only
- bottom plate: 3x M3 + washer weight + felt'''
fig.text(0.04,0.03,txt,fontsize=11.5,family='monospace',color='#333',va='bottom')
fig.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_base_families_v1.png',facecolor=fig.get_facecolor())
