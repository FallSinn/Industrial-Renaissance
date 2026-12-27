from layout import root
from pathlib import Path
import json
out=root/'docs'
out.mkdir(exist_ok=True)
cat,parts,layout=[json.loads((root/f'content/{n}.json').read_text('utf8'))for n in ('catalog','fabrication','layout')]
def write(k,lines):(out/k).write_text('\n'.join(lines)+'\n','utf8')
tier=['LV','MV','HV','EV']
machines=['# 109 контролерів GTIR','','Габарити подано як ширину, висоту й глибину. Кількість обшивки враховує мінімальний комплект портів. Після неї вказано число осердь та блоків ізоляції. Додаткові верхні секції позначено знаком +. Зірочка вказує на обов’язковий глушник.','','| MTE | Тир | Назва | Розмір | Обшивка / осердя / ізоляція | Процеси |','|---|---|---|---|---|---|']
materials=['# Компоненти, суміші та рідини','','| Внутрішній ключ | Тир | Клас | EN | UK | Температура |','|---|---|---|---|---|---|']
names={}
for p in cat['items']+parts['parts']+cat['fluids']:
    f='temp'in p
    typ=('gas' if p.get('gas') else 'fluid') if f else p['kind']
    tok=('f:' if f else 'i:')+p['key']
    names[tok]=p['uk']
    materials.append(f"| {tok} | {tier[p['tier']-1]} | {typ} | {p['name']} | {p['uk']} | "+(str(p['temp'])+' K' if f else '—')+' |')
def bundle(r,a,b):
    def chance(i):
        return (" ("+str(r['chances'][i]/100)+"%)") if a=="out" and "chances"in r and r["chances"][i]<10000 else ""
    return ' + '.join([f"{n} × {names.get(k,k)}"+chance(i) for i,(k,n) in enumerate(r[a].items())]+[f"{n} мБ {names.get(k,k)}" for k,n in r[b].items()])
def formula(r):return f"| {bundle(r,'items','fluids')} | {bundle(r,'out','liquids')} | {r['eu']} | {r['ticks']} |"
head=['| Вхід | Вихід | EU/t | Такти |','|---|---|---|---|']
lines=['# Виробничі лінії','','Кількість за один цикл без модифікаторів. Для зовнішніх ресурсів наведено назви полів GT5 або ключі Minecraft. У грі звіряйте рецепти через NEI.','']
for m,l in zip(cat['machines'],layout):
    i=m['id'];names['m:'+str(i)]=m['uk']
    machines.append(f"| {l['meta']} | {tier[l['tier']-1]} | {i}. {m['name']} {'*' if l['muffler']else ''} | {l['width']}×{l['height']}×{l['depth']}{'+' if l['expandable']else ''} | {l['casings']-6-l['muffler']} / {l['cores']} / {l['linings']} | {len(m['recipes']) or 'спецрежим'} |")
    lines.extend([f"## {i}. {m['uk']}",'',m['featureUk'],'',m['feature'],''])
    if m['recipes']:lines.extend(head+[formula(r)for r in m['recipes']]+[''])
machines.extend(['','## Оригінальні блоки GT і положення контролера','','| MTE | Колонка від лівого краю | Корпуси GT | Рами | Скло | Котушки |','|---|---|---|---|---|---|'])
for l in layout:
    machines.append(f"|{l['meta']}|{l['front']+1}|{l['gt']}|{l['frames']}|{l['glass']}|{l['coils']}|")
machines.extend(['','## Одноблочні машини LV–UIV','','| ID | Назва | Рецепти | Базова схема |','|---|---|---|---|'])
for idx,m in enumerate(cat['workshops']):
    base=31320+idx*11
    machines.append(f"|{base}–{base+10}|{m['name']}|{len(m['recipes'])}|{m['pattern']}|")
    lines.extend(['## Industrial '+m['name'],'',m['description'],'']+head+[formula(r) for r in m['recipes']]+[''])
machines.extend(['','Схема верстака відповідає тиру корпуса. H — корпус, L — пластина, P — насос, S — датчик, C — схема, M — мотор, B — конвеєр, T — поршень, G — скло, W — нагрівальний дріт.'])
write('MACHINES.md',machines);write('MATERIALS.md',materials);write('LINES.md',lines)
write('ASSEMBLY.md',['# Виготовлення обладнання','','tierCircuit від 0 до 3 позначає LV, MV, HV або EV. circuit позначає номер налаштування програмованої схеми, яка залишається у слоті.','']+head+[formula(r)for r in parts['recipes']])
