import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.image as im
R='/tmp/render/v3_'
def crop(a,t,b,l=0.15,r=0.85): h,w=a.shape[:2]; return a[int(h*t):int(h*b),int(w*l):int(w*r)]
fig=plt.figure(figsize=(16,13),dpi=120,facecolor='#faf8f4')
fig.text(0.04,0.95,'AL00017  COB (5 V USB) bases: printable v1',fontsize=24,fontweight='bold')
fig.text(0.04,0.93,'Ribbed shell + Ø70 twist-lock collar + screw-on bottom plate + drop-in COB cartridge.',fontsize=13,color='#555')
for i,(n,t,a,b) in enumerate([('cob_all','Bun 58 · Column 78 · Flare 52 · Twin 78 (+22 collar)',.25,.68),('cob_cut','Section: 2.4 mm wall, 45° cone under the deck, collar bore, screw ledge + bottom plate',.3,.65)]):
    ax=fig.add_axes([0.02,0.50-i*0.33,0.96,0.38]); ax.imshow(crop(im.imread(R+n+'.png'),a,b)); ax.axis('off'); ax.set_title(t,loc='left',fontsize=14,fontweight='bold')
fig.text(0.04,0.04,'Holder you design: Ø60 x 1.5 plate drops in the cartridge recess. Keep the LED inside Ø60. Cable + USB-A plug go through the Ø18 floor hole and out the 7 mm slot at the rear foot.',fontsize=11.5,color='#333')
fig.savefig('/mnt/project-files/modular-lamp/mockups/AL00017_COB_bases_v1.png',facecolor=fig.get_facecolor())
