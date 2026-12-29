from math import isclose
from test import case, run, json
from hsr_nous.sim.hit_profiles import HITS, SPLASH

for k,h in HITS.items():
    assert sum(h)==100 and min(h)>0,k
for k,h in SPLASH.items():
    assert sum(h)==100 and len(h)==len(HITS[k]) and min(h)>=0,k

x=case(['1310'],'enemy')
x['party'][0].update(json.load(open('ff_example.json')))
x.update(move='1131009',prepare=True)
for left,remaining in [(0,45),(1,38.25),(6.75,38.25),(7,31.5),(10,31.5),(27,18),(44,0),(45,0),(46,0)]:
    x['enemy']['left']=left
    r=run(x)
    pieces=r['pieces']
    assert sum(p['type']=='direct' for p in pieces)==5
    assert sum(p['type']=='break' for p in pieces)==int(0<left<=45)
    base=sum(p['factors']['superBreakBaseMulti'] for p in pieces if p['type']=='super_break')
    assert isclose(base,3767.5533*remaining/10),(left,base)
    assert isclose(sum(p['dmg'] for p in pieces),r['total'])

for i,k,counts in [('1112','111202',[8,0]),('1003','100302',[7,3]),('1002','100202',[4,0]),('1310','1131008',[5,0]),('1310','1131009',[5,5])]:
    x=case([i],'enemy')
    x.update(move=k,prepare=i=='1310')
    x['enemy'].update(count=2)
    r=run(x)
    assert [sum(p['type']=='direct' and p['target']==t for p in r['pieces']) for t in ('主目标','相邻1')]==counts,k
print('PASS',len(HITS))
