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


@pytest.fixture(scope="module", params=["colored", "stl"])
def dm(request):
    return mj.MjModel.from_xml_path(str(DM / f"mjcf/rebotarm_b601_{request.param}.xml"))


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
    # Hold the arm against gravity. Only the left slide receives a drive force.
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


def test_dm_travel_and_cube_release(dm):
    data = mj.MjData(dm)
    for i, angle in enumerate(ARM_POSE, 1):
        data.joint(f"joint{i}").qpos[0] = angle
    mj.mj_forward(dm, data)
    for opening in (.05, 0., .028):
        drive(dm, data, opening, 500)
        assert data.joint("finger_left").qpos[0] == pytest.approx(opening, abs=5e-5)

    palm = data.body("end_link")
    cube = dm.body("red_cube")
    start = dm.jnt_qposadr[cube.jntadr[0]]
    pose = data.qpos[start:start + 7]
    offset = [-.032, 0, 0]
    pose[:3] = palm.xpos + palm.xmat.reshape(3, 3) @ offset
    pose[3:] = palm.xquat
    mj.mj_forward(dm, data)
    drive(dm, data, 0., 700)
    contacts = {dm.geom(g).name for c in data.contact if cube.id in dm.geom_bodyid[c.geom]
                for g in c.geom}
    for side in ("left", "right"):
        assert f"finger_{side}_rear_collision" in contacts
    np.testing.assert_allclose((pose[:3] - palm.xpos) @ palm.xmat.reshape(3, 3), offset, atol=.003)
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
