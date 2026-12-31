"""Local real-data editor and independently checked repair engines."""
import re
from collections import defaultdict
from itertools import combinations
from io import BytesIO
from department import ROOT, load, gap, collision
from import_umt import sheets_from
try:
    from ortools.sat.python import cp_model
except (ImportError, OSError):
    cp_model = None


def dataset(raw=None):
    lines = None
    if raw:
        sheets = sheets_from(BytesIO(raw))
        template = (ROOT/'department.tsv').read_text(encoding='utf8').splitlines()
        lines, names = [], {}
        for name in ('AI','DS'):
            for row in sheets[name]:
                code,title,_,_,s,f,r,*week = row
                if code=='Course Code' or not title:
                    continue
                ref = (template[len(lines)].split('\t')+['']*6)
                if (code,s)!=(ref[1],ref[3]) or (name=='DS')!=(ref[0]=='DS'):
                    raise ValueError(f"Unexpected {name} layout near course row {len(lines)+1}. Use the Spring 2026 template.")
                key = re.sub(r'^(mr|ms|mrs|dr|miss)\.?\s+', '', ' '.join(f.casefold().split()))
                token = names.setdefault(key,'T'+str(len(names)+1)) if key not in ('','tba') else ''
                lines.append('\t'.join([ref[0],code,' '.join(title.split()),s,token,r]+[re.sub(r'\s','',x) for x in week]))
        if len(lines)!=len(template):
            raise ValueError("Incomplete workbook. Use the full Spring 2026 template.")
    events, missing = load(True,lines)
    return dict(events=events,missing=missing,caps={},sizes={},blocks=[],engine=bool(cp_model))


def validate(d):
    events = d['events']
    if not 1<=len(events)<=1000:
        raise ValueError("Expected 1 to 1,000 entries")
    for e in events:
        if not all(isinstance(e[k],str) and len(e[k])<=200 for k in ('g','r','f','s','c','title')):
            raise ValueError("Check meeting labels")
        if not all(type(e[k]) is int for k in ('d','t','l')) or not (0<=e['d']<6 and 480<=e['t'] and e['l']>0 and e['t']+e['l']<=1200):
            raise ValueError("Use Monday to Saturday, 08:00 to 20:00.")
    for key in ['caps','sizes']:
        if any(type(x)!=int or x<=0 for x in d[key].values()):
            raise ValueError("Seat counts must be positive.")
    for b in d['blocks']:
        if b['key'] not in ['r','f'] or not b['name'] or not 0<=b['day']<6 or not 480<=b['start']<b['end']<=1200:
            raise ValueError("Invalid unavailable period.")


def violation(d,e):
    size = d['sizes'].get(e['g'])
    seats = d['caps'].get(e['r'])
    if size and seats and seats<size:
        return 'Too few seats'
    for b in d['blocks']:
        if b['day']==e['d'] and b['name']==e[b['key']] and b['start']<e['t']+e['l'] and e['t']<b['end']:
            return 'Instructor unavailable' if b['key']=='f' else 'Room unavailable'


def available_rooms(d, index):
    """Known rooms free for the entire interval, ordered by suitability."""
    e = d['events'][index]
    start, end = e['t'], e['t']+e['l']
    size = d['sizes'].get(e['g'])
    rooms = set(d['caps'])
    blocked = {e['r'], ''}
    familiar = set()
    for other in d['events']:
        room = other['r']
        rooms.add(room)
        if e['c'] and other['c']==e['c'] and other['l']==e['l']:
            familiar.add(room)
        if other['d']==e['d'] and other['t']<end and start<other['t']+other['l']:
            blocked.add(room)
    for b in d['blocks']:
        if b['key']=='r' and b['day']==e['d'] and b['start']<end and start<b['end']:
            blocked.add(b['name'])
    choices = []
    for room in rooms-blocked:
        seats = d['caps'].get(room)
        if seats and size and seats<size:
            continue
        choices.append(dict(room=room,seats=seats,verified=bool(seats and size),
                            familiar=room in familiar))
    return sorted(choices,key=lambda x:(not x['verified'],not x['familiar'],
                                        x['seats'] or float('inf'),x['room']))


def assign_room(d,index,room):
    validate(d)
    if type(index)!=int or not 0<=index<len(d['events']):
        raise ValueError("Meeting not found.")
    if room not in {x['room'] for x in available_rooms(d,index)}:
        raise ValueError("That room is no longer available or is too small.")
    events = d['events'].copy()
    events[index] = dict(events[index],r=room)
    return audit(dict(d,events=events))


