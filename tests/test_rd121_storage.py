"""Greenfield RD121 facility tanks, legacy power data and embedded viewer results."""
from contextlib import redirect_stdout
from importlib.util import find_spec
from io import StringIO
import json
import math
import os
from pathlib import Path
import runpy
import shutil
import struct
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import physics
from thermal_storage import isolated_storage

TWIN = "amd-helios-rd121"
HOME = ROOT / "twins" / TWIN


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((HOME / "power.json").read_text())
        self.design = self.config["storage_design"]

    def test_thermal_bundle_without_storage_design(self):
        del self.config["storage_design"]
        expected = physics.load_scene_js(ROOT / "data/thermal-models.js")["twins"][TWIN]
        expected.pop("liquid_frac_scope")
        expected["liquid_frac"] = 0.86  # Historical catalog value, no RD121 attribution.
        read_text = Path.read_text

        def read_input(path, *args, **kwargs):
            if path == HOME / "power.json":
                return json.dumps(self.config)
            return read_text(path, *args, **kwargs)

        with patch.object(Path, "read_text", read_input):
            self.assertEqual(physics.build_thermal_models()["twins"][TWIN], expected)
            self.config["storage_design"] = None
            self.assertEqual(physics.build_thermal_models()["twins"][TWIN], expected)
            self.config["storage_design"] = dict(self.design, ai_liquid_fraction=0)
            self.assertEqual(physics.build_thermal_models()["twins"][TWIN]["liquid_frac"], 0)

    @unittest.skipUnless(find_spec("pandapower"), "Loadflow replay needs pandapower")
    def test_loadflow_without_storage_design(self):
        del self.config["storage_design"]
        script = ROOT / "tools/loadflow.py"
        target = ROOT / "data" / f"loadflow-{TWIN}.json"
        output = StringIO()

        # Supply the legacy input to the real script without overwriting either file.
        def open_study(path, mode="r"):
            if mode == "r":
                self.assertEqual(Path(path), HOME / "power.json")
                return StringIO(json.dumps(self.config))
            self.assertEqual((Path(path), mode), (target, "w"))
            return output

        with patch.object(sys, "argv", [str(script), TWIN]), redirect_stdout(StringIO()):
            runpy.run_path(str(script), init_globals={"open": open_study}, run_name="__main__")
        actual = json.loads(output.getvalue())
        self.assertNotIn("storage_design", actual)
        expected = json.loads(target.read_text())["ride_through"]
        for ride in expected:
            ride.pop("isolated_storage")
        self.assertEqual(actual["ride_through"], expected)

    def test_full_load_and_export_parity(self):
        power = json.loads((ROOT / "data" / f"loadflow-{TWIN}.json").read_text())
        scene = physics.load_scene_js(HOME / "out/scene.js")
        glb = (HOME / "out" / f"{TWIN}.glb").read_bytes()
        length = struct.unpack_from("<I", glb, 12)[0]
        self.assertEqual(json.loads(glb[20:20+length])["extras"]["meta"]["power"], power)
        self.assertEqual(scene["meta"]["power"], power)
        self.assertEqual(power["storage_design"], self.design)
        self.assertEqual(self.design["requirement"], {"minutes": 5, "basis": "maximum cooling capacity"})
        self.assertIn("RD121DS", self.design["reference"])
        self.assertNotIn("http", self.design["reference"])
        self.assertTrue(self.design["engineering_source"]["url"].startswith("https://www.motivaircorp.com/"))
        thermal = physics.load_scene_js(ROOT / "data/thermal-models.js")["twins"][TWIN]
        self.assertEqual(thermal, physics.build_thermal_models()["twins"][TWIN])
        self.assertEqual(thermal["liquid_frac"], self.design["ai_liquid_fraction"])
        self.assertEqual(thermal["liquid_frac"], 0.84)
        self.assertIn("AI rack heat only", thermal["liquid_frac_scope"])
        self.assertEqual(self.config["racks"], [{"n": 40, "kw": 246}, {"n": 22, "kw": 27.27}])
        self.assertEqual(scene["counts"]["suprack"], 22)
        self.assertEqual(scene["counts"]["hframe"], 6 * 40)
        self.assertEqual(scene["counts"]["tank"], 2)
        labels = {t["key"]: t["label"] for t in scene["types"]}
        for key, prefix, supply, ret in (("ht", "ht", 36, 48), ("lt", "chw", 20, 30), ("rack_tcs", "tcs", 40, 49.3)):
            for field, suffix, temp in (("supply_c", "_s", supply), ("return_c", "_r", ret)):
                self.assertEqual(self.design[key][field], temp)
                self.assertTrue(labels[prefix + suffix].endswith(f", {temp} C"))
        tanks = [p for p in scene["parts"] if scene["types"][p[0]]["key"] == "tank"]
        for key, gallons in (("ht", 20000), ("lt", 5000)):
            self.assertEqual(self.design[key]["us_gal"], gallons)
            tank, = [p for p in tanks if f"{gallons:,} gal" in scene["groups"][p[9]]]
            self.assertAlmostEqual(math.pi * (tank[4]/2)**2 * tank[5], gallons * 0.003785411784, delta=0.01)

        expected = isolated_storage(self.design, 40 * 246, 22 * 27.27)
        self.assertEqual(expected["it_kw"], 10439.94)
        self.assertEqual(expected["support_kw"], 599.94)
        self.assertEqual(expected["support_heat_loop"], "lt")
        self.assertEqual(expected["limiting_loops"], ["lt"])
        self.assertEqual(expected["runtime_min"], 6.073)
        self.assertEqual(expected["validation"], "not-validated")
        for key, heat, gallons, dt, mins in (("ht", 8265.60, 20000, 12, 7.668), ("lt", 2174.34, 5000, 10, 6.073)):
            # Independent joule balance using the US gallon definition in cubic inches.
            joules = gallons * 231 * 0.0254**3 * 1000 * 4186 * dt
            self.assertEqual(expected[key]["heat_kw"], heat)
            self.assertAlmostEqual(expected[key]["energy_kwh"], joules / 3.6e6, places=3)
            self.assertAlmostEqual(joules / (heat * 1000 * 60), mins, places=3)
            self.assertEqual(expected[key]["runtime_min"], mins)
        self.assertEqual([r["battery_runtime_min"] for r in power["ride_through"]], [7.2, 5.4])
        for r in power["ride_through"]:
            self.assertEqual(r["isolated_storage"], expected)
            self.assertEqual((r["tank_kwh_thermal"], r["tank_runtime_min"], r["tank_margin_min"]), (1276, 7.3, 3.3))

    def test_independent_tanks_and_heat_conservation(self):
        initial = isolated_storage(self.design, 9840, 599.94)
        self.design["rack_tcs"]["return_c"] = 60
        self.design["requirement"]["minutes"] = 9
        self.assertEqual(isolated_storage(self.design, 9840, 599.94), initial)
        self.design["lt"]["us_gal"] *= 2
        larger = isolated_storage(self.design, 9840, 599.94)
        self.assertEqual(larger["ht"], initial["ht"])
        self.assertEqual(larger["limiting_loops"], ["ht"])
        self.assertEqual(larger["runtime_min"], 7.668)
        self.design["ht"]["return_c"] = 42
        cooler = isolated_storage(self.design, 9840, 599.94)
        self.assertEqual(cooler["lt"], larger["lt"])
        self.assertEqual(cooler["runtime_min"], 3.834)
        for ai, support in [(123.456, 1.23), (9840, 0), (0, 599.94)]:
            result = isolated_storage(self.design, ai, support)
            self.assertEqual(result["ht"]["heat_kw"], round(ai * .84, 2))
            self.assertAlmostEqual(result["ht"]["heat_kw"] + result["lt"]["heat_kw"], round(ai + support, 2))
        self.design["ai_liquid_fraction"] = 0
        all_air = isolated_storage(self.design, 9840, 599.94)
        self.assertEqual(all_air["lt"]["heat_kw"], 10439.94)
        self.assertIsNone(all_air["ht"]["runtime_min"])

    def test_missing_invalid_and_zero(self):
        self.assertIsNone(isolated_storage(None, 9840, 600))
        for bad in ({}, dict(self.design, lt=None), dict(self.design, ai_liquid_fraction=1.1),
                    dict(self.design, ht=dict(self.design["ht"], return_c=30))):
            with self.assertRaises(ValueError):
                isolated_storage(bad, 9840, 600)
        for value in (None, -1, float("nan"), float("inf"), True):
            self.design["ht"]["us_gal"] = value
            with self.assertRaises(ValueError):
                isolated_storage(self.design, 9840, 600)
        self.design["ht"]["us_gal"] = 0
        self.assertEqual(isolated_storage(self.design, 9840, 600)["runtime_min"], 0)
        support_only = isolated_storage(self.design, 0, 600)
        self.assertIsNone(support_only["ht"]["runtime_min"])
        self.assertEqual(support_only["limiting_loops"], ["lt"])
        self.assertIsNone(isolated_storage(self.design, 0, 0)["runtime_min"])


