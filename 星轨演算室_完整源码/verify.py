"""Independent reference products + metamorphic checks for Orbit Lab 2."""
from test import case,run,db
from math import isclose
from copy import deepcopy
def near(x,y):
    assert isclose(x,y,abs_tol=1e-6,rel_tol=1e-8),(x,y)
x=case()
a=x['party'][0];a.update(cone='20000')
g=x['enemy']
expected=2430.72144*2.6*(1+0.224)*(1+0.494*0.5)
near(run(x)['total'],expected)
x['mode']='enemy'
target=expected*1000/(1000+1150)*0.9
near(run(x)['total'],target)
g['res']=20;near(run(x)['total'],target*.8)
g['vul']=20;near(run(x)['total'],target*.8*1.2)
g['left']=0;near(run(x)['total'],target*.8*1.2/.9)
g.update(left=20,vul=0,res=0)
assert run(x)['total']>target
g['weak']=[];near(run(x)['total'],target)
x['mode']='bare';near(run(x)['total'],expected)
a['rank']=5;near(run(x)['total'],expected*1.307/1.247)
a.update(rank=1,eid=3);near(run(x)['total'],expected*1.307/1.247*1.1)
a.update(eid=0,skill=1);near(run(x)['total'],expected*.5)
a.update(skill=10,sub={'crit_rate':80});near(run(x)['total'],expected*1.5/1.247)
a.update(sub={},wear=False)
assert 0<run(x)['total']<expected
a.update(wear=True,suit='',orb='')
assert run(x)['total']<expected
a.update(wear=True,suit='102',orb='301',cone='')
assert run(x)['total']<expected
print('Dan Heng',expected,target)
for delta in [0,22.5]:
    y=case(['1002','1106','1303','1301'],'team')
    y['party'][0].update(sub={'spd':delta},cone='20000',plan='E')
    y['enemy'].update(cycles=3)
    r=run(y)
    spd=r['panels']['1002']['spd']
    first=next(e for e in r['events'] if e['name']=='丹恒')['av']
    near(spd,152.632+delta);near(first,10000/spd)
    near(sum(e['dmg'] for e in r['events']),r['total'])
    near(sum(e['dmg'] for e in r['by']),r['total'])
    assert all(0<=e['av']<=350 for e in r['events'])
    print('speed / first AV / team total',spd,first,r['total'])
    prev=r['total']
    y['enemy']['cycles']=1
    r=run(y);assert r['total']<prev and all(e['av']<=150 for e in r['events'])
    y['party'][0]['plan']='A'
    assert run(y)['total']!=r['total']
print('PASS')
