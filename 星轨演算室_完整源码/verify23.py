from test import *
from math import isclose
def near(a,b):assert isclose(a,b,abs_tol=1e-6),(a,b)
x=case(['1310'],'enemy');a=x['party'][0];a.update(json.load(open('ff_example.json')))
p=run(x)['panels']['1310']
for k,v in dict(hp=2974,atk=2395,def_=1439).items():assert int(p[k])==v
near(p['gamma'],.472);near(p['break_effect'],3.1926);near(p['spd'],166.972)
a['precise']=False;near(run(x)['panels']['1310']['break_effect'],3.191);a['precise']=True
x.update(move='1131009',prepare=True);x['enemy'].update(count=3,left=0)
for n in (0,1,2):
 a['eid']=n;r=run(x);near(r['panels']['1310']['spd'],226.972)
 for y in r['pieces']:
  sb=y['type']=='super_break';pen=(.15 if n else 0)+(.25 if sb else 0)
  near(y['factors']['defMulti'],1000/(1000+1150*(1-pen)))
  near(y['factors']['vulnMulti'],1.44 if sb else 1)
  if sb:near(y['factors']['superBreakConversionMulti'],1.5)
x['enemy'].update(left=20,resMap={'fire':40})
r=run(x);b=next(y for y in r['pieces'] if y['type']=='break')
near(b['factors']['vulnMulti'],1.44);near(b['factors']['resMulti'],.6)
x['mode']='team';a.update(plan='E');x['enemy'].update(count=1,energy=100,cycles=5,tough=50,sp=1)
r=run(x);e=r['events'];assert e[1]['sp']==0 and e[1]['av']==e[2]['av']
end=next(y for y in e if y['name']=='完全燃烧倒计时')
near(end['av']-e[0]['av'],12000/70)
near(sum(y['dmg'] for y in e),r['total'])
mobs=json.load(open('enemies.json'));assert len(mobs)==252
ok=[m for m in mobs if m['resMap'] and m['tough']]
assert len(ok)==240 and all(len(m['resMap'])==7 and (m['base'] or m['speed']) for m in ok)
print('PASS',len(ok))
