import sys; sys.argv=['x','/tmp/expl']
import trimesh,numpy as np,json,urllib.parse
from manifold3d import Manifold,Mesh
from cob_bases import base
from coupon import cyl,tube
from bases3 import H
def M(f):
    t=trimesh.load(f); return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def T(m,n):
    me=m.to_mesh(); trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts)).export(f'/tmp/render/m2/{n}.glb')
FT='/mnt/project-files/modular-lamp/fit-test/stl_min/'
stack=M('shades_out/Shade_Stack.stl'); tier=M('shades_out/Shade_Tier.stl')
# COB lamp: Column COB base h78
hc=H['cob']['Column']; bc,pc,_=base('Column',hc)
T(pc,'x_c_plate'); T(bc,'x_c_base')
T(M(FT+'M4_COB_disc_30mm_v3.stl'),'x_c_disc')
T(cyl(1.6,15,0)+cyl(1,6,1.6),'x_c_board')
T(stack,'x_c_shade')
# B22 lamp: Column bulb base h125
hb=H['bulb']['Column']; bb,pb,_=base('Column',hb)
T(pb,'x_b_plate'); T(bb,'x_b_base')
T(M(FT+'M3_B22_cup_v4.stl').rotate((180,0,0)),'x_b_cup')    # disc top at z0, cup hangs below
T(cyl(25,17.7,-25)+cyl(27,16,0),'x_b_holder')
bulb=Manifold.sphere(30,96).translate((0,0,52))+cyl(22,11,0)+cyl(14,16,10)
T(bulb,'x_b_bulb'); T(tier,'x_b_shade')
G='#1fa84f';W='#f2f0eb';Bl='#86c4e8';P='#f0a3b8';K='#2a2a2c';Y='#ffd34d';R='#e8463c'
# exploded z positions
c=[['x_c_plate',K,-150,0,-40],['x_c_base',G,-150,0,0],['x_c_disc',P,-150,0,hc+19+45],['x_c_board',Y,-150,0,hc+19+75,1],['x_c_shade',W,-150,0,hc-12+150]]
L=hb+19
b=[['x_b_plate',K,150,0,-40],['x_b_base',Bl,150,0,0],['x_b_cup',P,150,0,L+70],['x_b_holder','#dddddd',150,0,L+150],['x_b_bulb',Y,150,0,L+240,1],['x_b_shade',W,150,0,hb-12+380]]
q=urllib.parse.urlencode(dict(p=json.dumps(c+b),az=0,el=10,d=2300,tz=260,fov=22))
json.dump([['explode',q,1800,2400]],open('/tmp/render/s8.json','w'))
print(hc,hb)
