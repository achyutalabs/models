from draw import *
import trimesh
from sec import section, spans
L=lambda p: trimesh.load(p)
base=L('/home/claude/lamp/bulbout/B22_base_Column.stl'); plate=L('/home/claude/lamp/bulbout/B22_bottom_plate_Column.stl')
cup=L('/home/claude/lamp/minout8/M3_B22_cup_v7.stl'); sh=L('/home/claude/lamp/shades_out2/Shade_Duo.stl')
H=base.bounds[1,2]   # collar top
plate.apply_translation([0,0,-3])
cup.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); cup.apply_translation([0,0,H-cup.bounds[1,2]])
sh.apply_translation([0,0,H-34+0.05])
fig=plt.figure(figsize=(18,12.5),dpi=110)
fig.suptitle('B22 bulb lamp: Column base (blue) + Duo shade (white)  -  side view cut through the centre (cable side)',fontsize=16,fontweight='bold',x=0.03,ha='left',y=0.98)
fig.text(0.03,0.947,'Blue = base + bottom plate, green = B22 cup (final, as printed), grey = Duo shade, orange = Goldmedal holder + your bulb (measured).',fontsize=10.5,color='0.25')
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
foot=46; yb=-(foot-2.4-7-8)
cx=[0,0,0,-0.6,-14.6,-28.6,-40,-60]; cz=[Z-24.5,60,20,4,4,4,3.5,3.5]
ax.plot(cx,cz,color='#8b0000',lw=2.2); ax.text(-60,6.5,'cable out',color='#8b0000',fontsize=9,fontweight='bold')
ax.text(-18,14,'S-grip posts\n(cable weaves\nround 3 posts)',color='#8b0000',fontsize=8.5,ha='center')
# dims
vdim(ax,-3,H,108,f'{H+3:.0f} base + plate height',right=True)
vdim(ax,-3,sh.bounds[1,2],125,f'{sh.bounds[1,2]+3:.0f} lamp height',right=True)
hdim(ax,-foot,foot,-10,f'Ø{2*foot:.0f} foot',above=False)
vdim(ax,0,7,-52,'7',right=False); ax.text(-62,-4,'cable slot 4.5 wide x 7 tall\n(open at the bottom edge)',fontsize=8,color='#c00000',ha='center',va='top')
ax.set_aspect('equal'); ax.set_xlim(-115,135); ax.set_ylim(-22,sh.bounds[1,2]+12); ax.grid(alpha=0.12); ax.tick_params(labelsize=7)
# plate top view
ax2=fig.add_axes([0.63,0.47,0.34,0.42]); topview(ax2,plate,[-2.9,-1,0.5,5])
ax2.set_title('TWIST-LOCK BOTTOM PLATE, top view (inside of the lamp)',fontsize=11,fontweight='bold')
pts=[(0,0),(4,yb+30),(-9,yb+28),(9,yb+14),(-9,yb),(0,-foot+4),(0,-foot-8)]
ax2.plot([p[0] for p in pts],[p[1] for p in pts],color='#8b0000',lw=2)
ax2.text(10,yb+20,'cable weaves: left of post 1,\nright of post 2, left of post 3\n→ a pull on the cable outside\nnever reaches the holder',fontsize=8.5,color='#8b0000')
ax2.text(0,-foot-10,'4.5 notch (lines up with the base slot)',ha='center',fontsize=8.5,color='#c00000')
ax2.set_xlim(-60,60); ax2.set_ylim(-65,55); ax2.tick_params(labelsize=7)
fig.text(0.63,0.42,'\n'.join([
'ASSEMBLY (no screws, plug never goes through a hole)',
' 1. Plate off. Push the holder up from inside the base and',
'    out through the collar. Cable hangs down inside.',
' 2. Slide the cup onto the cable sideways (4 mm slot), drop it',
'    into the collar (tabs in notches), pull the holder into it.',
' 3. Lay the cable in the 4.5 mm foot slot from below, weave it',
'    round the 3 posts on the plate.',
' 4. Plate in (pins in the 3 entry gaps), turn 25° until it',
'    clicks: it locks and closes the slot over the cable.',
' 5. Bulb in, shade on, turn 25° clockwise until it clicks.',
'',
'CHECKED IN THE MODEL',
' Collar = the M1 you proved (0.0 difference); cup = proven fit',
' Plate: enters free, clicks ~15°, locks 25°, flush, 0.2/side',
' Duo locks; bulb clear ≥20 mm all round, 20 mm above',
' Tips over only past ~18° tilt (washers in the Ø40 ring help)',
'',
'PRINT: base 149 cm³ blue, plate 20 + cup 7 cm³ blue,',
'       Duo 185 cm³ white. No supports. PLA+ 220-225 °C']),fontsize=10,va='top',linespacing=1.45)
fig.savefig(OUT+'AL00017_B22_Column_Duo_lamp.png',dpi=110); print('ok',H)
