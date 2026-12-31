"""Exercise the contact geometry and named tool frames of the two DM scenes."""
from pathlib import Path

import mujoco as mj
import numpy as np
import pytest

DM = Path(__file__).resolve().parents[1] / "DM"
LINKS = ["base_link"] + [f"link{i}" for i in range(1, 7)]
HAND = ["end_link", "finger_left_link", "finger_right_link"]


@pytest.fixture(scope="module", params=["colored", "stl"])
def scene(request):
    return mj.MjModel.from_xml_path(str(DM / f"mjcf/rebotarm_b601_{request.param}.xml"))


def pose(model, angles=(0, -45, -60, 0, 0, 0)):
    data = mj.MjData(model)
    for i, angle in enumerate(np.deg2rad(angles), 1):
        data.joint(f"joint{i}").qpos[0] = angle
    data.joint("finger_left").qpos[0] = .05
    data.joint("finger_right").qpos[0] = -.05
    data.joint("pinion_joint").qpos[0] = .05 * model.equality("rack_pinion").data[1]
    mj.mj_fwdPosition(model, data)
    return data


def cube_hits(model, data, center):
    """Place the scene's 50 mm cube without a solver step."""
    cube = model.body("red_cube")
    start = model.jnt_qposadr[cube.jntadr[0]]
    data.qpos[start:start + 3] = center
    data.qpos[start + 3:start + 7] = data.body("end_link").xquat
    mj.mj_fwdPosition(model, data)
    assert not data.warning.number.any()
    hits = set()
    for contact in data.contact:
        bodies = model.geom_bodyid[contact.geom]
        if cube.id in bodies:
            hits.update(model.body(i).name for i in bodies if i != cube.id)
    return hits


def test_arm_surface_contacts(scene):
    data = pose(scene)
    stl = np.dtype([("normal", "<3f"), ("vertices", "<f4", (3, 3)), ("attr", "<u2")])
    for name in LINKS:
        # Use a triangle on the original URDF mesh, independent of the convex hulls.
        triangles = np.fromfile(DM / f"meshes/collision/{name}.STL", stl, offset=84)["vertices"]
        a, b, c = triangles.transpose(1, 0, 2)
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        local = triangles[area.argmax()].mean(axis=0)
        body = data.body(name)
        center = body.xpos + body.xmat.reshape(3, 3) @ local
        assert name in cube_hits(scene, data, center)


def test_grasp_and_tool_frames(scene):
    data = pose(scene)
    palm = data.body("end_link")
    rotation = palm.xmat.reshape(3, 3)
    for name, x in (("tcp", 0), ("grasp_center", -.032), ("tcp_legacy", -.105)):
        site = data.site(name)
        np.testing.assert_allclose(site.xpos, palm.xpos + rotation[:, 0] * x, atol=1e-12)
        np.testing.assert_allclose(site.xmat, palm.xmat, atol=1e-12)
        if name != "tcp_legacy":
            assert not cube_hits(scene, data, site.xpos)
    for side, sign in (("left", 1), ("right", -1)):
        # The former 150 mm box extended 61 mm behind the actual finger.
        behind = palm.xpos + rotation @ [-.135, sign * .0605, 0]
        assert not cube_hits(scene, data, behind)
        tip = palm.xpos + rotation @ [-.015, sign * .0605, 0]
        assert f"finger_{side}_link" in cube_hits(scene, data, tip)


def test_self_collision_and_wrist_clearance(scene):
    def contacts(data):
        return {frozenset(scene.body(i).name for i in scene.geom_bodyid[c.geom])
                for c in data.contact if c.dist <= 0}

    robot = set(LINKS + HAND)
    for q in [(0, 0, 0, 0, 0, 0), (0, -45, -60, 0, 0, 18)]:
        data = pose(scene, q)
        assert not any(pair <= robot for pair in contacts(data))

    # Physical surface distance at J6 = 18 degrees. No planner padding in MJCF.
    def geoms(name):
        return np.flatnonzero((scene.geom_bodyid == scene.body(name).id) & (scene.geom_contype != 0))

    distance = min(mj.mj_geomDistance(scene, data, a, b, .05, None)
                   for a in geoms("link4") for b in geoms("link6"))
    assert distance == pytest.approx(.00149999, abs=2e-7)
    folded = pose(scene, (0, -90, -10, 60, -89, 10))
    assert frozenset(("link2", "link5")) in contacts(folded)


def test_collision_margins(scene):
    colored = mj.mj_name2id(scene, mj.mjtObj.mjOBJ_GEOM, "finger_left_front_collision") >= 0
    pad_names = {f"finger_{side}_{section}_collision" for side in ("left", "right")
                 for section in ("front", "mid", "transition", "rear")} if colored else set()
    for name in LINKS + HAND:
        ids = np.flatnonzero(scene.geom_bodyid == scene.body(name).id)
        active = [scene.geom(i) for i in ids if scene.geom_contype[i] or scene.geom_conaffinity[i]]
        assert active
        for geom in active:
            assert geom.contype[0] and geom.conaffinity[0]
            assert not geom.name.endswith("_visual")
            assert geom.margin[0] == (.00015 if geom.name in pad_names else 0.)
            assert geom.gap[0] == 0
            pad_names.discard(geom.name)
    assert not pad_names
