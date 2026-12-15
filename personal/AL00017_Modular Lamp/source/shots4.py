import json,urllib.parse
C={'Bun':'#1fa84f','Column':'#2a2a2c','Flare':'#f0a3b8','Twin':'#86c4e8'}
def q(parts,**k): return urllib.parse.urlencode(dict(p=json.dumps(parts),az=k.get('az',0),el=k.get('el',22),d=k['d'],tz=k.get('tz',45),fov=22))
ks=['Bun','Column','Flare','Twin']
sh=[['cob_all',q([[f'cobB_{k}',C[k],(i-1.5)*190,0,3.3] for i,k in enumerate(ks)],d=1200,el=24),2600,900],
    ['cob_cut',q(sum([[[f'cobBcut_{k}',C[k],(i-1.5)*190,0,3.3],[f'cobPcut_{k}','#bbbbbb',(i-1.5)*190,0,3.3]] for i,k in enumerate(ks)],[]),d=1200,el=8,az=0),2600,900],
    ['cob_under',q([[f'cobB_{k}',C[k],(i-1.5)*190,0,90] for i,k in enumerate(ks)],d=1200,el=-35,tz=90),2600,900]]
print(json.dumps(sh))
