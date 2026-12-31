from pathlib import Path
import runpy
import xml.etree.ElementTree as ET

import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

RS = Path(__file__).resolve().parents[1] / "RS"
camera_api = runpy.run_path(str(RS.parent / "tools/wrist_cameras.py"))
CAMERA_MODELS = camera_api["CAMERA_MODELS"]
WristCameraAssemblies = camera_api["WristCameraAssemblies"]
MODEL = RS / "mjcf/rs_grasp_scene.xml"
URDFS = RS.parent / "Camera/urdf"


@pytest.fixture
def scene():
    cameras = WristCameraAssemblies.load(MODEL)
    return cameras.model, mujoco.MjData(cameras.model), cameras


def optical_transform(model_name):
    root = ET.parse(URDFS / f"{model_name}.urdf").getroot()
    joints = {joint.find("child").get("link"): joint for joint in root.findall("joint")}

    def pose(name):
        if name == "gripper_end":
            return np.eye(4)
        joint = joints[name]
        origin = joint.find("origin")
        transform = np.eye(4)
        transform[:3, :3] = Rotation.from_euler("xyz", np.fromstring(origin.get("rpy", "0 0 0"), sep=" ")).as_matrix()
        transform[:3, 3] = np.fromstring(origin.get("xyz", "0 0 0"), sep=" ")
        return pose(joint.find("parent").get("link")) @ transform

    result = pose("camera_color_optical_frame")
    result[:3, :3] = result[:3, :3] @ np.diag([1, -1, -1])
    return result


@pytest.mark.parametrize("name", CAMERA_MODELS)
def test_switch_preserves_simulation_and_uses_urdf_optical_frame(scene, name):
    model, data, cameras = scene
    data.qpos[0] = 0.4
    data.qvel[0] = 0.2
    data.time = 3.25
    state = (data.qpos.copy(), data.qvel.copy(), data.ctrl.copy(), model.body_mass.copy(), model.body_inertia.copy())
    cameras.select(name)
    mujoco.mj_forward(model, data)
    for before, after in zip(state, (data.qpos, data.qvel, data.ctrl, model.body_mass, model.body_inertia)):
        np.testing.assert_array_equal(before, after)
    assert data.time == 3.25
    for variant in CAMERA_MODELS:
        for geom_id in cameras.geoms[variant]:
            assert model.geom_group[geom_id] == (1 if variant == name else 4)
            assert model.geom_rgba[geom_id, 3] == (1 if variant == name else 0)
            assert model.geom_contype[geom_id] == model.geom_conaffinity[geom_id] == 0
        for material_id in cameras.materials[variant]:
            assert model.mat_rgba[material_id, 3] == (1 if variant == name else 0)
    expected = optical_transform(name)
    np.testing.assert_allclose(model.cam_pos[cameras.camera_id], expected[:3, 3], atol=1e-11)
    wxyz = model.cam_quat[cameras.camera_id]
    np.testing.assert_allclose(Rotation.from_quat(wxyz[[1, 2, 3, 0]]).as_matrix(), expected[:3, :3], atol=1e-11)
    assert mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "d405_camera_body") == -1
    assert mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_MESH, "d405_wrist_mount") == -1


def test_front_details_stay_behind_rgb_near_plane(scene):
    model, data, cameras = scene
    near = model.vis.map.znear * model.stat.extent
    for name in CAMERA_MODELS:
        cameras.select(name)
        mujoco.mj_forward(model, data)
        eye = data.cam_xpos[cameras.camera_id]
        forward = -data.cam_xmat[cameras.camera_id].reshape(3, 3)[:, 2]
        details = set()
        for i in cameras.geoms[name]:
            mesh = model.mesh(model.geom_dataid[i])
            # Only surfaces on the camera body must stay entirely behind the
            # near plane. The bracket extends down toward the gripper.
            if "camera_link_" not in model.geom(i).name or not mesh.name.startswith("wrist_details_"):
                continue
            details.add(mesh.name)
            start = mesh.vertadr[0]
            vertices = model.mesh_vert[start:start + mesh.vertnum[0]]
            world = vertices @ data.geom_xmat[i].reshape(3, 3).T + data.geom_xpos[i]
            assert ((world - eye) @ forward).max() < near, mesh.name
        assert f"wrist_details_{name}_glass" in details


def test_invalid_selection_preserves_previous_camera(scene):
    model, _, cameras = scene
    cameras.select("gemini2")
    before = model.cam_pos.copy(), model.cam_quat.copy(), model.geom_group.copy(), model.mat_rgba.copy()
    with pytest.raises(ValueError, match="wrist_camera_model"):
        cameras.select("old_camera")
    for first, second in zip(before, (model.cam_pos, model.cam_quat, model.geom_group, model.mat_rgba)):
        np.testing.assert_array_equal(first, second)
    assert cameras.active == "gemini2"


def test_camera_contacts_follow_selection_and_clear_fingers(scene):
    model, data, cameras = scene
    fingers = [i for i in range(model.ngeom) if model.geom(i).name.startswith(("gripper_left_", "gripper_right_"))]
    all_hulls = set().union(*cameras.contacts.values())
    cube = data.joint("red_cube_freejoint")
    home = cube.qpos.copy()
    for name in (*CAMERA_MODELS, "d405"):
        cameras.select(name)
        ids = cameras.contacts[name]
        for i in all_hulls:
            assert model.geom_contype[i] == model.geom_conaffinity[i] == int(i in ids)
        for travel in np.linspace(0, .05, 101):
            data.qpos[6:9] = travel
            data.joint("pinion_joint").qpos[0] = travel * model.equality("rack_pinion").data[1]
            mujoco.mj_fwdPosition(model, data)
            assert all(mujoco.mj_geomDistance(model, data, i, j, .005, None) > .004
                       for i in ids for j in fingers)
        # Exercise actual broad-phase and contact filtering, including after a switch.
        for i in ids:
            # Touch the highest vertex with the cube's lower face. Placing a
            # small hull entirely inside the cube gives a degenerate GJK probe.
            mesh = model.mesh(model.geom_dataid[i])
            start = mesh.vertadr[0]
            vertices = model.mesh_vert[start:start + mesh.vertnum[0]]
            world = vertices @ data.geom_xmat[i].reshape(3, 3).T + data.geom_xpos[i]
            cube.qpos[:3] = world[world[:, 2].argmax()]
            cube.qpos[2] += model.geom("red_cube_geom").size[2] - .0005
            mujoco.mj_fwdPosition(model, data)
            hits = {g for c in data.contact if model.geom("red_cube_geom").id in c.geom
                    for g in c.geom if g in all_hulls}
            assert i in hits and hits <= set(ids)
        cube.qpos[:] = home


@pytest.mark.parametrize("arm", ["DM", "RS"])
def test_wrist_is_opt_in(arm):
    path = RS.parent / arm / "mjcf" / f"{arm.lower()}_arm.xml"
    bare = mujoco.MjModel.from_xml_path(str(path))
    assert bare.ncam == 0 and bare.nu == 7
    assert not any(bare.geom(i).name.startswith("wrist_") for i in range(bare.ngeom))
    cameras = WristCameraAssemblies.load(path, "uvc32")
    model = cameras.model
    assert model.ncam == 1 and cameras.active == "uvc32"
    assert model.camera("wrist_rgb").bodyid[0] == model.site("tcp").bodyid[0]
    np.testing.assert_array_equal(model.actuator_ctrlrange, bare.actuator_ctrlrange)
    np.testing.assert_array_equal(model.body_mass, bare.body_mass)
    cameras.select("d405")
    assert cameras.active == "d405"
