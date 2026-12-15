# anti-twist keys: 3 notches in the collar ledge, 3 tabs under the cup / disc
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from coupon import cyl,tube,rev
from manifold3d import Manifold
import numpy as np
ANG=(90,210,330)
def ledge_notches(ztop, w=6.4, d=2.0):
    # cut into the ledge (r26-29) from its top face down d mm
    m=Manifold()
    for a in ANG: m+=Manifold.cube((5,w,d+1)).translate((25.5,-w/2,ztop-d)).rotate((0,0,a))
    return m
def tabs(zbot, w=5.6, h=1.7):
    # under a disc whose bottom face is at zbot; tab spans r26.5-28.5, hangs h below
    m=Manifold()
    for a in ANG: m+=Manifold.cube((2.0,w,h+0.01)).translate((26.5,-w/2,zbot-h)).rotate((0,0,a))
    return m
from coupon import sector_box
PIN_A=(0,120,240); TURN=25
def bayonet_slots(zt):
    # L-slots in the collar OUTER wall (r35), collar top at zt. Drop in at a, twist clockwise 25 deg to lock.
    m=Manifold(); d=Manifold()
    for a in PIN_A:
        m+=sector_box(33.8,36.5,zt-7.9,zt+1,a-6,a+6)                     # vertical entry
        m+=sector_box(33.8,36.5,zt-7.9,zt-5.7,a-6-TURN,a+6)              # horizontal run
        d+=sector_box(33.7,34.45,zt-7.9,zt-5.7,a-6-TURN+11.5,a-6-TURN+13)    # click bump just behind the locked pin on the slot back wall
    return m, d
def bayonet_pins(zt):
    # 3 pins inside the shade skirt (skirt inner r35.4), seated height when the cone rests on the chamfer
    m=Manifold()
    for a in PIN_A: m+=sector_box(34.2,35.6,zt-7.6,zt-6.0,a-4,a+4)
    return m
