"""B601 gripper regressions. The triangle sweep also uses optional python-fcl."""
from pathlib import Path
import xml.etree.ElementTree as ET

import mujoco as mj
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
DM = ROOT / "DM"
DM_ARM = DM / "mjcf/dm_arm.xml"
DM_SCENE = DM / "mjcf/dm_grasp_scene.xml"
ARM_POSE = np.deg2rad([0, -45, -60, 0, 0, 0])
RATIO = 118.110641345  # radians per metre of single-finger travel
CUBE_OFFSET = [-.032, 0, 0]


@pytest.fixture(scope="module")
def dm():
    return mj.MjModel.from_xml_path(str(DM_SCENE))


@pytest.mark.parametrize("arm, fingers", [
    ("DM", ("finger_left", "finger_right")),
    ("RS", ("gripper_joint1", "gripper_joint2")),
])
def test_urdf_finger_limits(arm, fingers):
    robot = ET.parse(ROOT / arm / f"urdf/reBot_Arm_{arm}.urdf")
    for name in fingers:
        limit = robot.find(f"./joint[@name='{name}']/limit")
        assert float(limit.get("effort")) == 32
        assert float(limit.get("velocity")) == .024
    pinion = robot.find("./joint[@name='pinion_joint']/limit")
    assert float(pinion.get("effort")) == 0
    assert float(pinion.get("velocity")) == pytest.approx(.024 * RATIO)


def test_dm_arm_and_grasp_scene(dm):
    arm = mj.MjModel.from_xml_path(str(DM_ARM))
    assert (arm.nq, arm.nv, arm.nu, arm.nmocap) == (9, 9, 7, 0)
    assert (dm.nq, dm.nv, dm.nu, dm.nmocap) == (30, 27, 7, 1)
    assert dm.camera("overhead_rgb").id == 0
    for name in ("task_table", "red_cube", "blue_block", "yellow_cylinder", "ik_target"):
        assert dm.body(name).id > 0
        assert mj.mj_name2id(arm, mj.mjtObj.mjOBJ_BODY, name) == -1
    # Existing trajectories use these offsets after the three free objects.
    for i in range(arm.njnt):
        joint = arm.joint(i)
        scene_joint = dm.joint(joint.name)
        assert scene_joint.qposadr[0] == joint.qposadr[0] + 21
        assert scene_joint.dofadr[0] == joint.dofadr[0] + 18
    np.testing.assert_array_equal(arm.actuator_ctrlrange, dm.actuator_ctrlrange)
    poses = []
    for model in (arm, dm):
        data = mj.MjData(model)
        for i, angle in enumerate(ARM_POSE, 1):
            data.joint(f"joint{i}").qpos[0] = angle
        mj.mj_forward(model, data)
        poses.append(np.r_[data.site("tcp").xpos, data.site("tcp").xmat])
    np.testing.assert_allclose(*poses, atol=1e-12)


def test_dm_finger_limits(dm):
    assert dm.numeric("finger_force_limit").data[0] == 32
    assert dm.numeric("finger_speed_limit").data[0] == .024


# Pad X intervals and widths (left, right) in mm. Each inner face extends
# 0.027532 mm past the midplane at zero travel in the colored mesh.
PAD_INSET = .027532 / 1000
DM_PADS = {
    "front_collision": (-30, 0, 12.74160, 12.74376),
    "mid_collision": (-44, -30, 12.74160, 12.78122),
    "transition_collision": (-49, -44, 14.21841, 14.62104),
    "rear_collision": (-64.80933, -49, 31.37753, 31.96265),
}


def test_dm_pad_opening(dm):
    model = dm
    data = mj.MjData(model)
    for i, angle in enumerate(ARM_POSE, 1):
        data.joint(f"joint{i}").qpos[0] = angle
    fingers = {model.body(f"finger_{side}_link").id for side in ("left", "right")}
    for travel in np.linspace(0, .05, 101):
        data.joint("finger_left").qpos[0] = travel
        data.joint("finger_right").qpos[0] = -travel
        data.joint("pinion_joint").qpos[0] = RATIO * travel
        mj.mj_fwdPosition(model, data)
        # Opposing fingers are excluded from contact, even at full closure.
        assert not any(set(model.geom_bodyid[c.geom]) == fingers for c in data.contact)
        palm = data.body("end_link")
        for suffix, (lo, hi, left, right) in DM_PADS.items():
            gap = 0.
            for side, sign, width in (("left", 1, left), ("right", -1, right)):
                pad = model.geom(f"finger_{side}_{suffix}")
                assert pad.contype[0] and pad.conaffinity[0] and pad.margin[0] == .00015
                mesh = model.mesh(pad.dataid[0])
                start = mesh.vertadr[0]
                vertices = model.mesh_vert[start:start + mesh.vertnum[0]]
                # The compiled bounding box rotates with the mesh principal axes.
                # Measure the actual contact vertices in the end_link frame.
                geom = data.geom(pad.id)
                world = vertices @ geom.xmat.reshape(3, 3).T + geom.xpos
                local = (world - palm.xpos) @ palm.xmat.reshape(3, 3)
                x, y = local[:, 0], sign * local[:, 1]
                np.testing.assert_allclose([x.min(), x.max(), np.ptp(y)],
                                           np.array([lo, hi, width]) / 1000, atol=1e-8)
                assert y.min() == pytest.approx(travel - PAD_INSET, abs=1e-8)
                gap += y.min()
            assert gap == pytest.approx(2 * (travel - PAD_INSET), abs=1e-8)


