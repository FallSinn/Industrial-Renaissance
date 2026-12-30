"""Screen signed QA-jar exports for net-positive material cycles. Requires highspy."""
import collections
import json
import sys

import highspy


def load(path):
    flows = {}
    with open(path, encoding="utf8") as source:
        for line in source:
            name, eu, ticks, delta = json.loads(line)
            if eu < 1 or ticks < 1:
                continue
            flow = {k: v for k, v in delta.items() if v}
            if flow and any(v > 0 for v in flow.values()):
                flows[name] = flow
    return flows


def prune(flows):
    # An input without a producer cannot participate in a closed cycle.
    while True:
        products = {k for row in flows.values() for k, v in row.items() if v > 0}
        rest = {name: row for name, row in flows.items() if set(row) <= products}
        if len(rest) == len(flows):
            return rest
        flows = rest


def solve(flows):
    columns = list(flows)
    if not columns:
        return {}
    solver = highspy.Highs()
    solver.silent()
    solver.setOptionValue("threads", 1)
    solver.setOptionValue("primal_feasibility_tolerance", 1e-9)
    rows = collections.defaultdict(dict)
    for index, flow in enumerate(flows.values()):
        solver.addCol(float(sum(flow.values())), 0, 1, 0, [], [])
        for token, change in flow.items():
            rows[token][index] = change
    for row in rows.values():
        solver.addRow(0, highspy.kHighsInf, len(row), list(row), list(row.values()))
    solver.addRow(0, 1, len(columns), list(range(len(columns))), [1.0] * len(columns))
    solver.setMaximize()
    solver.run()
    assert solver.getModelStatus() == highspy.HighsModelStatus.kOptimal
    if solver.getObjectiveValue() <= 1e-7:
        return {}
    return {name: value for name, value in zip(columns, solver.getSolution().col_value) if value > 1e-10}


flows = load(sys.argv[1])
print(len(flows), "registered production flows from", len({k.rsplit("/",1)[0] for k in flows}), "maps")
flows = prune(flows)
print(len(flows), "flows after eliminating open chains")
hit = solve(flows)
if hit:
    print("Inspect candidate before drawing conclusions. Coefficients are relative batch counts.")
    for key, amount in hit.items():
        print(key, amount, flows[key])
    sys.exit(1)
print("No positive closed material cycle in the exported expected-value model")
