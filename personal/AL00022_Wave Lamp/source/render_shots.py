import json,urllib.parse as u
WH,BK,MW='#f2f2ee','#1c1c1c','#efe9de'
def q(parts,**k):
    d=dict(az=200,el=16,d=900,tz=80); d.update(k); d['p']=json.dumps(parts); return u.urlencode(d)
def P(V): return [[f'{V}_body.stl',MW],[f'{V}_base.stl',BK],[f'{V}_base_boss.stl',BK],[f'{V}_base_logo.stl',WH],[f'{V}_top_cover.stl',WH],[f'{V}_top_lotus.stl','#141414']]
print(json.dumps([['A_hero',q(P('A')),1100,1000],['B_hero',q(P('B')),1100,1000],
 ['A_logo',q(P('A'),az=180,el=4,d=330,tz=10),1000,520],['B_logo',q(P('B'),az=180,el=4,d=330,tz=14),1000,520],
 ['B_top',q(P('B'),az=180,el=70,d=560,tz=150),1000,800]]))
