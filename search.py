"""Bounded CSP search and local utility improvement."""
from time import perf_counter
from model import audit, domains, keys


def optimize(d, old=None, seconds=3):
    start = perf_counter()
    rows = d["classes"]
    if old:
        old = list(map(tuple, old))
        if len(old) != len(rows):
            raise ValueError("Start a fresh run after changing classes.")
    choices = domains(d)
    if not all(choices):
        i = choices.index([])
        raise ValueError(f"No available room or time for {rows[i][0]} / {rows[i][1]}. Check capacity and closures.")
    plan = [None] * len(rows)
    used = set()

    def legal(i, x):
        return used.isdisjoint(keys(rows[i], x))

    def cost(i, x):
        t, r = x
        s, _, teacher = rows[i]
        slots = [p for p in range(4) if ("section",s,4*(t//4)+p) in used]
        span = lambda a: max(a)-min(a)+1-len(a) if a else 0
        extra = span(slots+[t%4])-span(slots)
        penalty = 1000 if old and x != old[i] else 0
        return (penalty + 5*(t%4 not in d["teachers"][teacher]) + extra,
                len(slots), d["rooms"][r], t, r)

    def put(i, x):
        plan[i] = x
        used.update(keys(rows[i], x))

    def remove(i):
        used.difference_update(keys(rows[i], plan[i]))
        plan[i] = None

    def visit(todo):
        if not todo:
            return True
        if perf_counter()-start > seconds:
            raise ValueError("Search time limit reached. Feasibility unknown. Try fewer meetings.")
        # Minimum remaining values. A zero domain cuts off this branch.
        i, options = min(((j, [x for x in choices[j] if legal(j,x)]) for j in todo),
                         key=lambda pair: len(pair[1]))
        for x in sorted(options, key=lambda x: cost(i,x)):
            put(i,x)
            if visit([j for j in todo if j != i]):
                return True
            remove(i)
        return False

    todo = list(range(len(rows)))
    if old:
        # First try to move only meetings invalidated by the closure.
        for i, x in enumerate(old):
            if x in choices[i] and legal(i,x):
                put(i,x)
        if not visit([i for i in todo if not plan[i]]):
            used.clear()
            plan[:] = [None]*len(rows)
    if None in plan and not visit(todo):
        raise ValueError("No feasible timetable. Relax closures or add rooms.")
    for _ in range(4):
        improved = False
        for i in todo:
            prior = plan[i]
            remove(i)
            best = min((x for x in choices[i] if legal(i,x)), key=lambda x: cost(i,x))
            if cost(i,best)[0] < cost(i,prior)[0]:
                improved = True
                put(i,best)
            else:
                put(i,prior)
        if not improved:
            break
    result = audit(d,plan,start,old)
    if result["conflicts"] or result["count"] != len(rows):
        raise RuntimeError("Schedule failed independent audit.")
    return result
