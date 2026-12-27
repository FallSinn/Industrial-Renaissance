"""Build the Industrial Renaissance process catalogue using Python 3.11."""
from pathlib import Path
from collections import Counter
import json
import re


ROOT = Path(__file__).resolve().parent
def rows(file):
    for line in (ROOT / file).read_text(encoding='utf-8-sig').splitlines():
        if line and not line.startswith('#'):
            yield line.split('|')


machines = [
    dict(id=i, name=en, uk=uk, mode=mode, feature='', featureUk='', recipes=[])
    for i, (mode, en, uk) in enumerate(rows('machines.tsv'), start=1)
]
items, fluids = [], []
for tier, kind, key, en, uk, *temp in rows('products.tsv'):
    entry = dict(key=key, name=en, uk=uk, tier=int(tier))
    if kind in 'mc':
        items.append(dict(**entry, kind={'m':'mixture', 'c':'catalyst'}[kind]))
    else:
        assert kind in 'gl' and len(temp) == 1
        fluids.append(dict(**entry, temp=int(temp[0]), gas=kind == 'g'))


def side(text):
    """Parse grouped 'item:field=n Fluid=m' stacks. Never merge duplicate recipe slots."""
    stacks, tanks = {}, {}
    for part in text.split():
        key, _, n = part.partition('=')
        dest = tanks if ':' not in key or key.startswith(('raw:', 'molten:', 'f:')) else stacks
        assert key not in dest, text
        dest[key] = int(n or 1)
    assert stacks or tanks
    assert len(stacks) <= 4 and len(tanks) <= 4, text
    assert all(0 < n <= 64 for n in stacks.values()), text
    assert all(0 < n <= 64000 for n in tanks.values()), text
    return stacks, tanks


def recipe(no, eu, ticks, inputs, outputs):
    assert 1 <= no <= len(machines)
    assert 0 < eu <= [30, 120, 480, 1920][(no-1)//25] and 1 <= ticks <= 32767, no
    stack, tank = side(inputs)
    out, liquids = side(outputs)
    machines[no-1]['recipes'].append(dict(items=stack, fluids=tank, out=out, liquids=liquids, eu=eu, ticks=ticks))


def save():
    data = dict(machines=machines, items=items, fluids=fluids)
    (ROOT / 'catalog.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print(len(machines), 'machines,', len(items), 'items,', len(fluids), 'fluids,',
          sum(len(m['recipes']) for m in machines), 'process recipes')
    print(Counter(i['kind'] for i in items))


if __name__ == '__main__':
    import lines
    for func in (lines.low,lines.medium,lines.high,lines.extreme):
        func(recipe)
    for k,en,uk in rows('features.tsv'):
        machines[int(k)-1].update(feature=en,featureUk=uk)
    save()
