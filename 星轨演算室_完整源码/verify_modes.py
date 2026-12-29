from test import *
from math import isclose
x=case(['1310'],'enemy')
x['party'][0].update(json.load(open('ff_example.json')))
m=next(y for y in json.load(open('enemies.json')) if y['name']=='可可利亚，虚妄之母')
x['enemy'].update(level=82,weak=m['weak'],resMap=m['resMap'],tough=m['tough'],left=m['tough'])
for move in ['1131001','1131002','1131009']:
 x.update(move=move,prepare=move=='1131009')
 if x['prepare']:x['enemy']['left']=0
 vals=[];sb=[]
 for mode in ['never','always','expected']:
  x['crit']=mode;r=run(x);vals.append(r['total'])
  sb.append(sum(y['dmg'] for y in r['pieces'] if y['type']=='super_break'))
  assert isclose(r['panels']['1310']['spd'],166.972+60*x['prepare'])
 print(move,vals,sb)
 assert len(set(sb))==1 and vals[0]<vals[2]<vals[1]
 assert isclose(vals[2],vals[0]+.0824*(vals[1]-vals[0]))
 if not x['prepare']:assert int(vals[0])==(1067 if move=='1131001' else 2134)
y=case(['1002','1106','1303','1301'],'team')
a,b,c=[run(dict(y,crit=k))['total'] for k in ('never','expected','always')]
assert a<b<c
