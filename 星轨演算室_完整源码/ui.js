const {C,L,R}=DB,$=id=>document.getElementById(id),copy=x=>JSON.parse(JSON.stringify(x))
const paths={Memory:'记忆',Shaman:'同谐',Warrior:'毁灭',Rogue:'巡猎',Mage:'智识',Priest:'丰饶',Knight:'存护',Elation:'欢愉',Warlock:'虚无'}
const els={wind:'风',fire:'火',ice:'冰',physical:'物理',quantum:'量子',thunder:'雷',imaginary:'虚数'}
const lab={memosprite_skill:'忆灵技',memosprite_talent:'忆灵天赋',basic:'普攻',skill:'战技',ultimate:'终结技',talent:'天赋',follow_up:'追加攻击',elation_skill:'欢愉技',assist:'协助'}
const subs={atk:'固定攻击',hp:'固定生命',def_:'固定防御',spd:'速度',atk_pct:'攻击 %',hp_pct:'生命 %',def_pct:'防御 %',crit_rate:'暴击率 %',crit_dmg:'暴伤 %',effect_hit:'效果命中 %',effect_res:'效果抵抗 %',break_effect:'击破特攻 %'}
const mainStats={...subs,heal_bonus:'治疗量 %',energy_regen:'回能效率 %',...Object.fromEntries(Object.entries(els).map(([k,n])=>[k+'_dmg',n+'属性伤害 %']))}
const slots={body:['crit_rate','crit_dmg','atk_pct','hp_pct','def_pct','effect_hit','heal_bonus'],feet:['spd','atk_pct','hp_pct','def_pct'],sphere:['atk_pct','def_pct','hp_pct',...Object.keys(els).map(k=>k+'_dmg')],rope:['atk_pct','hp_pct','def_pct','break_effect','energy_regen']}
const limits={memosprite_skill:[1,6],memosprite_talent:[1,6],bite:[3,6],heat:[0,50],mood:[0,70],prior:[0,1000000000],elation_skill:[1,10],eid:[0,6],rank:[1,5],skill:[1,10],basic:[1,6],ultimate:[1,10],talent:[1,10],sp:[0,5],energy:[0,100],speed:[1,400],level:[1,120],res:[-100,100],vul:[0,500],count:[1,5],tough:[1,100000],left:[0,100000],cycles:[1,10]}
const colors=['#5157d5','#25a48c','#e79544','#bd67ae','#6c99ed']
const recent=['1503','1511','1512','1513','1514','1515']
const ids=recent.concat(Object.keys(C).filter(k=>C[k].moves?.length&&!recent.includes(k)))
const fmt=(v,n=0)=>Number(v).toLocaleString('zh-CN',{maximumFractionDigits:n,minimumFractionDigits:n==2?2:0})
const esc=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const between=(l,r)=>'<div class="between">'+l+r+'</div>',row=v=>'<div class="row">'+v+'</div>',grid=(v,n='')=>'<div class="f '+n+'">'+v+'</div>',bt=(label,js,c='',off=false)=>'<button class="'+c+'" onclick="'+js+'" '+(off?'disabled':'')+'>'+label+'</button>',note=(v,n='')=>'<div class="note '+n+'">'+v+'</div>',det=(t,b)=>'<details><summary>'+t+'</summary>'+b+'</details>'
const h=(n,t)=>'<h2><span class="step">'+n+'</span>'+t+'</h2>',panel=(k,v)=>'<section>'+k+v+'</section>'
const table=(head,body)=>'<table><thead><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+body.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
const options=(list,v)=>Object.entries(list).map(([k,n])=>'<option value="'+esc(k)+'" '+(v==k?'selected':'')+'>'+esc(n)+'</option>').join('')
const name=k=>C[k].name+(+k>=8000?' '+(+k%2?'穹':'星'):'')
const icon=(k,size='mini')=>'<img alt="" class="pic '+size+' '+C[k].element.toLowerCase()+'" src="'+(ICONS[k]||'icons/'+k+'.png')+'">'
const element=k=>els[C[k].element.toLowerCase()]+' · '+paths[C[k].path]
function fresh(mode){return {mode,crit:'expected',party:[null,null,null,null],enemy:{mob:-1,name:"训练木桩",count:1,level:95,speed:100,tough:120,left:120,weak:Object.keys(els),res:0,vul:0,cycles:3,sp:3,energy:50},move:'',prepare:false}}
function create(i){return {id:i,partner:"",bite:3,mood:12,heat:0,prior:0,memosprite_skill:6,memosprite_talent:6,punch:1,banger:20,manual:false,elation_skill:10,eid:0,cone:'',rank:1,basic:6,skill:10,ultimate:10,talent:10,plan:'EAA',wear:false,suit:'',suit2:'',orb:'',body:'crit_rate',feet:'spd',sphere:C[i].element.toLowerCase()+'_dmg',rope:'atk_pct',sub:Object.fromEntries(Object.keys(subs).map(k=>[k,0]))}}
let single=fresh('bare'),team=fresh('team'),d=single,ix=0,choosing=true,pg=0,res=null,ref=null,job=0,busy=false,ready=false,worker,timer,err='',savedList=[],text='',prop='',path='',modeFilter='all'
try{savedList=JSON.parse(localStorage.orbit2||'[]')}catch{}
const group=()=>d.mode==='team',current=()=>d.party[ix],complete=()=>group()?d.party.every(Boolean):!!d.party[0],baseURL=WORKER
function toast(t){$('toast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('toast').textContent='',3100)}
function reset(){res=null;err='';job++;busy=false;modeFilter='all'}
function changeMode(m){slot='head';d=m?team:single;ix=0;choosing=!current();pg=0;text=prop=path='';ref=null;reset();render()}
function input(k,l,obj='a',opts=null){
 let v=({a:current(),sub:current()?.sub,g:d.enemy,d})[obj][k],lim=limits[k]||[0,5000]
 let attr='data-obj="'+obj+'" data-key="'+k+'"'
 return '<label>'+l+(opts?'<select '+attr+'>'+options(opts,v)+'</select>':'<input type="number" step="'+(obj=='sub'?'any':'1')+'" min="'+lim[0]+'" max="'+lim[1]+'" value="'+v+'" '+attr+'>')+'</label>'
}
function update(e){
 let t=e.target,{key:k,obj}=t.dataset;if(!k)return
 let a=current(),g=d.enemy,o=({a,sub:a?.sub,g,d})[obj]
 if(t.type=='number'){
  let v=Math.min(+t.max,Math.max(+t.min,+t.value));if(obj!='sub')v=Math.round(v)
  if(k==='heat'&&a.eid<2)v=Math.min(30,v)
  if(k==='mood'&&a.eid<2)v=Math.min(50,v)
  if(k=='left')v=Math.min(v,g.tough)
  t.value=v;o[k]=v
  if(k=='tough'){g.left=v;let z=document.querySelector('[data-key=left]');if(z)z.value=v}
 }else o[k]=k=='cycles'||k=='count'||k=='eid'||k=='rank'?+t.value:t.value
 if(k==='eid'&&a.eid<2){a.heat=Math.min(30,a.heat);a.mood=Math.min(50,a.mood)}
 if(k==='level'){g.level=+t.value;if(mobs[g.mob])g.speed=mobSpeed(mobs[g.mob],g.level)}
 if(obj==='a'&&slots[k]&&a.gear){
  let i=a.gear[k].findIndex(([key])=>key===a[k])
  if(i!==-1){a.gear[k][i]=['',''];toast('已移除与主属性相同的副词条')}
 }
 if(k==='suit')a.suit2=''
 if(k==='move')d.prepare=['1131008','1131009','140709'].includes(d.move)
 reset()
 if(t.type=='number'){
  output()

  if(obj=='a'&&!['punch','banger','heat','bite','mood','prior'].includes(k)){
   t.closest('details').querySelector('summary').textContent='行迹基础等级　'+skillKeys(a).map(k=>a[k]).join(' / ')
   if(!group()&&$('moveInfo'))$('moveInfo').innerHTML=actions()
  }
  return
 }
 let ds=[...document.querySelectorAll('main details[open]')].map(el=>el.querySelector('summary').textContent)
 render()
 document.querySelectorAll('main details').forEach(el=>{if(ds.includes(el.querySelector('summary').textContent))el.open=true})
}
$('main').addEventListener('change',update)
$('main').addEventListener('input',e=>{if(e.target.type=='number'){reset();output()}})
function goPick(i){slot='head';ix=i;choosing=true;pg=0;text=prop=path='';render()}
function choose(i){
 if(group()&&d.party.some((a,j)=>a&&j!=ix&&(a.id===i||(+i>=8000&&+a.id>=8000)||(['1001','1224'].includes(i)&&['1001','1224'].includes(a.id)))))return toast('该角色或另一命途已在队中')
 if(current()?.id!==i){
 d.party[ix]=create(i);for(let a of d.party)if(a?.partner&&!d.party.some(b=>b?.id===a.partner))a.partner=''
 if(!group()){d.move=({'1503':'150308','1512':'1151201','1513':'151320','1514':'151408','1515':'151503','1511':'151103'})[i]||(C[i].moves.find(x=>x.t==='skill')||C[i].moves[0]).id;d.prepare=false}
 reset()
 }
 choosing=false;render()
}
const wiki=i=>'<a class="sourceLink" target="_blank" rel="noopener" href="https://wiki.biligame.com/sr/'+encodeURIComponent(name(i).split(' ')[0])+'">在 BWiki 查看'+esc(name(i))+' ↗</a>'
function picker(){
 return '<div class="search"><input type="search" placeholder="搜索角色名称或编号" aria-label="搜索角色" value="'+esc(text)+'" oninput="text=this.value;pg=0;filterCards()"><select aria-label="属性" onchange="prop=this.value;pg=0;filterCards()">'+options({'':'全部属性',...els},prop)+'</select><select aria-label="命途" onchange="path=this.value;pg=0;filterCards()">'+options({'':'全部命途',...paths},path)+'</select></div><div id="cards"></div>'
}
function filterCards(){
 let list=ids.filter(i=>(!prop||C[i].element.toLowerCase()==prop)&&(!path||C[i].path==path)&&(name(i)+i).toLowerCase().replace(/[·• ]/g,'').includes(text.trim().toLowerCase().replace(/[·• ]/g,'')))
 let pages=Math.ceil(list.length/18)
 $('cards').innerHTML=list.length?'<div class="cards">'+list.slice(pg*18,pg*18+18).map(i=>bt(icon(i,'')+esc(name(i)),'choose(\''+i+'\')',current()?.id==i?'on':'')).join('')+'</div>'+between('<small>'+list.length+' 条角色记录 · '+(pg+1)+' / '+pages+' 页</small>',row(bt('上一页','pg--;filterCards()','',!pg)+bt('下一页','pg++;filterCards()','',pg>=pages-1))):note('未找到可计算的角色。')
}
function party(){
 return '<div class="team">'+d.party.map((a,i)=>bt(a?icon(a.id)+esc(name(a.id))+' · '+a.eid+'魂':'＋ 第 '+(i+1)+' 位',a?'ix='+i+';choosing=false;render()':'goPick('+i+')',(ix==i?'on ':'')+(a?'':'empty'))).join('')+'</div>'
}
const items=(o,fn)=>Object.fromEntries(Object.entries(o).filter(([k,v])=>v.ok&&fn(k,v)).map(([k,v])=>[k,v.name]))
const values=(n,start=1)=>Object.fromEntries(Array.from({length:n},(_,i)=>[i+start,i+start]))
const desc=(s,p)=>esc((s||'').replace(/#(\d+)\[[^\]]+\](%?)/g,(raw,n,pc)=>p?.[n-1]===undefined?raw:fmt(p[n-1]*(pc?100:1),3)+pc))
const guidance={
 '1503':'终结技选定美学底本，随后按普攻策略消耗深度学习。欢愉技为队友的下一次攻击提供附伤，单独施放时不直接造成伤害。',
 '1511':'积累 8 点愿力可施放终结技。欢愉技在阿哈时刻最后结算，单人模式可补入其他角色已造成的非真实伤害。',
 '1512':'战技召唤乐手，气氛值达到 12 时进入 Fever。队伍中按乐手共同的行动条计算，伤害归入知更鸟。',
 '1513':'热意达到阈值时自动追加欢愉技。单人选择 All in 可调整热意，点击手动设定可另调笑点。',
 '1514':'队伍模式下，优先普攻且咬合力达到 3 时自动施放冰海潜游式。鲨牙布独立行动，伤害归入艾莲。',
 '1515':'战技强化普攻，终结技展开结界。与艾莲同队时可在行动记录中查看零号连线。'
}
function guide(a){
 const i=a.id
 if(!guidance[i])return ''
 let pick={'1503':'美学底本','1511':'欢愉令使','1512':'特邀嘉宾'}[i]
 let opt={'':'自动 · 首位其他队友'}
 for(const b of d.party)if(b&&b.id!==i)opt[b.id]=name(b.id)
 return note(guidance[i]+' '+wiki(i))+(group()&&pick?input('partner',pick,'a',opt):'')
}
function skillKeys(a){return ['basic','skill','ultimate','talent',...(C[a.id].path==='Elation'?['elation_skill']:[]),...(a.id==='1512'?['memosprite_skill','memosprite_talent']:[])]}
function loadFF(){
 if(current().wear&&!confirm('替换流萤当前的星魂、光锥和六件遗器？'))return
 Object.assign(current(),copy(DB.ff),{suit2:'',precise:true});slot='head';reset();render()
}
function equipment(){
 let a=current(),c=C[a.id],l=L[a.cone],plan={E:'优先战技',A:'仅普攻',EAA:'战技 → 普攻 → 普攻',EA:'战技 → 普攻',EEA:'战技 → 战技 → 普攻',AEE:'普攻 → 战技 → 战技'}
 let suits=items(R,k=>+k<300)
 return between('<div class="member">'+icon(a.id)+'<div><h2>'+esc(name(a.id))+'</h2><small>Lv.80　'+element(a.id)+'</small></div></div>',row(bt('更换角色','goPick(ix)','link')+(group()?bt('移除角色','clearSlot()','link'):'')))+
 (a.id==='1310'?bt('载入流萤 · 2魂1叠配装','loadFF()','link'):'')+guide(a)+grid(input('eid','星魂','a',values(7,0))+input('cone','光锥 · Lv.80','a',{'':'不装备光锥',...items(L,(k,v)=>v.path==c.path)})+(l?input('rank','叠影','a',values(5)):''),l?'three':'')+
 (l?det(l.skill+' · 光锥效果','<p>'+desc(l.desc,l.params[a.rank-1])+'</p>'):'')+
 (a.eid?det('已解锁 '+a.eid+' 个星魂',c.ranks.slice(0,a.eid).map(x=>'<p><b>'+esc(x.name)+'</b>　'+esc(x.desc.replace(/#\{series_ref_skill_desc:[^}]+\}/g,'欢愉万相期间，暴击率加成提高至20%，无视防御提高至60%。'))+'</p>').join('')):'')+
 det('行迹基础等级　'+skillKeys(a).map(k=>a[k]).join(' / '),grid(skillKeys(a).map(k=>input(k,lab[k])).join(''),'four')+'<small>填写星魂加成前的等级，星魂提升由模板处理。</small>')+
 '<div class="sep"></div>'+between('<h3>遗器配装</h3>',row(bt('无遗器','setWear(false)',!a.wear?'on':'')+bt('装备六件','setWear(true)',a.wear?'on':'')))+
 (a.wear?grid(input('suit','隧洞套装','a',{'':'散件',...suits})+input('orb','位面饰品','a',{'':'散件',...items(R,k=>+k>=300)}))+
 (a.suit?input('suit2','躯干与脚部套装','a',{'':'同套装 · 四件套',...suits}):'')+
 ([a.suit,a.suit2,a.orb].some(Boolean)?det('查看套装效果',[...new Set([a.suit,a.suit2,a.orb])].filter(Boolean).map(k=>'<p>'+esc(R[k].name)+' · '+esc(R[k].desc.slice(0,k==a.suit&&(!a.suit2||a.suit==a.suit2)?2:1).join(' '))+'</p>').join('')):'')+
 gearUI(a):'')+
 (group()?grid(input('plan','行动优先级','a',plan)+(!complete()?'<div style="align-self:end">'+bt('添加下一位 →','goPick(d.party.findIndex(a=>!a))','wide on')+'</div>':'')):'')
}
function setWear(v){current().wear=v;reset();render()}
const slotNames={head:'头部',hand:'手部',body:'躯干',feet:'脚部',sphere:'位面球',rope:'连结绳'}
const emptyGear=()=>Object.fromEntries(Object.keys(slotNames).map(k=>[k,Array.from({length:4},()=>['',''])]))
const mainKey=(a,k)=>({head:'hp',hand:'atk'}[k]||a[k])
let slot='head'
function newGear(){
 let a=current()
 if(!a.gear&&Object.values(a.sub).some(Boolean)&&!confirm('旧版合计无法自动拆分。改为逐件填写将清空当前副词条，原保存方案不变。'))return
 a.gear=emptyGear();a.sub={};slot='head';reset();render()
}
function gearUI(a){
 if(!a.gear&&Object.values(a.sub).some(Boolean))return det('旧方案 · 副词条合计',grid(Object.keys(subs).map(k=>input(k,subs[k],'sub')).join(''),'three'))+bt('改为逐件填写','newGear()','wide')
 a.gear??=emptyGear()
 let rows=a.gear[slot],key=mainKey(a,slot),title=slotNames[slot]
 let tabs=Object.entries(slotNames).map(([k,n])=>bt(n+'<small>'+a.gear[k].filter(([s,v])=>s&&v>0).length+' / 4</small>',"slot='"+k+"';render()",slot===k?'on':'')).join('')
 let main=slots[slot]?input(slot,title+'主属性','a',Object.fromEntries(slots[slot].map(x=>[x,mainStats[x]]))):'<b>'+title+'主属性　'+(slot==='head'?'生命值 +705':'攻击力 +352')+'</b>'
 return '<div class="gearTabs">'+tabs+'</div><div class="gearSheet">'+main+'<small>五星 +15 · 主属性自动计入，百分比按面板数字填写。</small>'+
 rows.map(([k,v],i)=>{
 let pick={'':'选择副属性',...Object.fromEntries(Object.entries(subs).filter(([x])=>x!==key&&!rows.some(([p],j)=>p===x&&i!==j)))}
 return '<div class="affix"><select aria-label="'+title+'副属性'+(i+1)+'" onchange="setAffix('+i+',this.value)">'+options(pick,k)+'</select><input type="number" aria-label="'+title+'数值'+(i+1)+'" step="any" min="0" max="5000" placeholder="数值" value="'+v+'" '+(k?'':'disabled')+' oninput="setRoll('+i+',this)">'+bt('×','setAffix('+i+',\'\')','link')+'</div>'
 }).join('')+'<label class="prec"><input type="checkbox" '+(a.precise!==false?'checked':'')+' onchange="current().precise=this.checked;reset();output()">按五星副词条档位还原隐藏小数</label><small>无法匹配时保留输入值。取消勾选可按原值计算。</small></div>'+det('查看六件副词条合计（录入值）','<div id="sums">'+sums(a)+'</div>')
}
function sums(a){
 let agg={}
 Object.values(a.gear).flat().forEach(([k,v])=>{if(k&&v>0)agg[k]=(agg[k]||0)+(+v)})
 return Object.keys(agg).length?table(['副属性','合计'],Object.entries(agg).map(([k,v])=>[subs[k],fmt(v,2)])):'尚未填写副词条'
}
function setAffix(i,k){
 current().gear[slot][i]=[k,''];reset();render()
 if(k)document.querySelectorAll('.affix input')[i].focus({preventScroll:true})
}
function setRoll(i,t){
 let a=current();if(+t.value<0||+t.value>5000)t.value=Math.max(0,Math.min(5000,+t.value))
 a.gear[slot][i][1]=t.value===''?'':+t.value
 $('sums').innerHTML=sums(a)
 document.querySelector('.gearTabs .on small').textContent=a.gear[slot].filter(([k,v])=>k&&v>0).length+' / 4'
}
const mobs=DB.enemies
const weakText=m=>m.weak.map(k=>els[k]).join(' · ')||'无'
function enemyPick(){
 modal('选择敌人', '<div class="mobSearch"><input id="mobQ" type="search" aria-label="搜索敌人" placeholder="搜索名称或阵营，如 齿狼" oninput="mobList()"><select id="mobW" aria-label="按弱点筛选" onchange="mobList()">'+options({'':'全部弱点',...els},'')+'</select><select id="mobR" aria-label="敌人类型" onchange="mobList()">'+options({'':'全部类型',...Object.fromEntries(mobs.map(m=>[m.rank,m.rank]))},'')+'</select></div><div id="mobList"></div>')
 mobList();$('mobQ').focus()
}
function mobList(){
 let norm=x=>x.replace(/[^a-z0-9一-龥]/gi,'').toLowerCase(),s=norm($('mobQ').value),w=$('mobW').value,r=$('mobR').value
 let list=mobs.map((m,i)=>({...m,i})).filter(m=>(!w||m.weak.includes(w))&&(!r||m.rank===r)&&norm(m.name+m.camp).includes(s))
 $('mobList').innerHTML=between('<small>'+list.length+' 条记录</small>',bt('使用训练木桩','pickMob(-1)','link'))+'<div class="mobScroll">'+list.map(m=>bt('<span><b>'+esc(m.name)+'</b><small>'+esc(m.rank)+' · '+weakText(m)+'</small></span><span>'+(m.tough&&m.resMap?'韧性 '+m.tough:'数据待补')+'</span>','pickMob('+m.i+')','mobItem',!m.tough||!m.resMap)).join('')+(!list.length?note('没有匹配的敌人，请更换关键词或筛选条件。'):'')+'</div>'
}
function mobSpeed(m,l){return m.base?Math.round(m.base*(l>=86?1.32:l>=78?1.2:l>=66?1.1:1)*100)/100:m.speed}
function pickMob(i){
 let g=d.enemy,m=mobs[i]
 Object.assign(g,{mob:i,name:m?.name||'训练木桩',weak:m?.weak.slice()||Object.keys(els),res:0,resMap:m?.resMap||{},vul:0,tough:m?.tough||120,speed:m?mobSpeed(m,g.level):100})
 g.left=g.tough;$('modal').close();reset();render()
}
function enemyCard(g){
 let m=mobs[g.mob],title=g.name||'训练木桩'
 return '<div class="foe">'+between('<div><h3>'+esc(title)+'</h3><small>'+(m?esc(m.camp+' · '+m.rank):g.mob===-2?'旧版配置':'全弱点 · 零抗性')+'</small></div>',bt('选择敌人','enemyPick()','on'))+
 '<p>弱点　'+weakText(g)+'</p>'+between('韧性 '+g.tough+'　速度 '+fmt(g.speed,2),'防御 '+(200+10*g.level))+
 '<div class="resist">'+Object.entries(els).map(([k,n])=>'<div class="'+(g.weak.includes(k)?'softW':'')+'">'+n+'<br><b>'+(g.resMap?.[k]??g.res)+'%</b></div>').join('')+'</div>'+
 '<small>基础抗性 · <a href="https://wiki.biligame.com/sr/'+encodeURIComponent(m?.name||'敌人筛选')+'" target="_blank" rel="noopener">BWiki ↗</a> · 同名敌人按基础形态计算</small></div>'+
 grid(input('level','敌人等级','g',values(100))+input('count','相同目标数','g',values(5)))+
 (group()?'':between(input('left','当前韧性','g'),row(bt('满韧','d.enemy.left=d.enemy.tough;reset();render()',g.left===g.tough?'on':'')+bt('已击破','d.enemy.left=0;reset();render()',g.left===0?'on':''))))
}
function target(){
 let g=d.enemy
 return (group()?'':'<div class="tabs">'+bt('不计敌方修正',"d.mode='bare';reset();render()",d.mode=='bare'?'on':'')+bt('指定敌人',"d.mode='enemy';reset();render()",d.mode=='enemy'?'on':'')+'</div>')+
 (d.mode=='bare'?'<p class="muted">单目标。防御、抗性、易伤与减伤按 1 计算，排除弱点击破。</p>':
 enemyCard(g)+(group()?grid(input('cycles','模拟轮数','g',values(10))+input('sp','初始战技点','g')+input('energy','开场能量 %','g'),'three')+note((g.cycles*100+50)+' AV · 满韧开场，目标按速度行动，不主动攻击。'):'')+'<p class="muted">仅模拟防御、抗性、弱点与韧性。固定高生命，不计击杀、锁韧、转阶段及关卡特效。</p>')
}
function elationOptions(a,m){
 if(C[a.id].path!=='Elation')return ''
 return '<div class="trace">'+between('<b>欢愉资源</b>',bt(a.manual?'恢复自动':'手动设定','current().manual=!current().manual;reset();render()','link'))+
 (a.manual?grid(input('punch','笑点')+input('banger','好活当赏'))+'<small>在所选技能施放前覆盖资源。预开终结技照常结算，固定笑点的技能保留专属规则。</small>':'<small>自动按战斗状态取值。欢愉技通常读取全队笑点，其他欢愉伤害通常读取好活当赏。</small>')+
 (m.id==='150220'?note('群攻削韧 20，随机 5 次各削韧 5，基础回能 5。'+(a.eid>=6?'六魂使群攻和随机段倍率翻倍，增笑另计。':'')+' '+wiki(a.id)):'')+'</div>'
}
function special(a,m){
 if(m.id==='151408')return input('bite','咬合力 · 3 至 6')+note('每多消耗 1 点，额外弹射 1 次。')
 if(m.id==='151321')return input('heat','热意 · 0 至 '+(a.eid>=2?50:30))
 if(m.id==='151120')return input('prior','本次阿哈时刻已累计的非真实伤害')
 if(m.id==='1151201')return input('mood','气氛值 · 12 起计入 Fever 加成')
 return ''
}
function actions(){
 let a=current(),c=C[a.id],m=c.moves.find(x=>x.id==d.move),sk=c.skills.find(x=>x.id==d.move)
 let track=m.id==='151404'?'talent':m.t,n=a[track]||10
 for(let j=1;j<=a.eid;j++)n+=Number(c.increments?.['E'+j]?.[track])||0
 return input('move','技能','d',Object.fromEntries(c.moves.map(x=>[x.id,lab[x.t]+' · '+x.n])))+
 (sk?note((a[track]?'Lv.'+n+'　':'')+desc(sk.desc,sk.params[Math.min(sk.params.length,n)-1])):note('按已编译的角色模板执行。'))+
 (m.t!='ultimate'&&c.moves.some(x=>x.t=='ultimate')?bt((d.prepare?'✓ ':'＋ ')+'施放前先开终结技'+(c.moves.filter(x=>x.t=='ultimate').length>1?' · '+esc(c.moves.find(x=>x.t=='ultimate').n):''),'d.prepare=!d.prepare;reset();render()',d.prepare?'on':''):'')+
 special(a,m)+elationOptions(a,m)+'<p class="muted">只统计本次出手与即时联动。单次试算按所选技能触发即时效果，不校验释放资格。</p>'
}
const critLabels={never:'非暴击',always:'暴击',expected:'暴击期望'}
const critName=x=>critLabels[x.crit]||'暴击期望'
function switchCrit(mode){
 d.crit=mode
 ref=null
 reset()
 render()
 calculate(false)
}
function critPanel(){
 return panel('<h3>伤害显示模式</h3>',row(Object.entries(critLabels).map(([k,n])=>bt(n,"switchCrit('"+k+"')",critName(d)===n?'on':'')).join(''))+'<small>仅影响可暴击的伤害段，击破与超击破保持原值。</small>')
}
function render(){
 $('nav').innerHTML=bt('单人伤害','changeMode(0)',!group()?'on':'')+bt('队伍模拟','changeMode(1)',group()?'on':'')
 let sel=choosing||!current()
 $('main').innerHTML=between('<h1>'+(group()?'队伍轮次模拟':'单人技能伤害')+'</h1>',row((d.party.some(Boolean)?bt('载入示例','examples()','link')+bt('清空配置','clearCurrent()','link'):'')))+
 '<div class="layout"><div>'+panel(between(h('01',group()?'编入四名角色':'角色与配装'),group()?'<small>'+d.party.filter(Boolean).length+' / 4</small>':''),(group()?party():'<div style="height:14px"></div>')+(sel?((current()?row(bt('取消更换','choosing=false;render()','link')+(group()?bt('将此位置留空','clearSlot()','link'):'')):'')+picker()):equipment()))+
 (complete()&&!sel?panel(h('02',group()?'敌人与轮次':'选择技能'),'<div style="height:12px"></div>'+(group()?target():'<div id="moveInfo">'+actions()+'</div>'))+(group()?'':panel(h('03','目标设置'),'<div style="height:12px"></div>'+target()))+
 critPanel()+'<div id="runbar">'+bt(group()?'开始模拟 →':'计算伤害 →','calculate()','primary go',busy)+'</div>':'')+
 '</div><div id="result"></div></div>'
 if(sel)filterCards()
 output()
}
const box=s=>'<div class="box" style="margin-top:15px">'+s+'</div>'
const orbit='<svg viewBox="0 0 260 260" fill="none"><g stroke="#a5bbff" transform="rotate(-35 130 130)"><ellipse cx="130" cy="130" rx="128" ry="42" opacity=".6"/><ellipse cx="130" cy="130" rx="115" ry="68" opacity=".4"/><circle cx="130" cy="130" r="86" opacity=".3"/><circle cx="32" cy="103" r="4" fill="#8dffee"/></g><path d="M130 83Q132 128 169 130Q132 132 130 177Q128 132 91 130Q128 128 130 83" fill="#eef4ff"/></svg>'
const banner=s=>'<div class="banner">'+orbit+s+'</div>'
const modeLabel=x=>critName(x)+' · '+scenario(x)
const scenario=x=>x.mode=='bare'?'无敌方修正':x.mode=='enemy'?'指定敌人':x.enemy.cycles+' 轮模拟'
function headline(x){
 let a=x.party[0]
 return x.mode=='team'?x.party.map(y=>name(y.id)).join(' / '):name(a.id)+' · '+C[a.id].moves.find(m=>m.id==x.move).n
}
const fNames={punchlineSource:'本段计入点数',punchlineMulti:'笑点乘区',elationLevelMultiplier:'等级基数',elationMulti:'欢愉度',elationDmgBoostMulti:'欢愉伤害加成',merrymakeMulti:'增笑',abilityMulti:'基础伤害',dmgBoostMulti:'增伤',indDmgBoostMulti:'独立增伤',defMulti:'防御',resMulti:'抗性',baseUniversalMulti:'韧性修正',vulnMulti:'易伤',critMulti:'暴击乘区',weakenMulti:'虚弱',dmgRedMulti:'减伤',finalDmgMulti:'最终伤害修正',breakEffectMulti:'击破特攻'}
function pieces(){
 let types={direct:'直伤',dot:'持续伤害',super_break:'超击破',break:'击破',true:'真实伤害',elation:'欢愉伤害',additional:'附加伤害',break_dot:'击破持续伤害'}
 let ps=res.pieces.map((p,i)=>det((i+1)+' · '+esc(p.skill||p.source)+' · '+esc(p.target)+' · '+esc(types[p.type]||p.type)+'　'+fmt(p.dmg,2),table(['结算项','数值'],Object.entries(p.factors).filter(([k,v])=>typeof v=='number').map(([k,v])=>[esc(k==='abilityMulti'&&p.type==='elation'?'欢愉倍率':fNames[k]||k),fmt(v,5)])))).join('')
 const totals=new Map(),ev=res.events[0]
 for(let p of res.pieces){
  const k=p.skill||types[p.type]||p.type
  let t=totals.get(k)||[k,0,0];t[1]++;t[2]+=p.dmg;totals.set(k,t)
 }
 const summary=totals.size>1?table(['伤害来源','记录数','伤害合计'],[...totals.values()].map(([k,n,v])=>[esc(k),n,fmt(v,2)])):''
 return box('<h3>本次伤害明细</h3>'+summary+(d.mode==='enemy'?note('各目标韧性净减少　'+ev.toughDelta.map(x=>fmt(x,2)).join(' / ')):'')+(ps||note(res.total?'详见技能日志。':'这次调用未产生即时伤害。增益、召唤、持续伤害或需要前置状态的技能，可在队伍模拟中查看后续效果。'))+det('技能日志',lines(res.events[0])))
}
const lines=e=>e.lines.map(x=>'<p>'+esc(x)+'</p>').join('')||'<p>无额外事件。</p>'
function rounds(){
 let g=d.enemy,acc=0
 let rows=Array.from({length:g.cycles},(_,i)=>{
  let limit=150+100*i,was=acc
  acc=res.events.filter(x=>x.av<=limit+1e-7).at(-1)?.total||0
  return [i+1,limit,fmt(acc-was),fmt(acc)]
 })
 return box('<h3>队伍伤害构成</h3><p></p>'+res.by.slice().sort((a,b)=>b.dmg-a.dmg).map((x,i)=>{
 let pct=100*x.dmg/(res.total||1)
 return between('<b>'+esc(x.name)+'</b>','<span>'+fmt(x.dmg)+'　<small>'+fmt(pct,1)+'%</small></span>')+'<div class="bar"><div style="width:'+Math.min(100,pct)+'%;background:'+colors[i%5]+'"></div></div>'
 }).join('')+(!res.total?note('当前窗口内没有伤害，检查速度、行动优先级与模板说明。'):'')+table(['轮次','截至 AV','本轮','累计'],rows))+
 box(between('<h3>行动记录</h3>',bt('导出 CSV','csv()','link'))+
 det('开场速度与首次行动',table(['角色','开场速度','首次行动 AV'],d.party.map(a=>[esc(name(a.id)),fmt(res.panels[a.id].spd,2),res.events.some(e=>e.name==C[a.id].name)?fmt(res.events.find(e=>e.name==C[a.id].name).av,2):'—'])))+'<small>依次显示行动值、行动者和本步新增伤害。展开查看联动。</small><select aria-label="按行动者筛选" onchange="modeFilter=this.value;logview()">'+options({'all':'全部行动者',...Object.fromEntries(res.events.map(x=>[x.name,x.name]))},modeFilter)+'</select><div id="log" class="actionlog"></div>')
}
function logview(){
 $('log').innerHTML=res.events.filter(x=>modeFilter=='all'||modeFilter==x.name).map(e=>det(fmt(e.av,2)+'　'+esc(e.name)+'　+'+fmt(e.dmg),note('战技点 '+e.sp+'　行动者能量 '+fmt(e.energy,1)+'　剩余韧性 '+e.tough.map(x=>fmt(x,1)).join(' / '))+lines(e))).join('')||note('窗口内没有匹配的行动。')
}
function panels(){
 let stats={hp:'生命',atk:'攻击',def_:'防御',spd:'速度',crit_rate:'暴击率',crit_dmg:'暴击伤害',break_effect:'击破特攻',energy_regen:'能量恢复效率',elation:'欢愉度',merrymake:'增笑',res_pen:'全属性抗性穿透',effect_res:'效果抵抗',effect_hit:'效果命中'}
 return d.party.filter(Boolean).map(a=>{
 let x=res.panels[a.id]
 let gamma=a.id==='1310'?note('γ模组 · 过载核心　+'+fmt(100*x.gamma,1)+'%<br>击破特攻 '+fmt((x.break_effect-x.gamma)*100,2)+'% + '+fmt(x.gamma*100,1)+'% = <b>'+fmt(100*x.break_effect,2)+'%</b>（面板截断 '+fmt(Math.floor(1000*x.break_effect+1e-7)/10,1)+'%）'):''
 return gamma+det(esc(name(a.id))+' · 速度 '+fmt(x.spd,2)+' · '+(d.prepare?'预施放后':'开场')+'面板',table(['属性','数值'],Object.entries(stats).map(([k,v],i)=>[v,i>=4?fmt(100*(x[k]||0),2)+'%':fmt(x[k],2)])))
 }).join('')
}
function brief(){
 let g=d.enemy
 let html=d.party.filter(Boolean).map(a=>'<div>'+between('<b>'+esc(name(a.id))+' · '+a.eid+' 魂</b>','<small>'+(a.cone?esc(L[a.cone].name)+' · 叠影 '+a.rank:'未装备光锥')+'</small>')+'<small>'+(a.wear?[...new Set([a.suit,a.suit2,a.orb].filter(Boolean))].map(k=>esc(R[k].name)).join(' / ')||'六件散件':'无遗器')+'</small></div>').join('')
 if(!group()&&d.party[0].manual&&C[d.party[0].id].path==='Elation')html+='<div>手动笑点 '+d.party[0].punch+' · 好活当赏 '+d.party[0].banger+'</div>'
 if(!group())html+='<div><b>'+esc(C[d.party[0].id].moves.find(m=>m.id==d.move).n)+'</b><small>'+(d.prepare?'先施放终结技，再单独统计所选技能':'直接施放所选技能')+'</small></div>'
 return box('<h3>当前配置</h3><div class="list">'+html+'</div>'+note(modeLabel(d)+(d.mode!='bare'?'　Lv.'+g.level+' × '+g.count+'　'+esc(g.name):'')))
}
function output(){
 let run=document.querySelector('#runbar button');if(run)run.disabled=busy
 let out=$('result'),is=group()
 if(err){out.innerHTML=box('<h3>本次未完成计算</h3>'+note(esc(err),'warning')+'<p>检查模板或重新选择角色。引擎加载失败时请刷新页面。</p>');return}
 if(busy){out.innerHTML=banner('<small>ORBIT LAB</small><h2>'+(ready?'正在结算…':'正在载入计算引擎…')+'</h2><small>首次运行需要几秒钟</small>');return}
 if(!res){
 out.innerHTML=banner('<small>'+(is?'队伍模拟':'单人伤害')+'　/　'+(complete()?'待计算':'待配置')+'</small><h2>'+(is?(complete()?'确认队伍与轮次':'已编入 '+d.party.filter(Boolean).length+' / 4 人'):current()?esc(name(current().id))+' · '+modeLabel(d):'从选择角色开始')+'</h2><small>'+(is?'模拟行动顺序，统计各轮伤害与队员占比':'技能倍率自动读取，可切换是否计入敌方修正')+'</small>')+
 (complete()?brief():box('<h3>'+'如何使用'+'</h3><div class="list">'+(is?[['编入四名角色','逐人选择光锥、星魂、遗器与行动优先级。'],['配置敌人和轮次','初始能量、战技点与速度会影响出手顺序。'],['开始模拟','结果包含每轮累计伤害和逐步行动记录。']]:[['角色与配装','默认零魂、无光锥、无遗器。可按需调整。'],['选择一个技能','倍率和效果随行迹等级读取，默认显示暴击期望。'],['选择计算条件','直接计算理论值，或指定敌人查看实际乘区。']]).map(([a,b],i)=>'<div><b>'+(i+1)+'　'+a+'</b><small>'+b+'</small></div>').join('')+'</div>'+bt('载入示例看看','examples()','wide on')));return
 }
 let g=d.enemy
 out.innerHTML=banner('<small>'+modeLabel(d)+' · '+(is?'队伍总伤害':'单次伤害')+'</small><div class="big">'+fmt(res.total,2)+'</div><p>'+esc(headline(d))+'</p><small>'+(is?'轮均 '+fmt(res.total/g.cycles)+'　每 100 AV '+fmt(100*res.total/(50+100*g.cycles)):d.mode=='bare'?'单目标 · 未计敌方乘区':'Lv.'+g.level+'　'+g.count+' 个目标　'+esc(g.name))+'</small>')+
 box(between(bt('保存方案','saveForm()','primary'),(savedList.some(x=>x.d.mode==d.mode)?bt('与已存方案比较','saved(true)','link'):'<small>保存后可对比改动</small>'))+compare())+
 (is?rounds():pieces())+box('<h3>计算依据</h3>'+panels()+(res.notes.length?note('部分条件效果尚未建模，详见下方模板记录。','warning')+det('模板记录 · '+res.notes.length+' 条','<div class="actionlog">'+res.notes.map(x=>'<p>'+esc(x)+'</p>').join('')+'</div>'):''))
 if(is)logview()
}
function compare(){
 if(!ref||ref.d.mode!=d.mode)return ''
 let delta=res.total-ref.total
 return note('对照方案 · '+esc(ref.title)+'　'+fmt(ref.total,2)+'<br>当前差值 '+(delta>0?'+':'')+fmt(delta,2)+(ref.total?'（'+fmt(100*delta/ref.total,2)+'%）':'')+(d.mode!='bare'&&JSON.stringify(ref.d.enemy)!=JSON.stringify(d.enemy)?'<br>注意，两套方案的敌人或开场条件不同。':'')+(d.mode!='team'&&ref.d.move!=d.move?'<br>两套方案选用的技能不同。':'')+bt('取消对照','ref=null;output()','link'))
}
function modal(t,s){
 let m=$('modal');m.innerHTML=between('<h2>'+t+'</h2>',bt('关闭',"$('modal').close()",'link'))+s
 if(!m.open)m.showModal();m.scrollTop=0
}
function saveForm(){if(res)modal('保存当前配置和结果','<p><input id="title" maxlength="60" aria-label="方案名" value="'+esc(headline(d)+' · '+modeLabel(d))+'"></p>'+bt('确认保存','saveNow()','primary wide'))}
function persist(){try{localStorage.orbit2=JSON.stringify(savedList);return true}catch{return false}}
function saveNow(){
 let t=$('title').value.trim();if(!t||!res)return
 savedList.unshift({version:23,title:t,d:copy(d),total:res.total})
 $('modal').close();output();toast(persist()?'已保存至本浏览器':'浏览器存储不可用，方案仅在本次打开期间保留')
}
function saved(cmp=false){
 modal(cmp?'选择对照方案':'我的方案',note(cmp?'仅列出新版同模式、同暴击口径的方案。旧方案需载入并重新计算保存。':'计算成功后可在结果下保存方案。载入后可调整配置并重新计算。')+(savedList.map((x,i)=>cmp&&(x.d.mode!=d.mode||critName(x.d)!==critName(d)||x.version!==23)?'':'<div class="sep"></div>'+between('<b>'+esc(x.title)+(x.version===23?'':' · 旧版')+'</b>',fmt(x.total,2))+'<p class="muted">'+esc(headline(x.d))+'　'+modeLabel(x.d)+'</p>'+row(cmp?bt('设为对照',"ref=savedList["+i+"];$('modal').close();output()",'on'):bt('载入','loadConfig(savedList['+i+'].d)','on')+bt('删除',"if(confirm('删除这条方案？')){savedList.splice("+i+",1);persist();saved()}",'link'))).join('')||'<p>暂无可用方案。</p>'))
}
function loadConfig(x){
 d=copy(x);slot='head'
 if(d.enemy.mob==null){d.enemy.name='旧方案目标';d.enemy.mob=-2}
 d.party=d.party.map(a=>a?{...create(a.id),...a}:null);if(group())team=d;else single=d
 ix=0;choosing=!current();pg=0;text=prop=path='';ref=null;reset();$('modal').close();render();scrollTo(0,0)
}
function clearSlot(){
 if(!group())return
 d.party[ix]=null
 for(const a of d.party)if(a?.partner&&!d.party.some(b=>b?.id===a.partner))a.partner=''
 ref=null;reset();goPick(ix)
}
function clearCurrent(){if(group()){loadConfig(fresh('team'));return}if(!d.party.some(Boolean)||confirm('清空当前配置？已保存的方案会保留。'))loadConfig(fresh(group()?'team':'bare'))}
const demos=[['1514','1515','1512','1503'],['1513','1511','1503','1502'],['1002','1106','1303','1301'],['1407','1409','1414','1415'],['1501','1502','1009','1301'],['1310','1321','1225','1222'],['1005','1307','1218','1211']]
function examples(){
 modal('载入示例',note('将替换当前页配置。示例用于演示操作，装备可在载入后修改。')+'<div class="list">'+(group()?demos:[['1002'],['1310'],['1502']]).map((list,i)=>bt(list.map(name).join(' / ')+(group()?'':i===2?' · 欢愉技分段核算':i?' · 二魂专锥 · 逐件配装':' · 无敌方修正'),'demo('+i+')')).join('')+'</div>')
}
function demo(i){
 if(!group()&&i===1){
 let x=fresh('enemy');x.party[0]=Object.assign(create('1310'),copy(DB.ff));x.move='1131002';loadConfig(x);return
 }
 if(!group()&&i===2){let x=fresh('enemy');x.party[0]=create('1502');x.move='150220';loadConfig(x);return}
 let x=fresh(group()?'team':i?'enemy':'bare')
 let list=group()?demos[i]:[i?'1310':'1002']
 list.forEach((id,j)=>{
 let a=create(id)
 Object.assign(a,{wear:true,cone:Object.keys(L).find(k=>L[k].ok&&L[k].path==C[id].path)||'',suit:'102',orb:'301',sphere:'atk_pct',plan:j?'EAA':'E'})
 if(group()&&i===5&&id==='1310')Object.assign(a,copy(DB.ff))
 if(group()&&i<2){
 const cones={'1503':'23055','1511':'23065','1512':'23063','1513':'23064','1514':'23066','1515':'23067'}
 Object.assign(a,{cone:cones[id]||'',suit:id==='1514'?'134':id==='1511'?'133':'102',orb:C[id].path==='Elation'?'329':'301',plan:id==='1514'?'A':id==='1512'?'E':j?'EAA':'E'})
 if(id==='1503')a.sphere='def_pct'
 if(id==='1512')a.sphere='hp_pct'
 x.enemy.energy=100
 }
 if(id=='1310')Object.assign(a,{rope:'break_effect',body:'atk_pct'})
 x.party[j]=a
 })
 if(!group())x.move='100202'
 loadConfig(x)
}
function help(){
 modal('计算说明','<p>2.3 支持逐件填写遗器、选择图鉴敌人。流萤使用加强后技能，独立倒计时按速度70推进。队伍示例的前两组分别演示零号连线和四欢愉队。新增角色的弹射按固定顺序分配，部分特殊状态采用简化计算，见结果下方的模板记录。旧方案请重新计算后再比较。爻光与火花的欢愉技参数参考 '+wiki('1502')+' · '+wiki('1501')+'。火花削韧按 20/3 加 20 次 5/3 计算。</p><p>单人模式直接执行一次指定技能。无敌方修正时敌方五项乘区为 1，默认目标未击破。需要击破伤害或超击破时请选择指定敌人，按需调整剩余韧性。</p><p>队伍模式按速度推进，首轮 150 AV，此后每轮 100 AV。按各人行动优先级循环，战技点不足时尝试普攻。终结技与联动由模板处理。目标不主动攻击，不模拟受击回能、击杀与转波。</p><p>暴击可切换三种计算模式，其他随机事件使用固定种子。角色与光锥固定 80 级。光锥按命途筛选。选择装备六件后，可逐件输入四条副属性。</p><p>收录 '+ids.length+' 条角色记录（含不同形态）、'+Object.values(L).filter(x=>x.ok).length+' 张光锥、'+Object.values(R).filter(x=>x.ok).length+' 套遗器及饰品。数据采用项目内置快照。部分星魂、削韧、特殊资源与条件效果未实现，请核对结果下的模板记录。</p><p><a href="https://github.com/pzc2004/HSR_Nous" target="_blank" rel="noopener">HSR_Nous</a> · StarRailRes · Pyodide 0.27.7</p>'+(WORKER.startsWith('blob:')?'<p>离线包源码见配套 ZIP。</p>':'<a href="source.zip" download>下载对应源码</a>'))
}
function csv(){
 let rows=[['行动值','行动者','本步伤害','累计伤害','战技点','能量','剩余韧性','日志'],...res.events.map(e=>[e.av,e.name,e.dmg,e.total,e.sp,e.energy,e.tough.join('/'),e.lines.join(' / ')])]
 let b=new Blob(['\ufeff'+rows.map(r=>r.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'})
 let a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='行动记录.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
let requests=[],failed=''
function calculate(scroll=true){
 if(!complete()||busy)return
 if(d.party.some(a=>a?.wear&&a.gear&&Object.values(a.gear).flat().some(([k,v])=>k&&!(v>0)))){toast('有已选副属性未填数值，请补全或清除');return}
 reset();busy=true;output()
 if(failed){failure(failed);return}
 requests.push(job);worker.postMessage(copy(d))
 if(!scroll)return
 if(innerWidth<761)$('result').scrollIntoView({behavior:'smooth'})
 else if($('result').getBoundingClientRect().top<0)$('result').scrollIntoView({behavior:'smooth'})
}
function failure(msg){failed=err=msg;busy=false;$('status').textContent='引擎加载失败';output()}
render()
try{
 $('status').textContent='载入计算引擎中…'
 worker=new Worker(WORKER)
 worker.onmessage=({data:r})=>{
 if(r.ready){ready=true;$('status').textContent='本地引擎已就绪';if(busy)output();return}
 if(!ready){failure(r.error);return}
 if(requests.shift()!=job)return
 busy=false
 if(r.error)err=r.error
 else if(r.critMode!==(d.crit||'expected'))err='计算引擎与当前伤害模式不匹配，请刷新页面。'
 else res=r
 output()
 }
 worker.onerror=e=>failure(e.message||'引擎未能在此浏览器中启动。请使用新版 Edge 或 Chrome。')
 worker.postMessage('boot')
}catch(e){failure(String(e))}
