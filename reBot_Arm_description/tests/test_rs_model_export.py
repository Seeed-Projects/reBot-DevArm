"""Regression tests for the two independent RS model exporters."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "RS"
URDF = Path("urdf/reBot_Arm_RS.urdf")
MJCF = Path("mjcf/rs_arm.xml")


class TestModelExport(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "RS"
        for file in ("config/rs_model.json", "config/rs_step.json", "tools/rs_model.py", "tools/model_files.py",
                     "urdf/reBot_Arm_RS.csv", "tools/sync_rs_urdf.py", "tools/sync_rs_mjcf.py", "tools/build_rs_finishes.py"):
            shared = file.startswith("tools/")
            target = (self.root.parent if shared else self.root) / file
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile((ROOT.parent if shared else ROOT) / file, target)

    def export(self, script, *args, check=True):
        # No site packages, CAD library or existing exported robot in the fixture.
        return subprocess.run([sys.executable, "-B", "-S", self.root.parent / "tools" / script, *args],
                              cwd=self.root, check=check, capture_output=True, text=True)

    def test_each_exporter_can_start_without_the_other(self):
        self.export("sync_rs_mjcf.py")
        mjcf = self.root / MJCF
        self.assertEqual(mjcf.read_text(encoding="utf8"), (ROOT / MJCF).read_text(encoding="utf8"))
        self.assertFalse((self.root / URDF).exists())
        mjcf.unlink()

        # Export only needs file names. The consistency suite checks the actual STL data.
        meshes = self.root / "meshes/visual"
        meshes.mkdir(parents=True)
        for src in (ROOT / "meshes/visual").glob("*.stl"):
            (meshes / src.name).touch()
        self.export("sync_rs_urdf.py")
        actual = (self.root / URDF).read_text(encoding="utf8")
        self.assertEqual(actual, (ROOT / URDF).read_text(encoding="utf8"))
        self.assertFalse(mjcf.exists())

    def test_check_is_read_only_and_outputs_round_trip(self):
        script = "build_rs_finishes.py"
        result = self.export(script, "--check", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / URDF).exists())
        self.assertFalse((self.root / MJCF).exists())
        self.export(script)
        self.export(script, "--urdf", self.root / URDF, "--check")
        file = self.root / MJCF
        file.write_bytes(b"local edit")
        result = self.export(script, "--check", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(file.name, result.stdout)
        self.assertEqual(file.read_bytes(), b"local edit")

    def test_legacy_import_preserves_step_alignment_and_new_measurements(self):
        # Reconstruct the original SolidWorks frames using the public CSV.
        source = ET.parse(ROOT / URDF)
        with (ROOT / URDF.with_suffix(".csv")).open(encoding="utf-8-sig", newline="") as f:
            rows = {r["Link Name"]: r for r in csv.DictReader(f)}
        for name in ("link1", "link2", "link3", "link4", "link5", "link6", "gripper_end"):
            row = rows[name]
            origin = source.find(f"joint[@name='{row['Joint Name']}']/origin")
            for field, keys in (("xyz", "XYZ"), ("rpy", ("Roll", "Pitch", "Yaw"))):
                origin.set(field, " ".join(row["Joint Origin " + k] for k in keys))
        for name in ("gripper_left", "gripper_right"):
            row = rows[name]
            limit = source.find(f"joint/child[@link='{name}']/../limit")
            limit.set("effort", row["Limit Effort"])
            limit.set("velocity", row["Limit Velocity"])
        com = source.find("link[@name='link1']/inertial/origin")
        com.set("xyz", "0.00817652280320541 0.00122584211922395 0.0331419658967293")
        file = self.root / "legacy.urdf"
        source.write(file, encoding="utf8")
        self.export("build_rs_finishes.py", "--urdf", file)
        self.export("build_rs_finishes.py", "--urdf", self.root / URDF, "--check")
        for path in (URDF, MJCF, Path("config/rs_model.json")):
            self.assertEqual((self.root / path).read_text(encoding="utf8"),
                             (ROOT / path).read_text(encoding="utf8"))

        # Later upstream measurements must survive the conversion.
        com.set("xyz", "0.008 0.002 0.033")
        source.find("joint[@name='joint2']/origin").set("xyz", "0.0204 0.0272 0.071")
        source.find("joint[@name='joint4']/origin").set("xyz", "0.228 -0.07275 0.0045")
        source.write(file, encoding="utf8")
        self.export("build_rs_finishes.py", "--urdf", file)
        updated = ET.parse(self.root / URDF)
        self.assertEqual(updated.find("link[@name='link1']/inertial/origin").get("xyz"),
                         "0.00765717 0.00101317 0.033")
        self.assertEqual(updated.find("joint[@name='joint2']/origin").get("xyz"),
                         "0.02005717 0.02621317 0.071")
        self.export("build_rs_finishes.py", "--urdf", self.root / URDF, "--check")
        self.assertEqual(updated.find("joint[@name='joint4']/origin").get("xyz"),
                         "0.228 -0.07275 0.0045")

    def test_coupled_limits_must_match(self):
        data = self.root / "config/rs_model.json"
        for field in ("effort", "velocity"):
            with self.subTest(field=field):
                model = json.loads((ROOT / "config/rs_model.json").read_text(encoding="utf8"))
                model["links"]["gripper_right"]["joint"]["limit"][field] = "1"
                data.write_text(json.dumps(model), encoding="utf8")
                result = self.export("build_rs_finishes.py", check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"same {field} limit", result.stderr)

    def test_inertial_rotation_is_applied_once(self):
        upstream = ET.parse(ROOT / URDF)
        path = "link[@name='link2']/inertial"
        inertial = upstream.find(path)
        rpy = "0 0 1.5707963267948966"
        inertial.find("origin").set("rpy", rpy)
        source = self.root / "rotated.urdf"
        upstream.write(source, encoding="utf8")
        self.export("build_rs_finishes.py", "--urdf", source)
        exported = ET.parse(self.root / URDF).find(path)
        self.assertEqual(exported.find("origin").get("rpy"), rpy)
        self.assertEqual(exported.find("inertia").attrib, inertial.find("inertia").attrib)

        # A quarter turn about +Z maps (x, y, z) to (-y, x, z) in the link frame.
        t = {k: float(v) for k, v in inertial.find("inertia").items()}
        expected = (t["iyy"], t["ixx"], t["izz"], -t["ixy"], -t["iyz"], t["ixz"])
        body = ET.parse(self.root / MJCF).find(".//body[@name='link2']/inertial")
        actual = body.get("fullinertia").split()
        self.assertEqual(len(actual), len(expected))
        for value, reference in zip(actual, expected):
            self.assertAlmostEqual(float(value), reference, places=14)

    def test_shared_changes_reach_both_exports(self):
        data = self.root / "config/rs_model.json"
        model = json.loads(data.read_text(encoding="utf8"))
        model["materials"]["rs_base_black"]["rgba"] = "0.1 0.2 0.3 1"
        data.write_text(json.dumps(model), encoding="utf8")
        step = self.root / "config/rs_step.json"
        manifest = json.loads(step.read_text(encoding="utf8"))
        manifest["pinion"]["rad_per_m"] = 100
        step.write_text(json.dumps(manifest), encoding="utf8")

        # Simulate a new measured URDF with a different link order and calibration.
        upstream = ET.parse(ROOT / URDF)
        link = upstream.find("link[@name='link2']")
        link.find("inertial/mass").set("value", "1.975")
        upstream.find("joint[@name='joint2']/limit").set("upper", "3.12")
        for name in ("gripper_joint1", "gripper_joint2"):
            limit = upstream.find(f"joint[@name='{name}']/limit")
            limit.set("effort", "17")
            limit.set("velocity", "0.02")
        upstream.getroot().remove(link)
        upstream.getroot().append(link)
        source = self.root / "upstream.urdf"
        upstream.write(source, encoding="utf8")
        self.export("build_rs_finishes.py", "--urdf", source)
        self.export("build_rs_finishes.py", "--check")
        u = ET.parse(self.root / URDF)
        m = ET.parse(self.root / MJCF)
        self.assertEqual(u.find("material[@name='rs_base_black']/color").get("rgba"), "0.1 0.2 0.3 1")
        self.assertEqual(m.find("asset/material[@name='rs_base_black_mat']").get("rgba"), "0.1 0.2 0.3 1")
        self.assertEqual(u.find("link[@name='link2']/inertial/mass").get("value"), "1.975")
        self.assertEqual(m.find(".//body[@name='link2']/inertial").get("mass"), "1.975")
        self.assertEqual(u.find("joint[@name='joint2']/limit").get("upper"), "3.12")
        self.assertEqual(m.find(".//joint[@name='joint2']").get("range"), "0 3.12")
        self.assertEqual(u.find("joint[@name='pinion_joint']/mimic").get("multiplier"), "100")
        self.assertEqual(u.find("joint[@name='pinion_joint']/limit").get("velocity"), "2")
        self.assertEqual(m.find("custom/numeric[@name='finger_force_limit']").get("data"), "17")
        self.assertEqual(m.find("custom/numeric[@name='finger_speed_limit']").get("data"), "0.02")
        self.assertEqual(m.find("actuator/motor[@joint='joint7']").get("ctrlrange"), "-34 34")
        self.assertEqual(m.find("equality/joint[@name='rack_pinion']").get("polycoef"), "0 100 0 0 0")
        self.assertEqual([j.get("joint") for j in m.findall("actuator/motor")],
                         [f"joint{i}" for i in range(1, 8)])


if __name__ == "__main__":
    unittest.main()
