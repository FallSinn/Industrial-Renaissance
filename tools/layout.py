"""Generate literal StructureLib slices (front to back, top to bottom)."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
groups=[
("Cistern","Резервуар"),("Steamworks","Паровий цех"),("Washery","Промивальня"),("Kiln","Піч"),("Foundry","Ливарня"),
("Wellhead","Гирло свердловини"),("Fractionator","Фракціонатор"),("Absorber","Абсорбер"),("Forming press","Формувальний прес"),("Reclaimer","Регенератор"),
("Vacuum column","Вакуумна колона"),("Reformer","Риформер"),("Scrubber","Скрубер"),("Annealer","Відпалювач"),("Microfactory","Мікрофабрика"),
("Coker","Коксівник"),("Autoclave","Автоклав"),("Leaching column","Колона вилуговування"),("Crystal puller","Установка росту кристалів"),("Heat network","Тепломережа")]
def design(i,mode):
    t=(i-1)//25+1
    g=(i-1)//5
    tower=i in {1,2,5,7,9,17,18,26,29,31,32,34,37,39,49,51,52,53,54,55,58,60,62,65,66,67,76,77,79,83,84,86,87,92,98}
    w=5+2*((i//3+t)%2)+(2 if t==4 and i%4==0 else 0)
    h=(6+t+i%4 if tower else 4+t//2+i%3)
    d=w if tower else 5+((3*i+t)%5)+t//2
    if i==100:w,h,d=11,7,13
    mid=w//2
    layers=[]
    for z in range(d):
        rows=[]
        for y in range(h):
            row=''
            for x in range(w):
                edge=x in (0,w-1) or z in (0,d-1)
                cap=y in (0,h-1)
                corner=x in (0,w-1) and z in (0,d-1)
                c='-'
                if cap or edge:
                    c='F'
                    if (corner and not cap) or (not cap and y==1+i%(h-2) and (x+z+i)%3!=0):c='L'
                    if tower and corner:c=' '
                    if not tower and y==0 and (x+z+i)%4==0:c='L'
                    if y==0 and x==mid and z==d//2:c='C'
                elif tower:
                    if (x==mid and z==d//2) or (y==h//2 and abs(x-mid)+abs(z-d//2)==1):c='C'
                    elif y%3==i%3 and (x==mid or z==d//2):c='L'
                else:
                    if (x==mid and y==h-2) or (z==d//2 and x in (1,w-2) and y==h-3):c='C'
                    elif x in (1,w-2) and (z+i)%3==0:c='L'
                    if i==100 and z in (4,8):c='L' if x!=mid else 'C'
                if z==0 and y==h-2 and x==mid:c='~'
                if z==d-1 and 0<x<w-1 and 0<y<h-1 and (y-1)*(w-2)+x<=7: c=chr(76 if (i>>((y-1)*(w-2)+x-1))&1 else 70)
                row+=c
            rows.append(row)
        layers.append(rows)
    flat=''.join(sum(layers,[]))
    expand=i in (1,2,5,25,31,53,76,98,99,100)
    return dict(id=i,meta=23639+i,width=w,height=h,depth=d,casings=flat.count('F'),cores=flat.count('C'),linings=flat.count('L'),
        frame=f'gtir:frame_{g}',core=f'gtir:core_{g}',lining=f'gtir:lining_{g}',part=f'gtir:drive_{i}',module=f'gtir:module_{g}',
        parallel=1 if i in (1,2,5,11,25,26,51,52,77,98,99) else 2*t+(i%3),muffler=i in (7,9,12,20,21,28,31,34,42,47,53,54,55,56,59,62,68,70,71,76,78,79,83,89,90,95),
        expandable=expand,shape=layers)
if __name__=='__main__':
    designs=[design(i+1,line.split('|')[0]) for i,line in enumerate((root/'content/machines.tsv').read_text('utf8').splitlines()) if line]
    assert len(designs)==100
    assert len(set(str(l['shape']) for l in designs))==100
    (root/'content/layout.json').write_text(json.dumps(designs,indent=1),'utf8')
