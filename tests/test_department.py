import unittest
from itertools import combinations
from department import solve


class Department(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = solve()

    def test_coverage(self):
        d = self.data
        self.assertEqual(len(d['missing']),42)
        self.assertEqual(len(d['flags']),8)
        self.assertEqual(sum(e['core'] for e in d['events']),470)
        self.assertEqual(len(d['results']['Original']['gaps']),39)

    def test_no_new_collisions(self):
        events = self.data['events']
        for plan in self.data['results'].values():
            flags = set()
            for i,j in combinations(range(len(events)),2):
                x,y = events[i],events[j]
                if not (x['core'] or y['core']) or x['d']!=y['d']:
                    continue
                p,q = plan['times'][i],plan['times'][j]
                if min(p+x['l'],q+y['l'])<=max(p,q):
                    continue
                if any(x[k] and x[k]==y[k] for k in ('g','f','r')):
                    flags.add((i,j))
            self.assertEqual(flags,set(self.data['flags']))
            for i,e in enumerate(events):
                if not e['move']:
                    self.assertEqual(e['t'],plan['times'][i])

    def test_savings(self):
        r = self.data['results']
        self.assertEqual([v['total'] for v in r.values()],[14880,17310,13725])
        diffs = [v-r['Optimized']['gaps'][g] for g,v in r['Original']['gaps'].items()]
        self.assertGreaterEqual(min(diffs),0)
        self.assertEqual(sum(x>0 for x in diffs),13)
        self.assertEqual(r['Optimized']['moved'],16)
        self.assertEqual(sum(diffs),1155)
