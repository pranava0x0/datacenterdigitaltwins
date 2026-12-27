"""RD115 UPS output sensitivity, independent of the balanced AC load flow."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
TWIN = "schneider-rd115-rapidscale"
HOME = ROOT / "twins" / TWIN


def run_js(code):
    script = """
    const assert = require('node:assert/strict');
    const {rd115Sharing: share} = require('./viewer/model.js');
    global.window = {};
    require('./twins/schneider-rd115-rapidscale/out/scene.js');
    const scene = window.TWIN;
    """ + code
    return subprocess.run(["node", "-e", script], cwd=ROOT, check=True, text=True,
                          stdout=subprocess.PIPE).stdout


class RD115SharingTests(unittest.TestCase):
    def test_scene_and_power_boundaries(self):
        cfg = json.loads((HOME / "power.json").read_text())
        scene = json.loads((HOME / "out/scene.js").read_text().split("=", 1)[1].strip().rstrip(";"))
        power = json.loads((ROOT / f"data/loadflow-{TWIN}.json").read_text())
        bom = json.loads((ROOT / f"data/bom-{TWIN}.json").read_text())
        self.assertEqual(scene["meta"]["power"], power)
        params = scene["meta"]["params"]
        self.assertEqual(cfg["ups_kw_per_train"], params["ups_per_train"] * params["ups_kw"])
        self.assertEqual(cfg["ups_kw_per_train"], 3750)
        self.assertEqual([cfg["operating_states"][k] for k in
                          ("normal", "normal_peak", "train_out", "train_out_peak")], [56, 46, 50, 42])

        # Count IT units in their own modules. The two cooling UPS units serve a separate load.
        def groups(key):
            return [scene["groups"][p[9]] for p in scene["parts"] if scene["types"][p[0]]["key"] == key]

        self.assertEqual(Counter(groups("ups")), Counter({g: 3 for g in groups("ptmod")}))
        self.assertEqual(len(groups("ptmod")), 4)
        self.assertEqual(len(groups("mups")), 2)
        self.assertEqual(len(groups("ups")), next(i["qty"] for i in bom["items"] if i["id"] == "ups-1000kva"))
        self.assertEqual(len(groups("busbar")), 56)
        network = Counter(int(g.split()[-2]) for g in groups("netrack"))
        self.assertEqual(network, {15: 16, 35: 8, 45: 8})
        self.assertEqual(sum(network.elements()), params["net_kw"])
        self.assertEqual(cfg["racks"][1]["n"] * cfg["racks"][1]["kw"], 880)
        for case in power["cases"]:
            live = sum(train["train"].startswith("IT-") for train in case["trains"])
            self.assertAlmostEqual(case["ups_loading_pct"], 100 * case["it_kw"] / (live * 3750), delta=0.051)
            # Recover IT output from the opposite side of the model. Intake is
            # rounded to 0.001 MW and total transformer loss to 0.1 kW.
            a = cfg["assumptions"]
            input_kw = 1000 * case["grid_mw"] - case["loss_kw"] - a["mech_peak_kw"]
            self.assertAlmostEqual(input_kw * a["ups_efficiency"], case["it_kw"], delta=0.55)

    def test_entire_slider_against_independent_balance(self):
        results = json.loads(run_js("""
        const before = JSON.stringify(scene);
        const rows = [];
        for (const n of [3,4]) for (let step=0; step<=40; step++)
          rows.push([n, step, share(scene,n,step/2)]);
        assert.equal(JSON.stringify(scene), before);
        console.log(JSON.stringify(rows));
        """))
        self.assertEqual(len(results), 82)
        for n, step, study in results:
            self.assertEqual((study["ratingKw"], study["networkKw"]), (3750, 880))
            counts = (50, 42, 56) if n == 3 else (56, 46, 56)
            self.assertEqual([m["mode"] for m in study["modes"]], ["Max-Q", "Max-P", "MaxLPS"])
            for mode, racks, kw in zip(study["modes"], counts, (188, 227, 156)):
                total = racks * kw + 8 * (15 + 15 + 35 + 45)
                self.assertEqual((mode["racks"], mode["rackKw"], mode["itKw"]), (racks, kw, total))
                self.assertAlmostEqual(mode["meanKw"] * n, total)
                self.assertAlmostEqual(mode["busiestKw"] * n * 200, total * (200 + step))
                self.assertAlmostEqual(mode["busiestKw"] + (n-1) * mode["otherKw"], total)
                self.assertAlmostEqual(mode["marginKw"] + mode["busiestKw"], 3750)
                self.assertAlmostEqual(mode["crossoverPct"], 100 * (3750*n - total) / total)
                self.assertEqual(mode["marginKw"] < 0, total * (200 + step) > n * 3750 * 200)

    def test_no_substitution_of_incompatible_or_uncurtailed_cases(self):
        run_js("""
        assert.equal(share({...scene,id:'other'},3,0),null);
        for (const bad of [null, NaN, Infinity, -1, 21]) assert.throws(()=>share(scene,3,bad),RangeError);
        assert.throws(()=>share(scene,2,0),RangeError);
        const power = scene.meta.power;
        power.cases.reverse();
        assert.equal(share(scene,3,10).modes[0].racks,50);
        // Changing input efficiency must not change the output-side balance.
        const baseline = share(scene,3,10);
        power.assumptions.ups_efficiency = 0.8;
        assert.deepEqual(share(scene,3,10),baseline);
        power.cases = power.cases.filter(c=>c.active_racks !== 50);
        assert.equal(share(scene,3,0),null);
        assert.ok(share(scene,4,0));
        scene.counts.ups--;
        assert.equal(share(scene,4,0),null);
        """)
