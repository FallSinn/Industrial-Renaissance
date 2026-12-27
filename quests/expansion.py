from patch import GT,LOCALES
from lexicon import pair,TIERS
def extend(book,cat,layouts):
 chapters=book['lines'];anchors=[97,1598,770,1406];ms=cat['machines']
 for n,ch in enumerate(chapters):
  links={q['key']:q for q in ch['quests']}
  kits=[k for k in links if k.startswith('kit-')]
  for j,key in enumerate(kits):
   k=links[key];u=links[key.replace('kit','upgrade')]
   k.update(x=1+2*j,y=0);u.update(x=1+2*j,y=1)
   if j:k['req'][0]=kits[j-1]
  parts=[k for k in links if k.startswith('part-')]
  for j,key in enumerate(parts):
   i=int(key[5:]);l=layouts[i-1];m=ms[i-1]
   p=links[key];b=links['plant-'+str(i)];test=links['test-'+str(i)]
   lane=j%2;level=j//2;offset=1 if (level+n)%2 else 0
   x=1+lane*5+offset;y=3+level*3
   p.update(x=x,y=y);b.update(x=x+1,y=y+1);test.update(x=x+2,y=y+1+(n+j)%2)
   group='kit-'+str(l['group'])
   if group in links:
    p['req'][0]=group
    b['req']=[key]
   for lang in LOCALES:
    en=lang=='en_US';tip=m['feature' if en else 'featureUk'];tier=TIERS[l['tier']-1]
    dim=' × '.join(str(l[k]) for k in ['width','height','depth'])
    p['desc'][lang]=tip+'\n\n'+('Reserve two actuators. For a single controller, compare the soldered pair with a pair built from laminated stock. Use NEI to check the selected circuit before supplying power.' if en else 'Відкладіть два механізми. Порівняйте паяння пари зі складанням із шаруватих заготовок. Перед запуском звірте номер схеми в NEI.')
    counts=f"{l['casings']-6-int(l['muffler'])} / {l['cores']} / {l['linings']}"
    b['desc'][lang]=tip+'\n\n'+(f'{dim} blocks. Face the short end and centre the controller one block above the floor. Follow the hologram. With one {tier} energy hatch, fit one item bus and one fluid hatch each way, plus maintenance'+(' and a muffler' if l['muffler'] else '')+f'. Shells / cores / liners left to place — {counts}.' if en else f'{dim} блоків. Контролер ставте в центрі фасаду на один блок вище підлоги. За голограмою встановіть енерголюк {tier}, по одній шині й люку в кожен бік, сервісний люк'+(' і глушник' if l['muffler'] else '')+f'. Решта блоків у порядку обшивка / осердя / ізоляція — {counts}.')
    test['desc'][lang]=test['desc'][lang].split('\n\n',1)[-1]
  side=[q for q in links.values() if q['key'].startswith(('port-','trunk-'))]
  for j,q in enumerate(side):
   q.update(x=j%5*2,y=6+3*((len(parts)+1)//2)+j//5*2+j%2)
   if q['key'].startswith('port-') and not q['key'].endswith('-0'):
    q['req'][-1]=q['key'][:-1]+str(int(q['key'][-1])-1)
 def task(ch,key,title,desc,icon,req,needs,x,y,main=False):
  ch['quests'].append(dict(key=key,name=title,desc=desc,icon=icon,req=req,needs=needs,x=x,y=y,main=main))
 air=dict(key='atmosphere',name=pair('Atmospheric industry','Атмосферна промисловість'),desc=pair('Survey biome humidity, separate gases and test output capacity before connecting a factory.','Виміряйте вологість біому, розділіть гази й перевірте пропускну здатність перед підключенням заводу.'),icon=[GT,23791],quests=[])
 chapters.append(air)
 task(air,'survey',pair('A permanent supply','Стабільна подача'),pair('Choose a site with biome humidity of at least 50%. Weather does not change this value. All collectors need a free output hatch and continuous power.','Виберіть біом із вологістю від 50%. Дощ її не змінює. Усі установки потребують вільного вихідного люка й безперервного живлення.'),air['icon'],['guide-0'],[],0,3,True)
 for j,i in enumerate([101,108,104,103,105,106,102,109,107]):
  m=ms[i-1];l=layouts[i-1];t=l['tier'];icon=[GT,l['meta']];r=l['rate'];tier=TIERS[t-1]
  line=air if r else chapters[5];x=2+(j-1)//2*3 if r else 1;y=(1 if j%2 else 5)+(j//3)%2 if r else 33
  desc=pair(m['feature'],m['featureUk'])
  for lang in LOCALES:
   dim=' × '.join(str(l[k])for k in ('width','height','depth'))
   desc[lang]+=f" {tier} · {dim}. "+('Build from the front centre with StructureLib. Install a maintenance hatch, one power hatch, item buses and fluid hatches in both directions.' if lang=='en_US' else 'Почніть із центру фасаду за підказками StructureLib. Встановіть сервісний та енергетичний люки, шини й рідинні люки в обидва боки.')
  task(line,'plant-'+str(i),pair(m['name'],m['uk']),desc,icon,['survey' if r else 'guide-5',anchors[t-1]],[icon],x,y,True)
  check=pair(f'Isolate the receiving tank. Expect {r//20} L per 60 ticks at {l["power"]} EU/t. After twenty cycles, check for {r} L. Block the outlet and verify the next batch waits.',f'Від’єднайте споживачів. За 60 тіків очікуйте {r//20} л при {l["power"]} EU/т. Після двадцяти циклів перевірте {r} л. Перекрийте вихід і перевірте зупинку.') if r else pair('Load two batches of a low-voltage assembler recipe. Compare the time with one batch. A gantry regulator opens a third lane when power and materials suffice.','Подайте дві партії за рецептом складальника LV. Порівняйте час з однією партією. За достатньої потужності й запасів регулятор порталу відкриє третю лінію.')
  task(line,'test-'+str(i),pair('Commission · '+m['name'],'Запуск · '+m['uk']),check,icon,['plant-'+str(i)],[],x+1,y+1)
 book['bridges']=[]
 for folder,ids in [('Tier1LV',[104,108,15]),('Tier2MV',[101,103,105]),('Tier3HV',[102,109,65]),('Tier4EV',[107,76,93]),('MultiblockGoals',[101,102,107])]:
  for j,i in enumerate(ids):
   l=layouts[i-1];m=ms[i-1];icon=[GT,l['meta']];k='bridge-'+folder+'-'+str(i)
   desc=pair(m['feature'],m['featureUk'])
   for loc in LOCALES:desc[loc]+=' '+(['Reserve one free output hatch before startup. Compare the first production run with the NEI entry or the controller display.','Set up a buffer between the controller and the next workshop. Isolate its output and check that production can resume safely.','Plan a second consumer before scaling up. Count the power hatches and measure one full cycle under load.'][j] if loc=='en_US' else ['До запуску залиште вільний вихідний люк. Порівняйте перший цикл із NEI або екраном контролера.','Встановіть буфер між контролером і сусіднім цехом. Від’єднайте споживача й перевірте відновлення роботи.','Перед розширенням підготуйте другого споживача. Порахуйте енерголюки та виміряйте цикл під навантаженням.'][j])
   book['bridges'].append(dict(folder=folder,key=k,name=pair('GTIR · '+m['name'],'GTIR · '+m['uk']),desc=desc,icon=icon,req=[anchors[l['tier']-1]],needs=[icon],main=False))

