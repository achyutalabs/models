import json,urllib.parse
H={'B1_Bun':64,'B2_Column':106,'B3_Flare':54,'B4_Twin':110}
C={'pink':'#f0a3b8','blue':'#86c4e8','black':'#2a2a2c','white':'#f2f0eb','green':'#1fa84f'}
def q(parts,**k):
    d=dict(p=json.dumps(parts),az=0,el=k.get('el',12),d=k['d'],tz=k.get('tz',90),fov=22)
    if k.get('dark'): d['dark']=1
    return urllib.parse.urlencode(d)
sh=[]
tops=[('S1_Bloom','white'),('S2_Stack','pink'),('S3_Tier','blue'),('S4_Dome','white')]
sh.append(['tops',q([[f,C[c],(i-1.5)*215,0,0] for i,(f,c) in enumerate(tops)],d=1150,tz=80,el=8),2400,900])
bases=[('B1_Bun','green'),('B2_Column','black'),('B3_Flare','pink'),('B4_Twin','blue')]
P=[]
for i,(f,c) in enumerate(bases):
    x=(i-1.5)*200; P+= [[f,C[c],x,0,0],['POST','#cfcfcf',x,0,H[f]-2]]
sh.append(['bases',q(P,d=1000,tz=60,el=14),2400,700])
combos=[('S1_Bloom','white','B1_Bun','green'),('S2_Stack','white','B2_Column','black'),('S3_Tier','white','B3_Flare','pink'),('S4_Dome','blue','B4_Twin','white')]
def cparts(lit):
    P=[]
    for i,(t,tc,b,bc) in enumerate(combos):
        x=(i-1.5)*230; P.append([b,C[bc],x,0,0]); P.append([t,C[tc],x,0,H[b]-12,(0.9 if lit else 0)])
    return P
sh.append(['combos',q(cparts(False),d=1350,tz=125),2400,1100])
sh.append(['combos_lit',q(cparts(True),d=1350,tz=125,dark=True),2400,1100])
print(json.dumps(sh))
