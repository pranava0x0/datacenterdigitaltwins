import base64
from collections import Counter
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import physics  # noqa: E402


def load_js_object(path: Path, prefix: str) -> dict:
    txt = path.read_text(encoding="utf-8")
    assert txt.startswith(prefix), f"Expected {path.name} to start with {prefix!r}"
    return json.loads(txt[len(prefix) :].strip().rstrip(";"))


class TestPhysicsAndPod(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = json.loads((ROOT / "twins/catalog.json").read_text(encoding="utf-8"))
        cls.published_ids = [t["id"] for t in cls.catalog if t.get("published")]
        cls.thermal = load_js_object(ROOT / "data/thermal-models.js", "window.THERMAL_MODELS = ")
        cls.pod = load_js_object(ROOT / "data/pod-gb300-nvl72-hall.js", "window.POD_THERMAL = ")

    def test_energy_conservation_across_operating_points(self) -> None:
        model = self.thermal["twins"]["gb300-nvl72-hall"]["model"]
        for util in (0.4, 0.7, 1.0):
            for ts in (25.0, 35.0, 40.0, 45.0):
                for ta in (10.0, 25.0, 40.0):
                    st = physics.solve_cooling_state(model, util, ts, ta)
                    # Q = m_dot * cp * dT on TCS loop
                    m_dot_tcs = st["flow_tcs_lpm"] / 60.0 * physics.RHO_WATER_KG_L
                    q_tcs_check = m_dot_tcs * physics.CP_WATER_KJ_KGK * st["dt_tcs_k"]
                    rel_tcs = abs(q_tcs_check - st["q_liquid_kw"]) / st["q_liquid_kw"]
                    self.assertLess(rel_tcs, 0.01, f"TCS energy error {rel_tcs:.4%} at {(util, ts, ta)}")

                    # Q = m_dot * cp * dT on HT loop
                    m_dot_ht = st["flow_ht_lpm"] / 60.0 * physics.RHO_WATER_KG_L
                    q_ht_check = m_dot_ht * physics.CP_WATER_KJ_KGK * st["dt_ht_k"]
                    rel_ht = abs(q_ht_check - st["q_liquid_kw"]) / st["q_liquid_kw"]
                    self.assertLess(rel_ht, 0.01, f"HT energy error {rel_ht:.4%} at {(util, ts, ta)}")

                    # Total heat rejected at stop 6 matches total facility power
                    self.assertAlmostEqual(st["stops"][5]["heat_kw"], st["p_total_kw"], delta=1.0)
                    self.assertGreaterEqual(st["pue"], 1.0)

    def test_all_published_twins_present_with_provenance(self) -> None:
        twins = self.thermal["twins"]
        self.assertEqual(set(twins.keys()), set(self.published_ids))
        valid_bases = {"confirmed", "reported", "estimate"}
        valid_topos = {"dlc-chiller", "dlc-dry-cooler", "air-chiller", "evap-tower", "hybrid"}

        for tid in self.published_ids:
            t = twins[tid]
            self.assertGreater(t["it_mw"], 0.0, tid)
            self.assertIn(t["it_mw_basis"], valid_bases, tid)
            self.assertIn(t["topology"], valid_topos, tid)
            self.assertIn(t["topology_basis"], valid_bases, tid)
            self.assertGreaterEqual(t["pue_design"], 1.0, tid)
            self.assertIn(t["wue_onsite"]["basis"], valid_bases, tid)
            self.assertGreaterEqual(t["wue_onsite"]["value"], 0.0, tid)
            self.assertIn(t["wue_grid"]["basis"], valid_bases, tid)
            self.assertGreater(t["wue_grid"]["value"], 0.0, tid)
            self.assertTrue(t["wue_grid"]["source"], tid)

    def test_gb300_follow_the_heat_six_stops(self) -> None:
        fth = self.thermal["twins"]["gb300-nvl72-hall"]["follow_the_heat"]
        expected = [
            "GPU Cold Plate",
            "Rack Manifold",
            "CDU Heat Exchanger",
            "Facility Water Loop",
            "Cooling Yard Chillers",
            "Outside Air",
        ]
        self.assertEqual([s["name"] for s in fth["stops"]], expected)

    def test_rd110_rack_and_loop_boundaries(self) -> None:
        root = ROOT / "twins/gb300-nvl72-hall"
        scene = physics.load_scene_js(root / "out/scene.js")
        power = json.loads((root / "power.json").read_text())
        bom = {i["id"]: i for i in json.loads((ROOT / "data/bom.json").read_text())["items"]}
        types = scene["types"]
        counts = Counter(types[p[0]]["key"] for p in scene["parts"])
        # Each rack has two manifolds but contributes only one parallel flow.
        racks = power["racks"][0]
        self.assertEqual((racks["n"], racks["kw"]), (48, 142))
        self.assertEqual((counts["man_s"], counts["man_r"], counts["netrack"]), (48, 48, 48))
        self.assertEqual(bom["rack-manifold"]["qty_basis"], "per rack")
        self.assertEqual(counts["man_s"] + counts["man_r"], racks["n"] * bom["rack-manifold"]["qty"])
        self.assertEqual(bom["cdu-inrow-1350kw"]["qty_basis"], "per hall")
        self.assertEqual(counts["cdu"], bom["cdu-inrow-1350kw"]["qty"])

        twin = self.thermal["twins"]["gb300-nvl72-hall"]
        comparison = twin["loop_comparison"]
        self.assertEqual(comparison, physics.build_thermal_models()["twins"][twin["id"]]["loop_comparison"])
        self.assertEqual(comparison["validation"], "not-validated")
        d = comparison["rd110"]
        labels = {t["key"]: t["label"] for t in types}
        for pipe, field, temp in (("tcs_s", "tcs_supply_c", 40), ("tcs_r", "tcs_return_c", 50),
                                  ("ht_s", "ht_supply_c", 37), ("ht_r", "ht_return_c", 47)):
            self.assertEqual(d[field], temp)
            self.assertTrue(labels[pipe].endswith(f", {temp} C"))

        # Independent SI check. Only compute heat enters the liquid loop.
        q_w = 142000 * 0.87
        modeled_rise = q_w / (4184 * (119 / 60))
        design_lpm = 60 * q_w / (4184 * 10)
        w = comparison["water_balance"]
        self.assertEqual(comparison["lenovo"]["rack_lpm"], 119)
        self.assertAlmostEqual(w["liquid_kw_per_rack"], q_w / 1000)
        self.assertAlmostEqual(w["rack_lpm_for_design_rise"], design_lpm, places=3)
        self.assertAlmostEqual(w["hall_lpm_for_design_rise"], 48 * design_lpm, places=3)
        self.assertAlmostEqual(w["modeled_tcs_return_c"], 40 + modeled_rise, places=3)
        self.assertAlmostEqual(w["modeled_ht_return_c"], 37 + modeled_rise, places=3)
        state = twin["follow_the_heat"]
        self.assertEqual(state["it_kw"], sum(r["kw"] * r["n"] for r in power["racks"]))
        self.assertEqual(state["flow_tcs_lpm"], 48 * 119)
        self.assertEqual(state["tcs_return_c"], w["modeled_tcs_return_c"])
        self.assertEqual(state["ht_return_c"], w["modeled_ht_return_c"])

    def test_rd110_comparison_rejects_mixed_or_interpolated_evidence(self) -> None:
        model = self.thermal["twins"]["gb300-nvl72-hall"]["model"]
        with self.assertRaisesRegex(ValueError, "RD110"):
            physics.rd110_loop_comparison(dict(model, rack_kw_max=135))
        table = model["flow_table"]
        for rows in ([row for row in table if row[0] != 40], table + [[40, 177]]):
            with self.assertRaisesRegex(ValueError, "LP2357"):
                physics.rd110_loop_comparison(dict(model, flow_table=rows))

    def test_pod_reconstruction_rmse_under_0p25c_and_size(self) -> None:
        pod_path = ROOT / "data/pod-gb300-nvl72-hall.js"
        self.assertLess(pod_path.stat().st_size, 80 * 1024)

        nx, ny, nz = self.pod["dims"]
        n_vox = nx * ny * nz
        mean_bytes = base64.b64decode(self.pod["mean_i16_b64"])
        self.assertEqual(len(mean_bytes), n_vox * 2)
        k_modes = int(self.pod["k_modes"])
        self.assertEqual(len(self.pod["modes_i8_b64"]), k_modes)
        for k_i in range(k_modes):
            self.assertEqual(len(base64.b64decode(self.pod["modes_i8_b64"][k_i])), n_vox)

        try:
            import numpy as np
            import scipy  # noqa: F401
        except ImportError:
            self.skipTest("numpy/scipy unavailable under stdlib-only python3 -S")

        mean_raw = np.frombuffer(mean_bytes, dtype="<i2").astype(np.float64)
        mean_field = mean_raw * float(self.pod["mean_scale"])
        self.assertEqual(mean_field.shape, (n_vox,))

        modes = np.zeros((n_vox, k_modes), dtype=np.float64)
        for k_i in range(k_modes):
            raw = np.frombuffer(base64.b64decode(self.pod["modes_i8_b64"][k_i]), dtype="i1").astype(np.float64)
            modes[:, k_i] = raw * float(self.pod["mode_scales"][k_i])

        weights = np.array(self.pod["weights"], dtype=np.float64)
        axes = self.pod["axes"]
        model = self.thermal["twins"]["gb300-nvl72-hall"]["model"]
        scene = physics.load_scene_js(ROOT / "twins/gb300-nvl72-hall/out/scene.js")
        grid = physics.extract_hall_heat_sources(scene, nx, ny, nz)

        sq_errors = []
        idx = 0
        for u in axes["util"]:
            for ts in axes["ts"]:
                for ta in axes["ta"]:
                    t_full = physics.solve_hall_3d(grid, model, u, ts, ta)
                    t_rec = mean_field + modes @ weights[idx]
                    sq_errors.append((t_full - t_rec) ** 2)
                    idx += 1

        rmse = float(np.sqrt(np.mean(np.concatenate(sq_errors))))
        self.assertLess(rmse, 0.25, f"POD RMSE {rmse:.4f} C >= 0.25 C")

    def test_node_check_generated_js(self) -> None:
        for rel in ("data/thermal-models.js", "data/pod-gb300-nvl72-hall.js"):
            proc = subprocess.run(
                ["node", "--check", str(ROOT / rel)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"node --check failed for {rel}: {proc.stderr}")


if __name__ == "__main__":
    unittest.main()
