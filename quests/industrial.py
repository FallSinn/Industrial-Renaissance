"""Group commissioning chains around the shared process cores. Never renumber published quests."""
from patch import GT,ROOT,read
from collections import defaultdict
import re
tiers='LV MV HV EV IV LuV ZPM UV UHV UEV UIV'.split()
anchors=[97,1598,770,1406]
def run(book,cat,ls):
 lines=book['lines'];ms=cat['machines']
 names={p['key']:p['name'] for p in cat['items']+cat['fluids']}
 def text(k):
  a,_,b=k.partition(':')
  if a in ('f','i'):return names[b]
  if a=='raw':return 'Distilled Water'
  if a=='circuit':return 'Programmed circuit '+b
  return re.sub('([a-z])([A-Z])',r'\1 \2',(b+' '+a if b and a!='minecraft' else b or a)).replace('_',' ').title()
 def sample(f):
  def show(a,b):
   chunks=[]
   for j,(k,v) in enumerate(f[a].items()):
    chance=f.get('chances',[])[j] if a=='out' and 'chances' in f else 10000
    chunks.append(f'{v}× {text(k)}'+(f' ({chance/100:g}%)' if chance<10000 else ''))
   chunks.extend(f'{v} L {text(k)}' for k,v in f[b].items())
   return ' + '.join(chunks)
  return f"{show('items','fluids')} → {show('out','liquids')}. {f['eu']} EU/t for {f['ticks']/20:g} s at base speed."
 additions=read(ROOT/'workbook.json')
 for n,c in enumerate(lines):
  q={v['key']:v for v in c['quests']}
  def move(key,x,y,req=None):
   q[key].update(x=x,y=y)
   if req!=None:q[key]['req']=req
  if n in (1,5,9,11):c['name']['en_US']=tiers[[1,5,9,11].index(n)]+' Industrial Revolution'
  if n==14:
   move('survey',3,2)
   for j,i in enumerate([108,104,103,105,106,102,109,107]):
    x,y=[(2,1),(3,1),(4,1),(2,2),(4,2),(2,3),(3,3),(4,3)][j]
    move('plant-'+str(i),x,y);move('test-'+str(i),2*x-3,2*y-2)
  elif n==0:move('guide-0',2,0)
  else:
   guide='guide-'+str(n)
   groups=defaultdict(list)
   for k in q:
    if k.startswith('part-'):groups[(int(k[5:])-1)//5].append(int(k[5:]))
   local=[int(k[4:])for k in q if k.startswith('kit-')]
   loose=[i for g,v in groups.items()if g not in local for i in v]
   positions=[(3,2),(11,2),(3,5),(11,5)]
   move(guide,3,0)
   for j,g in enumerate(local):
    x,y=positions[j]
    kit='kit-'+str(g)
    move(kit,x,y,[guide if j==0 else 'guide-0',anchors[g//5]])
    move('upgrade-'+str(g),x,y+1)
    for z,i in enumerate(groups[g]):
     side=-1 if z%2==0 else 1
     for v,k in enumerate(('part-','plant-','test-'),1):
      move(k+str(i),x+side*v,y+z//2-1,[kit] if v==1 else None)
   row=1+3*((len(local)+1)//2)
   for j,i in enumerate(loose):
    x=(j%4)*4;y=row+j//4
    if len(local)==3 and j<3:x=8;y=4+j
    move('part-'+str(i),x,y,['kit-'+str((i-1)//5),anchors[(i-1)//25]])
    move('plant-'+str(i),x+1,y,['part-'+str(i)])
    move('test-'+str(i),x+2,y)
   row+=(len(loose)+3)//4
   if n==5:
    move('plant-101',5,0);move('test-101',6,0)
   if n==3:
    for j in range(8):move('trunk-'+str(j),j%4,row+j//4,[anchors[[0,0,1,2,2,2,3,3][j]]])
    for t in range(4):
     for j in range(5):
      move(f'port-{t}-{j}',5+j,row+t,[anchors[t]]+([f'port-{t}-{j-1}'] if j in (1,2,4) else []))
  for k,v in q.items():
   if not k.startswith('plant-'):continue
   i=int(k[6:]);l=ls[i-1];m=ms[i-1];t=tiers[l['tier']-1]
   body=f"{m['feature']}\n\n{l['width']} × {l['height']} × {l['depth']} blocks. Facing the front, count {l['front']+1} blocks from the left. Set the controller one block above ground. Follow the StructureLib projection."
   body+=f"\n\nFit one to four {t} energy hatches, a maintenance hatch, item buses and fluid hatches in both directions"+(' and a muffler.' if l['muffler'] else '.')
   body+=f" Keep at least {l['casings']//2} shell panels. Prepare {l['cores']} cores, {l['linings']} linings, {l['frames']} frame boxes and {l['gt']} GT casings."
   if l['glass']:body+=f" Install {l['glass']} full glass blocks. Borosilicate is interchangeable."
   if l['coils']:body+=f" Use {l['coils']} matching heating coils."+(' A complete passive lining works at LV.' if t=='LV' else '')
   if m['recipes']:body+='\n\nFirst batch · '+sample(m['recipes'][0])
   v['desc']['en_US']=body
   v['desc']['uk_UA']=m['featureUk']+f"\n\n{l['width']} × {l['height']} × {l['depth']}. Контролер на другому ряду знизу, стовпець {l['front']+1} зліва. Встановіть 1–4 енерголюки {t}, вхідні й вихідні шини та рідинні люки, сервісний люк"+(" і глушник." if l['muffler'] else ".")+f" Мінімум панелей обшивки — {l['casings']//2}. Осердя — {l['cores']}, ізоляція — {l['linings']}, рами — {l['frames']}, корпуси GT — {l['gt']}, скло — {l['glass']}, котушки — {l['coils']}."
   if i<=100:
    q['part-'+str(i)]['desc']['en_US']=f"{m['feature']}\n\nAssemble two actuators for the {t} controller. Check the programmed circuit in NEI before choosing laminated stock or the soldered route. The structure also needs {l['cores']} process cores, so set a separate stock limit."
  start=max(v['y']for v in q.values())+1
  for j,r in enumerate(additions[n]['quests']):
   if r['key'].startswith('lab-'):
    pos=j//2
    x=pos%3*4;y=start+pos//3
    if n==1:
     x=12 if pos<3 else 8+(pos-3)*2
     y=4+pos if pos<3 else 7
    r.update(x=x+j%2,y=y)
   c['quests'].append(r)
 lines.extend(additions[15:])


