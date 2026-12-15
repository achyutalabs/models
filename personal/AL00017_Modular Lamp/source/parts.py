from draw import *
def outer(p,z): s=spans(p,z); return s[0][0],s[-1][1]
def gap(p,z):
    s=spans(p,z); 
    for a,b in zip(s,s[1:]):
        if a[1]<=0<=b[0]: return a[1],b[0]
def vext(p,x): s=vspans(p,x); return s[0][0],s[-1][1]
f=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')
# ---------------- M1
m=load('M1_collar_top_v3_twistlock')
def d1(T,F,S,pf,ps):
    a,b=outer(pf,0.5); hdim(F,a,b,-2.5,f'Ø{f(b-a)} flange',above=False)
    a,b=outer(pf,4.0); hdim(F,a,-a,11.5,f'Ø{f(-2*a)} collar outside (shade skirt Ø70.8 drops over this)')
    a,b=gap(pf,8.5); hdim(F,a,b,8.5,f'Ø{f(b-a)} bore')
    a,b=gap(pf,6.0); hdim(F,a,b,5.6,f'Ø{f(b-a)} ledge hole',above=False)
    vdim(F,0,10.0,-44,f'{f(m.bounds[1][2])} tall',right=False)
    vdim(F,7.0,10.0,-24,'3.0 ledge to top',right=True)
    lo,hi=vspans(pf,-38)[0]; vdim(F,lo,hi,-46.5,f'{f(hi-lo)} flange',right=False)
    vdim(F,8.0,10.0,37.5,'2 x 45° chamfer',right=True)
    vdim(F,2.0,5.0,-23,'45° underside (no support)',right=True)
    a,b=spans(pf,5.5)[-1]; hdim(F,b,35.0,1.0,f'slot {f(35-b)} deep',above=True)
    # side view: notch at 90 deg (+y)
    s=spans(ps,6.0); hdim(S,26.0,s[-1][0],3.3,f'key notch {f(s[-1][0]-29)} past bore',above=False)
    vdim(S,5.0,7.0,22.5,'notch 2.0 deep',right=False)
    a,b=outer(ps,4.0); hdim(S,a,-a,11.5,f'Ø{f(-2*a)}')
    for ang,lab in ((90,'key notch 6.4 wide'),(210,'key notch'),(330,'key notch')):
        r=np.radians(ang); T.annotate(lab,(27.5*np.cos(r),27.5*np.sin(r)),(46*np.cos(r),46*np.sin(r)),fontsize=8,color='#c00000',ha='center',arrowprops=dict(arrowstyle='->',color='#c00000',lw=0.7))
    for ang in (0,120,240):
        r=np.radians(ang-12); T.annotate('twist-lock L-slot\n(12° entry, 25° turn)' if ang==0 else 'L-slot',(35*np.cos(r),35*np.sin(r)),(50*np.cos(r),50*np.sin(r)-6),fontsize=8,color='#7030a0',ha='center',arrowprops=dict(arrowstyle='->',color='#7030a0',lw=0.7))
    hdim(T,-40,40,-46,'Ø80 flange'); hdim(T,-29,29,-6,'Ø58 bore'); hdim(T,-26,26,3,'Ø52 ledge hole')
sheet('M1','M1 collar top v3 (twist-lock)  -  test piece of the base collar','Same top 10 mm as every base. Printed as shown (flange on the bed). Holds the cup/disc on its ledge, the shade twists on outside.',
      m,[0.5,1.6,4.0,6.0,8.5,9.9],d1,[
'WHAT IT IS',' Top 10 mm of a base collar, plus a 1.2 mm flange so it stands on the bed.',
'KEY NUMBERS',' Bore Ø58.0  (cup/disc rim Ø57.6 + 6 bumps to Ø58.3)',' Ledge top 3.0 below collar top, hole Ø52',
' Outside Ø70.0, twist-lock slots cut to Ø67.6 (1.2 deep)',' 3 key notches in the ledge at 90/210/330°, 6.4 wide x 2 deep',
'PRINT',' Flange down, no supports, 0.2 mm layers, PLA+ 220-225 °C'],
'AL00017_M1_collar_top_v3_views.png',[((-58,58),(-58,58)),((-50,50),(-6,15)),((-50,50),(-6,15))])
# ---------------- M3 cup
m=load('M3_B22_cup_v7',flip=True)
def holder(ax,zs=8.0):
    # measured Goldmedal B22: ring Ø35.4 x1.5 on the shoulder, sleeve Ø32 x27 above, body Ø32 23 below ring incl taper (straight ~9 assumed)
    kw=dict(color='#e07000',lw=1.2,ls='--')
    ax.plot([-17.7,17.7,17.7,-17.7,-17.7],[zs,zs,zs+1.5,zs+1.5,zs],**kw)
    ax.plot([-16,-16],[zs+1.5,zs+15],**kw); ax.plot([16,16],[zs+1.5,zs+15],**kw)
    ax.plot([-16,-16,-9,-5],[zs,zs-9,zs-20,zs-23],**kw); ax.plot([16,16,9,5],[zs,zs-9,zs-20,zs-23],**kw)
    ax.text(-15.5,zs+12,'B22 holder (orange dashed, your measurements):\nsleeve Ø32 x 27 up, ring Ø35.3-35.5 x 1.5,\nbody Ø32, 23 below ring incl. taper',fontsize=7.5,color='#e07000',va='top')
