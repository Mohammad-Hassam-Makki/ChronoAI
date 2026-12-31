"""Spring 2026 pilot. Times are minutes after midnight, weekdays zero based."""
import json
import re
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from dataclasses import dataclass, asdict, replace

ROOT = Path(__file__).parent
SECTIONS = ("A7", "A8", "A9")
CODES = ["CC251","CC251L","CC230","CC230L","AI271","AI271L","HU201","","SD222"]


@dataclass(frozen=True)
class Event:
    section: str
    code: str
    day: int
    start: int
    length: int
    room: str
    teacher: str

    @property
    def fixed(self):
        return self.code in ("HU201","SD222")


def minutes(s):
    h,m = map(int,s.split(":"))
    return 60*(h+12 if h<8 else h)+m


def parse(rows):
    rows = [(r+[""]*13)[:13] for r in rows]
    chosen = {}
    for section in SECTIONS:
        start = next(i for i,r in enumerate(rows) if r[0]=="CC251" and r[4]==section)
        group = rows[start:start+9]
        if [r[0] for r in group]!=CODES or any(r[4]!=section for r in group[:6]):
            raise ValueError("Unexpected semester layout for "+section)
        chosen.update({start+j:section for j in range(9)})
    ids = {}
    events,external = [],[]
    skipped = 0
    for i,r in enumerate(rows):
        key = " ".join(r[5].casefold().split())
        for day,cell in enumerate(r[7:13]):
            if not cell:
                continue
            match = re.fullmatch(r"(\d{1,2}:\d\d)\s*[-–]\s*(\d{1,2}:\d\d)\s*(?:\(([^()]+)\))?",cell.strip())
            if not match:
                if i in chosen:
                    raise ValueError("Verify the meeting format for "+r[0])
                skipped += 1
                continue
            a,b,room = match.groups()
            a,b = minutes(a),minutes(b)
            room = (room or r[6]).strip().upper()
            if i in chosen:
                if not r[0] or b-a not in (75,150):
                    raise ValueError("Unexpected pilot course or duration")
                teacher = ids.setdefault(key,"F"+str(len(ids)+1)) if key not in ("","tba") else ""
                e = Event(chosen[i],r[0],day,a,b-a,room,teacher)
                if not e.fixed and not (teacher and room):
                    raise ValueError("Missing core resource")
                events.append(e)
            else:
                external.append((day,a,b,room,key))
    rooms = {e.room for e in events if e.room}
    blocks = [Event("","",d,a,b-a,r if r in rooms else "",ids.get(k,""))
              for d,a,b,r,k in external if b>a and (r in rooms or k in ids)]
    if len(events)!=39:
        raise ValueError("Expected 39 timed meetings")
    return dict(events=list(map(asdict,events)),blocks=list(map(asdict,blocks)),unparsed=skipped)


def overlaps(a,b):
    return (a.day==b.day and a.start<b.start+b.length and b.start<a.start+a.length and
            ((a.section and a.section==b.section) or (a.room and a.room==b.room)
             or (a.teacher and a.teacher==b.teacher)))


def audit(plan,blocks):
    groups = defaultdict(list)
    for e in plan:
        groups[e.section,e.day].append(e)
    gaps = {s:0 for s in SECTIONS}
    for (s,_),events in groups.items():
        end = 0
        for e in sorted(events,key=lambda e:e.start):
            if end:
                gaps[s] += max(0,e.start-end)
            end = max(end,e.start+e.length)
    clashes = sum(1 for a,b in combinations(plan,2) if overlaps(a,b))
    external = sum(1 for e in plan for b in blocks if overlaps(e,b))
    return dict(gaps=gaps,minutes=sum(gaps.values()),conflicts=clashes,external=external,
                days=len(groups),count=len(plan))


def compare(data):
    base = [Event(**x) for x in data["events"]]
    blocks = [Event(**x) for x in data["blocks"]]
    # Allow only starts actually observed for this type of class.
    domains = [[replace(e,start=t) for t in sorted({x.start for x in base if x.length==e.length})
                if t+e.length<=1170] if not e.fixed else [e] for e in base]
    def candidates(plan,i):
        for option in domains[i]:
            if any(overlaps(option,x) for x in blocks):
                continue
            if any(j!=i and overlaps(option,x) for j,x in enumerate(plan)):
                continue
            yield option
    def score(plan):
        m = audit(plan,blocks)
        return (m["conflicts"]+m["external"],m["minutes"],sum(a!=b for a,b in zip(base,plan)))
    greedy = base.copy()
    for i,e in enumerate(base):
        if not e.fixed:
            greedy[i] = next(candidates(greedy,i),e)
    # Days are independent because rooms, teachers, meeting days and loads stay fixed.
    best = base.copy()
    for day in range(6):
        todo = [i for i,e in enumerate(base) if e.day==day and not e.fixed]
        pinned = [e for e in base if e.day==day and e.fixed]
        occupied = [e for e in blocks if e.day==day] + pinned
        allowed = {i:[o for o in domains[i] if not any(overlaps(o,x) for x in occupied)]
                   for i in todo}
        todo.sort(key=lambda i:len(allowed[i]))
        explored = 0
        winner = None
        def visit(assign):
            nonlocal explored,winner
            if explored>=50000:
                return
            explored += 1
            if len(assign)==len(todo):
                cost = audit(pinned+list(assign.values()),[])["minutes"]
                rank = cost,sum(x!=base[i] for i,x in assign.items())
                if winner is None or rank<winner[0]:
                    winner = rank,assign.copy()
                return
            i = todo[len(assign)]
            for opt in allowed[i]:
                if not any(overlaps(opt,x) for x in assign.values()):
                    assign[i] = opt
                    visit(assign)
                    del assign[i]
        visit({})
        if winner:
            trial = best.copy()
            for i,x in winner[1].items():
                trial[i] = x
            if score(trial)<score(best):
                best = trial
    return {name:dict(**audit(plan,blocks),events=list(map(asdict,plan)),
                      moved=sum(x!=y for x,y in zip(base,plan)))
            for name,plan in zip(("Original","Greedy","Optimized"),(base,greedy,best))}


def pilot():
    return compare(json.loads((ROOT/"pilot.json").read_text()))
