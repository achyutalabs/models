from draw import *
import trimesh
from sec import section, spans
L=lambda p: trimesh.load(p)
base=L('/home/claude/lamp/bulbout/B22_base_Flare.stl'); plate=L('/home/claude/lamp/bulbout/B22_bottom_plate_Flare.stl')
cup=L('/home/claude/lamp/minout8/M3_B22_cup_v7.stl'); sh=L('/home/claude/lamp/shades_out2/Shade_Stack.stl')
H=base.bounds[1,2]   # collar top
plate.apply_translation([0,0,-3])
cup.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); cup.apply_translation([0,0,H-cup.bounds[1,2]])
sh.apply_translation([0,0,H-34+0.05])
fig=plt.figure(figsize=(18,12.5),dpi=110)
fig.suptitle('B22 bulb lamp: Flare base + Stack shade  -  side view cut through the centre (cable side)',fontsize=16,fontweight='bold',x=0.03,ha='left',y=0.98)
fig.text(0.03,0.947,'Blue = base + bottom plate, green = B22 cup (final, as printed), grey = Stack shade v2, orange = Goldmedal holder + your bulb (measured).',fontsize=10.5,color='0.25')
ax=fig.add_axes([0.03,0.04,0.56,0.89])
for m,fc,ec in ((base,'#cfe3f5','#1f4e79'),(plate,'#cfe3f5','#1f4e79'),(cup,'#cdeccf','#2e7d32'),(sh,'#e6e6e6','#777777')):
    fill(ax,section(m,'x'),fc,ec)
kw=dict(color='#e07000',lw=1.4,ls='--')
Z=H-0.1  # ring top
ax.plot([-17.7,17.7,17.7,-17.7,-17.7],[Z-1.5,Z-1.5,Z,Z,Z-1.5],**kw)
ax.plot([-16,-16,16,16],[Z,Z+27,Z+27,Z],**kw)
ax.plot([-16,-16,-9,-4],[Z-1.5,Z-10.5,Z-21.5,Z-24.5],**kw); ax.plot([16,16,9,4],[Z-1.5,Z-10.5,Z-21.5,Z-24.5],**kw)
zt=Z+119; R=29.5; zc=zt-R; th=np.linspace(0,np.pi,60); ax.plot(R*np.cos(th),zc+R*np.sin(th),**kw)
for sg in (-1,1):
    z=np.linspace(Z+27,zc,30); r=13+(R-13)*np.sin((z-z[0])/(z[-1]-z[0])*np.pi/2); ax.plot(sg*r,z,**kw)
# cable path (red-brown)
foot=77; yb=-(foot-2.4-7-8)
cx=[0,0,-2,-20,-31.6,-45.6,-59.6,-70,-90]; cz=[Z-24.5,60,30,8,4,4,4,3.5,3.5]
ax.plot(cx,cz,color='#8b0000',lw=2.2); ax.text(-88,6.5,'cable out',color='#8b0000',fontsize=9,fontweight='bold')
ax.text(-45,14,'S-grip posts\n(cable weaves\nround 3 posts)',color='#8b0000',fontsize=8.5,ha='center')
# dims
vdim(ax,-3,H,95,f'{H+3:.0f} base + plate height',right=True)
vdim(ax,-3,sh.bounds[1,2],110,f'{sh.bounds[1,2]+3:.0f} lamp height',right=True)
hdim(ax,-foot,foot,-10,f'Ø{2*foot:.0f} foot',above=False)
vdim(ax,0,7,-84,'7',right=False); ax.text(-84,-1.5,'cable slot 4.5 wide x 7 tall\n(open at the bottom edge)',fontsize=8,color='#c00000',ha='center',va='top')
ax.set_aspect('equal'); ax.set_xlim(-100,125); ax.set_ylim(-22,sh.bounds[1,2]+12); ax.grid(alpha=0.12); ax.tick_params(labelsize=7)
# plate top view
ax2=fig.add_axes([0.63,0.47,0.34,0.42]); topview(ax2,plate,[-2.9,-1,0.5,5])
ax2.set_title('BOTTOM PLATE, top view (inside of the lamp)',fontsize=11,fontweight='bold')
pts=[(0,0),(4,yb+30),(-9,yb+28),(9,yb+14),(-9,yb),(0,-foot+4),(0,-foot-8)]
ax2.plot([p[0] for p in pts],[p[1] for p in pts],color='#8b0000',lw=2)
ax2.text(14,yb+14,'cable weaves: left of post 1,\nright of post 2, left of post 3\n→ a pull on the cable outside\nnever reaches the holder',fontsize=8.5,color='#8b0000')
ax2.text(0,-foot-14,'4.5 notch (lines up with the base slot)',ha='center',fontsize=8.5,color='#c00000')
ax2.set_xlim(-85,85); ax2.set_ylim(-95,85); ax2.tick_params(labelsize=7)
fig.text(0.63,0.42,'\n'.join([
'HOW THE CABLE GOES IN (plug never goes through a hole)',
' 1. Bottom plate off. Push the holder up from inside the base,',
'    out through the collar. Cable hangs down inside.',
' 2. Slide the cup onto the cable sideways (4 mm slot), drop the',
'    cup into the collar, pull the holder down into the cup.',
' 3. Lay the cable into the 4.5 mm slot from below (it is open',
'    at the bottom edge), weave it round the 3 posts.',
' 4. Screw the plate on (3x M3x8 + heat-set inserts): it closes',
'    the slot and traps the cable. Bulb in, shade on, twist.',
'',
'CHECKED IN THE MODEL',
' Collar/ledge/notches/L-slots = the M1 you proved',
' Stack drops on and locks on this base, 0.4 lift blocked',
' Holder body hangs inside freely (≥8 mm around it)',
' Bulb top 119 above ring, 23 clear under the shade top',
' Plate sits flush under the foot (no overlap)',
'',
'PRINT: base ~160 cm³ (~8 h), plate 53 cm³, Stack ~5 h',' Screws: 3x M3x6 countersunk (NOT M3x8: hole is 4.5 deep)',
'NOTE: cable not cut, no joints inside: holder comes pre-wired.']),fontsize=10,va='top',linespacing=1.45)
fig.savefig(OUT+'AL00017_B22_Flare_lamp_cable_path.png',dpi=110); print('ok',H)
