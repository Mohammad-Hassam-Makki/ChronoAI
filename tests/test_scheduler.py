import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from app import ROOT, run, export
from model import validate, audit, greedy
from search import optimize
from time import perf_counter


class Schedule(unittest.TestCase):
    def setUp(self):
        self.d = json.loads((ROOT/"sample.json").read_text())

    def test_week(self):
        validate(self.d)
        a = optimize(self.d)
        self.assertEqual((a["count"],a["conflicts"],a["gaps"]),(30,0,0))
        self.assertGreater(a["hits"],greedy(self.d)["hits"])

    def test_repair(self):
        before = optimize(self.d)["plan"]
        t,r = before[0]
        for resource in [r,self.d["classes"][0][2]]:
            self.d["blocked"] = [[resource,t]]
            a = optimize(self.d,before)
            self.assertEqual((a["moved"],a["conflicts"],a["count"]),(1,0,30))
            self.assertNotEqual(before[0],a["plan"][0])

    def test_tiny_rooms(self):
        self.d["rooms"] = {"R":10}
        with self.assertRaisesRegex(ValueError,"capacity"):
            optimize(self.d)

    def test_bad_teacher(self):
        self.d["classes"][0][2] = "Unknown"
        with self.assertRaises(ValueError):
            validate(self.d)

    def test_collision(self):
        self.assertGreater(audit(self.d,[(0,"A-302")]*30,perf_counter())["conflicts"],0)

    def test_timeout(self):
        with self.assertRaisesRegex(ValueError,"unknown"):
            optimize(self.d,seconds=0)

    def test_new_input_and_exports(self):
        self.d["classes"].append(["A9","Data Ethics","Sara"])
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            result = run(self.d,db=folder/"test.sqlite")
            export(result,folder)
            self.assertEqual(result["optimized"]["count"],31)
            self.assertEqual(len((folder/"schedule.csv").read_text(encoding="utf-8-sig").splitlines()),32)
            self.assertNotIn("__RESULT__",(folder/"index.html").read_text(encoding="utf-8"))
