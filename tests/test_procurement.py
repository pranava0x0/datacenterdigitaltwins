"""Exercise the offline supply lab's calculator with only the component CI dependencies."""
from pathlib import Path
import subprocess
import unittest


class ProcurementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        page = (Path(__file__).resolve().parents[1] / 'viz/supply-chain.html').read_text()
        cls.script = page.split('<script id="procurement-model">', 1)[1].split('</script>', 1)[0]

    def run_model(self, checks):
        result = subprocess.run(['node', '-'], input=self.script + """
const assert = require('node:assert/strict');
const { initial, solve, compare } = procurement;
""" + checks, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_baselines_slack_and_handoffs(self):
        self.run_model("""
for (const [scope, finish] of Object.entries({
  new: [85, 110], feed: [62, 82], shell: [24, 42], it: [12, 16],
})) {
  assert.deepEqual(solve(initial(scope)).finish, finish);
}
const state = initial();
const baseline = solve(state);
assert.deepEqual(baseline.lanes.find(l => l.id === 'gen').slack, [23, 28]);
state.delay.gen = 23;
assert.deepEqual(solve(state).drivers, [['Transformer', 'Generator'], ['Transformer']]);
state.delay.gen = 24;
assert.deepEqual(solve(state).finish, [86, 110]);
state.delay.gen = 28;
assert.deepEqual(solve(state).drivers, [['Generator'], ['Transformer', 'Generator']]);
state.delay.gen = 29;
assert.deepEqual(solve(state).finish, [91, 111]);
state.delay.gear = 31;
assert.deepEqual(solve(state).drivers, [['Switchgear', 'Generator'], ['Switchgear', 'Generator']]);
assert.deepEqual(solve(initial()), baseline);
""")

    def test_rack_overlap_and_order_invariance(self):
        self.run_model("""
for (const logic of [0, 5, 20, 104]) for (const hbm of [0, 5, 20, 104])
for (const pack of [0, 3, 104]) for (const optics of [0, 10, 104]) {
  const state = { ...initial('it'), delay: { logic, hbm, pack, optics, tx: 104 } };
  const shift = Math.max(logic, hbm) + pack;
  const { finish, lanes } = solve(state);
  assert.deepEqual(finish, [Math.max(12 + shift, 4 + optics), Math.max(16 + shift, 7 + optics)]);
  assert.equal(lanes.length, 2);
  for (const l of lanes) assert.ok(l.slack.every(v => v >= 0));
  assert.deepEqual(finish, solve({ ...state, delay: { logic: hbm, hbm: logic, pack, optics } }).finish);
}
""")

    def test_alternate_replaces_original_and_review_follows(self):
        self.run_model("""
const state = { ...initial('feed'), delay: { gen: 40 }, bid: { lo: 50, hi: 74, review: 8 } };
assert.deepEqual(solve(state).finish, [60, 82]);
assert.deepEqual(solve(state).drivers, [['Switchgear'], ['Generator']]);
assert.deepEqual(solve({ ...state, bid: null }).finish, [102, 122]);
assert.deepEqual(solve({ ...state, scope: 'shell' }).finish, [24, 42]);
""")

    def test_pareto_uses_all_four_endpoints_and_conditional_tower(self):
        self.run_model("""
const state = initial('shell');
const frontier = basis => compare(state, basis).map(r => !r.better.length);
assert.deepEqual(frontier('installed'), [true, false, false]);
assert.deepEqual(frontier('machine'), [true, false, true]);
assert.deepEqual(compare(state, 'machine').map(r => r.finish), [[24,42],[36,52],[30,52]]);
state.delay.tower = 17;
assert.deepEqual(compare(state, 'machine')[2].finish, [31,52]);
state.delay.tower = 40;
assert.deepEqual(compare(state, 'machine').map(r => r.finish), [[24,42],[36,52],[54,66]]);
state.scope = 'new';
assert.deepEqual(frontier('machine'), [false, false, true]);
assert.equal(state.plant, 0);
assert.deepEqual(state.delay, { tower: 40 });
""")
