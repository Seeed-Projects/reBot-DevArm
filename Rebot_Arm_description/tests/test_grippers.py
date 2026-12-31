"""B601 gripper regressions. The triangle sweep also uses optional python-fcl."""
from pathlib import Path
import xml.etree.ElementTree as ET

import mujoco as mj
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
DM = ROOT / "DM"
ARM_POSE = np.deg2rad([0, -45, -60, 0, 0, 0])
RATIO = 118.110641345  # radians per metre of single-finger travel
CUBE_OFFSET = [-.032, 0, 0]


@pytest.fixture(scope="module", params=["colored", "stl"])
def dm(request):
    return mj.MjModel.from_xml_path(str(DM / f"mjcf/rebotarm_b601_{request.param}.xml"))


@pytest.mark.parametrize("arm, fingers", [
    ("DM", ("finger_left", "finger_right")),
    ("RS", ("gripper_joint1", "gripper_joint2")),
])
def test_urdf_finger_limits(arm, fingers):
    robot = ET.parse(ROOT / arm / f"urdf/ReBot_Arm_{arm}.urdf")
    for name in fingers:
        limit = robot.find(f"./joint[@name='{name}']/limit")
        assert float(limit.get("effort")) == 32
        assert float(limit.get("velocity")) == .024
    pinion = robot.find("./joint[@name='pinion_joint']/limit")
    assert float(pinion.get("effort")) == 0
    assert float(pinion.get("velocity")) == pytest.approx(.024 * RATIO)


def test_dm_finger_limits(dm):
    assert dm.numeric("finger_force_limit").data[0] == 32
    assert dm.numeric("finger_speed_limit").data[0] == .024


def test_dm_stl_pad_opening():
    model = mj.MjModel.from_xml_path(str(DM / "mjcf/rebotarm_b601_stl.xml"))
    data = mj.MjData(model)
    for travel in (0., .025, .05):
        data.joint("finger_left").qpos[0] = travel
        data.joint("finger_right").qpos[0] = -travel
        data.joint("pinion_joint").qpos[0] = RATIO * travel
        mj.mj_forward(model, data)
        palm = data.body("end_link")
        axis = palm.xmat.reshape(3, 3)[:, 1]
        for suffix in ("collision", "rear_collision"):
            pads = [model.geom(f"finger_{side}_{suffix}") for side in ("left", "right")]
            for pad in pads:
                # Mesh compilation can permute the local box axes.
                geom = data.geom(pad.id)
                half_width = np.abs(axis @ geom.xmat.reshape(3, 3)) @ pad.size
                center = abs((geom.xpos - palm.xpos) @ axis)
                assert center + half_width == pytest.approx(travel + .021, abs=1e-8)
            gap = mj.mj_geomDistance(model, data, pads[0].id, pads[1].id, .15, None)
            assert gap == pytest.approx(2 * travel, abs=1e-8)


def test_dm_stl_shallow_contact():
    # A 2 nm overlap triggered spurious deep box contacts at some arm poses.
    model = mj.MjModel.from_xml_path(str(DM / "mjcf/rebotarm_b601_stl.xml"))
    data = mj.MjData(model)
    joints = [model.joint(f"joint{i}") for i in range(1, 7)]
    q = [j.qposadr[0] for j in joints]
    lo, hi = np.array([j.range for j in joints]).T
    pads = {model.geom(f"finger_{side}_{suffix}").id for side in ("left", "right")
            for suffix in ("collision", "rear_collision")}
    data.joint("finger_left").qpos[0] = -1e-9
    data.joint("finger_right").qpos[0] = 1e-9
    data.joint("pinion_joint").qpos[0] = -1e-9 * RATIO
    for pose in np.random.default_rng(661).uniform(lo, hi, (128, 6)):
        data.qpos[q] = pose
        mj.mj_fwdPosition(model, data)
        depths = [-c.dist for c in data.contact if set(c.geom) <= pads]
        assert depths and 0 < max(depths) < 1e-6


