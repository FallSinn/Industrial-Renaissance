"""Build the two GTIR logistics language fragments and original 32×32 transparent pipe badges."""
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
TIERS = ('lv', 'mv', 'hv', 'ev')
# Each 5×5 pictogram is authored as five binary rows, displayed on the pipe wall.
LINES = [
    ('bulk', 'Bulk liquid trunk', 'Магістраль для рідин',
     'Rejects gases. Use a separate return for vapour.',
     'Не пропускає гази. Для пари прокладіть зворотну лінію.', '5cc8fb', [4, 4, 14, 31, 14]),
    ('steam', 'Insulated steam main', 'Ізольований паропровід',
     'Steam only. The outer jacket shields players from heat.',
     'Лише пара. Ізоляція захищає гравця від опіків.', 'eeeeed', [10, 20, 10, 0, 31]),
    ('gas', 'Sealed gas main', 'Герметичний газопровід',
     'Admits fluids flagged as gaseous by Forge.',
     'Пропускає лише речовини, які Forge розпізнає як гази.', 'a6ed83', [2, 16, 5, 2, 16]),
    ('hot', 'Refractory transfer line', 'Вогнетривкий трубопровід',
     'Insulated jacket. Use for hot process streams.',
     'Ізольована оболонка для гарячих технологічних потоків.', 'ff9447', [4, 6, 23, 31, 14]),
    ('cryo', 'Vacuum-jacketed transfer line', 'Трубопровід із вакуумною ізоляцією',
     'Cold streams only. The outer jacket shields players from frost.',
     'Лише холодні потоки. Ізоляція захищає гравця від обморожень.', '9bfcff', [21, 14, 31, 14, 21]),
    ('chemical', 'PTFE-lined chemical main', 'Хімічна магістраль із покриттям із ПТФЕ',
     'Gas-tight lining. Rejects hot batches before they enter.',
     'Газонепроникне покриття. Гарячі партії залишаються на вході.', 'f8eb70', [14, 10, 10, 17, 31]),
    ('pressure', 'Reinforced pressure main', 'Посилена напірна магістраль',
     'Single channel for high-volume transfers.',
     'Один канал для перекачування великих обсягів.', 'efa8ff', [4, 14, 21, 4, 31]),
    ('multi', 'Four-channel service trunk', 'Чотириканальний трубопровід',
     'Four isolated channels with independent intake quotas.',
     'Чотири окремі канали з незалежними лімітами подачі.', 'c4d4ff', [27, 27, 0, 27, 27]),
    ('pump', 'Industrial suction pump', 'Промисловий всмоктувальний насос',
     'Use a screwdriver to set the intake face. Defaults to the bottom.',
     'Викруткою виберіть бік забору. Початково забір знизу.', '64e5ed', [14, 19, 21, 25, 14]),
    ('regulator', 'Metering regulator', 'Регулятор витрати',
     'Use a screwdriver to halve intake per second, down to 1/64 of nominal flow.',
     'Викрутка вдвічі зменшує подачу за секунду аж до 1/64 номіналу.', 'b4e66e', [10, 30, 10, 15, 10]),
    ('manifold', 'Branch distributor', 'Розподільний колектор',
     'Use a screwdriver to set one inlet. Connected outlets share each pulse.',
     'Викруткою виберіть єдиний вхід. Потік ділиться між під’єднаними виходами.', 'e8c674', [21, 21, 31, 4, 4]),
    ('filter', 'Sample filter', 'Фільтр за зразком',
     'Learns the first fluid. Right-click with a filled cell to set. Clear with a screwdriver.',
     'Запам’ятовує першу рідину. ПКМ із повною капсулою змінює зразок. Викрутка скидає його.', '9aefaa', [31, 17, 14, 4, 4]),
    ('valve', 'Redstone isolation valve', 'Відсічний клапан із керуванням редстоуном',
     'Opens on a redstone signal. Use a screwdriver to reverse.',
     'Відкривається за сигналом редстоуну. Викрутка змінює логіку на протилежну.', 'ff756c', [17, 27, 31, 27, 17]),
    ('meter', 'Throughput meter', 'Витратомір',
     'Right-click to read the last 20 ticks of intake. A screwdriver resets the total.',
     'ПКМ показує подачу за минулі 20 тактів. Викрутка обнуляє лічильник.', '73ffbb', [14, 17, 21, 21, 31]),
]
PORTS = [
    ('intake', 'Buffer input hatch', 'Буферний вхідний люк'),
    ('outlet', 'Buffer output hatch', 'Буферний вихідний люк'),
    ('interlock', 'Interlocked input bus', 'Вхідна шина з блокуванням'),
    ('dispatch', 'Dispatch output bus', 'Вихідна шина з дозволом відправлення'),
]
EXTRA = [
    ('port.interlock', 'A redstone signal blocks automatic insertion.',
     'Сигнал редстоуну блокує автоматичне завантаження.'),
    ('port.dispatch', 'Automatic extraction and ejection require a redstone signal.',
     'Для автоматичного вилучення та вивантаження потрібен сигнал редстоуну.'),
    ('pipe.status', 'Stored %s of %s L', 'Запас %s із %s л'),
    ('pipe.fluid', '%s × %s L', '%s × %s л'),
    ('pipe.inlet', 'Intake face — %s', 'Бік забору — %s'),
    ('pipe.limit', 'Intake limit — %s L/s', 'Обмеження подачі — %s л/с'),
    ('pipe.polarity.0', 'Opens when powered', 'Відкривається за наявності сигналу'),
    ('pipe.polarity.1', 'Closes when powered', 'Закривається за наявності сигналу'),
    ('pipe.unset', 'Waiting for a sample', 'Очікується зразок'),
    ('pipe.locked', 'Admits only %s', 'Дозволено лише %s'),
    ('pipe.reading', 'Intake %s L/s  •  Total %s L', 'Подача %s л/с  •  Всього %s л'),
]
for index, (en, uk) in enumerate(zip(
    ('bottom', 'top', 'north', 'south', 'west', 'east'),
    ('низ', 'верх', 'північ', 'південь', 'захід', 'схід'))):
    EXTRA.append((f'side.{index}', en, uk))


def write_lang(column, code):
    entries = {}
    for index, (key, *data) in enumerate(LINES):
        title = data[column]
        prefix = f'gt.blockmachines.gtir.pipe.{key}'
        if index < 8:
            entries[prefix + '.name'] = title
        else:
            for tier in TIERS:
                entries[f'{prefix}.{tier}.name'] = f'{title} ({tier.upper()})'
        entries[f'gtir.pipe.desc.{key}'] = data[column + 2]
    for key, *data in PORTS:
        for tier in TIERS:
            entries[f'gt.blockmachines.gtir.{key}.{tier}.name'] = f'{data[column]} ({tier.upper()})'
    for key, *data in EXTRA:
        assert data[0].count('%s') == data[1].count('%s')
        entries['gtir.' + key] = data[column]
    assert len(entries) == 48 + 14 + len(EXTRA)
    (HERE / f'{code}.lang').write_text(''.join(f'{k}={v}\n' for k, v in entries.items()), encoding='utf-8')
    return set(entries)


if __name__ == '__main__':
    en = write_lang(0, 'en_US')
    uk = write_lang(1, 'uk_UA')
    assert en == uk
    out = HERE / 'assets/gtir/textures/blocks/gtir_pipe'
    out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0,str(HERE.parent/'tools'))
    from sprites32 import badges
    badges(LINES)
    assert len({p.read_bytes() for p in out.glob('*.png')}) == len(LINES)
    print(f'{len(en)} keys per locale, {len(LINES)} unique pipe badges')
