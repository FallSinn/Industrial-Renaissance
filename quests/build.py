"""Compile the bilingual GTIR quest overlay and native BetterQuesting translations."""
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

from patch import ROOT, GT, LOCALES, read, dump, validate, uid, encoded
from lexicon import Labels, TIERS, pair, dictionary

CONTENT = ROOT.parent / 'content'
BASE = 23740
ANCHORS = [97, 1598, 770, 1406]
AUX = {1, 2, 5, 11, 25, 26, 51, 52, 77, 98, 99}
MODES = dictionary("""
heat|Run consecutive batches to build heat. Idle time reduces the attainable parallel count.|Послідовні цикли накопичують тепло. Простій зменшує доступну паралельність.
pressure|The pressure bonus builds over completed runs. Keep feed steady to hold the extra capacity.|Тиск зростає після завершення циклів. Підтримуйте сталу подачу, щоб зберегти додаткову продуктивність.
vacuum|Sustained operation improves vacuum conditioning. Compare the first run with a later one.|Безперервна робота покращує вакуум. Порівняйте перший цикл із наступними.
rotary|The drive builds momentum with completed cycles. Supply whole batches before starting the line.|Привід набирає обертів із завершенням циклів. Перед запуском підготуйте цілі партії.
filter|Additional output buses raise the filtration limit. Keep space for every solid residue.|Додаткові вихідні шини підвищують межу фільтрації. Залиште місце для всіх твердих залишків.
cooling|More input hatches raise cooling capacity. Check the warm return before adding a parallel batch.|Додаткові вхідні люки підвищують межу охолодження. Перед паралельним запуском перевірте відведення нагрітої рідини.
settling|Output hatches limit simultaneous settling. Reserve distinct outlets for different liquids.|Кількість вихідних люків обмежує одночасне відстоювання. Виділіть окремі виходи для різних рідин.
chemical|Input hatches limit simultaneous charges. Separate incompatible feeds and check the exact recipe amounts.|Кількість вхідних люків обмежує одночасне завантаження. Розділіть потоки й звірте точні кількості з рецептом.
catalyst|Input buses limit simultaneous charges. Replenish catalysts and route used material separately.|Кількість вхідних шин обмежує одночасне завантаження. Поповнюйте каталізатори й відводьте відпрацьований матеріал окремо.
""")

NOTES = [
    pair('The LV workshop also builds GTIR actuator pairs. Start with the wood processing complex and mixing station to supply wicks, or use the paper route for a smaller water installation.',
         'У майстерні LV також складають пари механізмів GTIR. Для ґнотів почніть із деревообробки та змішування або використайте рецепт із папером для меншої водозбірної установки.'),
    pair('GTIR offers three ways into oil processing. Compare well output against sand washing and shale retorting. Plan separate destinations for brine and gas before committing to a tower.',
         'GTIR пропонує три шляхи до переробки нафти. Порівняйте видобуток зі свердловини з промиванням піску й переробкою сланцю. Заплануйте виходи розсолу й газу до побудови колони.'),
    pair('An HV workshop can add vacuum refining and catalyst regeneration. Keep spent pellets from the MV line and compare hydrogen demand between cracking routes.',
         'Майстерня HV відкриває вакуумну перегонку та відновлення каталізаторів. Зберігайте відпрацьовані гранули з лінії MV та зіставляйте витрату водню для різних видів крекінгу.'),
    pair('Before duplicating a refinery, compare the GTIR integrated route with individual towers. Check the remaining blast furnace and cleanroom steps for each advanced material in NEI.',
         'Перш ніж дублювати нафтопереробний завод, порівняйте інтегрований маршрут GTIR з окремими колонами. Для кожного складного матеріалу перевірте в NEI решту етапів у доменній печі та чистій кімнаті.')
]


def rows(filename):
    for line in (ROOT / filename).read_text('utf-8-sig').splitlines():
        if line and not line.startswith('#'):
            yield line.split('|')


def add(chapter, key, name, desc, icon, req, needs, x, y, main=False):
    chapter['quests'].append(dict(key=key, name=name, desc=desc, icon=icon, req=req, needs=needs,
                                  x=x, y=y, main=main))


