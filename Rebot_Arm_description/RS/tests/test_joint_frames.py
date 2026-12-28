"""STEP cylinder axes in base_link, independently of the two XML exporters."""
from pathlib import Path
from xml.etree import ElementTree as ET

import mujoco as mj
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
# Home registration from the mounting holes and motor cylinders (mm). Each
# point is on the motor axis at its joint plane. Signs follow the RS URDF.
Z4 = 217.7461339178548
AXES = (
    ((0, 0, 75), (0, 0, -1)),
    ((20, 26.25, 145), (0, 1, 0)),
    ((-216, 26.25, 145), (0, -1, 0)),
    ((12, 30.75, Z4), (0, -1, 0)),
    ((99, 0, Z4 + 48), (0, 0, 1)),
    ((135.5, 0, Z4), (-1, 0, 0)),
)


@pytest.fixture(scope="module")
def model():
    return mj.MjModel.from_xml_path(str(ROOT / "mjcf/rs_arm.xml"))


def test_both_exports_follow_step_axes(model):
    robot = ET.parse(ROOT / "urdf/ReBot_Arm_RS.urdf")
    data = mj.MjData(model)
    mj.mj_forward(model, data)
    p, rotation = np.zeros(3), np.eye(3)
    for i, (point, direction) in enumerate(AXES, 1):
        joint = robot.find(f"joint[@name='joint{i}']")
        origin = joint.find("origin")
        p += rotation @ np.fromstring(origin.get("xyz"), sep=" ") * 1000
        q, mat = np.empty(4), np.empty(9)
        mj.mju_euler2Quat(q, np.fromstring(origin.get("rpy"), sep=" "), "XYZ")
        mj.mju_quat2Mat(mat, q)
        rotation = rotation @ mat.reshape(3, 3)
        axis = rotation @ np.fromstring(joint.find("axis").get("xyz"), sep=" ")
        idx = model.joint(f"joint{i}").id
        for anchor, unit in ((p, axis), (data.xanchor[idx] * 1000, data.xaxis[idx])):
            np.testing.assert_allclose(anchor, point, rtol=0, atol=1e-8)
            np.testing.assert_allclose(unit, direction, rtol=0, atol=1e-12)


def test_j1_rotor_and_tcp_share_the_motor_axis(model):
    data = mj.MjData(model)
    # Recover the actual turned surface from the compiled mesh. An old mesh
    # in the new link frame can look correct at one angle and still orbit J1.
    mesh = model.mesh("step_link1_anodized_silver")
    geom, = np.flatnonzero(model.geom_dataid == mesh.id)
    first = mesh.vertadr[0]
    vertices = model.mesh_vert[first:first + mesh.vertnum[0]]
    for angle in (0., np.pi / 2, -np.pi / 2, 2.8, -2.8):
        data.joint("joint1").qpos[0] = angle
        mj.mj_forward(model, data)
        tcp = [301.71 * np.cos(angle), -301.71 * np.sin(angle), Z4]
        np.testing.assert_allclose(data.site("tcp").xpos * 1000, tcp, rtol=0, atol=1e-8)
        world = (vertices @ data.geom_xmat[geom].reshape(3, 3).T + data.geom_xpos[geom]) * 1000
        rim = world[np.abs(world[:, 2] - 66.) < 1e-4, :2]
        assert len(rim) >= 12
        np.testing.assert_allclose(np.linalg.norm(rim, axis=1), 6.975, rtol=0, atol=1e-4)
    # Rebasing link1 must not move its measured zero-pose centre of mass.
    data.joint("joint1").qpos[0] = 0.
    mj.mj_forward(model, data)
    np.testing.assert_allclose(data.body("link1").xipos * 1000,
                               [7.83369280320541, .23901211922395, 108.1419658967293],
                               rtol=0, atol=1e-9)
