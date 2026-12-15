import json,urllib.parse
C={'pink':'#f0a3b8','blue':'#86c4e8','black':'#2a2a2c','white':'#f2f0eb','green':'#1fa84f'}
H={'bulb':{'Bun':95,'Column':125,'Flare':88,'Twin':125},'cob':{'Bun':58,'Column':78,'Flare':52,'Twin':78}}
def q(parts,**k):
    d=dict(p=json.dumps(parts),az=0,el=k.get('el',10),d=k['d'],tz=k.get('tz',60),fov=22)
    if k.get('dark'): d['dark']=1
    return urllib.parse.urlencode(d)
cols={'Bun':'green','Column':'black','Flare':'pink','Twin':'blue'}
P=[]
for i,k in enumerate(['Bun','Column','Flare','Twin']):
    x=(i-1.5)*230
    P.append([f'bulb_{k}',C[cols[k]],x-55,0,0]); P.append([f'cob_{k}',C[cols[k]],x+55,0,0])
sh=[['fam',q(P,d=1450,tz=55),2600,800]]
pairs=[('S2_Stack','bulb_Column','black'),('S3_Tier','bulb_Bun','green'),('S1_Bloom','cob_Flare','pink'),('S4_Dome','cob_Twin','blue')]
def cp(lit):
    Q=[]
    for i,(s,b,c) in enumerate(pairs):
        x=(i-1.5)*240; h=H[b.split('_')[0]][b.split('_')[1]]
        Q.append([b,C[c],x,0,0]); Q.append([s,C['white'],x,0,h-12,(0.9 if lit else 0)])
    return Q
sh.append(['pairs',q(cp(False),d=1500,tz=135),2600,1200])
sh.append(['pairs_lit',q(cp(True),d=1500,tz=135,dark=True),2600,1200])
print(json.dumps(sh))