def build():
    cat = read(CONTENT / 'catalog.json')
    shop = read(CONTENT / 'fabrication.json')
    layouts = {s['id']: s for s in read(CONTENT / 'layout.json')[:100]}
    machines = {s['id']: s for s in cat['machines'][:100]}
    labels = Labels(cat, shop)
    examples = {int(k): pair(en, uk) for file in ('commission.tsv', 'commission_hv.tsv') for k, en, uk in rows(file)}
    if set(machines) != set(examples) or set(machines) != set(layouts):
        raise ValueError('Layout, machine and exercise IDs must match')
    assembly = defaultdict(list)
    for recipe in shop['recipes']:
        for token in recipe['out']:
            assembly[token].append(recipe)
    chapters = []
    assignments = {}
    order = []
    for idx, (en, uk, den, duk, ids) in enumerate(rows('chapters.tsv')):
        members = [] if ids == '-' else list(map(int, ids.split()))
        for index, mid in enumerate(members, 1):
            if mid in assignments:
                raise ValueError(f'Machine in two chapters: {mid}')
            assignments[mid] = (idx, index)
        order.append(members)
        page = dict(key=f'chapter-{idx}', name=pair(en, uk), desc=pair(den, duk),
                    icon=[GT, layouts[members[0] if members else 24]['meta']], quests=[])
        chapters.append(page)
        title = pair('Workshop orientation', 'Знайомство з майстернею') if not idx else pair(
            f'Plan · {en}', f'План · {uk}')
        introduction = pair(
            den + '\n\nMark this step after choosing your first supply line and a destination for its surplus.',
            duk + '\n\nПозначте крок, коли виберете першу лінію подачі й місце для її надлишків.')
        add(page, f'guide-{idx}', title, introduction, page['icon'], ['guide-0'] if idx else [], [], 0, 0, True)
    if set(assignments) != set(machines):
        raise ValueError('Every machine must have one chapter')

    # Shared machine families each have a small materials sample and an independent upgrade.
    for group in range(20):
        family = range(group * 5 + 1, group * 5 + 6)
        idx = Counter(assignments[n][0] for n in family).most_common(1)[0][0]
        y = min(assignments[n][1] for n in family if assignments[n][0] == idx)
        layout = layouts[family.start]
        tier = group // 5
        desc, upgrade = {}, {}
        for loc in LOCALES:
            products = [labels.get(layout[p], loc) for p in ('frame', 'core', 'lining')]
            eq = '\n'.join('• ' + labels.machines[n][loc] for n in family)
            count = sum(layouts[n]['cores'] for n in family)
            description = pair(
                f'Keep one of each block in inventory for inspection before building. The five designs share these blocks. Building all five would require {count} process cores in their structures.',
                f'Перед монтажем тримайте в інвентарі по одному блоку кожного типу для перевірки. П’ять споруд використовують спільні блоки. На всі п’ять конструкцій потрібно {count} робочих осердь.')
            desc[loc] = description[loc] + '\n\n' + '\n'.join(products) + '\n\n' + eq
            recipe = labels.recipe(assembly['i:' + layout['module'].split(':')[1]][0], loc)
            upgrade[loc] = pair(
                f'Put the matching module in the controller slot. On process machines it raises the nominal parallel limit by {tier+1} and shortens recipe time. Check power, operating conditions and free outlets before expecting additional throughput.',
                f'Покладіть відповідний модуль у слот контролера. У технологічних машинах він підвищує номінальну межу паралельності на {tier+1} та скорочує тривалість циклу. Перевірте живлення, режим і вільні виходи.')[loc] + '\n\n' + recipe + '\n\n' + eq
        add(chapters[idx], f'kit-{group}', labels.names[f'core_{group}'], desc, [layout['core']],
            [f'guide-{idx}', ANCHORS[tier]], [[layout[k]] for k in ('core', 'lining', 'frame')], 1, y)
        add(chapters[idx], f'upgrade-{group}', labels.names[f'module_{group}'], upgrade, [layout['module']],
            [f'kit-{group}'], [[layout['module']]], 0, y)

    for mid, machine in machines.items():
        idx, row = assignments[mid]
        l = layouts[mid]
        tier = (mid - 1) // 25
        group = (mid - 1) // 5
        short = TIERS[tier]
        drive = l['part'].replace('gtir:', 'i:')
        controller = assembly[f'm:{mid}'][0]
        amount = controller['items'][drive]
        test_icon = [GT, l['meta']]
        detect = []
        if machine['recipes']:
            sample = machine['recipes'][0]
            for item, n in sample['out'].items():
                if item.startswith('i:') or item.startswith('minecraft:'):
                    test_icon = [item.replace('i:', 'gtir:'), 0]
                    detect = [test_icon + [n]]
                    break
        elif mid not in AUX:
            raise ValueError(f'Missing recipes for {mid}')
        plans, builds, checks = {}, {}, {}
        for loc in LOCALES:
            name = labels.machines[mid][loc]
            feature = machine.get('feature' if loc == 'en_US' else 'featureUk') or ''
            plans[loc] = (feature + '\n\n' if feature else '') + pair(
                f'Before building {name}, compare the two assembler options. Keep {amount} actuators together for the controller. The first option saves a process core. The batch option uses solder and a core to reduce the number of assembly runs.',
                f'Об’єкт — {name}. Порівняйте два рецепти складальника. Відкладіть механізми для контролера в кількості {amount} шт. Перший варіант заощаджує осердя. Парна збірка потребує припою та осердя й скорочує кількість запусків.')[loc]
            plans[loc] += '\n\n' + '\n\n'.join(labels.recipe(r, loc) for r in assembly[drive])
            ext = pair(' Leave space above for extra sections.', ' Залиште місце зверху для додаткових секцій.')[loc] if l['expandable'] else ''
            muffler = pair(' and a muffler', ' і глушник')[loc] if l['muffler'] else ''
            dim = ' × '.join(map(str, (l['width'], l['height'], l['depth'])))
            material = '\n'.join(f"{qty}× " + labels.get(l[key], loc) for key, qty in
                                 [('frame', l['casings'] - 6 - int(l['muffler'])), ('core', l['cores']), ('lining', l['linings'])])
            builds[loc] = pair(
                f'{dim} blocks (width × height × depth). Centre the controller on the front, second row from the bottom. Use the StructureLib hints for the interior.{ext}\n\nMinimum port set and corresponding block counts below. Replace shell positions with one item bus and one fluid hatch in each direction, one maintenance hatch, one {short} energy hatch{muffler}. Up to four energy hatches, all {short}. Leave at least {l["casings"]//2} shell blocks.',
                f'{dim} блоків (ширина × висота × глибина). Контролер у центрі передньої грані, другий ряд знизу. Для внутрішніх блоків використовуйте підказки StructureLib.{ext}\n\nНижче наведено кількість блоків за мінімального набору портів. Замість обшивки встановіть по одній шині предметів і люку рідин на вхід та вихід, один сервісний люк, один енергетичний люк {short}{muffler}. Дозволено до чотирьох енергетичних люків лише {short}. Залиште щонайменше {l["casings"]//2} блоків обшивки.')[loc]
            builds[loc] += '\n' + material + '\n\n' + labels.recipe(controller, loc)
            checks[loc] = name + '\n\n' + examples[mid][loc]
            if machine['recipes']:
                n = len(machine['recipes'][0]['liquids'])
                checks[loc] += '\n\n' + pair(
                    f'Example at base settings, one operation. Provide {n} separate fluid outlets for this recipe.' if n else 'Example at base settings, one operation. Reserve space on the output bus.',
                    f'Приклад одного циклу за базових налаштувань. Окремих виходів рідин для цього рецепта потрібно {n}.' if n else 'Приклад одного циклу за базових налаштувань. Залиште місце на вихідній шині.')[loc]
                checks[loc] += '\n' + labels.recipe(sample, loc)
                checks[loc] += '\n\n' + pair(
                    f'Base parallel ceiling {l["parallel"]}. Power and the smaller of the two port groups can reduce it. ',
                    f'Базова межа паралельності — {l["parallel"]}. Її можуть знизити доступна потужність і менша з двох груп портів. ')[loc] + MODES[machine['mode']][loc]
                if mid == 3:
                    checks[loc] += pair(' The collector needs open sky.', ' Збирач потребує відкритого неба.')[loc]
            elif mid in (11, 26, 51, 52, 77):
                checks[loc] += '\n\n' + pair(
                    'Supply water and energy. Output depends on the site. Test the location before building permanent storage.',
                    'Подайте воду й енергію. Вихід залежить від місцевості. Перевірте ділянку перед спорудженням постійного сховища.')[loc]
            checks[loc] += '\n\n' + (pair(
                'For detection, carry the indicated output sample. The measurements are yours to verify.',
                'Для перевірки візьміть указаний зразок продукту до інвентарю. Вимірювання перевірте самостійно.') if detect else pair(
                'Tick the box after completing the test. This is a manual check.',
                'Позначте завдання після завершення випробування. Це ручна перевірка.'))[loc]
        page = chapters[idx]
        add(page, f'part-{mid}', labels.names[drive[2:]], plans, [l['part']],
            [f'guide-{idx}', ANCHORS[tier]], [[l['part'], 0, amount]], 2, row)
        add(page, f'plant-{mid}', labels.machines[mid], builds, [GT, l['meta']],
            [f'part-{mid}', f'kit-{group}'], [[GT, l['meta']]], 3, row, True)
        add(page, f'test-{mid}', pair('Trial · ' + machine['name'], 'Випробування · ' + machine['uk']),
            checks, test_icon, [f'plant-{mid}'], detect, 4, row)
    logistics(chapters)
    result = dict(version=1, lines=chapters, notes=[
        dict(id=qid, meta=211+i, text=NOTES[i]) for i, qid in enumerate(ANCHORS)])
    from expansion import extend
    extend(result,cat,read(CONTENT / 'layout.json'))
    from industrial import run
    run(result,cat,read(CONTENT / 'layout.json'))
    validate(result)
    return result