def test_dm_gripper_mass_properties(dm):
    # The measured 500 g includes both fingers. The pinion is a numerical follower.
    assert dm.body("end_link").subtreemass[0] == pytest.approx(.500, abs=1e-7)
    robot = ET.parse(DM / "urdf/ReBot_Arm_DM.urdf")
    for name in ("end_link", "finger_left_link", "finger_right_link"):
        body = dm.body(name)
        ref = robot.find(f"./link[@name='{name}']/inertial")
        assert body.mass[0] == pytest.approx(float(ref.find("mass").get("value")))
        np.testing.assert_allclose(body.ipos, np.fromstring(ref.find("origin").get("xyz"), sep=" "))

        # MuJoCo diagonalizes fullinertia at compile time. Rotate it back to link axes.
        rotation = np.empty(9)
        mj.mju_quat2Mat(rotation, body.iquat)
        rotation = rotation.reshape(3, 3)
        tensor = rotation @ np.diag(body.inertia) @ rotation.T
        inertia = ref.find("inertia")
        keys = ("ixx", "iyy", "izz", "ixy", "ixz", "iyz")
        xx, yy, zz, xy, xz, yz = (float(inertia.get(k)) for k in keys)
        expected = [[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]]
        np.testing.assert_allclose(tensor, expected, atol=1e-10)


def test_dm_transmission(dm):
    robot = ET.parse(DM / "urdf/ReBot_Arm_DM.urdf")
    pinion = robot.find("./link[@name='gripper_pinion']")
    assert pinion is not None and pinion.find("inertial") is None
    for name, equality, slope in (("finger_right", "opposed_racks", -1),
                                  ("pinion_joint", "rack_pinion", RATIO)):
        mimic = robot.find(f"./joint[@name='{name}']/mimic")
        assert mimic.get("joint") == "finger_left"
        assert float(mimic.get("multiplier")) == slope
        assert float(mimic.get("offset", 0)) == 0
        eq = dm.equality(equality)
        assert eq.obj1id[0] == dm.joint(name).id
        assert eq.obj2id[0] == dm.joint("finger_left").id
        np.testing.assert_allclose(eq.data[:5], [0, slope, 0, 0, 0])

    joint = robot.find("./joint[@name='pinion_joint']")
    origin = np.fromstring(joint.find("origin").get("xyz"), sep=" ")
    np.testing.assert_allclose(dm.body("gripper_pinion").pos, origin)
    np.testing.assert_allclose(np.fromstring(joint.find("axis").get("xyz"), sep=" "), [-1, 0, 0])
    np.testing.assert_allclose(dm.joint("pinion_joint").axis, [-1, 0, 0])
    np.testing.assert_allclose(dm.joint("pinion_joint").range, [0, .05 * RATIO])
    np.testing.assert_allclose(dm.joint("finger_left").range, [0, .05])
    np.testing.assert_allclose(dm.joint("finger_right").range, [-.05, 0])
    assert dm.nu == 0


def drive(dm, data, target, steps):
    # Exercise the passive transmission with a reduced force on the left slide only.
    joints = [dm.joint(f"joint{i}") for i in range(1, 7)]
    q = [j.qposadr[0] for j in joints]
    v = [j.dofadr[0] for j in joints]
    left, right = data.joint("finger_left"), data.joint("finger_right")
    pinion = data.joint("pinion_joint")
    for _ in range(steps):
        data.qfrc_applied[v] = data.qfrc_bias[v] + 80 * (ARM_POSE - data.qpos[q]) - 10 * data.qvel[v]
        force = 700 * (target - left.qpos[0]) - 14 * left.qvel[0]
        left.qfrc_applied[0] = np.clip(force, -8, 8)
        mj.mj_step(dm, data)
        assert abs(left.qpos[0] + right.qpos[0]) < 1e-5
        assert abs(left.qpos[0] - pinion.qpos[0] / RATIO) < 1e-5
    assert not data.warning.number.any()


def place_cube(dm, data):
    palm, cube = data.body("end_link"), dm.body("red_cube")
    start = dm.jnt_qposadr[cube.jntadr[0]]
    pose = data.qpos[start:start + 7]
    pose[:3] = palm.xpos + palm.xmat.reshape(3, 3) @ CUBE_OFFSET
    pose[3:] = palm.xquat
    mj.mj_forward(dm, data)
    return palm, cube, pose


