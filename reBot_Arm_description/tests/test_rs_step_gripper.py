"""Regression checks for the STEP contact envelope and the passive rack transmission."""
import json
from pathlib import Path
import runpy

import mujoco as mj
import numpy as np
import pytest

RS = Path(__file__).resolve().parents[1] / "RS"
Pinion = runpy.run_path(str(RS.parent / "tools/gripper.py"))["Pinion"]
MODELS = RS / "mjcf"
STEP = json.loads((MODELS.parent / "config/rs_step.json").read_text(encoding="utf8"))
PADS = {f"gripper_{side}_{pad}_pad_collision"
        for side in ("left", "right") for pad in ("front", "rear")}


@pytest.fixture(scope="module")
def model():
    return mj.MjModel.from_xml_path(str(MODELS / "rs_grasp_scene.xml"))


def set_pose(model, data, travel):
    for name in ("joint7", "joint_left", "joint_right"):
        data.joint(name).qpos[0] = travel
    Pinion(model).sync(data, travel)
    mj.mj_forward(model, data)


def test_coupled_drive_limits(model):
    assert model.numeric("finger_force_limit").data[0] == 32
    assert model.numeric("finger_speed_limit").data[0] == .024
    motor = model.actuator("joint7_motor")
    assert motor.ctrllimited[0] and motor.gear[0] == 1
    np.testing.assert_array_equal(motor.ctrlrange, [-64, 64])
    data = mj.MjData(model)
    for sign in (-1, 1):
        data.actuator("joint7_motor").ctrl[0] = sign * 100
        mj.mj_forward(model, data)
        assert data.actuator("joint7_motor").force[0] == sign * 64


def test_step_contacts_and_rotating_solids(model):
    assert model.nu == 7
    rotating = {s.split("/")[-1] for v in STEP["visuals"]
                if v["link"] == "gripper_pinion" for s in v["solids"]}
    assert rotating == {"5-GEAR-1M16C", "2-M7-ROTOR"}
    contacts = {v["mesh"]: v for v in STEP["contacts"] if v["link"].startswith("gripper_")}
    actual = {model.geom(i).name for i in range(model.ngeom)
              if model.geom_contype[i] and model.geom(i).name.startswith("gripper_")
              and model.body(model.geom_bodyid[i]).name.startswith("gripper_")}
    assert actual == set(contacts)
    for name, entry in contacts.items():
        geom = model.geom(name)
        assert entry["source"].startswith("07-RS-GRIPPER_ASM/")
        assert model.body(geom.bodyid[0]).name == entry["link"]
        assert model.mesh(geom.dataid[0]).name == name
        assert geom.group[0] == 3


def test_closure_phase_and_rack_travel(model):
    data = mj.MjData(model)
    gear = STEP["pinion"]
    pitch = gear["pitch_mm"] * .001
    assert pitch == pytest.approx(.003324841, abs=1e-9)
    assert gear["teeth"] == 16
    assert gear["phase_rad"] == pytest.approx(-.16331, abs=1e-4)
    for travel in (0, pitch, .025, .05, 0):
        set_pose(model, data, travel)
        palm, pinion = data.body("gripper_end"), data.body("gripper_pinion")
        frame = palm.xmat.reshape(3, 3)
        np.testing.assert_allclose(frame.T @ (pinion.xpos - palm.xpos), gear["origin"], atol=1e-8)
        # The lower rack lies at -Z. Opening rotates about -X, carrying it toward -Y.
        theta = travel * 2 * np.pi / (16 * pitch)
        c, s = np.cos(theta), np.sin(theta)
        np.testing.assert_allclose(frame.T @ pinion.xmat.reshape(3, 3),
                                   [[1, 0, 0], [0, c, s], [0, -s, c]], atol=1e-6)
        for name in PADS:
            geom = data.geom(name)
            mesh = model.mesh(model.geom_dataid[geom.id])
            start = mesh.vertadr[0]
            points = model.mesh_vert[start:start + mesh.vertnum[0]]
            world = points @ geom.xmat.reshape(3, 3).T + geom.xpos
            side = -1 if "left" in name else 1
            assert min(side * (world - palm.xpos) @ frame[:, 1]) == pytest.approx(travel, abs=1e-6)


def advance(model, data, target):
    drive = data.joint("joint7")
    data.ctrl[:6] = (data.qfrc_bias[:6] - data.qpos[:6] * [80, 100, 100, 35, 25, 18]
                     - data.qvel[:6] * [8, 10, 10, 4, 3, 2.5])
    force = 1800 * (target - drive.qpos[0]) - 18 * drive.qvel[0]
    data.actuator("joint7_motor").ctrl[0] = force  # MuJoCo clamps at the coupled limit.
    mj.mj_step(model, data)


@pytest.mark.parametrize("filename", ["rs_arm.xml", "rs_grasp_scene.xml"])
def test_dynamic_transmission(filename, model):
    if filename == "rs_arm.xml":
        model = mj.MjModel.from_xml_path(str(MODELS / filename))
    ratio = STEP["pinion"]["rad_per_m"]
    slides = ("joint7", "joint_left", "joint_right")
    damping = sum(model.dof_damping[model.joint(j).dofadr[0]] for j in slides)
    damping += model.dof_damping[model.joint("pinion_joint").dofadr[0]] * ratio ** 2
    assert damping == pytest.approx(11., abs=1e-5)
    data = mj.MjData(model)
    set_pose(model, data, 0)
    for target in (.05, 0):
        for _ in range(400):
            advance(model, data, target)
            predicted = data.joint("pinion_joint").qpos[0] / ratio
            for rack in slides:
                travel = data.joint(rack).qpos[0]
                # The two visible racks must stay within the tooth clearance.
                tolerance = .00015 if rack == "joint7" else .00002
                assert abs(predicted - travel) < tolerance
                assert -.00015 <= travel <= .05015
        assert data.joint("joint_left").qpos[0] == pytest.approx(target, abs=.00005)


def test_cube_grasp(model):
    data = mj.MjData(model)
    left, right = data.joint("joint_left"), data.joint("joint_right")
    set_pose(model, data, .028)
    palm = data.body("gripper_end")
    cube = data.joint("red_cube_freejoint")
    offset = np.array([-.032, 0., 0.])
    cube.qpos[:3] = palm.xpos + palm.xmat.reshape(3, 3) @ offset
    mj.mj_forward(model, data)
    for _ in range(700):
        advance(model, data, 0)
    pairs = [{model.geom(i).name for i in c.geom} for c in data.contact]
    assert all({"red_cube_geom", pad} in pairs for pad in PADS)
    assert left.qpos[0] + right.qpos[0] == pytest.approx(.045, abs=.0002)
    np.testing.assert_allclose((cube.qpos[:3] - palm.xpos) @ palm.xmat.reshape(3, 3), offset, atol=.001)
    for _ in range(100):
        advance(model, data, .05)
    assert cube.qpos[2] < palm.xpos[2] - .02
