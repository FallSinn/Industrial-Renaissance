"""Upgrade an already patched GTIR 0.1 installation. Pass game path and world name. Stop game and backup first."""
from pathlib import Path
import patch as a,sys,os,uuid,collections
mc=Path(sys.argv[1]);db=mc/'config/betterquesting/DefaultQuests'
world=mc/'saves'/sys.argv[2]/'betterquesting/QuestDatabase.json'
data=a.read(world);book=a.read(a.ROOT/'payload.json');a.validate(book)
q=data['questDatabase:9'];lines=data['questLines:9']
ids={a.from_nbt(x):k for k,x in q.items()}
chap={a.from_nbt(x,'questLine'):k for k,x in lines.items()}
assert len(ids)==len(q) and len(chap)==len(lines)
def put(tab,idx,k,v):
 if k not in idx:
  key=str(max(int(s.split(':')[0])for s in tab)+1)+':10'
  idx[k]=key
 tab[idx[k]]=v
files={}
for rel,obj in a.files(book,'en_US'):
 path=db/rel
 if path.exists():assert a.from_nbt(a.read(path),'questLine' if path.name=='QuestLine.json' else 'quest')==a.from_nbt(obj,'questLine' if path.name=='QuestLine.json' else 'quest')
 files[path]=a.dump(obj)
for j,c in enumerate(book['lines'],1):
 key=a.uid(c['key']);l=a.line(c,'en_US');l['order:3']=lines[chap[key]]['order:3'] if key in chap else len(lines)
 pts=[]
 for r in c['quests']:
  uid=a.uid(r['key']);sz=48 if r.get('main') else 36
  put(q,ids,uid,a.quest(r,'en_US'))
  pts.append({**a.to_nbt(uid),'sizeX:3':sz,'sizeY:3':sz,'x:3':48+r['x']*96-sz//2,'y:3':48+r['y']*84-sz//2})
 l['quests:9']=a.pack(pts);put(lines,chap,key,l)
order=db/'QuestLinesOrder.txt';s=order.read_text('utf8')
codes={a.encoded(a.uid(c['key'])):c['name']['en_US'] for c in book['lines']}
s=[x for x in s.splitlines() if x.partition(':')[0] not in codes]
files[order]=('\n'.join(s+[code+': '+title for code,title in codes.items()])+'\n').encode()
for folder,n in [('Tier1LV',3),('Tier2MV',4),('Tier3HV',5),('Tier4EV',6),('MultiblockGoals',12)]:
 uid=uuid.UUID(int=n);name=folder+'-'+a.encoded(uid)
 page=lines[chap[uid]]['quests:9'];old=[x for x in page.values() if a.from_nbt(x) not in {a.uid(r['key'])for r in book['bridges']}]
 assert (db/'QuestLines'/name).is_dir()
 y=max(x['y:3']+x['sizeY:3'] for x in old)+72
 x=min(x['x:3']for x in old)+48
 for j,r in enumerate(k for k in book['bridges'] if k['folder']==folder):
  key=a.uid(r['key']);task=a.quest(r,'en_US');put(q,ids,key,task)
  pos={**a.to_nbt(key),**a.near(old,r['req'][0],j)}
  old.append(pos)
  for group,obj in [('Quests',task),('QuestLines',pos)]:files[db/group/name/('GTIR-'+a.encoded(key)+'.json')]=a.dump(obj)
 lines[chap[uid]]['quests:9']=a.pack(old)
assert len(q)==len(ids) and len(lines)==len(chap)
assert all(a.prereq(k) in ids for c in book['lines'] for r in c['quests'] for k in r['req'])
for r in book['bridges']:
 assert a.prereq(r['req'][0]) in ids
for folder in ('Quests','QuestLines'):
 found={p for p in (db/folder).glob('GTIR*/*.json')}
 assert not found-set(files),list(found-set(files))[:2]
files[world]=a.dump(data)
print('Validated',len(q),len(lines),len(files))
if '--apply' in sys.argv:
 for path,b in files.items():
  path.parent.mkdir(parents=True,exist_ok=True)
  if path.exists() and path.read_bytes()==b:continue
  tmp=path.with_suffix('.tmp-gtir')
  with tmp.open('xb')as f:f.write(b)
  os.replace(tmp,path)
 assert a.read(world)==data
 print('Installed and verified')
