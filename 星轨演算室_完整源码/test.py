from solve import *
db=json.load(open('catalog.json'))
def case(ids=['1002'],mode='bare'):
    return dict(mode=mode,move=db['C'][ids[0]]['moves'][1]['id'],party=[dict(id=k,cone='',rank=1,eid=0,plan='EAA',basic=6,skill=10,ultimate=10,talent=10,wear=True,suit='102',suit2='',orb='301',body='crit_rate',feet='spd',sphere='atk_pct',rope='atk_pct',sub={}) for k in ids],enemy=dict(level=95,cycles=3,sp=3,energy=50,speed=100,count=1,weak=['wind','fire','ice','thunder','imaginary','physical','quantum'],tough=120,left=120,res=0,vul=0))
if __name__=='__main__':
 x=case();x['party'][0]['cone']='20000'
 for m in ['bare','enemy','team']:
    x['mode']=m;r=run(x);print(m,r['total'],r['pieces'][:1])
 json.dump(x,open('/tmp/request.json','w'))
