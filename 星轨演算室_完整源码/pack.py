from pathlib import Path
import json,sys,zipfile
sys.path.insert(0,'engine/src')
import yaml
from hsr_nous.sim.compile.build_compiler import _yaml_load_strict
D=json.load(open('db.json',encoding='utf8'))
meta={k:{} for k in ['characters','light_cones','relics']}
def encode(o):
 if type(o)==dict:return {('@@'+str(k)) if type(k)==int else k:encode(v) for k,v in o.items()}
 if type(o)==list:return list(map(encode,o))
 return o
with zipfile.ZipFile('vendor/engine.zip','w',8) as z:
 for p in sorted(Path('engine').rglob('*')):
    if p.is_dir() or p.suffix not in ['.py','.yaml']:continue
    if p.suffix=='.py':
        z.write(p);continue
    with p.open(encoding='utf8') as f:v=_yaml_load_strict(f,str(p))
    z.writestr(str(p.as_posix()),json.dumps(encode(v),ensure_ascii=False,separators=(',',':')))
    kind=p.parent.name
    if kind not in meta or 'legacy' in p.name:continue
    i=p.name.split('_')[0];meta[kind][i]=1
    if kind=='characters' and i in D['C']:
        c=D['C'][i]
        c['moves']=[dict(id=str(a['action_id']),n=a['name'],t=a.get('action_type'),weak=a.get('toughness_dmg',0))for a in v['actions'] if a['name']!='攻击' and a.get('action_type')in ['basic','skill','ultimate','follow_up','elation_skill','assist','memosprite_skill']]
        c['moves']=[{**a,'weak':bool(a['weak'])}for a in c['moves']]
        c['name']=v['name']
        c['increments']={str(k):x.get('skill_level_overrides',{}) for k,x in (v.get('eidolons') or {}).items() if isinstance(x,dict)}
for k in ['L','R']:
 for i,x in D[k].items():x['ok']=i in meta['light_cones' if k=='L' else 'relics']
print([sum(bool(x.get('ok',x.get('moves'))) for x in D[k].values()) for k in D])
json.dump(D,open('catalog.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
