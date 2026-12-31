"""Input contract, first-fit baseline and an independent schedule audit."""
from collections import defaultdict
from time import perf_counter


def validate(d):
    def require(ok, msg):
        if not ok:
            raise ValueError(msg)

    def label(x):
        return isinstance(x, str) and 0 < len(x.strip()) <= 60 and x[0].isalnum()

    require(isinstance(d, dict), "Expected a JSON object.")
    for key in ("rooms", "sections", "teachers"):
        v = d.get(key)
        require(isinstance(v, dict) and 1 <= len(v) <= 20 and all(map(label, v)),
                f"Check {key}: supply 1 to 20 names starting with a letter or digit.")
    for n in [*d["rooms"].values(), *d["sections"].values()]:
        require(type(n) is int and n > 0, "Sizes must be positive integers.")
    for prefs in d["teachers"].values():
        require(isinstance(prefs, list) and all(type(p) is int and 0 <= p < 4 for p in prefs),
                "Teacher preferences must be lists of periods 0 to 3.")
    require(not d["rooms"].keys() & d["teachers"].keys(), "Use distinct room and teacher names.")
    rows = d.get("classes")
    require(isinstance(rows, list) and 1 <= len(rows) <= 80, "Supply 1 to 80 class rows.")
    for row in rows:
        require(isinstance(row, list) and len(row) == 3 and all(map(label, row))
                and row[0] in d["sections"] and row[2] in d["teachers"],
                "Each class needs a known section, course name and known teacher.")
    require(isinstance(d.get("blocked"), list), "Include blocked as a list.")
    for b in d["blocked"]:
        require(isinstance(b, list) and len(b) == 2 and label(b[0])
                and (b[0] in d["rooms"] or b[0] in d["teachers"])
                and type(b[1]) is int and 0 <= b[1] < 20, "Invalid blocked resource or slot.")


def domains(d):
    blocked = set(map(tuple, d["blocked"]))
    return [[(t, r) for t in range(20) for r, cap in d["rooms"].items()
             if cap >= d["sections"][s] and (r, t) not in blocked and (teacher, t) not in blocked]
            for s, _, teacher in d["classes"]]


def keys(row, option):
    section, course, teacher = row
    slot, room = option
    return (("section", section, slot), ("room", room, slot),
            ("teacher", teacher, slot), ("day", section, course, slot // 4))


def audit(d, plan, start, old=None):
    seen = set()
    days = defaultdict(list)
    conflicts = hits = count = moved = 0
    for i, (s, c, f) in enumerate(d["classes"]):
        if plan[i] is None:
            continue
        t, r = plan[i]
        count += 1
        hits += t % 4 in d["teachers"][f]
        moved += bool(old and list(plan[i]) != list(old[i]))
        conflicts += int(d["rooms"][r] < d["sections"][s] or [r,t] in d["blocked"]
                         or [f,t] in d["blocked"] or t not in range(20))
        for k in [(0,s,t), (1,f,t), (2,r,t), (3,s,c,t//4)]:
            conflicts += k in seen
            seen.add(k)
        days[s,t//4].append(t)
    gaps = sum(max(a)-min(a)+1-len(set(a)) for a in days.values())
    return dict(plan=plan, count=count, hits=hits, conflicts=conflicts, gaps=gaps,
                moved=moved, ms=round((perf_counter()-start)*1000, 3))


def greedy(d):
    start = perf_counter()
    used, plan = set(), []
    for row, options in zip(d["classes"], domains(d)):
        choice = next((x for x in options if used.isdisjoint(keys(row, x))), None)
        if choice:
            used.update(keys(row, choice))
        plan.append(choice)
    return audit(d, plan, start)
