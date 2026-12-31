"""Department-wide, same-day interval scheduling on pseudonymous data."""
import json
import re
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from umt import minutes

ROOT = Path(__file__).parent


def load(combined=False, lines=None):
    mapping = iter((ROOT/"ds-groups.tsv").read_text(encoding="utf8").splitlines()) if combined else None
    meetings, missing = [], []
    for line in (ROOT/'department.tsv').read_text(encoding='utf8').splitlines() if lines is None else lines:
        group,code,title,section,teacher,room,*week = (line.split('\t')+['']*12)[:12]
        if combined and group=="DS":
            group,check_code,check_section,title = next(mapping).split("\t")
            if code != check_code or section != check_section:
                raise ValueError("DS mapping no longer aligns with the snapshot")
        core = group.startswith('S') and group!='DS'
        if core and not any(week):
            missing.append([group,title])
        for day,cell in enumerate(week):
            if not cell:
                continue
            m = re.fullmatch(r'(\d+:\d+)[–-](\d+:\d+)(?:\(([^)]+)\))?',cell)
            if not m:
                raise ValueError(cell)
            start,end,place = m.groups()
            t = minutes(start)
            duration = minutes(end)-t
            if duration<=0:
                raise ValueError(cell)
            location = (place or room).upper()
            move = bool(core and teacher and location and section==group.split('-')[1]
                        and duration in (75,150))
            meetings.append(dict(g=group,c=code,title=title,s=section,f=teacher,r=location,
                                 d=day,t=t,l=duration,core=core,move=move))
    if combined and next(mapping,None) is not None:
        raise ValueError("Unused DS rows")
    return meetings,missing


def linked(a,b):
    return (a['core'] and a['g']==b['g']) or (a['f'] and a['f']==b['f']) or (a['r'] and a['r']==b['r'])


def collision(a,t,b,u):
    return a['d']==b['d'] and t<u+b['l'] and u<t+a['l'] and bool(linked(a,b))


def gap(events,indices,times):
    end = total = 0
    for i in sorted(indices,key=times.__getitem__):
        if end:
            total += max(0,times[i]-end)
        end = max(end,times[i]+events[i]['l'])
    return total


def solve(combined=False):
    events,missing = load(combined)
    original = [e['t'] for e in events]
    days,groups = defaultdict(list),defaultdict(list)
    for i,e in enumerate(events):
        days[e['d']].append(i)
        if e['core']:
            groups[e['g'],e['d']].append(i)
    pairs = [(i,j) for ids in days.values() for i,j in combinations(ids,2)
             if (events[i]['core'] or events[j]['core']) and linked(events[i],events[j])]
    def overlaps(times):
        return [(i,j) for i,j in pairs if collision(events[i],times[i],events[j],times[j])]
    flags = overlaps(original)
    for i,j in flags:
        events[i]['move'] = events[j]['move'] = False
    choices = {}
    neighbors = defaultdict(set)
    for i,j in pairs:
        neighbors[i].add(j)
        neighbors[j].add(i)
    for i,e in enumerate(events):
        if e['move']:
            choices[i] = sorted({x['t'] for x in events if x['core'] and x['l']==e['l']
                                 and x['d']==e['d']})
    def free(i,t,times,skip):
        return all(j in skip or not collision(events[i],t,events[j],times[j]) for j in neighbors[i])
    greedy = original.copy()
    for i,domain in choices.items():
        greedy[i] = next(t for t in domain if free(i,t,greedy,()))
    best = original.copy()
    # Coordinate all eligible meetings of a section on one day at a time.
    for _ in range(4):
        changed = False
        for ids in groups.values():
            movable = [i for i in ids if i in choices]
            if not movable:
                continue
            domains = [[t for t in choices[i] if free(i,t,best,movable)] for i in movable]
            def rank(times):
                return gap(events,ids,times),sum(times[i]!=original[i] for i in ids)
            winner = rank(best)
            assignment = None
            trial = best.copy()
            for values in product(*domains):
                for i,t in zip(movable,values):
                    trial[i] = t
                if any(collision(events[i],trial[i],events[j],trial[j]) for i,j in combinations(movable,2)):
                    continue
                score = rank(trial)
                if score<winner:
                    winner,assignment = score,values
            if assignment:
                changed = True
                for i,t in zip(movable,assignment):
                    best[i] = t
        if not changed:
            break
    results = {}
    for name,times in [('Original',original),('Greedy',greedy),('Optimized',best)]:
        if overlaps(times)!=flags:
            raise RuntimeError("Overlap set changed")
        gaps = defaultdict(int)
        for (g,d),ids in groups.items():
            gaps[g] += gap(events,ids,times)
        results[name] = dict(total=sum(gaps.values()),gaps=dict(gaps),times=times,
                             moved=sum(a!=b for a,b in zip(times,original)))
    return dict(events=events,missing=missing,flags=flags,results=results)


if __name__=='__main__':
    data = solve()
    summary = {n:{k:v for k,v in r.items() if k!='times'} for n,r in data['results'].items()}
    (ROOT/'evidence'/'department.json').write_text(json.dumps(summary,indent=2))
    template = (ROOT/'department-template.html').read_text(encoding='utf8')
    (ROOT/'Department.html').write_text(template.replace('__DATA__',json.dumps(data).replace('<',r'\u003c')),encoding='utf8')