def d3(T,F,S,pf,ps):
    a,b=outer(pf,9.0); hdim(F,a,b,11.0,f'Ø{f(b-a)} disc (+6 bumps → Ø58.3, see top)')
    a,b=gap(pf,9.0); hdim(F,a,b,25.5,f'Ø{f(b-a)} ring pocket (3 ribs → Ø35.4)')
    s=spans(pf,4.0); hdim(F,s[0][0],s[-1][1],-3.2,f'Ø{f(s[-1][1]-s[0][0])} guide outside',above=False)
    hdim(F,-s[1][0],s[1][0],2.2,f'Ø{f(2*s[1][0])} guide bore (plain, no ribs)')
    vdim(F,0,9.6,-33,'9.6 total',right=False); vdim(F,6.6,9.6,31,'3.0 disc',right=True)
    vdim(F,8.0,9.6,21.5,'1.6 ring pocket',right=True); vdim(F,0,8.0,22.5,'8.0 guide (holds body)',right=True)
    holder(F); holder(S)
    s=spans(ps,5.5); vdim(S,4.9,6.6,30.5,'1.7 key tab',right=True)
    S.text(-26,4.5,'cable slot 4 wide\n(full height, this side)',color='#c00000',fontsize=8.5,fontweight='bold',ha='center')
    hdim(T,-28.8,28.8,-36,'Ø57.6 disc'); hdim(T,-18,18,-6,'Ø36 pocket'); hdim(T,-16.2,16.2,6,'Ø32.4 guide')
    for ang in (30,90,150,210,330):
        r=np.radians(ang); T.annotate('bump Ø58.3' if ang==30 else '',(29.1*np.cos(r),29.1*np.sin(r)),(40*np.cos(r),40*np.sin(r)),fontsize=8,color='#7030a0',ha='center',arrowprops=dict(arrowstyle='->',color='#7030a0',lw=0.7))
    for ang in (90,210,330):
        r=np.radians(ang); T.annotate('key tab' ,(27.5*np.cos(r),27.5*np.sin(r)),(36*np.cos(r+0.35),36*np.sin(r+0.35)),fontsize=8,color='#c00000',ha='center',arrowprops=dict(arrowstyle='->',color='#c00000',lw=0.7))
    T.annotate('cable slot 4 wide',(0,-24),(14,-44),fontsize=8.5,color='#c00000',fontweight='bold',arrowprops=dict(arrowstyle='->',color='#c00000'))
sheet('M3','M3 B22 cup v7  -  holds the Goldmedal B22 holder in the collar','Drawn as installed (disc on top). In the 3MF it is flipped: disc top face on the bed. "no tabs" version is identical minus the 3 key tabs.',
      m,[0.5,5.5,7.0,8.6,9.5],d3,[
'HOW IT FITS',' Disc (3.0) sits on the M1 ledge, top flush with the collar top.',' Holder red ring drops into the 1.6 pocket and rests on the flat shoulder.',
' Holder body (Ø32) sits in the 8 mm plain guide Ø32.4.',' Plug + cable go in from the side through the 4 mm slot (cable 3.5-4).',
'CLEARANCES vs MEASURED PARTS',' Ring Ø35.3-35.5 in pocket Ø36.0: ribs Ø35.4 grip it',' Body Ø32.0 in guide Ø32.4: 0.2/side (v7, was Ø32.9 + ribs)',
' Disc Ø57.6 in M1 bore Ø58.0: 0.2/side, bumps Ø58.3 press 0.15/side','STILL AN ASSUMPTION',' Straight part below ring ≈9 mm (from photo).',' Guide is 8, so it stays on the straight part.'],
'AL00017_M3_B22_cup_v7_views.png',[((-45,45),(-45,45)),((-36,36),(-17,27)),((-36,36),(-17,27))])
# ---------------- M4 COB disc
m=load('M4_COB_disc_v5',flip=True)
def d4(T,F,S,pf,ps):
    hdim(F,-28.8,28.8,4.6,'Ø57.6 disc (+6 bumps → Ø58.3)')
    hdim(F,-15.3,15.3,6.8,'Ø30.6 COB board recess (30 mm board)')
    hdim(F,-14,14,-0.9,'Ø28 hole (lip holds the board)',above=False)
    vdim(F,1.7,3.3,-31,'1.6 disc',right=False); vdim(F,1.7,2.5,-10,'0.8 lip',right=True)
    vdim(F,0,1.7,31,'1.7 key tab',right=True); vdim(F,0,3.3,-35,'3.3 total',right=False)
    S.text(0,-1.6,'(side cut passes through 2 key tabs only at 90°; 210/330 shown in top view)',ha='center',fontsize=8,color='0.3')
    hdim(T,-28.8,28.8,-36,'Ø57.6 disc'); hdim(T,-15.3,15.3,-5,'Ø30.6 recess'); hdim(T,-14,14,5,'Ø28 hole')
    T.annotate('USB cable slot 6 wide',(24,0),(30,-44),fontsize=8.5,color='#c00000',fontweight='bold',arrowprops=dict(arrowstyle='->',color='#c00000'))
    for ang in (90,210,330):
        r=np.radians(ang); T.annotate('key tab',(27.5*np.cos(r),27.5*np.sin(r)),(37*np.cos(r+0.35),37*np.sin(r+0.35)),fontsize=8,color='#c00000',ha='center',arrowprops=dict(arrowstyle='->',color='#c00000',lw=0.7))
