from test import *
from collections import Counter
cnt=Counter()
for k,c in db['C'].items():
 if not c.get('moves'): continue
 for m in c['moves']:
    x=case([k]) if len(c['moves'])>1 else case()
    x['party'][0].update(id=k,cone=next((j for j,l in db['L'].items() if l['ok']and l['path']==c['path']),''));x['move']=m['id']
    for mode in ['bare','enemy']:
        x['mode']=mode
        try:
            r=run(x)
            json.dumps(r,allow_nan=False)
            if abs(r['total']-sum(p['dmg'] for p in r['pieces']))>.01:print('diff',k,mode,m['id'],round(r['total']),round(sum(p['dmg'] for p in r['pieces'])))
            cnt[mode]+=1
        except Exception as e:print(k,mode,m['id'],str(e)[:100],flush=True)
for ids in [['1002','1106','1303','1301'],['1407','1409','1414','1415'],['1501','1502','1009','1301'],['1310','1321','1225','1222'],['1005','1307','1218','1211']]:
 try:print(ids,run(case(ids,'team'))['total'])
 except Exception as e:print(str(e))
print(cnt)
