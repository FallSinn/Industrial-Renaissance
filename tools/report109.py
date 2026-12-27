from pathlib import Path
import json,zipfile
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];out=root/'release/industry';out.mkdir(exist_ok=True,parents=True)
read=lambda k:json.loads((root/'content'/(k+'.json')).read_text('utf8'))
ms=read('catalog')['machines'];ls=read('layout');shop=read('fabrication')
base=['LV','MV','HV','EV']
rows=['# GTIR · 109 промислових установок','','Паралелі вказані до модулів, обмежень люків і налаштувань. Час у тіках за базової швидкості. F/L/C — блоки обшивки, ізоляції та осердя до заміни обшивки портами. Усі три матеріали мають суфікс номера групи. Для сховищ і видобутку цикл задає Auxiliary.java.','','| ID | Машина | Тир | Ш × В × Г | Рецепти | EU/т | Паралелі | Тіки | Група · F/L/C | Функція |','|---|---|---|---|---|---|---|---|---|---|']
def span(seq):
 return str(min(seq)) if min(seq)==max(seq) else f'{min(seq)}–{max(seq)}'
disc=[]
for m,l in zip(ms,ls):
 i=m['id'];r=m['recipes'];count=len(r) if r else 'GT Assembler' if i==101 else 'прямий цикл'
 power=span([a['eu']for a in r]) if r else l.get('power') or ('≤128' if i==101 else max(1,(8,32,128,512,2048)[l['tier']]*(40 if i in (11,26,51,52,77) else 10)//100))
 ticks=span([a['ticks'] for a in r]) if r else '60' if i>101 else 'за циклом'
 rows.append(f"|{i}|{m['name']}|{base[l['tier']-1]}|{l['width']}×{l['height']}×{l['depth']}|{count}|{power}|{l['parallel']}|{ticks}|{l['group']} · {l['casings']}/{l['linings']}/{l['cores']}|{m['featureUk']}|")
 solid={(x,y,z) for z,layer in enumerate(l['shape']) for y,row in enumerate(layer) for x,c in enumerate(row) if c in 'FCLBSGH~'}
 stack=[solid.pop()]
 while stack:
  x,y,z=stack.pop()
  for nb in [(x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)]:
   if nb in solid:solid.remove(nb);stack.append(nb)
 if solid:disc.append((i,len(solid)))
print('Disconnected',disc);assert not disc
rows+=['','## Атмосферні установки','','За 20 TPS, від 50% вологості, без простоїв. Назва в колонці GT — зареєстрована назва рідини Forge.','','|Машина|GT|л/цикл|л/хв|л/год|EU/т|Тир|','|---|---|---|---|---|---|---|']
for l in ls[101:]:
 rows.append(f"|{ms[l['id']-1]['name']}|{l['gas'].lower()}|{l['rate']//20}|{l['rate']}|{60*l['rate']}|{l['power']}|{base[l['tier']-1]}|")
rows+=['','## Нові компоненти','','Ключ · назва · тир','']+[f"- {p['key']} · {p['uk']} · {base[p['tier']-1]}" for p in shop['parts'][230:]]
(out/'MACHINES.md').write_text('\n'.join(rows),'utf8')
pic=Image.new('RGB',(1248,1104),'#181d28')
d=ImageDraw.Draw(pic)
for j,i in enumerate([1,4,11,21,31,49,77,85,100,101,107,109]):
 l=ls[i-1];w,h,depth=l['width'],l['height'],l['depth']
 X=208+j%3*416;Y=163+j//3*276
 a=min(13,178/(w+depth),192/(h+(w+depth)*.5))
 def pt(x,y,z):return (X+a*(x-w/2+z-depth/2),Y+a*((x-w/2-z+depth/2)*.5+y-h/2))
 for z in reversed(range(depth)):
  for x in range(w):
   for y in reversed(range(h)):
    c=l['shape'][z][y][x]
    if c not in 'FCLBSGH~':continue
    color={'F':[(100,103,111),(91,153,183),(164,166,189),(202,148,214)][l['tier']-1],'L':(64,86,101),'C':(217,138,55),'~':(95,255,175),'B':(132,152,155),'G':(72,200,233),'S':(94,72,61),'H':(238,79,41)}[c]
    for f,k in [([(0,0,0),(1,0,0),(1,1,0),(0,1,0)],.81), ([(1,0,0),(1,0,1),(1,1,1),(1,1,0)],.56), ([(0,0,0),(1,0,0),(1,0,1),(0,0,1)],1.1)]:
     d.polygon([pt(x+u,y+v,z+b)for u,v,b in f],tuple(min(255,int(q*k))for q in color),'#232936')
 d.text((X-189,Y-151),f"{i:03}   {ms[i-1]['name']}",font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',16),fill='#e2edf3')
pic.save(out/'structures.png')
