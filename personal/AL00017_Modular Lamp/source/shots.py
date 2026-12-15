import json,urllib.parse,subprocess,sys
H={'B1_Stalk':130,'B2_Pebble':64,'B3_Drum':55,'B4_Halo':42}
C={'pink':'#f0a3b8','blue':'#86c4e8','black':'#2a2a2c','white':'#f2f0eb','green':'#1fa84f'}
def q(parts,**k):
    d=dict(p=json.dumps(parts),az=k.get('az',0),el=k.get('el',12),d=k['d'],tz=k.get('tz',90),tx=k.get('tx',0),fov=k.get('fov',22))
    if k.get('dark'): d['dark']=1
    return urllib.parse.urlencode(d)
sh=[]
tops=[('T1_Cap','pink'),('T2_Lantern','white'),('T3_Pagoda','blue'),('T4_Moon','green')]
sh.append(['tops',q([[f,C[c],(i-1.5)*215,0,0] for i,(f,c) in enumerate(tops)],d=1150,tz=85),2400,900])
bases=[('B1_Stalk','white'),('B2_Pebble','pink'),('B3_Drum','black'),('B4_Halo','blue')]
sh.append(['bases',q([[f,C[c],(i-1.5)*200,0,0] for i,(f,c) in enumerate(bases)],d=1000,tz=45),2400,700])
combos=[('T1_Cap','pink','B1_Stalk','white'),('T2_Lantern','white','B4_Halo','green'),('T3_Pagoda','white','B3_Drum','black'),('T4_Moon','blue','B2_Pebble','pink')]
def cparts(lit):
    P=[]
    for i,(t,tc,b,bc) in enumerate(combos):
        x=(i-1.5)*230; P.append([b,C[bc],x,0,0]); P.append([t,C[tc],x,0,H[b]-11,(0.9 if lit else 0)])
    return P
sh.append(['combos',q(cparts(False),d=1300,tz=115),2400,1100])
sh.append(['combos_lit',q(cparts(True),d=1300,tz=115,dark=True),2400,1100])
print(json.dumps(sh))