def test_dm_loaded_opening(dm):
    # Start just clear of the 50 mm cube and apply opposing forces to both racks.
    data = mj.MjData(dm)
    arm = [dm.joint(f"joint{i}").dofadr[0] for i in range(1, 7)]
    for i, angle in enumerate(ARM_POSE, 1):
        data.joint(f"joint{i}").qpos[0] = angle
    left, right = data.joint("finger_left"), data.joint("finger_right")
    left.qpos[0], right.qpos[0] = .0253, -.0253
    data.joint("pinion_joint").qpos[0] = RATIO * left.qpos[0]
    mj.mj_forward(dm, data)
    _, cube, _ = place_cube(dm, data)
    limit = dm.numeric("finger_force_limit").data[0]
    for i in range(500):
        data.qfrc_applied[arm] = data.qfrc_bias[arm] - 10 * data.qvel[arm]
        force = limit * min(1., (i + 1) / 30)
        left.qfrc_applied[0], right.qfrc_applied[0] = -force, force
        mj.mj_step(dm, data)
    assert not data.warning.number.any()
    width = 2 * dm.geom_size[cube.geomadr[0], 1]
    assert left.qpos[0] - right.qpos[0] == pytest.approx(width, abs=.0005)


def test_dm_travel_and_cube_release(dm):
    data = mj.MjData(dm)
    for i, angle in enumerate(ARM_POSE, 1):
        data.joint(f"joint{i}").qpos[0] = angle
    mj.mj_forward(dm, data)
    for opening in (.05, 0., .028):
        drive(dm, data, opening, 500)
        assert data.joint("finger_left").qpos[0] == pytest.approx(opening, abs=5e-5)

    palm, cube, pose = place_cube(dm, data)
    drive(dm, data, 0., 700)
    contacts = {dm.geom(g).name for c in data.contact if cube.id in dm.geom_bodyid[c.geom]
                for g in c.geom}
    for side in ("left", "right"):
        assert f"finger_{side}_rear_collision" in contacts
    np.testing.assert_allclose((pose[:3] - palm.xpos) @ palm.xmat.reshape(3, 3), CUBE_OFFSET, atol=.003)
    height = pose[2]
    drive(dm, data, .05, 180)
    assert pose[2] < height - .10


@pytest.mark.parametrize("variant", ["colored", "stl", "rs"])
def test_visible_teeth_clear_both_racks(variant):
    # Convex contact hulls fill tooth valleys. Check the rendered triangles instead.
    fcl = pytest.importorskip("fcl")
    if variant == "rs":
        path = ROOT / "RS/mjcf/rs_arm.xml"
        gear, rack = "step_gripper_pinion_fastener_steel", "step_gripper_{}_anodized_silver"
    else:
        path = DM / f"mjcf/rebotarm_b601_{variant}.xml"
        gear = "gripper_pinion_mesh"
        rack = "finger_{}_crossed_rack_mesh" if variant == "colored" else "finger_{}_mesh"
    m = mj.MjModel.from_xml_path(str(path))
    d = mj.MjData(m)
    objects = {}
    for name in (gear, rack.format("left"), rack.format("right")):
        mesh = m.mesh(name)
        i, = np.flatnonzero((m.geom_type == mj.mjtGeom.mjGEOM_MESH) & (m.geom_dataid == mesh.id))
        v, f = mesh.vertadr[0], mesh.faceadr[0]
        shape = fcl.BVHModel()
        shape.beginModel(mesh.facenum[0], mesh.vertnum[0])
        shape.addSubModel(m.mesh_vert[v:v + mesh.vertnum[0]].astype(float),
                          m.mesh_face[f:f + mesh.facenum[0]])
        shape.endModel()
        objects[i] = fcl.CollisionObject(shape)
    pinion, left, right = objects.values()
    for travel in np.linspace(0, .05, 201):
        if variant == "rs":
            for name in ("joint7", "joint_left", "joint_right"):
                d.joint(name).qpos[0] = travel
        else:
            d.joint("finger_left").qpos[0] = travel
            d.joint("finger_right").qpos[0] = -travel
        d.joint("pinion_joint").qpos[0] = RATIO * travel
        mj.mj_fwdPosition(m, d)
        for i, obj in objects.items():
            obj.setTransform(fcl.Transform(d.geom_xmat[i].reshape(3, 3), d.geom_xpos[i]))
        for finger in (left, right):
            # Allow for solver lag on reversal and catch a rack sliding off the gear.
            assert 20e-6 < fcl.distance(pinion, finger) < 120e-6
