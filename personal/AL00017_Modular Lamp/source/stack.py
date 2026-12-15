from draw import *
import trimesh
m=trimesh.load('/home/claude/lamp/shades_out2/Shade_Stack.stl')
ZC=34.0; top=m.bounds[1][2]
pf=section(m,'y')
def outer(p,z): s=spans(p,z); return s[0][0],s[-1][1]
fig=plt.figure(figsize=(17,12),dpi=110)
fig.suptitle('Stack shade v2 with your B22 bulb  -  front view cut through the centre',fontsize=17,fontweight='bold',x=0.03,ha='left',y=0.975)
fig.text(0.03,0.94,'Shade as printed (rim on the bed). Grey = collar top position when locked on a base. Orange = your bulb (104.2 long, Ø59, top 119 above the red ring = collar top).',fontsize=10.5,color='0.25')
ax=fig.add_axes([0.04,0.05,0.62,0.86]); fill(ax,pf); ax.set_aspect('equal'); ax.axvline(0,color='0.6',lw=0.5,ls='-.')
ax.axhline(ZC,color='0.5',lw=1,ls='--'); ax.text(-75,ZC+1,'collar top (= red ring top)',fontsize=8.5,color='0.35')
# collar + cup ghost
ax.add_patch(MP(np.array([(-35,ZC-22),(35,ZC-22),(35,ZC),(-35,ZC)]),closed=True,fc='#e8e8e8',ec='0.5',lw=0.8,ls='--',alpha=0.6))
ax.text(0,ZC-12,'base collar Ø70',ha='center',fontsize=8,color='0.4')
# bulb: holder sleeve Ø32 x27 above ring, bulb to 119, widest Ø59
kw=dict(color='#e07000',lw=1.4,ls='--')
ax.plot([-16,-16,16,16],[ZC,ZC+27,ZC+27,ZC],**kw)
zt=ZC+119; R=29.5; zc=zt-R   # top sphere centre
th=np.linspace(0,np.pi,60); ax.plot(R*np.cos(th),zc+R*np.sin(th),**kw)
for sgn in (-1,1):
    z=np.linspace(ZC+27,zc,30); r=13+(R-13)*np.sin((z-z[0])/(z[-1]-z[0])*np.pi/2)
    ax.plot(sgn*r,z,**kw)
ax.text(31,zc+5,'bulb Ø59',color='#e07000',fontsize=9,fontweight='bold')
# dims
a,b=outer(pf,1.0); hdim(ax,a,b,-8,f'Ø{b-a:.1f} rim (bottom)',above=False)
vdim(ax,0,top,-75,f'{top:.0f} total height',right=False)
vdim(ax,ZC,top,70,f'{top-ZC:.0f} collar top → top opening',right=True)
vdim(ax,ZC,zt,48,'119 bulb top (your measurement)',right=True)
vdim(ax,zt,top,34,f'{top-zt:.0f} clear above bulb',right=True)
s=spans(pf,zc); inner=s[1][0] if len(s)>2 else None
hdim(ax,R,s[-1][0] if len(s)>1 else 50,zc-6,f'{s[-1][0]-R:.0f} side gap',above=False)
a,b=gap_top=spans(pf,top-0.5)[0][1],spans(pf,top-0.5)[-1][0]; hdim(ax,a,b,top+4,f'Ø{b-a:.0f} vent opening')
hdim(ax,-35.2,35.2,ZC-8.5,'Ø70.4 rim over collar',above=False)
ax.set_xlim(-95,95); ax.set_ylim(-18,top+14); ax.tick_params(labelsize=7); ax.grid(alpha=0.15)
fig.text(0.69,0.88,'\n'.join([
'CHECKED IN THE MODEL',
f' Bulb top 119 vs opening {top-ZC:.0f}: {top-zt:.0f} mm clear above',
f' Widest part of bulb: ≥{s[-1][0]-R:.0f} mm to the wall each side',
' Seat = the M2 you printed (Ø70.4 rim, twist-lock)',
' Locks on all 4 bases, cannot lift or shift',
'',
'OTHER SHADES WITH THIS BULB',
' Tier / Dome: 114 inside < 119  → bulb hits',
' Bloom: 88 → bulb hits',
' So: normal bulb = Stack only; golf bulb later for the rest',
'',
'PRINT (Stack)',
' Rim down, no supports, 107 cm³, ~5 h',
' 0.2 mm layers, PLA+ 220-225 °C',
' Use an LED bulb ≤ 9 W',
'',
'NOT MEASURED',
' Bulb outline between cap and widest point',
' is drawn as a smooth curve (only length,',
' Ø59 and the 119 are measured).']),fontsize=10.5,va='top',linespacing=1.5)
fig.savefig(OUT+'AL00017_Stack_shade_v2_with_B22_bulb.png',dpi=110); print('ok', top, zt, s)
