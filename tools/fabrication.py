"""Fabrication BOMs. All custom machines are bootstrapped via the pack assembler."""
import json
from layout import groups,root
tiers=['LV','MV','HV','EV']
metals=['Steel','Aluminium','StainlessSteel','Titanium']
alloys=['Bronze','Steel','Aluminium','StainlessSteel']
electric=['Copper','Copper','Gold','Aluminium']
kits=['Electric_Motor','Electric_Piston','Electric_Pump','Conveyor_Module','Robot_Arm']
stations=['Cistern yoke','Valve seat','Vapour diffuser','Steam coupler','Retort carriage','Quarry spindle','Grizzly deck','Rinse cradle','Foam baffle','Kiln trunnion','Melting pan','Ionic bridge','Pallet sled',
          'Desander','Still neck','Salt catch','Gas plenum','Sulfur basket','Chloride cell','Nitride bed','Polymer die','Casting cradle','Roller bed','Scrap chute','Settler cage',
          'Well riser','Vacuum tray','Catalyst grate','Aromatic trap','Reformer shroud','Organic condenser','Wash column','Adsorption bed','Gas nozzle','Quench cradle','Sintering boat','Laminate chuck','Etching cradle',
          'Offshore skid','Pitch splitter','Hydrocarbon bed','Lined vessel','Pressure seal','Ion channel','Earth filter','Refractory bowl','Seed holder','Bonding shoe','Thermal bank','Routing backplane']
stationUk=['Скоба цистерни','Сідло клапана','Дифузор пари','Парова муфта','Каретка реторти','Шпиндель кар’єру','Колосникова решітка','Колиска промивки','Пінна перегородка','Цапфа печі','Плавильна чаша','Іонний міст','Полозна платформа',
           'Пісковловлювач','Шийка перегінного куба','Солевловлювач','Газова камера','Сірчаний кошик','Хлоридна комірка','Нітридний шар','Полімерна фільєра','Ливарна колиска','Станина вальців','Лоток брухту','Каркас відстійника',
           'Свердловинний стояк','Вакуумна тарілка','Решітка каталізатора','Пастка ароматичних сполук','Кожух риформера','Органічний конденсатор','Промивна колона','Адсорбційний шар','Газове сопло','Гартувальна колиска','Човник спікання','Затискач ламінату','Колиска травлення',
           'Морська опора','Дільник пеку','Вуглеводневий шар','Футерована посудина','Ущільнення тиску','Іонний канал','Фільтр земель','Вогнетривка чаша','Тримач затравки','Притискний башмак','Тепловий блок','Комутаційна панель']
def generate(data):
    parts=[]; recipes=[]
    def item(key,name,uk,kind):
        parts.append(dict(key=key,name=name,uk=uk,tier=t+1,kind=kind))
    def recipe(key,n,inputs,ticks,fluid=None):
        recipes.append(dict(items=inputs,fluids=fluid or {},out={key if key.startswith('m:') else 'i:'+key:n},liquids={},ticks=ticks,eu=[24,96,384,1536][t]))
    def kit(k):return 'gt:'+kits[k]+'_'+tiers[t]
    for t in range(4):
        metal=metals[t]; alloy=alloys[t]; cable=electric[t]
        count=[13,12,13,12][t]; first=sum([13,12,13,12][:t])
        mounts=['mount_'+str(first+j) for j in range(count)]
        joints={'molten:Tin' if t<2 else 'molten:SolderingAlloy':144}
        for j,key in enumerate(mounts):
            item(key,stations[first+j],stationUk[first+j],'mount')
            # Two alternatives: bolted joints, or a brazed larger batch with foil.
            recipe(key,2,{'plate:'+metal:4,'screw:'+alloy:4,'circuit:'+str(j+1):1,'plate:'+cable:2},180+20*(j%4))
            recipe(key,4,{'plate:'+metal:7,'foil:'+cable:12,'circuit:'+str(j+1):1,'plate:'+alloy:2},300+30*(j%4),joints)
        for j in range(5):
            g=t*5+j
            for typ,en,uk in [('frame','shell','обшивка'),('lining','insulation','ізоляція'),('core','process core','робоче осердя'),('module','control module','модуль керування')]:
                item(typ+'_'+str(g),groups[g][0]+' '+en,groups[g][1]+' — '+uk,'module' if typ=='module' else 'block')
            anchor='i:'+mounts[j*2]
            recipe(f'frame_{g}',8,{anchor:1,'plate:'+metal:6,'plate:'+alloy:2},140)
            recipe(f'lining_{g}',6,{anchor:1,'minecraft:glass':4,'plate:'+alloy:4},160)
            recipe(f'core_{g}',2,{'i:'+mounts[j*2+1]:1,'i:frame_'+str(g):1,kit(j):1,'plate:'+cable:4},240)
            recipe(f'module_{g}',1,{'i:core_'+str(g):2,'i:lining_'+str(g):2,kit(4):1,'gt:Hull_'+tiers[t]:1,'tierCircuit:'+str(t):2},480,joints)
        for j in range(25):
            i=t*25+j+1; g=(i-1)//5
            m=data['machines'][i-1]; key='drive_'+str(i)
            item(key,m['name']+' · actuator',m['uk']+' · виконавчий механізм','actuator')
            k={'rotary':0,'chemical':2,'pressure':1,'filter':3,'settling':3,'heat':0,'cooling':2,'catalyst':4,'vacuum':2}[m['mode']]
            mount='i:'+mounts[j*count//25]
            recipe(key,1,{mount:2,kit(k):2,'tierCircuit:'+str(t):1,'circuit:'+str(j%5+14):1},260+20*(j%5))
            # Late bulk retrofit path for the same actuator. The central core replaces a pair of loose mounting parts.
            inp={mount:3,kit(k):3,'tierCircuit:'+str(t):2,'circuit:'+str(j%5+20):1,'i:core_'+str(g):1}
            recipe(key,2,inp,360+20*(j%5),joints)
            recipe('m:'+str(i),1,{'i:'+key:2,'i:core_'+str(g):2,'i:lining_'+str(g):4,'gt:Hull_'+tiers[t]:1,'tierCircuit:'+str(t):4,kit(0):2},600+100*t,joints)
    assert len(parts)==230 and len(recipes)==480
    return dict(parts=parts,recipes=recipes)
if __name__=='__main__':
    v=generate(json.loads((root/'content/catalog.json').read_text('utf8')))
    (root/'content/fabrication.json').write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
