"""Verify content and layout, produce diagrams. No Minecraft process required."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys, re, json, math, collections, itertools, zipfile
root=Path(__file__).resolve().parents[1]
dest=root/'release/industry';dest.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(root/'quests'))
import patch
read=lambda name:json.loads((root/name).read_text(encoding='utf8'))
book=read('quests/payload.json')
patch.validate(book)
cat=read('content/catalog.json')
ms=cat['machines'];work=cat['workshops'];ls=read('content/layout.json')
assert len({line['key'] for line in work})==len({line['pattern'] for line in work})==15
assets=root/'src/main/resources/assets/gtir'
lang=dict(row.split('=',1) for row in (assets/'lang/en_US.lang').read_text('utf8').splitlines()if '=' in row)
for i,l in enumerate(work):
 assert re.fullmatch('[A-Z]{3}/[A-Z]{3}/[A-Z]{3}',l['pattern']) and l['pattern'][5]=='H'
 assert 'gtir.line.'+l['key'] in lang and min(r['eu']for r in l['recipes'])<=32
 for t in range(1,12):
  assert 'gt.blockmachines.gtir.'+l['key']+'.'+str(t)+'.name' in lang
 for suffix in ('','_active'):
  tile=Image.open(assets/('textures/blocks/workshop/'+l['key']+suffix+'.png'))
  assert tile.getchannel('A').getextrema()==(0,255)
for l in ls:
 assert l['previous']!=l['shape']
 counts=collections.Counter(''.join(sum(l['shape'],[])))
 for k,ch in [('frames','B'),('glass','G'),('coils','H'),('gt','S')]:assert counts[ch]==l[k]
 assert l['casings']-l['casings']//2>=6+int(l['muffler'])
 assert not l['expandable'] or l['front']==l['width']//2
assert ls[101]['rate']==3000
java=(root/'src/main/java/gtir/ProcessFrontend.java').read_text()
widths={k:list(map(int,w.split(','))) for k,w in re.findall(r'(\w+)\((\d,\d,\d,\d),PROGRESSBAR_',java)}
def grid(m):
 rules=m['recipes']
 n=[max(len(r[k]) for r in rules) for k in ['items','out','fluids','liquids']] if rules else [0,0,0,1]
 basic='pattern' in m
 if basic:assert max(n[2:])<=1
 for r in rules:
  for k in r['out']:
   assert not k.startswith(('m:','i:frame_','i:core_','i:lining_','i:drive_','i:module_')),(m['name'],k)
  if 'chances'in r:assert len(r['chances'])==len(r['out']) and all(0<c<=10000 for c in r['chances'])
 cols=widths[m['style']].copy()
 rows=[math.ceil(a/b)for a,b in zip(n,cols)]
 y=[0]*4
 for j in (0,1):
  k=j+2
  if rows[j]+rows[k]>4:
   for u in (j,k):cols[u]=3;rows[u]=math.ceil(n[u]/3)
  assert rows[j]+rows[k]<=4
  center=33 if basic else 42
  y[j]=6 if n[j]*n[k] else center-9*rows[j]
  y[k]=((61 if basic else 79)-18*rows[k]) if n[j]*n[k] else center-9*rows[k]
 tiles=[]
 for j in range(4):
  x=(40 if j%2==0 else 136)-9*min(cols[j],n[j])
  for idx in range(n[j]):
   px,py=x+18*(idx%cols[j]),y[j]+18*(idx//cols[j])
   assert 3<=px<=149 and 3<=py<=61,(m['name'],px,py)
   assert all(abs(px-xx)>=18 or abs(py-yy)>=18 for xx,yy,_ in tiles)
   assert px+18<=78 or px>=98
   if basic:assert py+18<=62 or px>=43
   tiles.append((px,py,j))
 return tiles
maps=[m for m in ms if m['recipes'] or m['id']>101]+work
arr=[grid(m) for m in maps]
assert len({m['style'] for m in maps})==11
assert all(len(m['recipes'])>=2 for m in maps if m.get('id',0)<102)
assert {m['id']for m in ms if not m['recipes']}=={1,2,5,11,25,26,51,52,77,98,99,101,*range(102,110)}
assert all(set(r['out'])<={'i:scale','i:cake','i:gangue','dust:Clay'} for r in ms[3]['recipes'])
assert all(r['liquids'] and r['fluids'] for r in ms[3]['recipes'])
assert not any('\ufffd' in v for v in lang.values())
def font(n):
 try:return ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',n)
 except OSError:return ImageFont.load_default()
pic=Image.new('RGB',(1100,3*230),'#151e28')
d=ImageDraw.Draw(pic)
for j,i in enumerate([15,24,4,32,70,46]):
 m=ms[i-1];x=13+(j%2)*546;y=10+(j//2)*230
 d.text((x,y),m['name']+'  /  '+str(len(m['recipes']))+' recipes',font=font(18),fill='#e9eff3')
 y+=30
 d.rounded_rectangle((x,y,x+521,y+180),6,'#c6c6c6')
 for a,b,c in grid(m):
  u,v=x+90+2*a,y+2*b
  d.rectangle((u,v,u+35,v+35),'#fff');d.rectangle((u,v,u+33,v+33),'#575757')
  d.rectangle((u+2,v+2,u+33,v+33),'#919191')
  d.rectangle((u+7,v+7,u+28,v+28),['#996e43','#d3c7a6','#306293','#49868b'][c])
 d.polygon([(x+90+a*2,y+b*2)for a,b in [(78,30),(89,30),(89,25),(98,34),(89,43),(89,38),(78,38)]],'#efefef','#505050')
 d.text((x+261,y+162),'EU/t   ·   Duration',font=font(13),fill='#3b3c42',anchor='mm')
pic.save(dest/'nei-grid.png')
def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def check(c):
 pts={q['key']:(48+96*q['x'],48+84*q['y'])for q in c['quests']}
 edges=[(pts[k],pts[q['key']]) for q in c['quests'] for k in q['req'] if k in pts]
 for a,b in itertools.combinations(pts.values(),2):assert math.dist(a,b)>=72
 for a,b in edges:
  assert math.dist(a,b)<285,(c['key'],a,b)
  for p in pts.values():
   if p==a or p==b:continue
   if sum((p[j]-a[j])*(p[j]-b[j]) for j in (0,1))<=0:
    assert abs(orient(a,b,p))/math.dist(a,b)>30,(c['key'],a,b,p)
 for (a,b),(e,f) in itertools.combinations(edges,2):
  assert orient(a,b,e)*orient(a,b,f)>=0 or orient(e,f,a)*orient(e,f,b)>=0,c['key']
 assert all(q['req'] or q['key']=='guide-0' for q in c['quests'])
 return pts,edges
for c in book['lines']:check(c)
page=book['lines'][1];pts,edges=check(page)
pic=Image.new('RGB',(max(x for x,y in pts.values())+58,max(y for x,y in pts.values())+56),'#17232f')
d=ImageDraw.Draw(pic)
for a,b in edges:d.line([a,b],fill='#669baa',width=3)
for q in page['quests']:
 x,y=pts[q['key']];k=q['key'];size=24 if q.get('main') else 18
 d.rounded_rectangle((x-size,y-size,x+size,y+size),7,'#355463' if size>20 else '#253a4b','#addbdc',2)
 key,_,n=k.partition('-')
 if key=='plant':tile=Image.open(assets/('textures/blocks/panel_'+n+'.png'))
 elif key=='lab':tile=Image.open(assets/('textures/blocks/workshop/'+n.split('-')[0]+'.png'))
 elif key=='part':tile=Image.open(assets/('textures/items/drive_'+n+'.png'))
 else:tile=None
 if tile:pic.paste(tile,(x-16,y-16),tile)
 else:d.text((x,y),dict(test='OK',kit='Kit',upgrade='+',guide='LV').get(key,'?'),fill='#d2e8e7',font=font(14),anchor='mm')
pic.save(dest/'quest-grid.png')
processes=[r for m in ms+work for r in m['recipes']]
fresh=[r for r in processes if r.get('industry')]
def gt(r):
 return any(not k.startswith(('i:','f:','minecraft:','raw:','circuit:')) for k in r['items']|r['out']|r['fluids']|r['liquids'])
print('GTIR maps',len(maps),'styles',len(widths),'position sets',len(set(map(str,arr))))
print('All processes',len(processes),'new',len(fresh),'new with GT',sum(map(gt,fresh)),'old removed vs 646',646-len(processes)+len(fresh))
print('Structure counts',[(k,sum(bool(l[k])for l in ls))for k in ('frames','gt','glass','coils')],'shifted',sum(l['front']!=l['width']//2 for l in ls))
print('Quests',sum(len(c['quests'])for c in book['lines'])+len(book['bridges']),'grid checks passed for',len(book['lines']),'chapters')