def test_dm_mass_properties(dm):
    # The measured 500 g includes both fingers. The pinion is a numerical follower.
    assert dm.body("end_link").subtreemass[0] == pytest.approx(.500, abs=1e-7)
    robot = ET.parse(DM / "urdf/reBot_Arm_DM.urdf")
    arm = ["base_link"] + [f"link{i}" for i in range(1, 7)]
    for name in arm + ["end_link", "finger_left_link", "finger_right_link"]:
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
        # The 3.8 diagonalizer leaves up to 2.2e-9 kg m² on the long links.
        tolerance = 3e-9 if name in ("link2", "link3") else 1e-10
        np.testing.assert_allclose(tensor, expected, rtol=0, atol=tolerance)


def test_dm_transmission(dm):
    robot = ET.parse(DM / "urdf/reBot_Arm_DM.urdf")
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


def test_dm_motor_interface(dm):
    """Match RS channel order, with DM effort limits and opposed finger forces."""
    robot = ET.parse(DM / "urdf/reBot_Arm_DM.urdf")
    arm = [f"joint{i}" for i in range(1, 7)]
    slides = ["finger_left", "finger_right"]
    dofs = [dm.joint(name).dofadr[0] for name in arm + slides]
    limits = [float(robot.find(f"./joint[@name='{name}']/limit").get("effort")) for name in arm]
    limits.append(2 * dm.numeric("finger_force_limit").data[0])
    assert dm.nu == 7 and dm.na == 0
    assert [dm.actuator(i).name for i in range(7)] == [f"joint{i}_motor" for i in range(1, 8)]
    assert dm.actuator_ctrllimited.all()
    np.testing.assert_array_equal(dm.actuator_ctrlrange, np.outer(limits, [-1, 1]))

    data = mj.MjData(dm)
    for scale in (0, 1, -1, 100, -100):
        data.ctrl[:] = scale * np.arange(1, 8)
        mj.mj_forward(dm, data)
        force = np.clip(data.ctrl, -np.array(limits), limits)
        expected = np.zeros(dm.nv)
        expected[dofs] = [*force[:6], force[6] / 2, -force[6] / 2]
        # No motor force on the passive pinion or free objects in the scene.
        np.testing.assert_allclose(data.qfrc_actuator, expected, atol=1e-12)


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
    pose[:3] = data.site("grasp_center").xpos
    pose[3:] = palm.xquat
    mj.mj_forward(dm, data)
    return palm, cube, pose


@pytest.mark.parametrize("control", ["qfrc_applied", "ctrl"])
def test_dm_loaded_opening(dm, control):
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

    def apply_force(force):
        torque = data.qfrc_bias[arm] - 10 * data.qvel[arm]
        if control == "ctrl":
            data.ctrl[:6] = torque
            data.ctrl[6] = 2 * force
        else:
            data.qfrc_applied[arm] = torque
            left.qfrc_applied[0], right.qfrc_applied[0] = force, -force
        mj.mj_step(dm, data)

    for i in range(500):
        apply_force(-limit * min(1., (i + 1) / 30))
    assert not data.warning.number.any()
    width = 2 * dm.geom_size[cube.geomadr[0], 1]
    assert left.qpos[0] - right.qpos[0] == pytest.approx(width, abs=.0005)

    # After holding the cube, reopen both slides with the same input method.
    speed = dm.numeric("finger_speed_limit").data[0]
    for i in range(350):
        target = width / 2 + min(.006, i * speed * dm.opt.timestep)
        force = np.clip(1800 * (target - left.qpos[0]) - 18 * left.qvel[0], -limit, limit)
        apply_force(force)
    assert not data.warning.number.any()
    assert left.qpos[0] - right.qpos[0] == pytest.approx(width + .012, abs=.0001)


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


@pytest.mark.parametrize("variant", ["dm", "rs"])
def test_visible_teeth_clear_both_racks(variant):
    # Convex contact hulls fill tooth valleys. Check the rendered triangles instead.
    fcl = pytest.importorskip("fcl")
    if variant == "rs":
        path = ROOT / "RS/mjcf/rs_arm.xml"
        gear, rack = "step_gripper_pinion_fastener_steel", "step_gripper_{}_anodized_silver"
    else:
        path = DM_ARM
        gear = "gripper_pinion_mesh"
        rack = "finger_{}_crossed_rack_mesh"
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
