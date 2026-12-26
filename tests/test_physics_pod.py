import base64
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
