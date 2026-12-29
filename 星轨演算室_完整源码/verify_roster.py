"""Regression checks on both sides of each threshold plus representative rotations."""
from test import *
from math import isclose
from hsr_nous.sim.lab import NEW
def single(i,key,mode='bare',**more):
    x=case([i],mode);x['party'][0].update(wear=False,**more);x['move']=key
    r=run(x)
    assert isclose(sum(p['dmg'] for p in r['pieces']),r['total'],abs_tol=1e-6)
    return r
def near(v,w):
    assert isclose(v,w,abs_tol=1e-6),(v,w)
for i in NEW:
    for m in db['C'][i]['moves']:
        for n in (0,6):
            for mode in ('bare','enemy'):single(i,m['id'],mode,eid=n)
near(single('1503','150301')['total'],727.65*1.225*.9*1.025)
near(single('1511','151101')['total'],7535.107*.5*(1+.17*.873)*(1+100/260))
near(single('1512','151201')['total'],1203.048*1.18*.5*(1+.617*.5))
near(single('1513','151301')['total'],485.1*(1+.237*.98))
near(single('1514','151401')['total'],756.756*1.144*(1+.237*.5))
near(single('1515','151501')['total'],659.736*1.18*1.224*(1+.55*.5))
ice=single('1514','151408',bite=6)['pieces']
assert [p['skill'] for p in ice]==['冰海潜游式']*2+['冰海潜游式·弹射']*3
near(ice[0]['dmg']*7,ice[1]['dmg']*3)
assert len(single('1513','151321',heat=30)['pieces'])==41
near(single('1511','151120',prior=10000)['total']-single('1511','151120')['total'],2000)
for i in ['8009','8010','1505','1506']:
    near(single(i,i+('21' if i=='1506' else '20'),'enemy')['events'][0]['toughDelta'][0],10 if i=='1506' else 20)
for ids in [['1514','1515','1512','1503'],['1513','1511','1503','1502'],['1512','1513','1515','1514']]:
 for n in [0,6]:
  x=case(ids,'team');x['enemy'].update(count=3,energy=100,cycles=3)
  for a in x['party']:a.update(eid=n,cone=dict(zip(NEW,['23055','23065','23063','23064','23066','23067'])).get(a['id'],''))
  r=run(x)
  near(sum(b['dmg'] for b in r['by']),r['total'])
  near(sum(b['dmg'] for b in r['events']),r['total'])
  assert all(0<=b['av']<=350 for b in r['events'])
  logs=' '.join(l for b in r['events'] for l in b['lines'])
  if '1514' in ids:
    assert '邦布帮帮' in logs and '共舞，跃动轻音' in logs and '叽叽啾啾四重奏' in logs
  if '1511' in ids:assert '满月·真实伤害' in logs and '热意·追加弹射' in logs
for i,flat in [('1310',5),('1215',9),('1225',14)]:
    x=case([i])
    x['party'][0].update(suit='114',orb='',feet='hp_pct')
    near(run(x)['panels'][i]['spd'],db['C'][i]['b']['spd']*1.06+flat)
print('PASS')