def audit(d):
    validate(d)
    events = d['events']
    groups,days = defaultdict(list),defaultdict(list)
    issues = []
    unknown = 0
    for i,e in enumerate(events):
        days[e['d']].append(i)
        if e['core']:
            groups[e['g'],e['d']].append(i)
            unknown += int(e['g'] not in d['sizes'] or e['r'] not in d['caps'])
        reason = violation(d,e)
        if reason:
            issues.append([i,None,reason])
    for ids in days.values():
        for i,j in combinations(ids,2):
            a,b = events[i],events[j]
            if (a['core'] or b['core']) and collision(a,a['t'],b,b['t']):
                labels = [name for k,name in [('g','Section'),('r','Room'),('f','Instructor')] if a[k] and a[k]==b[k]]
                issues.append([i,j,' + '.join(labels)+' overlap'])
    times = [e['t'] for e in events]
    affected={i for a,b,_ in issues for i in (a,b) if i is not None}
    suggestions={i:available_rooms(d,i) for i in affected}
    return dict(rooms=suggestions,issues=issues,unknown=unknown,minutes=sum(gap(events,x,times) for x in groups.values()))


def options(d):
    events = d['events']
    starts, rooms = defaultdict(set),defaultdict(set)
    for e in events:
        if e['core']:
            starts[e['d'],e['l']].add(e['t'])
            if e['r'] and e['c']:
                rooms[e['c'],e['l']].add(e['r'])
    for e in events:
        choices = []
        if e['move'] and e['core'] and e['r'] and e['f']:
            available = {e['r']}
            if violation(d,e) and e['g'] in d['sizes']:
                available.update(r for r in rooms[e['c'],e['l']] if r in d['caps'])
            for t in sorted(starts[e['d'],e['l']]):
                for r in sorted(available):
                    x = dict(e,t=t,r=r)
                    if not violation(d,x):
                        choices.append(x)
        yield choices or [e]


def greedy(d,domains):
    plan = d['events'].copy()
    for i,choices in enumerate(domains):
        for x in sorted(choices,key=lambda c:(c!=plan[i],c['t'])):
            if not any(i!=j and collision(x,x['t'],y,y['t']) for j,y in enumerate(plan)):
                plan[i] = x
                break
    return plan


def resources(e):
    for k in ('g','f','r'):
        if e[k] and (k!='g' or e['core']):
            yield k,e[k],e['d']


def improve(d,domains):
    plan=greedy(d,domains)
    groups=defaultdict(list)
    days=defaultdict(list)
    for i,e in enumerate(plan):
        days[e['d']].append(i)
        if e['core']:
            groups[e['g'],e['d']].append(i)
    times=[x['t'] for x in plan]
    for _ in range(3):
        for (g,day),ids in groups.items():
            for i in ids:
                if len(domains[i])<2:
                    continue
                prior=plan[i]
                best=gap(plan,ids,times)
                for opt in domains[i]:
                    times[i]=opt['t']
                    cost=gap(plan,ids,times)
                    if cost<best and not any(j!=i and collision(opt,opt['t'],plan[j],times[j]) for j in days[day]):
                        best=cost
                        plan[i]=opt
                times[i]=plan[i]['t']
    return plan


