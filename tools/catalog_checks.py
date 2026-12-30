"""Run from the checkout. --cycles additionally requires highspy."""
from pathlib import Path
from collections import Counter, defaultdict
import json
import math
import sys

root = Path(__file__).resolve().parent.parent / 'content'
catalog, layouts, fabrication = (json.loads((root / (s + '.json')).read_text(encoding='utf8'))
                                 for s in ('catalog', 'layout', 'fabrication'))
groups = [('fabrication', fabrication['recipes'], 4)]
groups += [(str(m['id']), m['recipes'], l['tier']) for m, l in zip(catalog['machines'], layouts, strict=True)]
groups += [(w['key'], w['recipes'], 11) for w in catalog['workshops']]
assert len(groups) == 125
assert [sum(len(r) for _, r, _ in groups[i:j]) for i, j in ((0,1),(1,110),(110,125))] == [646,755,364]
grades = {('f:' if 'temp' in p else 'i:')+p['key']:p['tier']
          for p in catalog['items']+catalog['fluids']+fabrication['parts']}
flows = {}
available = set()
for name, rules, tier in groups:
    seen, unlock = set(), set()
    for number, r in enumerate(rules, 1):
        key = f'{name}/{number}'
        assert 0 < r['eu'] <= 8*4**tier and 0 < r['ticks'] and r['ticks']*r['eu'] < 2**63, key
        inputs = {**r['items'], **r['fluids']}
        outputs = {**r['out'], **r['liquids']}
        assert inputs and outputs and all(n > 0 for n in (*inputs.values(), *outputs.values())), key
        assert all(n <= 64 for n in (*r['items'].values(), *r['out'].values())), key
        chances = r.get('chances', [10000]*len(r['out']))
        assert len(chances)==len(r['out']) and all(0 < n <= 10000 for n in chances), key
        signature = tuple(sorted(inputs.items()))
        assert signature not in seen, key
        seen.add(signature)
        level = next(t for t in range(1, 12) if 8*4**t >= r['eu'])
        access = level if tier == 11 or name == 'fabrication' else tier
        assert all(grades.get(token, 0) <= access for token in inputs), (key, inputs, access)
        unlock.add(level)
        if tier==11:
            assert max(len(r['fluids']), len(r['liquids'])) <= 1, key
            assert max([0, *r['fluids'].values(), *r['liquids'].values()]) <= 16000*level, key
        flow = Counter(outputs)
        flow.subtract({k:n for k,n in inputs.items() if not k.startswith('circuit:')})
        flows[key] = flow
    if tier == 11:
        assert unlock == set(range(1,12)), (name, unlock)

# Only internal tokens need native producers. External forms are resolved by the live game.
for _ in range(len(flows)):
    old = len(available)
    for flow in flows.values():
        if all(n>=0 or not k.startswith(('i:','f:')) or k in available for k,n in flow.items()):
            available.update(k for k,n in flow.items() if n>0)
    if old==len(available):
        break
blocked = {k for flow in flows.values() for k,n in flow.items()
           if n<0 and k.startswith(('i:','f:')) and k not in available}
assert not blocked, sorted(blocked)

for number, family, expected in ((46,'leach',4),(92,'crystal',6)):
    shared = [r for r in groups[number][1] if any(all(r[k]==v[k] for k in ('items','fluids','out','liquids'))
              for v in next(rs for name,rs,_ in groups if name==family))]
    assert len(shared)==expected
    for r in shared:
        assert math.ceil(r['eu']*.9) * math.ceil(r['ticks']*.7) < r['eu']*r['ticks']
    print(number, family, len(shared), 'shared, nominal single-lane EU/batch',
          r['eu']*r['ticks'], '->', math.ceil(r['eu']*.9)*math.ceil(r['ticks']*.7))
for r in groups[97][1]:
    if 'f:hot_loop' in r['liquids']:
        steam = next(x for x in groups[97][1] if 'f:hot_loop' in x['fluids'])
        cost = sum(x['eu']*x['ticks'] for x in (r,steam))
        print('97',r['fluids'],'base EU',cost,'LV turbine gross',steam['liquids']['Steam']//7*3,
              'loop loss',r['fluids']['f:cold_loop']-steam['liquids']['f:cold_loop'])
print(len(flows),'formulas, 165 family/tier unlocks, all internal feeds reachable')

if '--cycles' in sys.argv:
    import highspy
    # Conservative relaxation: grant all chance outputs. Net inventory must be
    # non-negative for every token, and total recipe events are normalized to one.
    def solve(rules):
        h=highspy.Highs()
        h.silent()
        h.setOptionValue('threads',1)
        stocks=defaultdict(dict)
        for i,flow in enumerate(rules.values()):
            h.addCol(float(sum(flow.values())),0,1,0,[],[])
            for k,n in flow.items():
                stocks[k][i]=float(n)
        for row in stocks.values():
            h.addRow(0,highspy.kHighsInf,len(row),list(row),list(row.values()))
        h.addRow(0,1,len(rules),list(range(len(rules))),[1.]*len(rules))
        h.setMaximize()
        h.run()
        assert h.getModelStatus()==highspy.HighsModelStatus.kOptimal
        if h.getObjectiveValue()>1e-7:
            raise AssertionError([(k,v) for k,v in zip(rules,h.getSolution().col_value) if v>1e-8])
        print(len(rules), 'columns, no net-positive closed cycle in this model')
    solve(flows)
    # Add reversible, lossless GT forming and recovery as an upper bound.
    units={'ingot':8,'plate':8,'plateDouble':16,'plateDense':72,'bolt':1,'screw':1,
           'ring':2,'stick':4,'stickLong':8,'gearGt':32,'gearGtSmall':8,'foil':2}
    for k in {x for f in flows.values() for x in f}:
        form,_,metal=k.partition(':')
        if form in units and form!='ingot':
            for d in (-1,1):
                flows['form/'+k+'/'+str(d)]={k:8*d,'ingot:'+metal:-units[form]*d}
    solve(flows)
