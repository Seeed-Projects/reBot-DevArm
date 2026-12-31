"""Compare the two packaged soft-gripper variants and exercise their contacts."""
from pathlib import Path
import runpy
from xml.etree import ElementTree as ET

import mujoco as mj
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
RS = "Soft_Gripper/mjcf/rs_grasp_scene_soft_gripper.xml"
DM = "Soft_Gripper/mjcf/dm_grasp_scene_soft_gripper.xml"
wrist = runpy.run_path(str(ROOT / "tools/wrist_cameras.py"))
drive = runpy.run_path(str(ROOT / "tests/test_rs_step_gripper.py"))
rviz = runpy.run_path(str(ROOT / "tools/rviz_urdf_compat.py"))
STL = np.dtype([("n", "<f4", 3), ("vertices", "<f4", (3, 3)), ("attr", "<u2")])


@pytest.fixture(scope="module")
def rs():
    return mj.MjModel.from_xml_path(str(ROOT / RS))


@pytest.fixture(scope="module")
def dm():
    return mj.MjModel.from_xml_path(str(ROOT / DM))


def pose(model, data, travel):
    if mj.mj_name2id(model, mj.mjtObj.mjOBJ_JOINT, "joint7") >= 0:
        drive["set_pose"](model, data, travel)
        return data.body("gripper_end")
    data.joint("finger_left").qpos[0] = travel
    data.joint("finger_right").qpos[0] = -travel
    data.joint("pinion_joint").qpos[0] = model.equality("rack_pinion").data[1] * travel
    mj.mj_forward(model, data)
    return data.body("end_link")


def points_in_palm(model, data, palm, name):
    geom = data.geom(name)
    mesh = model.mesh(model.geom_dataid[geom.id])
    start = mesh.vertadr[0]
    vertices = model.mesh_vert[start:start + mesh.vertnum[0]]
    world = vertices @ geom.xmat.reshape(3, 3).T + geom.xpos
    return (world - palm.xpos) @ palm.xmat.reshape(3, 3)


def canonical(node):
    return ET.canonicalize(ET.tostring(node), strip_text=True)


@pytest.mark.parametrize("arm", ["RS", "DM"])
def test_urdf_kinematics_and_rviz(arm):
    base = ROOT / arm / "urdf"
    standard = ET.parse(base / f"reBot_Arm_{arm}.urdf")
    path = ROOT / "Soft_Gripper/urdf" / f"reBot_Arm_{arm}_soft_gripper.urdf"
    soft = ET.parse(path)
    for tag in ("joint", "link/inertial"):
        assert list(map(canonical, standard.findall(tag))) == list(map(canonical, soft.findall(tag)))
    compat = ET.fromstring(rviz["make_rviz_compatible"](path.read_text(encoding="utf8")))
    assert all(len(link.findall("visual")) <= 1 for link in compat.findall("link"))
    for tag in ("visual", "collision"):
        names = sorted(v.get("filename") for v in soft.findall(f".//{tag}/geometry/mesh"))
        assert names == sorted(v.get("filename") for v in compat.findall(f".//{tag}/geometry/mesh"))
        for part in ("mount", "finger"):
            assert names.count(f"../meshes/{part}.stl") == 2
        assert not any(name.endswith(("_finger_black.stl", "/left_finger.stl", "/right_finger.stl"))
                       or ("step_gripper_" in name and name.endswith(("_pla_black.stl", "_wordmark_black.stl")))
                       for name in names)


