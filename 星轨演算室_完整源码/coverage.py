"""Smoke test across supported templates. No network needed."""
from test import *
from collections import Counter
tot=Counter()
def check(x,c):
    try:
        r=run(x)
        json.dumps(r,allow_nan=False)
        assert math.isfinite(r['total'])
        tot[c]+=1
    except Exception as e:print('ERROR',c,x['party'][0]['id'],x['party'][0]['cone'],x['party'][0]['suit'],x['party'][0]['orb'],str(e)[:190],flush=True)
ids=[k for k,c in db['C'].items() if c.get('moves')]
for k in ids:
    members=[k]+[m for m in ['1301','1303','1106','1002'] if m!=k][:3]
    x=case(members,'team')
    a=x['party'][0];a.update(eid=6,plan='E',cone=next((j for j,l in db['L'].items()if l['ok']and l['path']==db['C'][k]['path']),''),rank=5)
    x['enemy'].update(count=3,cycles=2)
    check(x,'team')
for k,c in db['L'].items():
    if not c['ok']: continue
    x=case([next(i for i in ids if db['C'][i]['path']==c['path'])])
    x['party'][0].update(cone=k,rank=5)
    check(x,'cone')
for k,c in db['R'].items():
    if not c['ok']:continue
    x=case()
    x['party'][0]['suit' if int(k)<300 else 'orb']=k
    check(x,'set')
print(tot)