def logistics(chapters):
    page=chapters[3]
    first=max(q['y'] for q in page['quests'])+2
    for idx,(level,en,uk,temp,desc,duk) in enumerate(rows('logistics.tsv')):
        tier=int(level)-1
        item=[GT,BASE+idx]
        add(page, f'trunk-{idx}',pair(en,uk),pair(
            f'{TIERS[tier]} · {temp} K maximum. '+desc,
            f'{TIERS[tier]} · До {temp} К. '+duk),item,['guide-3',ANCHORS[tier]],[item],idx%4,first+idx//4)
    for t,name in enumerate(TIERS):
        a=BASE+8+t*6
        b=BASE+32+t*4
        for j,(label,ua,en,uk) in enumerate([
          ('Pump and regulator','Насос і регулятор','Fit a pump at the source and a regulator before the receiver. Select a lower rate and watch the tank fill for one minute.','Поставте насос біля джерела, а регулятор перед приймачем. Зменште витрату й спостерігайте за наповненням бака протягом хвилини.'),
          ('Branch isolation','Відокремлення гілок','Split a line at the manifold, then filter a branch. Try a mismatched fluid before connecting valuable feedstock.','Розгалузьте лінію розподільником і поставте фільтр. Перевірте його невідповідною рідиною до під’єднання цінної сировини.'),
          ('Valve and meter','Клапан і лічильник','Compare the meter with the change in tank level. Toggle the valve and wait for the downstream pipe to empty before taking a second reading.','Зіставте покази лічильника зі зміною рівня в баку. Перемкніть клапан і зачекайте, доки спорожніє вихідна ділянка.'),
          ('Fluid ports','Рідинні порти','Replace two shell blocks with matched hatches and test both directions. Leave independent outputs for products that must stay separate.','Замініть два блоки обшивки парою люків і перевірте обидва напрямки. Передбачте незалежні виходи для несумісних продуктів.'),
          ('Item ports','Шини предметів','Fit an input and an output bus. Test a full batch with a blocked destination, then reopen it and count the recovered items.','Встановіть вхідну й вихідну шини. Заблокуйте вихід під час перевірки цілої партії, відновіть відведення й перерахуйте предмети.')]):
            id=a+j*2 if j<3 else b+(j-3)*2
            item=[GT,id]
            add(page,f'port-{t}-{j}',pair(name+' · '+label,name+' · '+ua),pair(en,uk),item,
                [ANCHORS[t],f'trunk-{[0,0,3,6][t]}'],[item,[GT,id+1]],j,first+3+t)

if __name__=='__main__':
    book=build()
    (ROOT/'payload.json').write_bytes(dump(book))
    (ROOT/'lang').mkdir(exist_ok=True)
    for lang in LOCALES:
        strings=[]
        for chapter in book['lines']:
            for row in [chapter]+chapter['quests']:
                kind='questline' if row is chapter else 'quest'
                for field in ('name','desc'):
                    value=row[field][lang].replace('\n\n','   ◆   ').replace('\n','  ·  ')
                    strings.append('betterquesting.'+kind+'.'+encoded(uid(row['key'])).rstrip('=')+'.'+field+'='+value)
        (ROOT/'lang'/(lang+'.lang')).write_text('\n'.join(strings)+'\n',encoding='utf8')
    with ZipFile(ROOT/'gtir-quests.zip','w',compression=ZIP_DEFLATED) as z:
        for file in ('patch.py','payload.json','README.md','upgrade.py'):
            if (ROOT/file).exists():z.write(ROOT/file,file)
    print(sum(len(c['quests']) for c in book['lines']),'quests in',len(book['lines']),'chapters')
