"""Stateless simulation requests for Orbit. All game logic uses the same compiler."""
import sys,json,os,warnings,math,dataclasses
sys.path.insert(0,os.path.abspath('engine/src'))
warnings.filterwarnings("ignore",category=UserWarning)
from hsr_nous.sim.compile import compile_encounter,build_compiler
from hsr_nous.sim.engine import CombatEngine
from hsr_nous.sim.pipeline import MODE_EXPECTED
from hsr_nous.sim_schema.rulebook import parse
import yaml
def decode(obj):
    return {int(k[2:]) if k.startswith('@@') else k:v for k,v in obj.items()}
if sys.platform=='emscripten':
    build_compiler._yaml_load_strict=lambda f,p:json.load(f,object_hook=decode)
    yaml.safe_load=lambda v:json.loads(v.read() if hasattr(v,'read') else v,object_hook=decode)
# Five-star affix tiers from StarRailRes. Reconstruct only compatible displayed values.
tiers=dict(hp=(33.87,4.23376),atk=(16.935,2.11688),def_=(16.935,2.11688),
    hp_pct=(3.456,.432),atk_pct=(3.456,.432),def_pct=(4.32,.54),spd=(2,.3),
    crit_rate=(2.592,.324),crit_dmg=(5.184,.648),effect_hit=(3.456,.432),
    effect_res=(3.456,.432),break_effect=(5.184,.648))
def recover(k,v):
    base,step=tiers[k]
    unit=1 if k in ('hp','atk','def_') else .1
    candidates={round(base*n+step*j,6) for n in range(1,7) for j in range(2*n+1)}
    near=[x for x in candidates if -unit*.5-1e-7<=x-v<unit-1e-7]
    return min(near,key=lambda x:(abs(x-v),x)) if near else v

def build(a):
    m=dict(character_template=a['id'],level=80,eidolon=a['eid'],skill_levels=dict(basic=a['basic'],skill=a['skill'],ultimate=a['ultimate'],talent=a['talent'],memosprite_skill=a.get('memosprite_skill',6),memosprite_talent=a.get('memosprite_talent',6),elation_skill=a.get('elation_skill',10)))
    if a['cone']:
        m.update(light_cone_template=a['cone'],light_cone=dict(level=80,superimposition=a['rank']))
    parts={}
    if a['wear']:
        for k in ['head','hand','body','feet','sphere','rope']:
            ref=a['orb'] if k in ['sphere','rope'] else a['suit2'] if k in ['body','feet'] and a['suit2'] else a['suit']
            part={'main':{'head':'hp','hand':'atk'}.get(k,a.get(k))}
            if ref:part['set_id']=ref
            parts[k]=part
        values={k:v/(1 if k in ['spd','hp','atk','def_'] else 100) for k,v in a['sub'].items() if v}
        if a.get('gear') is not None:
            for slot,rows in a['gear'].items():
                vs={}
                for k,v in rows:
                    if not k:continue
                    if k==parts[slot]['main'] or k in vs:raise ValueError('同件遗器的词条不能重复')
                    v=float(v or 0)
                    if a.get('precise',True):v=recover(k,v)
                    vs[k]=v/(1 if k in ['spd','hp','atk','def_'] else 100)
                parts[slot].update(subs={k:1 for k in vs},sub_values=vs)
        else:
            parts['head'].update(subs={k:1 for k in values},sub_values=values)
    m['relics']=parts
    return m

