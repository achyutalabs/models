from draw import *
def outer(p,z): s=spans(p,z); return s[0][0],s[-1][1]
def gap(p,z):
    s=spans(p,z); 
    for a,b in zip(s,s[1:]):
        if a[1]<=0<=b[0]: return a[1],b[0]
def vext(p,x): s=vspans(p,x); return s[0][0],s[-1][1]
f=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')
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