@pytest.mark.parametrize("arm,sign,gap_mm", [("RS", -1, 3.865), ("DM", 1, 3.766)])
def test_assembly_and_travel(rs, dm, arm, sign, gap_mm):
    model = rs if arm == "RS" else dm
    data = mj.MjData(model)
    path = ROOT / "Soft_Gripper/urdf" / f"reBot_Arm_{arm}_soft_gripper.urdf"
    robot = ET.parse(path)
    for travel in (0, .025, .05, 0):
        palm = pose(model, data, travel)
        for side, direction in (("left", sign), ("right", -sign)):
            for part in ("mount", "finger"):
                name = f"soft_{side}_{part}_visual"
                visual = robot.find(f".//visual[@name='{name}']")
                origin = visual.find("origin")
                matrix = Rotation.from_euler("xyz", np.fromstring(origin.get("rpy"), sep=" "))
                mesh = path.parent / visual.find("geometry/mesh").get("filename")
                stl = np.fromfile(mesh, dtype=STL, offset=84)["vertices"].reshape(-1, 3)
                local = matrix.apply(stl) + np.fromstring(origin.get("xyz"), sep=" ")
                link = data.body(model.geom_bodyid[model.geom(name).id])
                world = local @ link.xmat.reshape(3, 3).T + link.xpos
                expected = (world - palm.xpos) @ palm.xmat.reshape(3, 3)
                actual = points_in_palm(model, data, palm, name)
                for bound in (np.min, np.max):
                    np.testing.assert_allclose(bound(actual, axis=0), bound(expected, axis=0), atol=1e-7)
                if part == "finger":
                    assert min(direction * actual[:, 1]) == pytest.approx(gap_mm / 2000 + travel, abs=1e-6)
                    assert max(actual[:, 0]) == pytest.approx(.02858, abs=2e-6)
                    tip = points_in_palm(model, data, palm, f"soft_{side}_finger_4_collision")
                    assert min(direction * tip[:, 1]) == pytest.approx(gap_mm / 2000 + travel, abs=1e-6)


def test_rs_camera_clearance():
    cameras = wrist["WristCameraAssemblies"].load(ROOT / RS)
    rs = cameras.model
    data = mj.MjData(rs)
    kit = [i for i in range(rs.ngeom) if rs.geom(i).name.startswith("soft_") and rs.geom_contype[i]]
    assert len(kit) == 16
    try:
        for camera, contacts in cameras.contacts.items():
            cameras.select(camera)
            for travel in np.linspace(0, .05, 101):
                pose(rs, data, travel)
                assert all(mj.mj_geomDistance(rs, data, i, j, .02, None) > .015
                           for i in contacts for j in kit)
    finally:
        cameras.select("d405")


def test_rs_hold_and_release(rs):
    data = mj.MjData(rs)
    palm = pose(rs, data, .029)
    cube = data.joint("red_cube_freejoint")
    offset = np.array([-.015, 0., 0.])
    cube.qpos[:3] = palm.xpos + palm.xmat.reshape(3, 3) @ offset
    mj.mj_forward(rs, data)
    for _ in range(700):
        drive["advance"](rs, data, 0)
    pads = {rs.geom(i).name for c in data.contact if rs.geom("red_cube_geom").id in c.geom
            for i in c.geom if rs.geom(i).name != "red_cube_geom"}
    assert pads == {"soft_left_finger_0_collision", "soft_right_finger_0_collision"}
    np.testing.assert_allclose((cube.qpos[:3] - palm.xpos) @ palm.xmat.reshape(3, 3), offset, atol=.001)
    for _ in range(130):
        drive["advance"](rs, data, .05)
    assert cube.qpos[2] < palm.xpos[2] - .02


def test_dm_bilateral_contact(dm):
    data = mj.MjData(dm)
    palm = pose(dm, data, .035)
    cube = dm.body("red_cube")
    start = dm.jnt_qposadr[cube.jntadr[0]]
    data.qpos[start:start + 3] = palm.xpos + palm.xmat.reshape(3, 3) @ [-.015, 0., 0.]
    for travel in (.035, .0205, .05):
        pose(dm, data, travel)
        touched = {dm.geom(i).name for c in data.contact if cube.geomadr[0] in c.geom
                   for i in c.geom if i != cube.geomadr[0]}
        expected = {"soft_left_finger_0_collision", "soft_right_finger_0_collision"}
        assert touched == (expected if travel == .0205 else set())
