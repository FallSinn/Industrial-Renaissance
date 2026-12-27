"""Generate native GTIR textures and localization."""
from sprites32 import generate
import json
from layout import root
out=root/'src/main/resources/assets/gtir'
cat,shop=[json.loads((root/f'content/{k}.json').read_text('utf8')) for k in ('catalog','fabrication')]
for path in ['lang','textures/blocks','textures/items']:(out/path).mkdir(parents=True,exist_ok=True)
generate(cat,shop)
modes={'settling':('Settling','Відстоювання'),'rotary':('Rotary drive','Роторний привід'),'pressure':('Compression','Стиснення'),'heat':('Heating','Нагрівання'),'cooling':('Cooling','Охолодження'),'chemical':('Reaction','Реакція'),'catalyst':('Catalysis','Каталіз'),'vacuum':('Vacuum','Вакуум'),'filter':('Filtration','Фільтрація')}
modes.update(assembly=('Assembly','Складання'),atmosphere=('Atmospheric collection','Атмосферний збір'))
texts="""rule.assembly|Use MV energy hatches and separate input buses for independent feeds.|Встановіть енерголюки MV й окремі шини для різних потоків.
rule.atmosphere|The controller checks biome humidity, not current weather.|Контролер перевіряє вологість біому незалежно від погоди.
ui.humidity|Humidity % (min 50)|Вологість % (мін. 50)
ui.batch|L per 60 ticks|Л за 60 тіків
ui.rate|L/min at 20 TPS|Л/хв за 20 TPS
upgrade|Slot upgrade|Модуль у слот
limit|Base parallel limit|Базова межа паралельності
wrongtier|Check energy hatch tier|Перевірте рівень енергетичних люків
structure.shell|Any shell panel|На обшивці
structure.front|Front centre, second row up|Центр спереду, другий ряд знизу
structure.bank|1–4 banks above centre. Use 2–5 hint items.|1–4 секції над центром. Для підказки візьміть 2–5 предметів.
structure.ports|One bus and one fluid hatch each way|Для кожного напрямку потрібні шина та рідинний люк
ui.parallel|Parallel|Паралельно
ui.eu|EU/t|EU/т
ui.banks|Banks|Секції
ui.stored|In store|Запас
ui.capacity|Per channel|На канал
ui.pressure|kPa|кПа
ui.channel|Channel|Канал
ui.cursor|Site index|Індекс ділянки
ui.fluids|Feed mB at start|мВ на старті
ui.reagent|Reagents at start|Реагенти на старті
ui.heat|K|К
ui.cooling|Coolant ports|Люки охолодження
ui.rpm|RPM|об/хв
rule.heat|Continuous operation raises furnace temperature.|Безперервна робота нагріває піч.
rule.pressure|Consecutive cycles raise working pressure.|Тиск зростає з кожним циклом.
rule.rotary|Continuous operation increases shaft speed.|Безперервна робота прискорює вал.
rule.vacuum|Run continuously to lower chamber pressure.|Тривала робота знижує тиск у камері.
rule.cooling|Add feed hatches for cooling capacity.|Додайте вхідні люки для охолодження.
rule.catalyst|Add input buses to increase parallel capacity.|Вхідні шини підвищують межу паралельності.
rule.chemical|Add feed hatches for more charges.|Додаткові вхідні люки збільшують завантаження.
rule.filter|Add output buses for solid residues.|Додайте вихідні шини для твердих залишків.
rule.settling|Add output hatches for more separation lanes.|Додайте вихідні люки для розділених фракцій."""
for j,lang in enumerate(('en_US','uk_UA')):
    data={'gtir.'+row.split('|')[0]:row.split('|')[j+1] for row in texts.splitlines()}
    data['GT5U.gui.text.recipe_result.gtir_dry']=['Biome humidity below 50%', 'Вологість біому нижча за 50%'][j]
    for k,n in modes.items():data['gtir.mode.'+k]=n[j]
    name=['name','uk'][j]
    for l in cat['workshops']:
        data['gtir.line.'+l['key']]=l['name']
        for t,v in enumerate('LV MV HV EV IV LuV ZPM UV UHV UEV UIV'.split(),1):
            data['gt.blockmachines.gtir.'+l['key']+'.'+str(t)+'.name']=v+' Industrial '+l['name']
    for m in cat['machines']:
        n=str(m['id'])
        data['gt.blockmachines.gtir.machine.'+n+'.name']=m[name]
        data['gtir.recipe.'+n]=m[name]
        data['gtir.tip.'+n]=m[['feature','featureUk'][j]]
    for p in shop['parts']+cat['items']:
        data[('tile' if p['kind']=='block' else 'item')+'.gtir.'+p['key']+'.name']=p[name]
    for p in cat['fluids']:data['fluid.gtir.'+p['key']]=p[name]
    text=''.join(f'{k}={v}\n' for k,v in data.items())
    for folder in ['logistics','quests/lang']:text+='\n'+(root/folder/(lang+'.lang')).read_text('utf-8-sig')
    (out/'lang'/(lang+'.lang')).write_text(text,'utf8')
print('Generated',len(list(out.rglob('*.png'))),'sprites plus logistics decals')
