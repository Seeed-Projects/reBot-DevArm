"""Keep the standalone RS package consistent across URDF, MuJoCo and Pinocchio."""
import importlib.util
import json
import runpy
from pathlib import Path
import struct
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
URDF = ROOT / "urdf/ReBot_Arm_RS.urdf"
MODELS = ROOT / "mjcf"
LINKS = ("base_link", "link1", "link2", "link3", "link4", "link5",
         "link6", "gripper_end", "gripper_left", "gripper_right")


def vector(value):
    return [float(x) for x in value.split()]


class TestModelConsistency(unittest.TestCase):
    def test_urdf_and_camera_references(self):
        for path in (URDF, *sorted((ROOT / "cameras/urdf").glob("*.urdf"))):
            for mesh in ET.parse(path).iter("mesh"):
                with self.subTest(source=path.name, mesh=mesh.get("filename")):
                    self.assertTrue((path.parent / mesh.attrib["filename"]).is_file())

    def test_packed_mesh_references(self):
        model = ET.parse(MODELS / "rs_arm.xml")
        # Camera meshes and geoms are separate fragments in the asset and palm sections.
        for inc in list(model.iter("include")):
            inc.extend(ET.parse(MODELS / inc.get("file")).getroot())
        meshes = list(model.find("asset").iter("mesh"))
        names = {mesh.get("name") for mesh in meshes}
        self.assertEqual(len(meshes), len(names))
        self.assertEqual(names, {geom.get("mesh") for geom in model.iter("geom") if geom.get("mesh")})
        for mesh in meshes:
            if mesh.get("file"):
                self.assertTrue((ROOT / mesh.get("file")).is_file(), mesh.get("file"))
        counts = {m.get("name"): len(m.get("face").split()) // 3 for m in meshes if m.get("face")}
        step = json.loads((ROOT / "config/rs_step.json").read_text(encoding="utf8"))
        for part in step["contacts"]:
            self.assertEqual(counts[part["mesh"]], part["triangles"])
        contacts = [geom for geom in model.iter("geom") if geom.get("group") == "3"]
        cameras = json.loads((ROOT / "config/wrist_cameras.json").read_text(encoding="utf8"))
        expected = [p["mesh"] for p in step["contacts"]]
        expected.extend(name for camera in cameras.values() for name in camera["contacts"])
        self.assertCountEqual([geom.get("name") for geom in contacts], expected)
        self.assertEqual({geom.get("mesh") for geom in contacts}, set(counts))

    def test_joint_axes_and_limits_match_urdf(self):
        urdf = ET.parse(URDF)
        model = ET.parse(MODELS / "rs_arm.xml")
        for i in range(1, 7):
            name = f"joint{i}"
            with self.subTest(joint=name):
                source = urdf.find(f"./joint[@name='{name}']")
                joint = model.find(f".//joint[@name='{name}']")
                limits = source.find("limit")
                self.assertEqual(vector(joint.get("axis")), vector(source.find("axis").get("xyz")))
                self.assertEqual(vector(joint.get("range")),
                                 [float(limits.get(k)) for k in ("lower", "upper")])

    def test_visual_finishes_and_black_base(self):
        urdf = ET.parse(URDF)
        model = ET.parse(MODELS / "rs_arm.xml")
        for source in urdf.findall("./material"):
            name = source.get("name") + "_mat"
            actual = model.find(f"./asset/material[@name='{name}']")
            self.assertEqual(vector(actual.get("rgba")), vector(source.find("color").get("rgba")))

        step = json.loads((ROOT / "config/rs_step.json").read_text(encoding="utf8"))
        self.assertEqual(sum(step["instances"].values()), 263)
        self.assertEqual(sum(n for path, n in step["instances"].items() if path.endswith("/2-CD")), 8)
        expected = {"1-BASE-PLATE": "rs_base_black", "2-CD": "rs_cd_silver",
                    "1-COVER": "rs_seeed_green", "1-CLIP": "rs_pla_black"}
        paths = set()
        for item in step["visuals"]:
            for path in item["solids"]:
                paths.add(path)
                name = path.split("/")[-1]
                if name in expected:
                    self.assertEqual(item["material"], expected[name])
        self.assertEqual(paths, set(step["instances"]))

    def test_urdf_and_mujoco_use_same_step_meshes(self):
        step = json.loads((ROOT / "config/rs_step.json").read_text(encoding="utf8"))
        model = ET.parse(MODELS / "rs_arm.xml")
        urdf = ET.parse(URDF)
        visuals = {}
        for link in urdf.findall("link"):
            name = link.get("name")
            files = []
            for visual in link.findall("visual"):
                file = visual.find("geometry/mesh").get("filename")
                files.append(file)
                self.assertNotIn(file, visuals)
                visuals[file] = (name, visual.find("material").get("name"))
            collisions = [m.get("filename") for m in link.findall("collision/geometry/mesh")]
            self.assertCountEqual(collisions, [] if name == "gripper_pinion" else files)
        self.assertEqual(len(visuals), len(step["visuals"]))
        self.assertEqual(len(visuals), 42)
        self.assertEqual(len(urdf.findall("link/collision")), 40)
        meshes = {m.get("name"): m.get("file") for m in model.findall("./asset/mesh")}
        self.assertEqual({s for s in meshes if s.startswith("step_")}, {v["mesh"] for v in step["visuals"]})
        self.assertEqual({v["link"] for v in step["visuals"]}, set(LINKS) | {"gripper_pinion"})
        for item in step["visuals"]:
            name, link = item["mesh"], item["link"]
            with self.subTest(mesh=name):
                self.assertEqual(meshes[name], "meshes/visual/" + name + ".stl")
                self.assertEqual(visuals["../" + meshes[name]], (link, item["material"]))
                geom = model.find(f".//body[@name='{link}']/geom[@mesh='{name}']")
                self.assertEqual(geom.get("material"), item["material"] + "_mat")
                self.assertEqual([geom.get(k) for k in ("group", "contype", "conaffinity", "mass")],
                                 ["1", "0", "0", "0"])
                path = ROOT / meshes[name]
                with path.open("rb") as f:
                    count = struct.unpack_from("<I", f.read(84), 80)[0]
                self.assertEqual(count, item["triangles"])
                self.assertEqual(path.stat().st_size, 84 + 50 * count)

    def test_pinion_follows_slider_without_an_extra_command(self):
        robot = ET.parse(URDF)
        independent = [j.get("name") for j in robot.findall("joint")
                       if j.get("type") != "fixed" and j.find("mimic") is None]
        self.assertEqual(independent, [f"joint{i}" for i in range(1, 7)]
                         + ["gripper_joint1", "gripper_joint2"])
        joint = robot.find("joint[@name='pinion_joint']")
        self.assertEqual(joint.get("type"), "revolute")
        self.assertEqual(joint.find("parent").get("link"), "gripper_end")
        self.assertEqual(joint.find("child").get("link"), "gripper_pinion")
        mimic = joint.find("mimic")
        self.assertEqual(mimic.get("joint"), "gripper_joint1")
        self.assertEqual(float(mimic.get("offset", 0)), 0)
        mjcf = ET.parse(MODELS / "rs_arm.xml")
        gear = mjcf.find(".//body[@name='gripper_pinion']")
        self.assertEqual(vector(joint.find("origin").get("xyz")), vector(gear.get("pos")))
        self.assertEqual(vector(joint.find("axis").get("xyz")), vector(gear.find("joint").get("axis")))
        coef = vector(mjcf.find("equality/joint[@name='rack_pinion']").get("polycoef"))
        self.assertEqual(float(mimic.get("multiplier")), coef[1])
        slide = robot.find("joint[@name='gripper_joint1']/limit")
        for end in ("lower", "upper"):
            self.assertAlmostEqual(float(joint.find("limit").get(end)), float(slide.get(end)) * coef[1])

    @unittest.skipUnless(importlib.util.find_spec("pinocchio"), "optional Pinocchio")
    def test_sdk_dynamics_exclude_the_visual_follower(self):
        import numpy as np
        import pinocchio as pin

        loader = runpy.run_path(str(ROOT / "tools/pinocchio_model.py"))
        model = loader["load_robot_model"](URDF)
        self.assertEqual((model.nq, model.nv), (8, 8))
        self.assertEqual(list(model.names)[-2:], ["gripper_joint1", "gripper_joint2"])
        np.testing.assert_allclose(model.lowerPositionLimit[-2:], 0.)
        np.testing.assert_allclose(model.upperPositionLimit[-2:], .05)
        data = model.createData()
        q, v = pin.neutral(model), np.zeros(model.nv)
        gravity = pin.computeGeneralizedGravity(model, data, q).copy()
        np.testing.assert_allclose(pin.aba(model, data, q, v, gravity), 0., atol=1e-9)

    def test_step_finger_parts_move_with_their_own_slider(self):
        step = json.loads((ROOT / "config/rs_step.json").read_text(encoding="utf8"))
        for finger in ("gripper_left", "gripper_right"):
            parts = {p.split("/")[-1] for v in step["visuals"] if v["link"] == finger for p in v["solids"]}
            self.assertEqual(parts, {"1-CLIP", "2-SLIDER-FIX", "6-SLIDER", "2-RACK-1M", "6-SILICONE-L30W9H2"})

    def test_inertials_and_gripper(self):
        urdf = ET.parse(URDF).getroot()
        root = ET.parse(MODELS / "rs_arm.xml").getroot()
        for name in LINKS:
            with self.subTest(link=name):
                source = urdf.find(f"./link[@name='{name}']/inertial")
                actual = root.find(f".//body[@name='{name}']/inertial")
                self.assertIsNotNone(source)
                self.assertIsNotNone(actual)
                self.assertAlmostEqual(float(source.find("mass").get("value")),
                                       float(actual.get("mass")), delta=1e-8)
                for a, b in zip(vector(source.find("origin").get("xyz")),
                                vector(actual.get("pos"))):
                    self.assertAlmostEqual(a, b, delta=1e-7)
                source_i = source.find("inertia")
                expected = [float(source_i.get(k)) for k in
                            ("ixx", "iyy", "izz", "ixy", "ixz", "iyz")]
                if actual.get("fullinertia") is not None:
                    result = vector(actual.get("fullinertia"))
                else:
                    result = vector(actual.get("diaginertia")) + [0., 0., 0.]
                self.assertEqual(len(result), 6)
                for a, b in zip(expected, result):
                    self.assertAlmostEqual(a, b, delta=1e-8)
        for name in ("joint7", "joint_left", "joint_right"):
            j = root.find(f".//joint[@name='{name}']")
            self.assertIsNotNone(j, name)
            self.assertEqual(vector(j.get("range")), [0., .05])
        for side in ("joint_left", "joint_right"):
            matches = [j for j in root.findall("./equality/joint")
                       if j.get("joint1") == "joint7"
                       and j.get("joint2") == side]
            self.assertEqual(len(matches), 1, side)
            self.assertEqual(vector(matches[0].get("polycoef")), [0., 1., 0., 0., 0.])


if __name__ == "__main__":
    unittest.main()
