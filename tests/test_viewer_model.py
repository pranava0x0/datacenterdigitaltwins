"""Numerical parity and geometry regressions for the zero-dependency viewer helpers."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import physics


def node(script, payload):
    result = subprocess.run(['node', '-e', script, str(ROOT / 'viewer/model.js')],
                            input=json.dumps(payload), text=True, capture_output=True, check=True)
    return json.loads(result.stdout)


class ViewerModelTests(unittest.TestCase):
    def test_browser_cooling_and_all_tour_stops_match_python(self):
        scenes = [physics.load_scene_js(p) for p in (ROOT / 'twins').glob('*/out/scene.js')]
        models = [s['meta']['model'] for s in scenes if s['meta'].get('model')]
        self.assertTrue(models)
        cases = [(m, u, ts, ta) for m in models for u, ts, ta in
                 itertools.product((0.1, 0.5, 1.0), (25, 35, 40, 45), (-5, 12, 25, 45))]
        got = node("""
const api=require(process.argv[1]),fs=require('node:fs');
console.log(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(c=>api.cooling(...c))));
""", cases)
        keys = {'itKw': 'it_kw', 'liqKw': 'q_liquid_kw', 'airKw': 'q_air_kw',
                'coolingKw': 'p_cooling_kw', 'facKw': 'p_total_kw', 'pue': 'pue',
                'Tret': 'tcs_return_c', 'htReturn': 'ht_return_c', 'totalLpm': 'flow_tcs_lpm'}
        for case, actual in zip(cases, got):
            expected = physics.solve_cooling_state(*case)
            for js, py in keys.items():
                self.assertAlmostEqual(actual[js], expected[py], delta=0.0051, msg=str((case[1:], js)))
            self.assertEqual(actual['freeL'], expected['ht_free_cooling'])
            self.assertEqual(actual['freeA'], expected['lt_free_cooling'])
            for a, e in zip(actual['stops'], expected['stops']):
                for key, tolerance in [('temp_c', .0051), ('flow_lpm', .051), ('heat_kw', .051)]:
                    self.assertAlmostEqual(a[key], e[key], delta=tolerance)

    def test_oriented_bounds_and_clipped_picking(self):
        result = node("""
const api=require(process.argv[1]),assert=require('node:assert/strict');
// A long horizontal cylinder must not contribute its length to Y bounds.
const xpipe=[0,0,4,0,.2,46,.2,0,0],zpipe=[0,0,5,0,.4,38,.4,45,2];
const b=api.bounds([xpipe,zpipe]);
assert.equal(b.lo[1],3.9);assert.equal(b.hi[1],5.2);
assert.ok(b.hi[0]>=23);
// A box straddling the plane is hit at its new cut face; fully hidden boxes miss.
const box=[0,0,2,0,2,4,2,0,-1];
assert.equal(api.rayHit(box,[0,10,0],[0,-1,0],1),9);
assert.equal(api.rayHit(box,[0,10,0],[0,-1,0],-1),Infinity);
assert.equal(api.rayHit(box,[-10,2,0],[1,0,0],1),Infinity);
assert.equal(api.rayHit(box,[-10,1,0],[1,0,0],1),9);
assert.equal(api.rayHit(box,[0,-2,0],[0,1,0],1),2);
const upper=[0,0,5,0,2,1,2,30,-1];
assert.equal(api.rayHit(upper,[0,10,0],[0,-1,0],1),Infinity);
console.log(JSON.stringify(b));
""", None)
        self.assertEqual(result['lo'][1], 3.9)

    def test_gb300_height_bounds(self):
        scene = physics.load_scene_js(ROOT / 'twins/gb300-nvl72-hall/out/scene.js')
        bounds = node("""
const api=require(process.argv[1]),fs=require('node:fs');
console.log(JSON.stringify(api.bounds(JSON.parse(fs.readFileSync(0,'utf8')))));
""", scene['parts'])
        self.assertAlmostEqual(bounds['lo'][1], -.3)
        self.assertAlmostEqual(bounds['hi'][1], 8)

    def test_pod_covers_every_energy_slider_endpoint(self):
        import re
        html = (ROOT / 'viewer/index.html').read_text()
        pod = physics.load_scene_js(ROOT / 'data/pod-gb300-nvl72-hall.js')
        for control, axis, scale in [('sU', 'util', .01), ('sT', 'ts', 1), ('sA', 'ta', 1)]:
            tag = re.search(r'<input[^>]*id="' + control + r'"[^>]*>', html)[0]
            low, high = (float(re.search(attr + r'="([^"]+)"', tag)[1]) * scale
                         for attr in ('min', 'max'))
            self.assertLessEqual(pod['axes'][axis][0], low)
            self.assertGreaterEqual(pod['axes'][axis][-1], high)


if __name__ == '__main__':
    unittest.main()