class ViewerTests(unittest.TestCase):
    def test_storage_panel(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Optional browser check needs Playwright and Chrome")
        chrome = os.getenv("CHROME_PATH") or shutil.which("google-chrome") or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if not Path(chrome).is_file():
            self.skipTest("Set CHROME_PATH to run the viewer check")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=chrome, args=["--use-angle=swiftshader"])
            for width, height in [(1366, 900), (390, 844)]:
                with self.subTest(width=width):
                    phone = width < 640
                    page = browser.new_page(viewport={"width": width, "height": height}, is_mobile=phone, has_touch=phone)
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    page.route("https://**", lambda route: route.abort())
                    page.goto((ROOT / "viewer/index.html").as_uri() + f"?twin={TWIN}&test=1")
                    page.wait_for_function("window.__ready === true", timeout=12000)
                    if phone:
                        page.locator("#mobile-details").tap()
                    page.locator("#powerbox > summary").click()
                    panel = page.locator("#tank-study")
                    self.assertTrue(panel.is_hidden())
                    for case, battery in [("0", "7.2"), ("1", "5.4"), ("5", "7.2")]:
                        page.select_option("#pcase", case)
                        self.assertTrue(panel.is_visible())
                        self.assertIn(battery + " min", page.inner_text("#ptable"))
                        self.assertIn("7.3 min", page.inner_text("#ptable"))
                        self.assertEqual(page.locator("#tank-results td:nth-child(2)").all_text_contents(), ["8265.60", "2174.34"])
                        self.assertEqual(page.locator("#tank-results td:last-child").all_text_contents(), ["7.668", "6.073"])
                        self.assertIn("6.073", page.inner_text("#tank-limit"))
                        self.assertIn("5 minutes at maximum cooling capacity", panel.inner_text())
                    panel.locator("summary").click()
                    self.assertIn("84% of AI rack heat", panel.inner_text())
                    self.assertIn("599.94 kW", panel.inner_text())
                    self.assertIn("40 → 49.3 °C", panel.inner_text())
                    self.assertEqual(panel.locator("a").count(), 1)
                    self.assertIn("motivaircorp.com", panel.locator("a").get_attribute("href"))
                    self.assertTrue(page.locator("#right").evaluate("e => e.scrollWidth <= e.clientWidth"))
                    page.select_option("#pcase", "-1")
                    self.assertTrue(panel.is_hidden())
                    self.assertFalse(errors)
                    page.close()
            browser.close()
