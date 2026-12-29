"""Orbit 2.2 extensions. Each encounter owns its counters and temporary effects."""
from collections import Counter
from dataclasses import replace
from math import floor
from .labdata import PARAMS,CONES
from ..sim_schema.action import Action

P,A,R,S,E,Y='1503','1511','1512','1513','1514','1515'
NEW=(P,A,R,S,E,Y)
def attach(e,team,group,move):
    cfg={a['id']:a for a in team}
    if not any(i in NEW or a['cone'] in CONES or (a['wear'] and (a['suit'] in ('133','134') or a['orb'] in ('329','330'))) for i,a in cfg.items()):return
    q=e.state; pipe=e.pipeline; sch=e.scheduler; units=q.actors
    stars={i:a['eid'] for i,a in cfg.items()}
    def rank(i):return stars.get(i,-1)
    def buddy(i):
        ref=cfg[i].get('partner','')
        return ref if ref in cfg and ref!=i else next((j for j in cfg if i!=j),None)
    def val(i,key,n,track='talent'):
        rows=PARAMS[key]
        lv=units[i].actor.skill_levels.get(track,10)
        return rows[min(lv,len(rows))-1][n-1]
    def act(i,key):return next(a for a in e.actions_by_actor[i] if a.action_id==key)
    def gain(i,n,fixed=False):
        if i and i!=A:e._grant_energy(units[i],n,source=i,action_id=None,reason='技能联动',err_exempt=fixed)
    def sp(n):e._adjust_skill_points(n,reason='技能联动')
    def bump(i,k,n):
        if i:e._gain_resource(units[i],k,n)
    def good(i):return e._resource_value(units[i],'certified_banger') if i else 0
    def adv(i,n):
        if group and i in units:sch.advance_action(units[i].actor,n)
    def log(s):q.log.append(f'AV{q.clock:.1f}: {s}')
    def el(i):return i and units[i].actor.path=='elation'
    count=sum(bool(el(i)) for i in cfg)
    def cone(i):return cfg.get(i,{}).get('cone','')
    def cp(i,n):return CONES[cone(i)][cfg[i]['rank']-1][n-1]
    def suit(i,k):
        a=cfg[i];return a['wear'] and a['suit']==k and a['suit2'] in ('',k)
    def orb(i,k):return cfg[i]['wear'] and cfg[i]['orb']==k
    state=Counter()
    state.update(bite=cfg.get(E,{}).get('bite',3) if not group else 3,
                 sync=10 if rank(Y)>=6 else 0,
                 heat=cfg.get(S,{}).get('heat',0) if not group else 0,
                 mood=cfg.get(R,{}).get('mood',12) if not group and move=='1151201' else 0)
    if R in cfg and not group and state['mood']>=12:state.update(fever=1,members=3)
    if S in cfg:units[S].resources['banger_turns']=3
    if P in cfg:units[P].resources['banger_turns']=999
    if rank(A)>=1:bump(A,'wish',5)
    pending=set(); timers={}; clock=Counter()
    buffs={}
    def buff(key,who,duration,targets,**values):
        buffs[key]=(who,clock[who]+duration,set(targets),values)
    def alivebuff(key):return key in buffs
    def who(i):return units[i].actor
    base=pipe.effective_stats
    active=[]
    def stats(u,**kw):
        v=base(u,**kw);i=u.actor.actor_id
        if i not in cfg:
            if e._is_enemy(u.actor):
                if state['field']:v['vulnerability']+=val(Y,'151503',3,'ultimate')
                if state['members']:v['vulnerability']+=val(R,'1151203',2+state['members'],'memosprite_talent')
                if state['coneVul']:v['vulnerability']+=state['coneVul']
                if E in cfg and i=='enemy0' and active and active[-1][1]=='basic':
                    v['vulnerability']+=val(E,'151402',5,'skill')
            return v
        def add(k,n):pipe._add_eff(v,k,n)
        def pct(k,n):v[k]+=getattr(u.actor.stats,k)*n
        for owner,end,targets,vals in buffs.values():
            if i in targets:
                for k,n in vals.items():
                    if k.endswith('_pct'):pct(k[:-4],n)
                    else:add(k,n)
        typ=active[-1][1] if active and active[-1][0]==i else ''
        key=active[-1][2] if typ else ''
        c=cone(i)
        if c=='21066':
            add('elation',cp(i,1))
            if typ=='elation_skill':add('def_pen',cp(i,2))
        if c=='22008':pct('atk',cp(i,1));add('crit_dmg',cp(i,2)*state['follow'+i])
        if c=='22009':add('crit_dmg',cp(i,1)*count+cp(i,2)*(A in cfg))
        if c=='23055':pct('def_',cp(i,1))
        if c=='23063':pct('hp',cp(i,1))
        if c=='23064':
            add('crit_rate',cp(i,1))
            if state['wind'+i]:pct('spd',cp(i,2))
            if state['trend'+i]:add('elation',cp(i,3))
        if c=='23065':add('spd',cp(i,1))
        if c=='23066':
            add('crit_dmg',cp(i,1));add('energy_regen',cp(i,5))
            if alivebuff('drink'+i) and typ in ('basic','ultimate'):add('def_pen',cp(i,3)+(cp(i,4) if alivebuff('snack'+i) else 0))
        if c=='23067':pct('atk',cp(i,1))
        if state['conePen']:add('def_pen',state['conePen'])
        if state['orb330']:add('break_effect',.18)
        if rank(P)>=1:add('elation',[0,0,.1,.2,.6][count])
        if rank(P)>=2:add('merrymake',.15)
        if rank(P)>=6 and state['learn']:add('res_pen',.2)
        if rank(A)>=1:add('merrymake',.15)
        if i==state['chosen']:add('elation',val(A,'151102',1,'skill'))
        if rank(R)>=2:add('res_pen',.18)
        if state['fever']:add('def_pen',val(R,'151204',8)+state['mood']*val(R,'151204',9))
        if S in cfg and count>1:add('elation',.2+(.8 if i==S else 0))
        if state['sync']:
            add('dmg_basic',state['sync']*val(Y,'151504',1))
            add('all_dmg',.4)
            if rank(Y)>=2:add('crit_dmg',.04*state['sync'])
        if state['field'] and rank(Y)>=6:add('res_pen',.2)
        if P in cfg and good(P):add('effect_res',.5)
        if state['ascend'] and S in cfg and count==2:pct('spd',.25)
        if i==P:
            if v['def_']>=2400:add('elation',.32+min(36,floor((v['def_']-2400)/100))*.03)
            add('heal_bonus',v['elation']*.2)
        if i==A:
            add('elation',1.5 if v['spd']>=150 else 1.2 if v['spd']>=125 else 0)
            if state['ascend']:
                add('crit_rate',.2 if rank(A)>=2 else .12);add('def_pen',.6 if rank(A)>=2 else .3)
        if i==R:
            add('crit_rate',.5)
            if state['fever']:add('all_dmg',val(R,'1151203',1,'memosprite_talent')+state['mood']*val(R,'1151203',2,'memosprite_talent'))
        if i==S:
            add('crit_dmg',.48)
            if v['spd']>=140:add('elation',.30+.01*min(200,floor(v['spd']-140)))
            if rank(S)>=1:add('res_pen',.24)
            if rank(S)>=6:add('merrymake',.25)
        if i==E:
            supporters={o for o,_,ts,vs in buffs.values() if i in ts and o!=i and vs}
            for j in cfg:
                if j!=E and any(m.modifier_type=='buff' and (getattr(m,'effect_scope','')=='team' ) for m in units[j].all_modifiers()):supporters.add(j)
            supporters.update(getattr(m,'source_id','') for m in u.all_modifiers() if m.modifier_type=='buff' and getattr(m,'source_id','') in cfg and m.source_id!=E)
            add('crit_dmg',.64*min(len(supporters),2))
            if len(supporters)>=2:add('all_dmg',.48)
            if key=='151408':
                add('res_pen',.2*(rank(E)>=1)+.2*(rank(E)>=6))
                if rank(E)>=4:add('def_pen',.24)
                if state['sharkcrit']:add('crit_dmg',.4)
        if i==Y:
            add('crit_rate',.5);add('crit_dmg',min(10,max(0,floor((v['atk']-2000)/200)))*.2)
        return v
    pipe.effective_stats=stats
    def panel(i):return stats(units[i])
    def speed():
        for j in cfg:
            a=who(j);old=sch.spd_of(sch.handle_of(j));new=panel(j)['spd']
            if abs(old-new)>1e-7:sch.on_speed_change(a,old,new)
    for i in cfg:
        if cone(i)=='23063':buff('new'+i,i,int(cp(i,4))+1,cfg,spd_pct=cp(i,3));adv(i,cp(i,2))
        if cone(i)=='23064':sp(1)
        if cone(i)=='23066':buff('drink'+i,i,4,[i])
    speed()
    for i in cfg:
        if i==A:adv(i,.3)
        if orb(i,'329') and panel(i)['elation']>=.4:adv(i,.4)
        if orb(i,'330') and panel(i)['spd']>=145:state['orb330']=1
    def timer(key,owner,spd,title):
        if not group:return
        if key not in timers:
            a=replace(who(owner),actor_id=key,name=title,stats=replace(who(owner).stats,spd=spd))
            timers[key]=a;sch.add_actor(a)
        else:
            sch.unfreeze(key);sch.set_action_delay(timers[key],1)
            sch.on_speed_change(timers[key],sch.spd_of(sch.handle_of(key)),spd)
    if E in cfg:timer('shark',E,200,'鲨牙布')
    def bite(n):
        extra=min(max(0,state['bite']+n-6),2-state['overflow'])
        if extra>0:adv(E,.1*extra);state['overflow']+=extra
        state['bite']=min(6,state['bite']+n)
    def mood(n,src=None):
        if rank(R)>=2 and not state['moodBoost']:n+=2;state['moodBoost']=1
        state['mood']=min(70 if rank(R)>=2 else 50,state['mood']+n)
        m=state['mood']
        if src in cfg:
            if panel(src)['atk']>panel(R)['atk']:value={'atk':panel(R)['hp']*(.16+.004*m)}
            else:value={'crit_dmg':.4+.015*m}
            buff('chord'+src,R,2,[src],**value)
        if not state['members']:return
        while state['members']<3 and m>=state['members']*6:
            state['members']+=1;gain(R,20)
        if m>=12 and not state['fever']:
            state['fever']=1
            if rank(R)>=4:state['mood']=min(70,m+12)
            if rank(R)>=6 and not state['once']:gain(R,140,True);state['once']=1
            sch.freeze(R)
            timer('band',R,panel(R)['spd']*val(R,'151204',2)*(1.2+.005*state['mood'] if rank(R)>=4 else 1),'晴空乐手')
            timer('end',R,140,'Fever 倒计时')
            log('晴空乐手全员登台，进入 Fever')
    # Additional damage is not a new action. Route it through the same multipliers.
    original=pipe.settle_damage
    def settle(category,source,target,*args,**kw):
        i=getattr(source,'actor',source).actor_id
        if state['ascend'] and category=='elation' and getattr(kw.get('action'),'name','')=='大吉大利':
            kw['params']={**kw['params'],'ability_multiplier':1.4*kw['params']['ability_multiplier']}
        if i==A and category=='elation':
            z=dict(kw['params'])
            if kw['action'].action_id in ('151101','151102','151103'):z['punchline_source']=good(A)
            if rank(A)>=4:z['punchline_source']+=sum(good(j) for j in cfg if j!=A)
            kw['params']=z
        result=original(category,source,target,*args,**kw)
        if i in cfg and category!='true':
            if state['members']:state['record']+=result.value
            if state['inAha']:state['ahaSum']+=result.value
        return result
    pipe.settle_damage=settle
    def extra(i,label,amount,targets,kind='elation',pool=None,typ='follow_up',element=None):
        if not i or amount<=0:return
        element=element or who(i).element
        a=Action('lab_'+label,label,typ,'single',damage_type=element,scaling=[{'atk':amount}])
        for t in targets:
            if kind=='direct':z=dict(target_broken=t.broken)
            elif kind=='true':z=dict(fixed_value=amount,true_dmg_rate=1)
            else:z=dict(ability_multiplier=amount,punchline_source=good(i) if pool is None else pool)
            r=pipe.settle_damage(kind,units[i],t,action=a,element=element,params=z)
            t.current_hp-=r.value;q.total_damage+=r.value;q.damage_by_actor[i]+=r.value
            log(f'{who(i).name} · {label} → {t.actor.name}　{r.value:,.0f}')
    def insert(i,key,tag='联动',pool=None):
        e.trigger_action(units[i],act(i,key),tag=tag,pool_override=pool)
    def heat(n):
        old=state['heat'];new=min(50 if rank(S)>=2 else 30,old+n)
        state['heat']=new
        for threshold in ([10] if rank(S)<1 else [10,20,30,40,50]):
            if old<threshold<=new:
                state['enhanced']=1
                insert(S,'151320','热意',20)
    def punch(i,n):bump(i,'punchline',n)
    def resource(i,n):
        if i==P:n=min(n,max(0,(75 if state['ascend'] else 50)-good(P)))
        if n:bump(i,'certified_banger',n)
    heal0=pipe.heal
    def heal(source,target,*args,**kw):
        result=heal0(source,target,*args,**kw)
        src=getattr(source,'actor',source)
        if src and src.actor_id in cfg:
            if target.actor.actor_id==A and src.actor_id!=A and not state['healWish']:
                bump(A,'wish',1);state['healWish']=1
            if R in cfg and not state['healMood']:
                state['healMood']=1;mood(1,src.actor_id)
        return result
    pipe.heal=heal
    def pearlHeal(baseAmount,repeat=True):
        healed=[]
        for j in cfg:healed.append(pipe.heal(units[P],units[j],baseAmount).value)
        if repeat:
            j=min(cfg,key=lambda k:units[k].current_hp/panel(k)['hp'])
            pipe.heal(units[P],units[j],baseAmount)
        log(f'真珠 · 群体治疗，首位目标理论回复 {healed[0]:,.1f}'+('，最低生命比例目标额外回复一次' if repeat else ''))
    emit=e.bus.emit
    def listen(event,data,*args,**kw):
        i=data.get('actor')
        if event=='aha_instant_start':
            state['moodBoost']=state['healMood']=0
            state['ahaSum']=0;state['inAha']=1
        if event=='aha_instant_end':
            state['inAha']=0
            if state['ascend'] and not data['extra']:punch(A,data['consumed']*.1)
            if not data['extra']:state['forty']=0
            if P in cfg:
                cap=75 if state['ascend'] else 50
                if good(P)>cap:units[P].banger_entries=[dict(value=cap,turns=999)]
        if event=='on_turn_start':
            state['moodBoost']=state['healMood']=0
            if i in cfg:
                clock[i]+=1
                for k,(owner,end,_,_) in list(buffs.items()):
                    if owner==i and clock[i]>=end:del buffs[k]
                if i==E:
                    if rank(E)>=1:bite(4)
                if i==A:state['ascend']=max(0,state['ascend']-1)
                if i==Y:
                    state['field']=max(0,state['field']-1)
                    if not alivebuff('sync'):state['sync']=0
                if i==state['chosen']:bump(A,'wish',1)
                if P in cfg:
                    if i==P:state['pearlGain']=0
                    if state['pearlGain']<50:resource(P,5);state['pearlGain']+=5
                if i==state['guest']:state['guestTurns']=max(0,state['guestTurns']-1)
                if i==state['pearlExtra']:
                    state['pearlExtra']=0
                    state['extraActive']=i;state['savedGood']=list(units[i].banger_entries)
                    n=2 if rank(P)>=2 else 1
                    resource(i,30*n);punch(P,60*n)
                if not alivebuff('follow'+i):state['follow'+i]=0
                speed()
            if i=='enemy0' and state['vulTurns']:
                state['vulTurns']-=1
                if not state['vulTurns']:state['coneVul']=0
        if event=='on_turn_end':
            if i==E:
                state['overflow']=0
                if state['feast']:
                    state['feast']-=1;state['bite']=6;sch.grant_extra_turn(E)
            if i==state['extraActive']:
                n=2 if rank(P)>=2 else 1;keep=.2 if state['ascend'] else 0
                units[i].banger_entries=state['savedGood'];resource(i,30*n*keep)
                punch(P,-60*n*(1-keep));state['extraActive']=0
        if event=='on_resource_gain' and A in cfg and data.get('resource_id')=='punchline' and data.get('current',0)>=40 and not state['forty']:
            state['forty']=1;bump(A,'wish',1)
            buff('forty',A,3,cfg,crit_dmg=val(A,'151104',9))
        return emit(event,data,*args,**kw)
    e.bus.emit=listen
    def timed(key):
        state['moodBoost']=state['healMood']=0
        if key=='shark':insert(E,'151404','鲨牙布')
        if key=='band':insert(R,'1151201','晴空乐手')
        if key=='end':
            state['mood']=max(0,state['mood']-max(12,state['mood']*.5))
            log(f"气氛值降至 {state['mood']:g}")
            if rank(R)>=6:gain(R,140,True)
            if not state['mood']:
                state['members']=state['fever']=state['record']=0
                sch.freeze('band');sch.freeze('end');sch.unfreeze(R);adv(R,.5)
                log('Fever 结束')
    e.lab_timers=timers;e.lab_timed=timed
    old=e._execute_action
    def execute(u,a,**kw):
        i=u.actor.actor_id
        if i not in cfg:return old(u,a,**kw)
        typ=a.action_type;key=a.action_id;h=rank(i)
        info=kw.get('_action_broadcast') or {}
        tag=info.get('tag','')
        if group and not kw.get('_insert') and typ=='basic':
            if i==E and state['bite']>=3:a=act(E,'151408')
            if i==Y and alivebuff('song'):a=act(Y,'151508')
            if i==P and state['learn']:a=act(P,'150308' if el(buddy(P)) else '150310')
        if key=='151320' and ((state['enhanced'] and tag=='aha') or (h>=6 and state['plays']>=2)):
            a=act(S,'151321')
        key=a.action_id
        if info:kw['_action_broadcast']={**info,'action_id':key,'target_type':a.target_type}
        active.append((i,typ,key))
        c=cone(i);partner=buddy(i);before=q.total_damage
        if typ=='basic':
            if c=='23066':buff('snack'+i,i,2,[i],atk_pct=cp(i,2))
            if suit(i,'134'):buff('fruit'+i,i,2,[i],atk_pct=.2)
        if typ=='ultimate' and c=='23066':buff('drink'+i,i,3,[i])
        if typ=='elation_skill' and c=='23064':
            state['wind'+i]=1
            if state['last'+i] and key!=state['last'+i]:state['trend'+i]=1
            state['last'+i]=key;state['cone'+i]+=1
            if state['cone'+i]%int(cp(i,4))==0:sp(1)
            speed()
        if partner and (key in ('151102','150303','151203') or a.target_type=='ally_single'):
            if suit(i,'133'):
                buff('mask'+i,i,3,[partner],elation=.16)
                if good(i)>=10:buff('maskCD'+i,i,3,cfg,crit_dmg=.12)
            if c=='23065' and typ=='skill' and not alivebuff('lc'+i):
                punch(i,cp(i,2));state['conePen']=max(state['conePen'],cp(i,4));buff('lc'+i,i,1,[])
        if key=='151102' and partner:state['chosen']=partner
        if key=='151103':
            state['ascend']=3;state['healWish']=0;speed();adv('aha_instant',.2)
        if key=='151302':
            state['bonusHeat']=0
            if h>=4:buff('wave',S,3,cfg,def_pen=.18)
        if key=='151503':state['field']=4
        factor=1
        if key=='1151201':factor=val(R,'151204',1)*(2 if h>=6 else 1)
        if key=='151503' and h>=4:factor=2
        if key=='151508' and h>=4:factor=1.6
        if factor!=1:a=replace(a,scaling=[{k:x*factor for k,x in row.items()} for row in a.scaling])
        if key=='151408' and tag!='零号连线' and state['bite']<3:
            raise ValueError('冰海潜游式至少需要 3 点咬合力')
        old(u,a,**kw)
        hit=a.target_type in ('aoe','single','blast','bounce_blast') and bool(a.scaling)
        enemies=e._enemies_alive()
        targets=enemies if a.target_type=='aoe' else enemies[:2 if a.target_type=='blast' else 1]
        def bounce(n):return [enemies[j%len(enemies)] for j in range(int(n))]
        dmg=q.total_damage-before
        if typ=='ultimate':
            if c=='23063':sp(1)
            if c=='23067':
                for j in cfg:adv(j,cp(i,2))
                buff('songLC'+i,i,4,cfg,crit_dmg=cp(i,3))
            if P in cfg and i==buddy(P) and el(i) and not state['paid']:gain(P,90,True);state['paid']=1
        if typ=='follow_up' and c=='22008':
            buff('follow'+i,i,2,[]);state['follow'+i]=min(10,state['follow'+i]+1)
        if state['ascend'] and key=='150203':gain(i,30,True);punch(i,10)
        if key=='150302':
            resource(P,15)
            pearlHeal(panel(P)['def_']*val(P,key,2,'skill')+val(P,key,3,'skill'))
        if key=='150303':
            resource(P,20);state['learn']=3;state['paid']=0
            if partner:
                for j in cfg:
                    if j==partner or (j!=P and h>=2 and el(j)):adv(j,[0,.10,.15,.30,.30][count])
                if count==4:sch.grant_extra_turn(partner);state['pearlExtra']=partner
        if key=='150320':
            pending.update(cfg)
            if c=='23055':
                state['coneVul']=cp(i,4);state['vulTurns']=3;gain(P,cp(i,2),True);pearlHeal(panel(P)['def_']*cp(i,5),False)
            log('真珠为全队下一次攻击附加欢愉伤害')
        if key in ('150308','150310'):
            pearlHeal(panel(P)['def_']*val(P,key,2,'basic')+val(P,key,4,'basic'))
            if key=='150308' and good(P):extra(P,'幻造星月·附伤',val(P,key,5,'basic'),targets)
            if partner:
                if el(partner):extra(partner,'深度学习',val(P,'150303',2,'ultimate'),targets,element='ice')
                if h>=6:extra(partner,'真珠六魂',2.4,targets,element='ice')
            state['learn']=max(0,state['learn']-1)
        if i==A:
            if key=='151102' and partner:
                extra(partner,'令使追加',.2,targets);sp(1)
            if key=='151103':
                extra(A,'宇宙笑点大爆炸·弹射',val(A,key,4,'ultimate'),bounce(5),pool=good(A))
                if h>=6 and not state['firstA']:adv('aha_instant',1);punch(A,100);state['firstA']=1
            else:bump(A,'wish',1)
            if key=='151120':
                orig=state['ahaSum'] if state['inAha'] else dmg+cfg[A].get('prior',0)
                extra(A,'满月·真实伤害',orig*.2*(1.25 if h>=4 else 1)/len(enemies),enemies,'true')
        if key=='151202':
            if state['members']:mood(6)
            else:state['members']=1;gain(R,20);mood(0)
        if key=='151203' and partner:
            adv(partner,1);gain(partner,who(partner).stats.max_energy*.2,True)
            state['guest']=partner;state['guestTurns']=2
        if key=='1151201' and h>=1:
            extra(R,'乐手·记录伤害',state['record']*(.11+.001*state['mood']),enemies[:1],'true')
            state['record']*=.5
        if key in ('151302','151303'):
            if good(S):extra(S,'热意·附伤',val(S,'151304',2 if typ=='skill' else 3),targets)
            if typ=='ultimate':buff('summer',S,4,[S],spd_pct=.3);speed()
            punch(S,4 if typ=='skill' else 6);heat(4 if typ=='skill' else 8)
        if i==S and typ=='elation_skill':
            state['plays']+=1
            pool=e._resource_value(u,'punchline')
            extra(S,'欢愉技·弹射',val(S,key,3 if key=='151320' else 4,'elation_skill'),bounce(10),pool=pool,typ=typ)
            if key=='151321':
                state['enhanced']=0
                extra(S,'热意·追加弹射',val(S,key,2,'elation_skill'),bounce(state['heat']),pool=pool,typ=typ)
                if h<6 or tag=='aha':state['heat']=0
            if h>=2:heat(4)
        if key=='151402':bite(1)
        if key=='151403':
            extra(E,'咬痕·额外伤害',val(E,key,2,'ultimate'),enemies[:1],'direct',typ=typ)
            if h>=6:state['feast']=min(2,state['feast']+1)
        if key=='151408':
            linked=tag=='零号连线'
            used=6 if linked else state['bite']
            if not linked:state['bite']=0
            extra(E,'冰海潜游式·弹射',val(E,key,3,'basic'),[targets[j%len(targets)] for j in range(used-3)],'direct',typ='basic')
            state['sharkcrit']=0
            if h>=1 and used==6 and not linked:adv(E,.25)
            if h>=2:insert(E,'151404','鲨牙布')
        if key=='151404':
            bite(1+(h>=2))
            if h>=2:state['sharkcrit']=1
        if key=='151502':
            buffs.pop('song',None)
            buff('song',Y,3,cfg,atk=panel(Y)['atk']*(val(Y,key,1,'skill')+(.12 if h>=2 else 0))+val(Y,key,3,'skill'))
        if key=='151508':gain(Y,20 if h>=1 else 10)
        if key=='151503':
            if E not in cfg:gain(Y,40)
            if h>=6 and state['ultY']%4==0:gain(Y,240,True)
            state['ultY']+=1
        if hit:
            primaryDamage=q.total_damage-before
            if i in pending:
                pending.remove(i);extra(i,'真珠·渲染理性',val(P,'150320',count,'elation_skill')*(2 if rank(P)>=4 else 1),targets)
            if E in cfg and typ in ('basic','skill','ultimate') and key!='151408':bite(1)
            if Y in cfg:
                basicDmg=primaryDamage
                if typ=='basic' and state['field']:
                    extra(Y,'星夜·附加伤害',val(Y,'151503',4,'ultimate'),targets,'direct',typ='additional')
                    if rank(Y)>=1:extra(Y,'星夜·真实伤害',.24*basicDmg,targets[:1],'true')
                state['sync']=min(10,state['sync']+1+(typ=='basic'));buff('sync',Y,3,[])
            if S in cfg and i!=S:
                bonus=typ in ('basic','skill','follow_up','ultimate') and state['bonusHeat']<6
                if bonus:
                    state['bonusHeat']+=1;buff('gold',S,3,cfg,crit_dmg=.48)
                duo=bool(state['ascend'] and count==2)
                if count==1 or duo:
                    resource(S,2)
                    actor=e._turn_handler_unit('aha_turn')
                    if actor:
                        oldSpd=sch.spd_of(sch.handle_of(actor.actor.actor_id))
                        sch.on_speed_change(actor.actor,oldSpd,oldSpd+25)
                punch(S,1+int(count==1 or duo)+2*duo);heat(1+2*bonus+2*duo)
            if R in cfg:mood(1+2*(i==state['guest'] and state['guestTurns']>0),i)
        if key=='151403' and Y in cfg:
            insert(E,'151408','零号连线');insert(Y,'151512','零号连线');sch.grant_extra_turn(Y)
        if key=='151503' and E in cfg:
            insert(Y,'151508','零号连线');insert(E,'151401','零号连线');bite(1);insert(E,'151408','零号连线')
        active.pop()
        if i in NEW:
            status={E:f"咬合力 {state['bite']}",Y:f"切分音 {state['sync']}",R:f"气氛值 {state['mood']:g}",S:f"热意 {state['heat']}",P:f"深度学习 {state['learn']}",A:f"愿力 {u.resources.get('wish',0):g}"}
            log(who(i).name+' · '+status[i])
    e._execute_action=execute
