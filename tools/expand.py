"""Build the expansion after content/generate.py. Re-running this file is idempotent."""
from layout import root,design
from fabrication import generate,metals,tiers,kits,electric,alloys
import json,collections
path=root/'content/catalog.json'
cat=json.loads(path.read_text('utf8'))
ms=cat['machines']=cat['machines'][:100]
for m in ms:m['recipes']=[r for r in m['recipes'] if not r.get('expansion') and not r.get('industry')]
shop=generate(cat)
rows="""Industrial Assembler|Промисловий складальник|2|-|0|0|7|6|15|Gantry|Портал
Atmospheric Chlorine Generator|Атмосферний генератор хлору|3|Chlorine|3000|360|11|9|7|Halogen trap|Уловлювач галогенів
Atmospheric Hydrogen Generator|Атмосферний генератор водню|2|Hydrogen|6000|96|7|11|7|Diffuser|Дифузор
Atmospheric Oxygen Collector|Атмосферний збирач кисню|1|Oxygen|8000|24|11|5|5|Intake fan|Вентилятор
Atmospheric Nitrogen Collector|Атмосферний збирач азоту|2|Nitrogen|12000|90|9|8|9|Gas riser|Газовий стояк
Atmospheric Carbon Dioxide Collector|Атмосферний збирач вуглекислого газу|2|CarbonDioxide|4000|80|13|5|7|Absorption bed|Абсорбер
Atmospheric Argon Separator|Атмосферний сепаратор аргону|4|Argon|1500|1440|7|13|11|Cold box|Кріогенний модуль
Atmospheric Moisture Collector|Атмосферний збирач вологи|1|Water|24000|20|7|7|7|Dew net|Збірник роси
Industrial Air Processing Station|Станція промислової обробки повітря|3|Air|18000|384|13|10|13|Air train|Повітряний каскад"""
def shape(l,m):
 w,h,d,i=l['width'],l['height'],l['depth'],l['id'];a=w//2;b=d//2
 grid=[[['-' for x in range(w)] for y in range(h)] for z in range(d)]
 def put(x,y,z,c='F'):
  if 0<=x<w and 0<=y<h and 0<=z<d:grid[z][h-y-1][x]=c
 def column(x,z,n,r=1):
  for y in range(1,n):
   for u in range(-r,r+1):
    for v in range(-r,r+1):
     if abs(u)+abs(v)>r+(y==1 or y==n-1):continue
     put(x+u,y,z+v,'C' if not u and not v else 'L' if (y+i)%3==0 else 'F')
 def arch(z,n,r):
  for x in (a-r,a+r):
   for y in range(1,n):put(x,y,z,'L' if y==n-2 else 'F')
  for x in range(a-r,a+r+1):put(x,n-1,z,'C' if x==a else 'L')
 for z in range(d):
  for x in range(w):
   if z in (0,d-1) or x in (0,w-1,a) or z==b or abs(x-a)==1:put(x,0,z)
 for x in range(1,w-1):put(x,1,0)
 for x in (0,w-1):
  for z in (0,d-1):put(x,1,z)
 if i>=102:
  towers={102:[(1,3,9),(5,3,6),(9,3,7),(8,5,4)],103:[(3,3,11),(1,4,4),(5,4,4)],104:[(1,2,4),(5,2,5),(9,2,4)],105:[(1,2,8),(4,5,7),(7,2,8)],106:[(1,3,4),(6,3,5),(11,3,4)],107:[(3,2,8),(3,5,11),(3,8,13)],108:[(3,3,5)],109:[(2,3,9),(10,3,7),(6,6,6),(2,9,5),(10,9,10)]}
  for x,z,n in towers[i]:
   for u in range(min(x,a),max(x,a)+1):put(u,2,z,'L');put(u,0,z)
   for v in range(min(b,z),max(b,z)+1):put(a,2,v,'L')
   column(x,z,n)
  if i in (104,106):
   for x in (2,w-3):
    for u in range(x-1,x+2):
     for y in range(1,4):put(u,y,1,'C' if u==x and y==2 else 'L')
  elif i==108:
   for z in (1,3,5):arch(z,h,a)
   for x in (1,5):
    for z in range(1,6):put(x,h-2,z,'C')
  elif i in (107,109):
   for z in range(1,d-1,3):arch(z,h//2,a)
  else:arch(b,h//2,a)
 elif i==101 or m['mode'] in ('rotary','filter') or i==100:
  for z in range(1,d):
   for x in range(a-1,a+2):put(x,1,z,'C' if x==a else 'L')
   if z==1 or z==d-2 or (z+i)%(4 if i==101 else 3)==0:
    arch(z,h if z==1 else h-z%2,a)
    for y in range(3,h-1-z%2):put(a,y,z,'C')
    put(1,2,z,'C');put(w-2,2,z,'C')
   elif m['mode']=='filter':
    for x in (1,w-2):put(x,2,z,'L')
 elif m['mode']=='heat':
  for z in range(1,d):
   for x in range(w):
    for y in range(1,h-1):
     if y>h-3 and x in (0,w-1):continue
     if x in (0,w-1) or y==h-2 or z in (1,d-1):put(x,y,z,'L' if (z+i)%3==0 or y==2 else 'F')
     elif y==1:put(x,y,z,'C')
  for z in range(1,d,3):put(a+(i%3)-1,h-1,z,'C')
 else:
  column(a,b,h,2 if w>=7 and d>=6 else 1)
  for z in (1,d-2):arch(z,max(3,h-2-(i+z)%2),a)
  for x in (0,w-1):
   for z in range(1,d-1):put(x,2,z,'L')
   for y in range(1,3+(i+x)%max(1,h-3)):put(x,y,b,'C' if y%2 else 'F')
  for x in range(w):put(x,2,b,'L' if x!=a else 'C')
 # A continuous service beam and distinct bracing at the rear
 for x in range(w):put(x,1,d-1,'F')
 for x in range(1,w-1):put(x,2,d-1,'L' if (x+i)%3 else 'C')
 if i==49:arch(b,h,a)
 put(a,1,0,'~')
 # Tie unsupported equipment to the plinth.
 for z in range(d):
  for x in range(w):
   if grid[z][-2][x]!='-':put(x,0,z)
 l['shape']=[[''.join(row) for row in layer] for layer in grid]
 s=''.join(sum(l['shape'],[]))
 l.update(casings=s.count('F'),linings=s.count('L'),cores=s.count('C'))
 return l
layouts=[]
for m in ms:
 i=m['id'];l=design(i,m['mode']);l.update(legacy=l['shape'],legacyMin=l['casings']//2,tier=(i-1)//25+1,group=(i-1)//5)
 layouts.append(shape(l,m))
def formula(items,out,t,fluid=None,ticks=240):
 return dict(items=items,out=out,eu=[24,96,384,1536][t-1],fluids=fluid or {},ticks=ticks,liquids={},expansion=True)
def part(k,en,uk,kind,t):shop['parts'].append(dict(key=k,name=en,uk=uk,kind=kind,tier=t))
def make(k,n,t,inputs,fluid=None,ticks=240):shop['recipes'].append(formula(inputs,{k:n},t,fluid,ticks))
for i,row in enumerate(rows.splitlines(),101):
 en,uk,t,gas,rate,power,w,h,d,sub,su=row.split('|');t,rate,power,w,h,d=map(int,[t,rate,power,w,h,d]);g=i-81
 desc=f'{rate} L/min at 50% biome humidity or higher. Keep the outlet clear.' if rate else 'Standard GT assembler recipes up to 128 EU/t without special conditions. Two lanes, three with a module.'
 ua=f'{rate} л/хв за вологості біому від 50%. Забезпечте вільний вихід.' if rate else 'Рецепти складальника GT до 128 EU/т без спеціальних умов. Дві лінії, три з модулем.'
 m=dict(id=i,name=en,uk=uk,mode='atmosphere' if rate else 'assembly',feature=desc,featureUk=ua,recipes=[]);ms.append(m)
 l=dict(id=i,meta=23788+i-101,tier=t,group=g,rate=rate,power=power,gas=gas,width=w,height=h,depth=d,parallel=1 if rate else 2,muffler=False,expandable=False)
 for k in ['frame','core','lining','module','part']:l[k]='gtir:'+('drive_'+str(i) if k=='part' else k+'_'+str(g))
 layouts.append(shape(l,m))
 for k,name,title,kind in [('frame','frame','рама','block'),('core','head','головка','block'),('lining','baffle','перегородка','block'),('module','regulator','регулятор','module'),('part','servo','сервопривід','actuator')]:
  if rate and k=='module':continue
  part(l[k][5:],sub+' '+name,su+' · '+title,kind,t)
 metal='plate:'+metals[t-1];kit=lambda j:'gt:'+kits[j]+'_'+tiers[t-1]
 f,b,c,v=['i:'+l[k][5:] for k in ['frame','lining','core','part']]
 make(f,8,t,{metal:8,'i:frame_'+str((t-1)*5):2,'circuit:'+str(i-90):1})
 make(b,6,t,{f:2,'minecraft:glass':6,'foil:'+electric[t-1]:8})
 make(c,2,t,{b:2,kit(4 if i==101 else 2):1,metal:4})
 make(v,2,t,{c:1,kit(0):2,kit(3 if i==101 else 2):2,'tierCircuit:'+str(t-1):2})
 make('m:'+str(i),1,t,{v:2,c:4,f:4,'gt:Hull_'+tiers[t-1]:1,'tierCircuit:'+str(t-1):4,kit(4 if i==101 else 3):2},{'molten:Tin' if t<3 else 'molten:SolderingAlloy':288},900)
 if i==101:make('i:module_20',1,t,{c:2,v:1,'circuit:16':1,kit(4):2,'tierCircuit:1':4})
# Local feedstock and dedicated subassemblies for each workshop.
for g in range(20):
 t=g//5+1;family=ms[5*g:5*g+5]
 en,uk=next((p['name'].removesuffix(' shell'),p['uk'].split(' —')[0])for p in shop['parts'] if p['key']=='frame_'+str(g))
 k='stock_'+str(g);part(k,en+' laminated stock',uk+' · шарувата заготовка','mixture',t)
 make('i:'+k,4,t,{'i:lining_'+str(g):2,'plate:'+metals[t-1]:4,'foil:'+electric[t-1]:8},ticks=180)
 for j,m in enumerate(family):
  act='i:drive_'+str(m['id']);kit='gt:'+kits[j if j!=4 else 1]+'_'+tiers[t-1]
  make(act,2,t,{'i:'+k:3,kit:3,'tierCircuit:'+str(t-1):2,'circuit:'+str(5+j):1},ticks=490)
  # Vary the final controller mechanism while retaining the tier hull.
  bom=next(r for r in shop['recipes'] if 'm:'+str(m['id']) in r['out'])
  bom['items'].pop('gt:Electric_Motor_'+tiers[t-1])
  bom['items']['gt:'+kits[dict(heat=1,chemical=2,settling=2,pressure=1,rotary=0,filter=3,catalyst=3,cooling=2,vacuum=2)[m['mode']]]+'_'+tiers[t-1]]=2
from production import install
install(cat)
from architecture import refit
for l,m in zip(layouts,ms):refit(l,m)
for name,v in [('catalog',cat),('layout',layouts),('fabrication',shop)]:
 (root/'content'/f'{name}.json').write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
print(len(set(str(l['shape'])for l in layouts)),len(shop['parts']),len(shop['recipes']),sum(len(m['recipes'])for m in ms))