def run(d):
    group=d['mode']=='team'
    bare=d['mode']=='bare'
    g=dict(d['enemy'])
    if bare:g.update(level=80,res=0,vul=0,count=1,tough=10**8,left=10**8,weak=[])
    team=d['party'][:4 if group else 1]
    rule=dict(name='auto',action_rules=[dict(condition='true',action='basic',priority=1)])
    av=50+g['cycles']*100
    targets=[dict(actor_id='enemy'+str(i),name=g.get('name','主目标') if not i else '相邻'+str(i),level=g['level'],hp=1e12,spd=g['speed'],max_toughness=g['tough'] if not bare else 1e8,weakness=[] if bare else g['weak'],**{'def':(200+g['level']*10)}) for i in range(1 if bare else g['count'])]
    c=compile_encounter({'build':dict(team=list(map(build,team)),policy=rule)},{'stage':dict(stage_id='lab',enemies=targets,termination=dict(mode='fixed_av',max_action_value=av))})
    e=CombatEngine.from_compiled(c,mode=MODE_EXPECTED,seed=42,initial_sp=g['sp'] if group else 5,initial_energy_ratio=g['energy']/100 if group else 1)
    q=e.state;pipe=e.pipeline
    crit=d.get('crit','expected')
    if crit in ('never','always'):
        zones=dict(pipe._rb.zones)
        zones['crit_expected_multi']=parse('1.0' if crit=='never' else '1.0 + crit_dmg',layer='formula')
        pipe._rb=dataclasses.replace(pipe._rb,zones=zones)
        pipe._comp_cache.clear()
    if bare:
        zones=dict(pipe._rb.zones)
        for k in ('def_multi','res_multi','vuln_multi','base_universal_multi','dmg_red_multi'):
            zones[k]=parse('1.0',layer='formula')
        pipe._rb=dataclasses.replace(pipe._rb,zones=zones)
        pipe._comp_cache.clear()
    else:
        pipe._base_res=lambda el,t:g.get('resMap',{}).get(str(el),g['res'])/100+float(pipe.effective_stats(t).get('res_'+str(el),0))
        for actor in c.stage.enemies:actor.stats.vulnerability=g['vul']/100
    plans={a['id']:a['plan'] for a in team};turns={}
    def policy(st,eng):
        i=st.actor.actor_id;p=plans.get(i,'E')
        n=turns.get(i,0);turns[i]=n+1
        return 'skill' if p[n%len(p)]=='E' else 'basic'
    e.decision.select_action_type=policy
    pipe.routed={a['id']:.20+.04*a['rank'] for a in team if a['cone']=='23025'}
    if '1310' in plans:
        pipe.ff_eid=next(a['eid'] for a in team if a['id']=='1310')
        level=next(a['ultimate'] for a in team if a['id']=='1310')+2*(pipe.ff_eid>=5)
        pipe.ff_spd=[30,33,36,39,42,45,48.75,52.5,56.25,60,63,66,69,72,75][level-1]
        pipe.ff_vul=pipe.ff_spd/300
        talent=next(a['talent'] for a in team if a['id']=='1310')+2*(pipe.ff_eid>=5)
        pipe.ff_dr=[.2,.22,.24,.26,.28,.3,.325,.35,.375,.4,.42,.44,.46,.48,.5][talent-1]
        if pipe.ff_eid:
            e.actions_by_actor['1310']=[dataclasses.replace(a,skill_point_cost=0) if a.action_id=='1131009' else a for a in e.actions_by_actor['1310']]
    e.setup()
    from hsr_nous.sim.lab import attach
    attach(e,team,group,d.get('move'))
    # This lab uses full-health 1e12 HP dummies so Dan Heng E1 is always active.
    for a in team:
        if a['id']=='1002' and a['eid']>=1:
            q.actors['1002'].actor.stats.crit_rate+=0.12
    if not bare:
        for z in targets:
            t=q.actors[z['actor_id']]
            t.actor.stats.vulnerability=g['vul']/100
            if not group:
                t.toughness=min(g['left'],g['tough'])
                t.broken=t.toughness==0
                if t.broken:t.bar_index=len(t.extra_bars)+1
    notes=list(dict.fromkeys(x['actor']+' · '+x['text'] for x in c.caveats))
    if '1002' in plans:notes.insert(0,'本工具已补入丹恒削韧（普攻 10、战技 20、终结技 30）与满血木桩条件下的星魂 1。下列上游原始记录中对应缺项已修复。')
    panel={}
    def read():
        for a in team:
            u=q.actors[a['id']]
            panel[a['id']]=pipe.effective_stats(u)
    read()
    events=[];pieces=[]
    double_yao=any(a['id']=='1502' and a['eid']>=6 for a in team)
    before=pipe.settle_damage
    def trace(category,source,target,*args,**kw):
        action=kw.get('action')
        owner=getattr(source,'actor',source)
        if (double_yao and category=='elation' and owner.actor_id=='1502'
            and action is not None and action.action_type=='elation_skill'):
            kw['params']={**kw['params'],'ability_multiplier':2*kw['params']['ability_multiplier']}
        r=before(category,source,target,*args,**kw)
        if r.value and not group:
            pieces.append(dict(skill=getattr(action,"name",""),type=category,dmg=r.value,factors=r.node,source=getattr(source,'actor',source).name,target=getattr(target,'actor',target).name))
        return r
    pipe.settle_damage=trace
    if group:
        prev=0;last=0
        for _ in range(1400):
            r=e.step()
            if not r:break
            if q.clock>av+1e-6:raise ValueError('超出行动值窗口')
            id=r['actor_id'];u=q.actors.get(id)
            events.append(dict(av=q.clock,name=u.actor.name if u else '完全燃烧倒计时' if id=='ff_end' else e.lab_timers[id].name,sp=q.skill_points,energy=u.current_energy if u else 0,dmg=q.total_damage-prev,total=q.total_damage,lines=q.log[last:],tough=[q.actors[x['actor_id']].toughness for x in targets]))
            prev=q.total_damage;last=len(q.log)
        else:raise ValueError('行动过多，请缩短窗口。')
        if q.truncated:notes.insert(0,'引擎已截断部分事件，请检查日志。')
        total=q.total_damage
    else:
        id=team[0]['id'];u=q.actors[id];moves=e.actions_by_actor[id]
        act=next(x for x in moves if str(x.action_id)==d['move'])
        def cast(move):
            if move.action_type=='ultimate':return e._fire_ultimate(u,move,free=True)
            e._execute_action(u,move,_action_broadcast=dict(actor=id,action_type=move.action_type,
                action_id=move.action_id,target_type=move.target_type,actor_type=u.actor.actor_type))
        if d.get('prepare') and act.action_type!='ultimate':
            ult=next(x for x in moves if x.action_type=='ultimate')
            cast(ult)
            read()
        a=team[0]
        if u.actor.path=='elation' and a.get('manual'):
            q.punchline=float(a['punch'])
            u.banger_entries=[dict(value=float(a['banger']),turns=u.resources.get('banger_turns',2))] if a['banger'] else []
            read()
        pieces.clear();start=q.total_damage;last=len(q.log)
        initial_energy=u.current_energy
        initial_tough=[q.actors[z['actor_id']].toughness for z in targets]
        cast(act)
        total=q.total_damage-start
        events.append(dict(av=0,energyDelta=u.current_energy-initial_energy,toughDelta=[v-q.actors[z["actor_id"]].toughness for v,z in zip(initial_tough,targets)],name=u.actor.name,sp=q.skill_points,dmg=total,total=total,lines=q.log[last:]))
    return dict(critMode=crit,total=total,by=[dict(name=q.actors[k].actor.name if k in q.actors else k,dmg=v) for k,v in q.damage_by_actor.items() if v],events=events,pieces=pieces,panels=panel,notes=notes)
def solve(raw):
    try:return json.dumps(run(json.loads(raw)),ensure_ascii=False,allow_nan=False)
    except Exception as ex:return json.dumps({'error':type(ex).__name__+' '+str(ex)[:400]},ensure_ascii=False)
