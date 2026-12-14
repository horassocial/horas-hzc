import copy
import json
import unittest
from pathlib import Path
from hzc import evaluate, timestamp, unique_object

ROOT = Path(__file__).resolve().parents[1]

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.p = json.loads((ROOT/'examples/policy.json').read_text())
        self.s = json.loads((ROOT/'examples/snapshot.json').read_text())
        self.now = timestamp('2026-01-01T12:05:00Z')
        self.k = 'supabase.database.bytes'
    def state(self):
        return evaluate(self.p, self.s, self.now)['state']
    def test_degrade(self): self.assertEqual(self.state(), 'DEGRADE')
    def test_allow(self):
        self.s['metrics'][self.k]['used'] = 1
        self.assertEqual(self.state(), 'ALLOW')
    def test_boundary(self):
        self.s['metrics'][self.k]['used'] = 899999
        self.assertEqual(self.state(), 'HOLD')
    def test_over(self):
        self.s['metrics'][self.k]['used'] = 1000000
        self.assertEqual(self.state(), 'HOLD')
    def test_missing(self):
        del self.s['metrics'][self.k]
        self.assertEqual(self.state(), 'HOLD')
    def test_stale(self):
        self.now = timestamp('2026-01-01T12:10:01Z')
        self.assertEqual(self.state(), 'HOLD')
    def test_expired(self):
        self.now = timestamp('2026-01-02T00:00:00Z')
        self.assertEqual(self.state(), 'HOLD')
    def test_future(self):
        self.now = timestamp('2026-01-01T11:59:00Z')
        self.assertEqual(self.state(), 'HOLD')
    def test_negative(self):
        self.s['metrics'][self.k]['used'] = -1
        self.assertEqual(self.state(), 'HOLD')
    def test_bool(self):
        self.s['metrics'][self.k]['used'] = True
        self.assertEqual(self.state(), 'HOLD')
    def test_bad_reserve(self):
        self.p['metrics'][self.k]['reserve'] = 1000000
        self.assertEqual(self.state(), 'HOLD')
    def test_wrong_window(self):
        self.s['metrics'][self.k]['window'] = 'weekly'
        self.assertEqual(self.state(), 'HOLD')
    def test_empty(self):
        self.p['metrics'] = {}
        self.assertEqual(self.state(), 'HOLD')
    def test_unknown_metric(self):
        self.s['metrics']['unknown'] = {}
        self.assertEqual(self.state(), 'HOLD')
    def test_no_plan(self):
        self.s['metrics'][self.k]['planned'] = 0
        self.assertEqual(self.state(), 'HOLD')
    def test_duplicate(self):
        with self.assertRaises(ValueError): unique_object([('a',1),('a',2)])
    def test_exact_warning(self):
        self.s['metrics'][self.k]['used'] = 719999
        self.assertEqual(self.state(), 'DEGRADE')
    def test_inputs_not_mutated(self):
        before=copy.deepcopy((self.p,self.s))
        self.state()
        self.assertEqual((self.p,self.s),before)

if __name__ == '__main__': unittest.main()
