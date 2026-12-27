"""Material and equipment names for displayed recipe examples."""
from patch import LOCALES

TIERS = ('LV', 'MV', 'HV', 'EV')


def pair(en, uk):
    return dict(zip(LOCALES, (en, uk)))


def dictionary(table):
    return {k: pair(en, uk) for k, en, uk in (r.split('|') for r in table.strip().splitlines())}


WORD = dictionary("""
Electric_Motor|Electric motor|Електродвигун
Conveyor_Module|Conveyor|Конвеєр
Electric_Piston|Electric piston|Електричний поршень
Electric_Pump|Electric pump|Електричний насос
Robot_Arm|Robot arm|Роботизований маніпулятор
Hull|Hull|Корпус
IC2_Resin|Sticky resin|Липка смола
Circuit_Parts_Resistor|Resistor|Резистор
Air|Air|Повітря
Water|Water|Вода
Steam|Steam|Пара
Chlorine|Chlorine|Хлор
Ethane|Ethane|Етан
Ethylene|Ethylene|Етилен
Gas|Refinery gas|Нафтовий газ
Hydrogen|Hydrogen|Водень
Methane|Methane|Метан
NaturalGas|Natural gas|Природний газ
Nitrogen|Nitrogen|Азот
Oil|Oil|Нафта
Oxygen|Oxygen|Кисень
SaltWater|Salt water|Солона вода
SulfuricGas|Sulfuric gas|Сірчистий газ
SulfuricLightFuel|Sulfuric light fuel|Сірчисте легке паливо
SulfuricNaphtha|Sulfuric naphtha|Сірчиста нафта-розчинник
WoodVinegar|Wood vinegar|Деревний оцет
Gold|Gold|Золото
Coal|Coal|Кам’яне вугілля
Magnetite|Magnetite|Магнетит
Ash|Ash|Попіл
Iron|Iron|Залізо
RubberRaw|Raw rubber|Сира гума
SodiumHydroxide|Sodium hydroxide|Гідроксид натрію
Sulfur|Sulfur|Сірка
Wood|Wood|Деревина
Chalcopyrite|Chalcopyrite|Халькопірит
Aluminium|Aluminium|Алюміній
Copper|Copper|Мідь
Charcoal|Charcoal|Деревне вугілля
brick|Brick|Цеглина
clay_ball|Clay ball|Грудка глини
cobblestone|Cobblestone|Кругляк
glass|Glass|Скло
gravel|Gravel|Гравій
log|Oak log|Дубова колода
planks|Oak planks|Дубові дошки
string|String|Нитка
SolderingAlloy|Soldering alloy|Припій
Tin|Tin|Олово
Oilsands|Oil sand|Нафтоносний пісок
Bronze|Bronze|Бронза
Polyethylene|Polyethylene|Поліетилен
StainlessSteel|Stainless steel|Нержавіюча сталь
Steel|Steel|Сталь
Titanium|Titanium|Титан
LightFuel|Light fuel|Легке паливо
Naphtha|Naphtha|Лігроїн
HydricSulfide|Hydrogen sulfide|Сірководень
Carbon|Carbon|Вуглець
Methanol|Methanol|Метанол
Benzene|Benzene|Бензен
Styrene|Styrene|Стирен
SulfuricAcid|Sulfuric acid|Сірчана кислота
LiquidNitrogen|Liquid nitrogen|Рідкий азот
AnnealedCopper|Annealed copper|Відпалена мідь
Glue|Glue|Клей
paper|Paper|Папір
crushed|Crushed ore|Подрібнена руда
crushedPurified|Washed ore|Промита руда
dust|Dust|Пил
dustTiny|Tiny dust|Крихітна купка пилу
foil|Foil|Фольга
gem|Gem|Самоцвіт
ingot|Ingot|Злиток
molten|Melt|Розплав
ore|Ore|Руда
pipeSmall|Small pipe|Мала труба
plate|Plate|Пластина
screw|Screw|Гвинт
wireGt01|Single wire|Одинарний дріт
stick|Rod|Стрижень
wireFine|Fine wire|Тонкий дріт
HeavyFuel|Heavy fuel|Важке паливо
Polytetrafluoroethylene|PTFE|ПТФЕ
Chloroform|Chloroform|Хлороформ
HydrofluoricAcid|Hydrofluoric acid|Плавикова кислота
Tetrafluoroethylene|Tetrafluoroethylene|Тетрафторетилен
HydrochloricAcid|Hydrochloric acid|Соляна кислота
CarbonDioxide|Carbon dioxide|Вуглекислий газ
sand|Sand|Пісок
Deuterium|Deuterium|Дейтерій
Bastnasite|Bastnäsite|Бастнезит
Cooperite|Cooperite|Куперит
Ilmenite|Ilmenite|Ільменіт
IlmeniteSlag|Ilmenite slag|Ільменітовий шлак
Scheelite|Scheelite|Шеєліт
Trichlorosilane|Trichlorosilane|Трихлорсилан
SiliconSG|Solar-grade silicon|Кремній сонячної якості
Quicklime|Quicklime|Негашене вапно
Acetone|Acetone|Ацетон
Lubricant|Lubricant|Мастило
IronIIIChloride|Iron(III) chloride|Хлорид заліза(III)
Circuit_Board_Plastic_Advanced|Advanced plastic circuit board|Удосконалена пластикова плата
Circuit_Silicon_Wafer|Silicon wafer|Кремнієва пластина
Circuit_Silicon_Ingot|Silicon boule|Злиток кремнію
""")


class Labels:
    def __init__(self, catalog, workshop):
        self.names = {r['key']: pair(r['name'], r['uk'])
                      for r in catalog['items'] + catalog['fluids'] + workshop['parts']}
        self.machines = {r['id']: pair(r['name'], r['uk']) for r in catalog['machines']}

    def get(self, token, lang):
        left, _, right = token.partition(':')
        if left in ('i', 'f', 'gtir'):
            return self.names[right][lang]
        if left == 'm':
            return self.machines[int(right)][lang]
        if left == 'circuit':
            return pair('Programmed circuit', 'Програмована схема')[lang] + ' ' + right
        if left == 'tierCircuit':
            return pair('Circuit', 'Схема')[lang] + ' ' + TIERS[int(right)]
        if left == 'gt':
            if right[-2:] in TIERS:
                return WORD[right[:-3]][lang] + ' ' + right[-2:]
            return WORD[right][lang]
        if not right:
            return WORD[left][lang]
        if left in ('minecraft', 'raw') or token in ('ore:Oilsands', 'gem:Charcoal'):
            return WORD[right][lang]
        return WORD[left][lang] + ' (' + WORD[right][lang] + ')'

    def recipe(self, r, lang):
        def bundle(items, fluids):
            parts = []
            for k, n in r[items].items():
                name = self.get(k, lang)
                parts.append(name if k.startswith('circuit:') else f'{n}× {name}')
            unit = 'mB' if lang == 'en_US' else 'мВ'
            for k, n in r[fluids].items():
                parts.append(f'{n} {unit} ' + self.get(k, lang))
            return ' + '.join(parts)
        seconds = format(r['ticks'] / 20, 'g')
        power = f"{r['eu']} EU/t · {seconds} " + pair('s', 'с')[lang]
        return f"{bundle('items', 'fluids')} → {bundle('out', 'liquids')}\n{power}"
