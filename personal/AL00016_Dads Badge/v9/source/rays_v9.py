import numpy as np, cv2
from scipy import ndimage
c=np.load('c2_v8.npy');h=np.load('h_v8.npy')
yy,xx=np.mgrid[0:2600,0:2600].astype(np.float32);rr=np.hypot(xx-1300,yy-1300)
k=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
B1,REND=763,741
Y=(c==2)&(rr<B1-0.5);ly,_=ndimage.label(Y);hand=ly==ly[1300,1300]
hand_core=cv2.morphologyEx(hand.astype(np.uint8),cv2.MORPH_OPEN,k(45))>0
cr=((c==0)&(rr<B1)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(cr)
hills=np.isin(lab,np.argsort(st[1:,4])[::-1][:2]+1)
hh=float(np.median(h[hills]))
hs=cv2.GaussianBlur(cv2.morphologyEx(hills.astype(np.uint8),cv2.MORPH_OPEN,k(31)).astype(np.float32),(0,0),3)>0.5
O=(cv2.dilate(hs.astype(np.uint8),k(37))>0)&~hs&(rr<B1)&~hand
nonhand=Y&~hand
base=cv2.morphologyEx(nonhand.astype(np.uint8),cv2.MORPH_OPEN,k(71))>0
base=cv2.GaussianBlur((base|O).astype(np.float32),(0,0),5)>0.5
ring=(rr>=B1-1)&(rr<B1+30)
cl=cv2.morphologyEx((base|O|ring).astype(np.uint8),cv2.MORPH_CLOSE,k(61))>0
base|=cl&nonhand
base=cv2.morphologyEx(base.astype(np.uint8),cv2.MORPH_OPEN,k(9))>0
base&=~hs&(rr<B1)
# ray ends from v8 at r=725
rayp=nonhand&~(cv2.dilate(base.astype(np.uint8),k(9))>0)&~hs
ang=np.radians(np.arange(0,360,0.05))
R0=722
px=(1300+R0*np.cos(ang)).astype(int);py=(1300+R0*np.sin(ang)).astype(int)
on=rayp[py,px]
# runs (circular)
runs=[];i=0;N=len(on)
if on.all(): raise SystemExit
st0=np.argmin(on)  # start on an off sample
seq=np.roll(on,-st0);a_=np.roll(ang,-st0)
j=0
while j<N:
    if seq[j]:
        s=j
        while j<N and seq[j]: j+=1
        runs.append((a_[s],a_[j-1]))
    j+=1
print('runs',len(runs))
newc=c.copy();newh=h.copy()
inner=(rr<B1-0.5)&~hand
newc[inner]=1;newh[inner]=3.0
newc[base]=2;newh[base]=3.4
newc[hs]=0;newh[hs]=hh
obst=((newc!=1)&(rr<B1-1))
dcr=cv2.distanceTransform((~hs).astype(np.uint8),cv2.DIST_L2,5)
handd=cv2.distanceTransform((~hand).astype(np.uint8),cv2.DIST_L2,5)
obd=cv2.distanceTransform((~(obst&~hand&(dcr>20))).astype(np.uint8),cv2.DIST_L2,5)
rays=np.zeros((2600,2600),bool);info=[];FITS=[]
for a0,a1 in runs:
    a1u=a1 if a1>=a0 else a1+2*np.pi
    am=(a0+a1u)/2;wout=R0*(a1u-a0)
    if wout<10 or wout>80: continue
    pe=np.array([1300+R0*np.cos(am),1300+R0*np.sin(am)])
    # direction from v8 pixels of this ray near its outer end
    lr,_=ndimage.label(rayp[int(pe[1])-140:int(pe[1])+140,int(pe[0])-140:int(pe[0])+140])
    sub=lr==lr[140,140]
    ys,xs=np.nonzero(sub);P=np.c_[xs,ys].astype(float)+pe-140
    P=P[np.hypot(P[:,0]-pe[0],P[:,1]-pe[1])<140]
    mu=P.mean(0);w_,V_=np.linalg.eigh(np.cov((P-mu).T));ax=V_[:,1]
    if np.dot(ax,pe-1300)<0: ax=-ax
    # line through pe with dir ax
    FITS.append([am,wout,pe,ax,len(P)])
    continue
    # march inward
    s=60.0;stop='len'
    while s>-1500:
        q=pe+s*ax;qx,qy=int(round(q[0])),int(round(q[1]))
        w=max(18,wout-0.045*(0-s)) if s<0 else wout
        if np.hypot(qx-1300,qy-1300)<120: break
        if dcr[qy,qx]<=18: stop='hill';break
        if handd[qy,qx]<26+w/2: stop='hand';break
        if obd[qy,qx]<12+w/2: stop='obst';break
        s-=2
    sin=s-(8 if stop=='hill' else 0)
    S=np.linspace(sin,80,80);W=np.array([max(18,wout-0.045*max(0,-t)) for t in S])
    L=pe+np.outer(S,ax)+np.outer(W/2,nr);Rr=pe+np.outer(S,ax)-np.outer(W/2,nr)
    pm=np.zeros((2600,2600),np.uint8);cv2.fillPoly(pm,[np.round(np.vstack([L,Rr[::-1]])*8).astype(np.int32)],1,shift=3)
    rays|=pm>0;info.append((round(np.degrees(am),1),round(wout),round(-sin),stop))
A=np.zeros((2,2));b=np.zeros(2)
for am,wout,pe,ax,npx in FITS:
    nr=np.array([-ax[1],ax[0]]);M=np.outer(nr,nr);A+=M;b+=M@pe
F=np.linalg.solve(A,b);print('F',F)
for am,wout,pe,ax,npx in FITS:
    if min(abs(np.degrees(am)-41.3),abs(np.degrees(am)-139.8))<8: continue
    ax2=(pe-F)/np.linalg.norm(pe-F)
    print(round(np.degrees(am),1),'dev',round(np.degrees(np.arccos(min(1,abs(ax@ax2)))),2))
    ax=ax2;nr=np.array([-ax[1],ax[0]])
    s=60.0;stop='len'
    while s>-1500:
        q=pe+s*ax;qx,qy=int(round(q[0])),int(round(q[1]))
        w=max(18,wout-0.045*(0-s)) if s<0 else wout
        if np.hypot(qx-1300,qy-1300)<120: break
        if dcr[qy,qx]<=18: stop='hill';break
        if handd[qy,qx]<26+w/2: stop='hand';break
        if obd[qy,qx]<12+w/2: stop='obst';break
        s-=2
    sin=s-(8 if stop=='hill' else 0)
    S=np.linspace(sin,80,80);W=np.array([max(18,wout-0.045*max(0,-t)) for t in S])
    L=pe+np.outer(S,ax)+np.outer(W/2,nr);Rr=pe+np.outer(S,ax)-np.outer(W/2,nr)
    pm=np.zeros((2600,2600),np.uint8);cv2.fillPoly(pm,[np.round(np.vstack([L,Rr[::-1]])*8).astype(np.int32)],1,shift=3)
    rays|=pm>0;info.append((round(np.degrees(am),1),round(wout),round(-sin),stop))
rays&=(rr<REND)&~hand&(handd>26)&~hs
newc[rays&(newc!=0)]=2;newh[rays&(newc==2)&(rr<REND)&~base]=3.4
for t in info: print(t)
np.save('c2.npy',newc);np.save('h.npy',newh)