sheet('M4','M4 COB disc v5  -  holds the 30 mm USB COB board in the collar','Drawn as installed (tabs down into the M1 key notches). In the 3MF it is flipped: flat top face on the bed.',
      m,[0.5,2.0,3.2],d4,[
'HOW IT FITS',' Sits on the M1 ledge, tabs drop into the 3 notches (stops twisting).',' Disc top is 1.4 below the collar top (ledge 3.0, disc 1.6).',
' COB board drops into the Ø30.6 recess, rests on the 0.8 lip.',' USB cable leaves through the 6 mm slot.',
'CLEARANCES',' Disc Ø57.6 in bore Ø58.0: 0.2/side, bumps press 0.15/side',' Tab 5.6 wide in notch 6.4: 0.4/side',' Board Ø30 in recess Ø30.6: 0.3/side (board size from listing, not measured)'],
'AL00017_M4_COB_disc_v5_views.png',[((-45,45),(-45,45)),((-38,38),(-4,9)),((-38,38),(-4,9))])
# ---------------- M2 shade seat
m=load('M2_shade_seat_v4_twistlock')
def d2(T,F,S,pf,ps):
    hdim(F,-42,42,-2.2,'Ø84.0 outside at bottom',above=False)
    hdim(F,-35.2,35.2,5.6,'Ø70.4 skirt inside (over Ø70 collar, 0.2/side)')
    hdim(F,-37.2,37.2,-0.2,'Ø74.4 skirt outside',above=True)
    hdim(F,-31,31,12.6,'Ø62.0 top opening')
    vdim(F,0,12,-46,'12.0 total',right=False); vdim(F,0,4.3,-29,'4.3 skirt',right=True)
    vdim(F,0.8,2.4,30.0,'twist pin 1.6 tall, 1.0 deep',right=False)
    T.text(0,-48,'3 twist pins inside the skirt at 0/120/240°, 8° wide',ha='center',fontsize=8.5,color='#7030a0',fontweight='bold')
    hdim(T,-42,42,-38,'Ø84'); hdim(T,-35.2,35.2,-4,'Ø70.4 skirt'); hdim(T,-31,31,6,'Ø62 opening')
sheet('M2','M2 shade seat (twist-lock, Ø70.4 skirt)  -  the inside seat of every shade','Printed as shown (wide end on the bed). Sits on M1 like a hat: 45° cone rests on the collar chamfer, skirt hangs over the outside.',
      m,[0.3,1.5,4.0,8.0,11.9],d2,[
'HOW IT FITS (checked in the model)',' NEEDS the twist-lock M1 (3 L-slots). On a plain M1 it sits 6 mm high.',' Rests on M1 at 1.65 above the M1 base; skirt bottom clears the flange by 0.4.',
' Skirt Ø70.4 over collar Ø70.0: 0.2/side (was 0.4, too loose).',' Pins enter the 3 L-slots, turn 25° clockwise, click past the bump.',' Locked: a 0.4 mm lift hits the slot top (it cannot pull off).',
'PRINT',' Wide end down, no supports. 0.5 mm chamfer on the rim bottom edge (stops elephant foot making it tight).'],
'AL00017_M2_shade_seat_twistlock_views.png',[((-52,52),(-52,52)),((-50,50),(-5,15)),((-50,50),(-5,15))])
