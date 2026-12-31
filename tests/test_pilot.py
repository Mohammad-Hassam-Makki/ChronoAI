import unittest
import json
from umt import ROOT, pilot, overlaps, Event, minutes


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = pilot()

    def test_counts_and_times(self):
        self.assertEqual(minutes("1:30"),810)
        for plan in self.results.values():
            self.assertEqual(plan["count"],39)
            self.assertEqual(plan["days"],15)
            self.assertEqual(sum(x["length"]==150 for x in plan["events"]),9)
            self.assertEqual(plan["conflicts"]+plan["external"],0)

    def test_invariants(self):
        src = self.results["Original"]["events"]
        for plan in self.results.values():
            for a,b in zip(src,plan["events"]):
                self.assertEqual(a,dict(b,start=a["start"]))
                if a["code"] in ("SD222","HU201"):
                    self.assertEqual(a,b)

    def test_minutes(self):
        self.assertEqual([x["minutes"] for x in self.results.values()],[1440,1890,1230])
        self.assertEqual(self.results["Optimized"]["gaps"]["A9"],495)

    def test_interval_conflict(self):
        lab = Event("A7","CC230L",0,480,150,"R","F1")
        self.assertTrue(overlaps(lab,Event("A8","X",0,570,75,"R","F2")))
        self.assertFalse(overlaps(lab,Event("A8","X",0,630,75,"R","F2")))
