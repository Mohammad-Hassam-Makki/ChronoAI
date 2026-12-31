import unittest
from itertools import combinations
from department import solve


class Combined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = solve(combined=True)

    def test_groups(self):
        d = self.data
        self.assertEqual(len(d['missing']),57)
        self.assertEqual(len(d['flags']),9)
        self.assertEqual(sum(e['core'] for e in d['events']),620)
        self.assertEqual(len(d['results']['Original']['gaps']),52)
        self.assertEqual(sum('-D' in e['g'] for e in d['events']),150)

    def test_shared(self):
        for key,count in [('r',17),('f',15)]:
            a,b = [{e[key] for e in self.data['events'] if dept in e['g'] and e[key]}
                   for dept in ('-A','-D')]
            self.assertEqual(len(a&b),count)

    def test_occupancy(self):
        events = self.data['events']
        for result in self.data['results'].values():
            times = result['times']
            flags = set()
            for i,j in combinations(range(len(events)),2):
                a,b = events[i],events[j]
                if a['d']!=b['d'] or not (a['core'] or b['core']):
                    continue
                if min(times[i]+a['l'],times[j]+b['l'])<=max(times[i],times[j]):
                    continue
                if any(a[k] and a[k]==b[k] for k in ('g','r','f')):
                    flags.add((i,j))
            self.assertEqual(flags,set(self.data['flags']))
            for i,e in enumerate(events):
                if not e['move']:
                    self.assertEqual(times[i],e['t'])

    def test_gaps(self):
        results = self.data['results']
        self.assertEqual([r['total'] for r in results.values()],[20055,22215,18270])
        self.assertEqual(results['Optimized']['moved'],21)
        for code,total in [('-A',1155),('-D',630)]:
            diffs = [m-results['Optimized']['gaps'][g] for g,m in results['Original']['gaps'].items() if code in g]
            self.assertGreaterEqual(min(diffs),0)
            self.assertEqual(sum(diffs),total)
