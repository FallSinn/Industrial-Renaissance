"""Refresh text, tasks and prerequisites without regenerating BetterQuesting identifiers."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
payload = json.loads((ROOT / 'quests/payload.json').read_text(encoding='utf8'))
languages = ('en_US', 'uk_UA')
assert (len(payload['lines']), len(payload['bridges']), len(payload['notes'])) == (22, 15, 4)
all_ids = None


def output(path, text):
    if path.read_text(encoding='utf8').rstrip() == text.rstrip():
        return
    if '--write' not in sys.argv:
        raise ValueError(f'Out of sync: {path}. Run tools/quest_sync.py --write')
    path.write_text(text, encoding='utf8', newline='\n')


def stack(spec):
    item, meta, *count = spec if len(spec) > 1 else [spec[0], 0]
    return {'id:8': item, 'Count:3': count[0] if count else 1, 'Damage:2': meta, 'OreDict:8': ''}


def qid(record, kind='quest'):
    return {kind+'ID'+end+':4': record[kind+'ID'+end+':4'] for end in ('High', 'Low')}


def update(src, dst, code):
    props = dst['properties:10']['betterquesting:10']
    for field in ('name', 'desc'):
        text = src[field][lang]
        props[field+':8'] = text
        if code:
            translated[code+'.'+field] = text.replace('\n\n', '   ◆   ').replace('\n', '   ')
    if 'req' not in src:
        return
    props['icon:10'] = stack(src['icon'])
    dst['preRequisites:9'] = {
        f'{i}:10': ids[q] if isinstance(q, str) else {'questIDHigh:4': 0, 'questIDLow:4': q}
        for i, q in enumerate(src['req'])
    }
    task = dst['tasks:9']['0:10']
    if src['needs']:
        task.update({'index:3': 0, 'taskID:8': 'bq_standard:retrieval',
                     'requiredItems:9': {f'{i}:10': stack(x) for i, x in enumerate(src['needs'])},
                     'autoConsume:1': 0, 'consume:1': 0, 'groupDetect:1': 0, 'ignoreNBT:1': 1,
                     'partialMatch:1': 1, 'requireOnlyOneItem:1': 0})
    else:
        dst['tasks:9'] = {'0:10': {'index:3': 0, 'taskID:8': 'bq_standard:checkbox'}}


for lang in languages:
    path = ROOT / 'quests/installer/resources' / ('book-'+lang+'.json')
    book = json.loads(path.read_text(encoding='utf8'))
    ids, pairs, translated, order, unique = {}, [], {}, [], set()
    for name, record in book['files'].items():
        if not (name.startswith('Quests/') or name.endswith('QuestLine.json')):
            continue
        folder, *file = re.findall(r'GTIR(\d+)-([A-Za-z0-9_-]+)==', name)
        src = payload['lines'][int(folder[0])-1]
        if file:
            src = src['quests'][int(file[0][0])-1]
            code = 'betterquesting.quest.'+file[0][1]
            ids[src['key']] = qid(record)
            unique.add(tuple(qid(record).values()))
        else:
            code = 'betterquesting.questline.'+folder[1]
            order.append(folder[1]+'==: '+src['name'][lang])
            unique.add(tuple(qid(record, 'questLine').values()))
        pairs.append((src, record, code))
    assert len(ids) == 464 and len(order) == book['chapters'] == 22
    for src, record, code in pairs:
        update(src, record, code)
    book['order'] = '\n'.join(order)+'\n'
    for src, bridge in zip(payload['bridges'], book['bridges'], strict=True):
        assert bridge['folder'].startswith(src['folder']+'-')
        update(src, bridge['quest'], None)
        unique.add(tuple(qid(bridge['quest']).values()))
    assert len(unique) == 501 and book['count'] == 479
    assert set(book['ids']) == {f'{a}:{b}' for a, b in unique}
    if all_ids is not None:
        assert ids == all_ids
    all_ids = ids
    for note in payload['notes']:
        target = book['notes']['0:'+str(note['id'])]
        assert target['meta'] == note['meta']
        target['text'] = note['text'][lang]
    output(path, json.dumps(book, ensure_ascii=False, indent=2)+'\n')
    for base in ('quests/lang', 'src/main/resources/assets/gtir/lang'):
        target = ROOT / base / (lang+'.lang')
        lines = target.read_text(encoding='utf8').splitlines()
        found = set()
        for n, line in enumerate(lines):
            key = line.partition('=')[0]
            if key in translated:
                lines[n] = key+'='+translated[key]
                found.add(key)
        assert found == translated.keys(), (target, list(translated.keys()-found)[:3])
        output(target, '\n'.join(lines)+'\n')
    print(lang, '464 quests, 15 bridges, 22 chapters, 4 anchors')
