from draw import *
def outer(p,z): s=spans(p,z); return s[0][0],s[-1][1]
def gap(p,z):
    s=spans(p,z); 
    for a,b in zip(s,s[1:]):
        if a[1]<=0<=b[0]: return a[1],b[0]
def vext(p,x): s=vspans(p,x); return s[0][0],s[-1][1]
f=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')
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
