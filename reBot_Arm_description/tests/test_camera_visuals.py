"""Check the shipped wrist meshes against their mating parts in millimetres."""
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation

URDFS = Path(__file__).resolve().parents[1] / "Camera/urdf"


def triangles(link, material):
    parts = []
    for visual in link.findall("visual"):
        if visual.find("material").get("name") != "camera_" + material:
            continue
        mesh = visual.find("geometry/mesh")
        path = URDFS / mesh.get("filename")
        assert mesh.get("scale") == "0.001 0.001 0.001"
        stl = np.fromfile(path, offset=84, dtype="3<f4,(3,3)<f4,<u2")
        points = stl["f1"].astype(float)
        origin = visual.find("origin")
        if origin is not None:
            rotation = Rotation.from_euler("xyz", np.fromstring(origin.get("rpy"), sep=" "))
            points = points @ rotation.as_matrix().T + np.fromstring(origin.get("xyz"), sep=" ") * 1000
        parts.append(points)
    return np.concatenate(parts)


def mesh_edges(tris):
    vertices, indices = np.unique(tris.reshape(-1, 3), axis=0, return_inverse=True)
    faces = indices.reshape(-1, 3)
    return vertices, np.stack((faces, np.roll(faces, -1, axis=1)), axis=2).reshape(-1, 2)


@pytest.mark.parametrize("name", ["d405", "d435i", "gemini2", "uvc32"])
def test_closed_bracket_and_recessed_fasteners(name):
    mount = ET.parse(URDFS / f"{name}.urdf").find("link[@name='camera_mount_link']")
    surface, edges = mesh_edges(triangles(mount, "mount_black"))
    # Every edge must have exactly one oppositely wound neighbour, including
    # the repaired countersink on each of the two imported bracket designs.
    oriented = edges[:, 0] * len(surface) + edges[:, 1]
    reverse = edges[:, 1] * len(surface) + edges[:, 0]
    assert len(np.unique(oriented)) == len(oriented)
    np.testing.assert_array_equal(np.sort(oriented), np.sort(reverse))

    # Fit each drive floor independently. Its normal should pass through the
    # centre of a complete circular rim on the original mounting surface.
    drives, edges = mesh_edges(triangles(mount, "drive"))
    graph = coo_matrix((np.ones(len(edges)), edges.T), shape=(len(drives),) * 2)
    count, labels = connected_components(graph, directed=False)
    assert count == (4 if name == "uvc32" else 6)
    for i in range(count):
        floor = drives[labels == i]
        offset = surface - floor.mean(axis=0)
        normal = np.linalg.eigh(np.cov(floor.T))[1][:, 0]
        depth = offset @ normal
        radius = np.linalg.norm(offset - depth[:, None] * normal, axis=1)
        rim_radius = 3.15 if abs(normal[2]) > .99 else 3.9
        rim = (np.abs(np.abs(depth) - 1.14) < .02) & (np.abs(radius - rim_radius) < .01)
        assert rim.sum() >= 40
        np.testing.assert_allclose(offset[rim].mean(axis=0), normal * depth[rim].mean(), atol=.01)


def test_uvc_board_clearance_and_pilot_holes():
    root = ET.parse(URDFS / "uvc32.urdf")
    mount = root.find("link[@name='camera_mount_link']")
    camera = root.find("link[@name='camera_link']")
    pcb = triangles(camera, "board").reshape(-1, 3)
    np.testing.assert_allclose(np.ptp(pcb, axis=0), [32, 32, 1.6], atol=1e-5)
    pose = root.find("joint[@name='mount_to_camera']/origin")
    rotation = Rotation.from_euler("xyz", np.fromstring(pose.get("rpy"), sep=" "))
    bracket = triangles(mount, "mount_black").reshape(-1, 3)
    bracket = (bracket - np.fromstring(pose.get("xyz"), sep=" ") * 1000) @ rotation.as_matrix()
    for points, radius in [(pcb, 1.1), (bracket, .95)]:
        plane = points[np.abs(points[:, 2]) < 1e-4, :2]
        for x in (-14, 14):
            for y in (-14, 14):
                distances = np.linalg.norm(plane - (x, y), axis=1)
                ring = distances[distances < 1.5]
                assert len(ring) > 40
                np.testing.assert_allclose(ring, radius, atol=1e-4)


def test_shared_optical_textures_and_board_artwork():
    mjcf = URDFS.parents[1] / "RS/mjcf"
    assets = ET.parse(URDFS.parent / "mjcf/assets.xml")
    textures = {t.get("name"): (mjcf / t.get("file")).resolve() for t in assets.iter("texture")}
    assert set(textures) == {"wrist_board", "wrist_mask", "wrist_glass", "wrist_projector"}
    for urdf in URDFS.glob("*.urdf"):
        images = {t.get("filename") for t in ET.parse(urdf).iter("texture")}
        kinds = {Path(filename).stem for filename in images}
        assert "glass" in kinds
        assert ("board" in kinds) == (urdf.stem == "uvc32")
        for filename in images:
            path = (URDFS / filename).resolve()
            assert path.is_file()
            assert path == textures["wrist_" + path.stem]
