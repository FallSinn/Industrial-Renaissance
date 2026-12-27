"""Install GTIR as a separate, named BetterQuesting 3.8.87-GTNH database."""

import argparse
import base64
import json
import os
import re
import stat
import struct
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAMESPACE = uuid.UUID('f8ae28b6-0177-4d77-8556-fdd66e6ca8a6')
GT = 'gregtech:gt.blockmachines'
LOCALES = ('en_US', 'uk_UA')


def uid(key):
    # IDs depend only on stable internal keys, never on translated names or page positions.
    return uuid.uuid5(NAMESPACE, key)


def encoded(value):
    return base64.urlsafe_b64encode(value.bytes).decode('ascii')


def to_nbt(value, kind='quest'):
    hi, lo = struct.unpack('>qq', value.bytes)
    return {kind + 'IDHigh:4': hi, kind + 'IDLow:4': lo}


def from_nbt(obj, kind='quest'):
    return uuid.UUID(bytes=struct.pack('>qq', obj[kind + 'IDHigh:4'], obj[kind + 'IDLow:4']))


def pack(items):
    return {str(i) + ':10': x for i, x in enumerate(items)}


def stack(item, damage=0, count=1):
    if not re.fullmatch(r'[a-z0-9_]+:[a-zA-Z0-9_.-]+', item):
        raise ValueError(f'Invalid registry name {item!r}')
    if not 0 <= damage <= 32767 or not 1 <= count <= 2147483647:
        raise ValueError('Invalid stack damage or count')
    return {'id:8': item, 'Count:3': count, 'Damage:2': damage, 'OreDict:8': ''}


def task(needs):
    if needs:
        return {'index:3': 0, 'taskID:8': 'bq_standard:retrieval',
                'requiredItems:9': pack(stack(*item) for item in needs),
                'autoConsume:1': 0, 'consume:1': 0, 'groupDetect:1': 0, 'ignoreNBT:1': 1,
                'partialMatch:1': 1, 'requireOnlyOneItem:1': 0}
    return {'index:3': 0, 'taskID:8': 'bq_standard:checkbox'}


def props(record, lang):
    return {'name:8': record['name'][lang], 'desc:8': record['desc'][lang],
            'icon:10': stack(*record['icon'])}


def prereq(key):
    if isinstance(key, int):
        # Only legacy GTNH quest IDs use the high=0 representation.
        return uuid.UUID(int=key)
    return uid(key)


def quest(record, lang):
    return {
        **to_nbt(uid(record['key'])),
        'properties:10': {'betterquesting:10': {
            **props(record, lang), 'autoClaim:1': 1, 'countAsQuest:1': 1, 'globalShare:1': 1,
            'isGlobal:1': 0, 'isMain:1': int(record.get('main', False)), 'isSilent:1': 0,
            'lockedProgress:1': 0, 'partySingleReward:1': 0, 'questLogic:8': 'AND',
            'repeatTime:3': -1, 'repeat_relative:1': 1, 'simultaneous:1': 0,
            'snd_complete:8': 'random.levelup', 'snd_update:8': 'random.levelup',
            'taskLogic:8': 'AND', 'visibility:8': 'NORMAL'}},
        'preRequisites:9': pack(to_nbt(prereq(x)) for x in record['req']),
        'tasks:9': pack([task(record['needs'])]), 'rewards:9': {}
    }


def line(record, lang):
    return {**to_nbt(uid(record['key']), 'questLine'),
            'properties:10': {'betterquesting:10': {
                **props(record, lang), 'bg_image:8': '', 'bg_size:3': 256,
                'visibility:8': 'UNLOCKED'}}}


