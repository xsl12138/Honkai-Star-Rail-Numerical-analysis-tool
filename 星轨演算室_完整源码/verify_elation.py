"""Check BWiki skill rows and isolate conditional multipliers."""
from test import case,run
from math import isclose
def near(x,y):
    assert isclose(x,y,abs_tol=1e-6), (x,y)
x=case(['1502'],'enemy')
a=x['party'][0]
a.update(wear=False)
x['move']='150220'
for eid in range(7):
    a['eid']=eid
    r=run(x)
    hits=r['pieces']
    assert len(hits)==7
    near(r['events'][0]['toughDelta'][0],45)
    near(r['total'],sum(p['dmg'] for p in hits))
    for p in hits:
        f=p['factors']
        near(f['defMulti'],1000/(1000+1150*(.8 if eid else 1)))
        near(f['merrymakeMulti'],1.25 if eid==6 else 1)
        if p['skill']=='大吉大利':
            near(f['abilityMulti'],.22 if eid>=5 else .2)
            near(f['punchlineSource'],20)
        else:
            near(f['punchlineSource'],1)
            near(f['abilityMulti'],(1+.05*(eid>=3)+.05*(eid>=5))*(2 if eid==6 else 1)*(.2 if '随机段' in p['skill'] else 1))
x['mode']='bare'
a.update(eid=0,manual=True,banger=0,punch=60,elation_skill=1)
r=run(x)
assert len(r['pieces'])==6
near(r['total'],7535.107*1.1*1.2607*2)
x['mode']='enemy'
a.update(manual=False,eid=1)
x['move']='150201'
r=run(x)
near(r['pieces'][0]['factors']['defMulti'],1000/2150)
x=case(['1501'],'enemy')
x['move']='150120'
x['party'][0]['wear']=False
r=run(x)
near(r['events'][0]['toughDelta'][0],40)
assert len(r['pieces'])==21
x=case(['1502','1501','1505','8009'],'team')
for a in x['party']:a.update(wear=False)
x['enemy'].update(cycles=1,energy=0,tough=999,left=999)
r=run(x)
near(next(t['energy'] for t in r['events'] if t['name']=='爻光'),35)
def ally(r):
    return next(line for line in r['events'][0]['lines'] if '火花 对 主目标 使用' in line)
x['party'][0]['eid']=1
one=run(x)
import re
def damage(r):
    return int(re.search(r'造成 ([\d,]+)',ally(r))[1].replace(',',''))
assert abs(damage(one)-damage(r)*2150/1920)<1.2
x['party'][0]['eid']=5
five=run(x)
x['party'][0]['eid']=6
six=run(x)
assert abs(damage(six)-damage(five)*1.25)<1.2
print('PASS')