def cp_solve(d,domains,compact,seed):
    model = cp_model.CpModel()
    reservations,groups = defaultdict(list),defaultdict(list)
    penalties=[]
    pick,changes = {},[]
    for i,(e,choices) in enumerate(zip(d['events'],domains)):
        if len(choices)==1 and choices[0]==e:
            start=e['t']
            for key in resources(e):
                reservations[key].append((i,e,None))
        else:
            bits = [model.new_bool_var(f"m{i}_{j}") for j in range(len(choices))]
            pick[i]=bits
            model.add_exactly_one(bits)
            for x,bit in zip(choices,bits):
                model.add_hint(bit,int(x==seed[i]))
            start=model.new_int_var(480,1200,'start'+str(i))
            model.add(start==sum(x['t']*b for x,b in zip(choices,bits)))
            for x,b in zip(choices,bits):
                if x!=e:
                    changes.append(b)

                for key in resources(x):
                    reservations[key].append((i,x,b))
        if e['core']:
            groups[e['g'],e['d']].append((start,start+e['l'],e['t'],e['t']+e['l']))
    # Existing conflicts can remain only at their original assignments.
    # Count each pair once even when it shares multiple resources.
    seen=set()
    for items in reservations.values():
        for (i,x,b),(j,y,c) in combinations(items,2):
            if i==j or (b is None and c is None) or not collision(x,x['t'],y,y['t']):
                continue
            pair=(i,j,x['t'],x['r'],y['t'],y['r'])
            if pair in seen:
                continue
            seen.add(pair)
            bits=[v for v in (b,c) if v is not None]
            if x==d['events'][i] and y==d['events'][j]:
                keep=model.new_bool_var('unresolved')
                penalties.append(keep)
                model.add(sum(bits)<=len(bits)-1+keep)
            else:
                model.add(sum(bits)<=len(bits)-1)
    spans=[]
    if compact:
        for rows in groups.values():
            lo,hi=model.new_int_var(480,1200,''),model.new_int_var(480,1200,'')
            for start,end,_,_ in rows:
                model.add(lo<=start)
                model.add(hi>=end)
            spans.append(hi-lo)
    model.minimize((len(domains)+1)*(721*len(groups)+1)*sum(penalties)+sum(changes)+(len(domains)+1)*sum(spans))
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=8
    solver.parameters.num_search_workers=1
    status=solver.solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return None,solver.status_name(status)
    plan=d['events'].copy()
    for i,bits in pick.items():
        plan[i]=next(x for x,b in zip(domains[i],bits) if solver.value(b))
    return plan,solver.status_name(status)


def process(d,mode):
    before=audit(d)
    if mode=='audit':
        return before
    domains=list(options(d))
    seed=improve(d,domains) if mode=="compact" else greedy(d,domains)
    status="Local search"
    plan=None
    if cp_model and mode!='local':
        plan,state=cp_solve(d,domains,mode=='compact',seed)
        status='CP-SAT '+state+(' / local repair' if plan is None else '')
    if plan is None:
        plan=seed
    after=audit(dict(d,events=plan))
    if mode=="compact":
        local=audit(dict(d,events=seed))
        if (local['minutes'],len(local['issues']))<(after['minutes'],len(after['issues'])) and len(local['issues'])<=len(after['issues']):
            plan,after=seed,local
            status+=" / local result selected"
        if after['minutes']>before['minutes']:
            plan,after=d['events'],before
            status+=" / no reduction, kept prior week"
    if not set(map(tuple,after['issues'])).issubset(set(map(tuple,before['issues']))):
        raise ValueError('New conflicts detected. Retained the previous timetable.')
    return dict(after,events=plan,status=status,before=before,
                moved=[i for i,(a,b) in enumerate(zip(d['events'],plan)) if a!=b])


def preview_times(d):
    """Propose same-room moves for explicit review, including fixed classes."""
    before=audit(d)
    plan=d['events'].copy()
    current=before
    moved=[]
    slots=defaultdict(set)
    for e in plan:
        if e['core']:
            slots[e['l']].add((e['d'],e['t']))
    for _ in range(30):
        involved=defaultdict(int)
        for i,j,_reason in current['issues']:
            involved[i]+=1
            if j is not None:
                involved[j]+=1
        candidates=[]
        for i in sorted(involved,key=lambda k:-involved[k]):
            e=plan[i]
            if not e['core'] or not e['r'] or i in moved:
                continue
            if candidates and involved[i]<-candidates[0][0]:
                break
            for day,start in sorted(slots[e['l']]):
                x=dict(e,d=day,t=start)
                if violation(d,x) or x==e:
                    continue
                if any(j!=i and y['d']==day and
                       (collision(x,start,y,y['t']) or
                        (day!=e['d'] and y['g']==e['g'] and y['c']==e['c'] and y['s']==e['s']))
                       for j,y in enumerate(plan)):
                    continue
                ids=[j for j,y in enumerate(plan) if y['g']==e['g'] and j!=i and y['d']==day]
                adjacent=min((min(abs(start-plan[j]['t']-plan[j]['l']),abs(start+e['l']-plan[j]['t'])) for j in ids),default=600)
                candidates.append((-involved[i],day!=e['d'],not bool(ids),adjacent,abs(start-e['t']),not e['move'],i,day,start))
        if not candidates:
            break
        i,day,start=min(candidates)[-3:]
        plan[i]=dict(plan[i],d=day,t=start)
        moved.append(i)
        current=audit(dict(d,events=plan))
    if not set(map(tuple,current['issues'])).issubset(set(map(tuple,before['issues']))):
        raise ValueError("New overlap found. Original preserved.")
    return dict(current,events=plan,moved=moved,before=before)