def files(delta, lang):
    for idx, chapter in enumerate(delta['lines'], 1):
        folder = f"GTIR{idx:02d}-" + encoded(uid(chapter['key']))
        yield f'QuestLines/{folder}/QuestLine.json', line(chapter, lang)
        for index, record in enumerate(chapter['quests'], 1):
            value = uid(record['key'])
            filename = f'{folder}/GTIR{index:03d}-{encoded(value)}.json'
            size = 48 if record.get('main') else 36
            pos = {**to_nbt(value), 'sizeX:3': size, 'sizeY:3': size,
                   'x:3': 48 + record['x'] * 96 - size // 2, 'y:3': 48 + record['y'] * 84 - size // 2}
            yield 'QuestLines/' + filename, pos
            yield 'Quests/' + filename, quest(record, lang)


def near(points,anchor,j):
    # Find the closest vacant ring around the actual tier quest.
    source=next((p for p in points if from_nbt(p)==prereq(anchor)),None)
    if source is None and points:
        source=min(points,key=lambda p:(p['y:3'],p['x:3']))
    x,y=(source['x:3'],source['y:3']) if source else (96,96)
    for radius in range(1,65):
        offsets=[(a,b) for a in range(-radius,radius+1) for b in range(-radius,radius+1) if max(abs(a),abs(b))==radius]
        offsets.sort(key=lambda p:(p[0]**2+p[1]**2,-p[0],-p[1]))
        for dx,dy in offsets:
            u,v=x+dx*72,y+dy*72
            if u<0 or v<0:continue
            if all(u+48<=p['x:3'] or v+48<=p['y:3'] or u>=p['x:3']+p['sizeX:3']+12 or v>=p['y:3']+p['sizeY:3']+12 for p in points):
                return {'sizeX:3':36,'sizeY:3':36,'x:3':u,'y:3':v}
    raise ValueError('No vacant bridge position')

def validate(delta):
    if delta['version'] != 1 or len(delta['lines']) != 22:
        raise ValueError('Unsupported or incomplete patch')
    graph, names = {}, set()
    anchors = set(note['id'] for note in delta['notes'])
    if anchors != {97, 1598, 770, 1406}:
        raise ValueError('Tier anchors must match GTNH 2.9.0-RC-1')
    for chapter in delta['lines']:
        used = set()
        for record in [chapter] + chapter['quests']:
            key = record['key']
            if not isinstance(key, str) or key in names or uid(key) in names:
                raise ValueError(f'Duplicate key {key}')
            names.update((key, uid(key)))
            for loc in LOCALES:
                if not record['name'][loc].strip() or len(record['desc'][loc]) < 60:
                    raise ValueError(f'Missing text for {key} in {loc}')
            if record is chapter:
                continue
            pos = (record['x'], record['y'])
            if pos in used:
                raise ValueError(f'Overlapping quests on {chapter["key"]}')
            used.add(pos)
            graph[key] = set(record['req'])
    if len(graph) < 350:
        raise ValueError('Incomplete quest graph')
    known = anchors.copy()
    while graph:
        available = {key for key, refs in graph.items() if refs <= known}
        if not available:
            raise ValueError('Unreachable quests or cycle: ' + repr(list(graph.items())[:4]))
        known.update(available)
        for key in available:
            del graph[key]
    for loc in LOCALES:
        paths = [path.casefold() for path, _ in files(delta, loc)]
        if len(paths) != len(set(paths)):
            raise ValueError('Path collision')
    return {x for x in names if isinstance(x, uuid.UUID)}


def dump(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def read(source):
    return json.loads(source.read_bytes().decode('utf-8-sig'))


def install(source, destination, delta, lang, config=None, check=False):
    # Never write inside the source or an existing destination. Do not follow shortcuts.
    source, destination = source.resolve(strict=True), destination.absolute()
    if destination.is_symlink() or destination.exists() or destination.resolve().is_relative_to(source):
        raise ValueError(f'Choose a new, separate output directory: {destination}')
    if config is None:
        for parent in source.parents[:2]:
            if parent.name.lower() == 'betterquesting' and (parent.parent / 'gtir.cfg').is_file():
                config = parent.parent / 'gtir.cfg'
                break
    if config is not None:
        cfg = config.read_text(encoding='utf-8-sig')
        if not re.search(r'(?im)^\s*B:quests\s*=\s*true\s*$', cfg):
            raise ValueError('Missing B:quests=true in the supplied Forge configuration')
    order_path = source / 'QuestLinesOrder.txt'
    settings_path = source / 'QuestSettings.json'
    if not (source / 'Quests').is_dir() or not (source / 'QuestLines').is_dir():
        raise ValueError('Expected a split BetterQuesting database, e.g. config/betterquesting/DefaultQuests')
    new_ids = validate(delta)
    bridges=delta.get('bridges',[])
    for record in bridges:
        key=uid(record['key'])
        if key in new_ids or any(x not in (97,1598,770,1406) for x in record['req']):
            raise ValueError('Invalid GTNH chapter link')
        new_ids.add(key)
    notes = {uuid.UUID(int=n['id']): n for n in delta['notes']}
    existing, lines, patched, visited = set(), set(), set(), set()
    if not check:
        destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.gtir-', dir=None if check else destination.parent) as temp:
        staging = Path(temp) / 'book'

        def put(rel, data):
            if rel.casefold() in visited:
                raise ValueError(f'File collision: {rel}')
            visited.add(rel.casefold())
            if not check:
                p = staging / rel
                p.parent.mkdir(exist_ok=True, parents=True)
                with p.open('xb') as stream:
                    stream.write(data)

        def on_error(error):
            raise error

        for root, folders, filenames in os.walk(source, onerror=on_error):
            for name in folders + filenames:
                path = Path(root, name)
                if path.is_symlink() or getattr(path.lstat(), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    raise ValueError(f'Linked entry in quest database: {path}')
            for filename in filenames:
                path = Path(root, filename)
                rel = path.relative_to(source).as_posix()
                if path == order_path:
                    continue
                data = path.read_bytes()
                if path == settings_path:
                    settings = json.loads(data)
                    if settings.get('format:8') != '3.1.0' or 'betterquesting:10' not in settings:
                        raise ValueError('Unexpected BetterQuesting settings')
                if rel.startswith('Quests/') and rel.endswith('.json'):
                    obj = json.loads(data)
                    value = from_nbt(obj)
                    if value in existing or value in new_ids:
                        raise ValueError(f'Quest ID collision at {rel}')
                    existing.add(value)
                    if value in notes:
                        note = notes[value]
                        properties = obj['properties:10']['betterquesting:10']
                        icon = properties['icon:10']
                        if (icon['id:8'], icon['Damage:2']) != (GT, note['meta']):
                            raise ValueError(f'Tier anchor differs from GTNH 2.9.0-RC-1: {rel}')
                        if '[GTIR]' in properties['desc:8']:
                            raise ValueError(f'Already annotated: {rel}')
                        properties['desc:8'] += '\n\n[note][GTIR] ' + note['text'][lang] + '[/note]'
                        data = dump(obj)
                        patched.add(value)
                elif rel.startswith('QuestLines/') and rel.endswith('/QuestLine.json'):
                    value = from_nbt(json.loads(data), 'questLine')
                    if value in lines or value in new_ids:
                        raise ValueError(f'Quest line collision at {rel}')
                    lines.add(value)
                put(rel, data)
        if patched != set(notes) or 'questsettings.json' not in visited:
            raise ValueError('Missing QuestSettings.json or tier assembler anchors. No patch was installed.')
        order = order_path.read_bytes()
        order_ids = {row.partition(':')[0] for row in order.decode('utf-8-sig').splitlines() if row}
        if any(encoded(x) in order_ids for x in new_ids):
            raise ValueError('GTIR entry already present in QuestLinesOrder.txt')
        additions = ''.join(encoded(uid(row['key'])) + ': ' + row['name'][lang] + '\n' for row in delta['lines'])
        put('QuestLinesOrder.txt', order + (b'' if order.endswith(b'\n') else b'\n') + additions.encode())
        for rel, obj in files(delta, lang):
            put(rel, dump(obj))
        for folder,num in [('Tier1LV',3),('Tier2MV',4),('Tier3HV',5),('Tier4EV',6),('MultiblockGoals',12)]:
            name=folder+'-'+encoded(uuid.UUID(int=num))
            directory=source/'QuestLines'/name
            if not directory.is_dir():raise ValueError('Missing GTNH chapter '+name)
            positions=[read(p) for p in directory.glob('*.json') if p.name!='QuestLine.json']
            y=max((v['y:3']+v['sizeY:3'] for v in positions),default=0)+72
            x=min((v['x:3'] for v in positions),default=0)+48
            for j,r in enumerate(v for v in bridges if v['folder']==folder):
                value=uid(r['key'])
                tail='/'+name+'/GTIR-'+encoded(value)+'.json'
                put('Quests'+tail,dump(quest(r,lang)))
                pos={**to_nbt(value),**near(positions,r['req'][0],j)}
                put('QuestLines'+tail,dump(pos))
                positions.append(pos)
        if not check:
            if destination.exists():
                raise FileExistsError(destination)
            staging.rename(destination)
    return {'base_quests': len(existing), 'base_chapters': len(lines), 'annotated': len(patched),
            'added_quests': len(new_ids) - len(delta['lines']), 'added_chapters': len(delta['lines']),
            'written': None if check else str(destination)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Path to config/betterquesting/DefaultQuests')
    parser.add_argument('--output', type=Path, help='New folder, defaults to ../saved_quests/GTIR')
    parser.add_argument('--lang', choices=LOCALES, default='en_US', help='Base text and annotations')
    parser.add_argument('--config', type=Path, help='Optional GTIR Forge configuration, requires B:quests=true')
    parser.add_argument('--check', action='store_true', help='Validate without writing a book')
    args = parser.parse_args()
    parent = args.source.resolve().parent
    dest = args.output or (parent if parent.name == 'saved_quests' else parent / 'saved_quests') / 'GTIR'
    result = install(args.source, dest, read(ROOT / 'payload.json'), args.lang, args.config, args.check)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, struct.error) as error:
        sys.exit(f'GTIR: {error}')
