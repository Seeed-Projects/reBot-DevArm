"""Rebuild B601-DM MuJoCo contact includes from the packaged STL meshes."""
import argparse
import hashlib
import re
import json
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull

DESCRIPTION = Path(__file__).resolve().parents[1]
MESHES = DESCRIPTION / "DM/meshes"
OUTPUT = MESHES / "collision"
ARM = DESCRIPTION / "DM/mjcf/dm_arm.xml"

# Only the builder needs these shared utilities. The generated XML is standalone.
from model_files import sync_files
from mesh_pack import STL, include_xml
from contact_geometry import cut, slab


def shells(triangles):
    """Number connected shells by the lexicographically first vertex in each."""
    points, ids = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    ids = ids.reshape(-1, 3)
    edges = (ids.ravel(), np.roll(ids, -1, axis=1).ravel())
    graph = coo_matrix((np.ones(ids.size, dtype=bool), edges), shape=(len(points), len(points)))
    count, labels = connected_components(graph, directed=False)
    for index in range(count):
        yield triangles[labels[ids[:, 0]] == index]


def slices(part, axis, *bounds):
    """Clip both sides of each plane in link-local mm, retaining the cut edges."""
    for position in bounds:
        yield cut(part, axis, position, -1)
        part = cut(part, axis, position, 1)
    yield part


def parts(link, index, triangles):
    # Separate the feet, side plates, flanges and slots before taking hulls.
    # A single convex mesh across these recesses can block the adjoining joint.
    x, y, z = range(3)
    if link == "base_link" and index == 0:
        yield from slices(triangles, z, 14.001)
    elif link == "link1" and index == 0:
        left, foot, right = slices(triangles, y, -35.125, 35.125)
        yield foot
        for side in (left, right):
            yield from slices(side, z, 3.5)
    elif link == "link2" and index in (1, 2):
        left, j3, rail, j2, right = slices(triangles, x, -243.95, -218, -46, -20.05)
        yield from slices(left, x, -251.82, -247.904)
        for bracket in (j3, j2):
            if index == 1:
                yield from slices(bracket, z, -61.499)
            else:
                yield bracket
        yield from slices(rail, x, -201, -181, -83, -63)
        yield from slices(right, x, -16.096, -12.18)
    elif link == "link2" and index == 16:
        yield from slices(triangles, x, -221, -200, -181, -83, -64, -43)
    elif link == "link3" and index in (0, 1):
        elbow, *rail = slices(triangles, x, 54, 76, 151, 172, 208, 223)
        yield from slices(elbow, y, -50, -41.5, -18)
        yield from rail
    elif link == "link4" and index in (0, 1):
        yield from slices(triangles, y, -37.5, -35, -25, -13.29, -4.501)
    elif link == "link4" and index == 16:
        start, slot, middle, hole, end = slices(triangles, x, 36.31, 46.3, 59.57, 97.04)
        yield start
        yield from slices(slot, z, -30)
        yield middle
        yield from slices(hole, z, -30)
        yield end
    elif link == "link5" and index == 3:
        yield from slices(triangles, z, 5.5)
    elif link == "link5" and index in (6, 13):
        yield from slices(triangles, z, 25, 55)
    elif link == "link6" and index in (0, 1):
        # Preserve the two edges of the rotating wrist shell facing link4.
        low, mid, high = slices(triangles, y, -15, 15)
        yield mid
        for edge in (low, high):
            if index == 1:
                front, back = slices(edge, z, 6.68429)
                yield front
                yield from slices(back, x, -7.83, -4.54, 4.54, 7.83)
            else:
                yield edge
    elif link == "end_link" and index in (4, 5):
        yield from slices(triangles, y, -85, -39, -24, -15, 15, 24, 39, 85)
    else:
        yield triangles


def hull_mm(triangles):
    # Round to STL precision in metres before choosing the extreme vertices.
    points = (triangles.reshape(-1, 3) / 1000).astype(np.float32)
    return ConvexHull(np.unique(points, axis=0).astype(float))


def hulls(link, triangles):
    """Drop fully enclosed solids without changing the exterior contact surface."""
    items = []
    for index, shell in enumerate(shells(triangles)):
        for part in parts(link, index, shell.astype(float) * 1000):
            hull = hull_mm(part)
            vertices = hull.points[hull.vertices]
            items.append((vertices, vertices.min(0), vertices.max(0), hull))
    for index, (vertices, lo, hi, hull) in enumerate(items):
        for _, lower, upper, other in items:
            if other.volume <= hull.volume or (lo < lower).any() or (hi > upper).any():
                continue
            planes = other.equations
            if np.all(vertices @ planes[:, :3].T + planes[:, 3] <= 1e-12):
                break
        else:
            yield index, vertices


def mesh_xml(name, vertices):
    xyz = " ".join(f"{v:.9g}" for v in vertices.ravel())
    return f'  <mesh name="{name}" vertex="{xyz}"/>'


def contact_files():
    manifest = json.loads((DESCRIPTION / "source.json").read_text(encoding="utf8"))
    hashes = {entry["path"]: entry["sha256"] for entry in manifest["files"]}

    def read_mesh(path):
        # Shell indices and cut planes are specific to the packaged CAD export.
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != hashes[path.relative_to(DESCRIPTION).as_posix()]:
            raise ValueError(f"Review DM contact cuts for the changed source mesh: {path.name}")
        return np.frombuffer(content, dtype=STL, offset=84)["points"]

    arm, gripper = [], []
    xml = ARM.read_text(encoding="utf8")
    for link in ("base_link", *(f"link{i}" for i in range(1, 7)), "end_link"):
        palm = link == "end_link"
        source = MESHES / "collision" / ("gripper_base.stl" if palm else f"{link}.STL")
        group = "palm_collision" if palm else "arm_collision"
        geoms = []
        for index, vertices in hulls(link, read_mesh(source)):
            mesh = f"{link}_hull_{index}"
            (gripper if palm else arm).append(mesh_xml(mesh, vertices))
            # Retain the old palm geom name on the central housing.
            name = "gripper_palm_collision" if palm and index == 8 else mesh
            geoms.append(f'  <geom class="{group}" name="{name}" mesh="{mesh}"/>')
        # Replace just this link's contiguous generated hulls. Keep all hand-written geoms.
        pattern = rf'(?m)^([ ]*)<geom class="{group}" [^>\n]*mesh="{link}_hull_\d+" */>\n'
        rows = list(re.finditer(pattern, xml))
        if not rows or any(a.end() != b.start() for a, b in zip(rows, rows[1:])):
            raise ValueError(f"Expected one generated contact block on {link}")
        block = "".join(rows[0][1] + row.strip() + "\n" for row in geoms)
        xml = xml[:rows[0].start()] + block + xml[rows[-1].end():]

    # Split the widening shoulder of each pad. The front and rear are existing STLs.
    for side in ("left", "right"):
        source = MESHES / "visual" / f"colored_{side}_finger_finger_black.stl"
        finger = read_mesh(source).astype(float) * 1000
        for label, lo, hi in (("mid", -44, -30), ("transition", -49, -44)):
            hull = hull_mm(slab(finger, 0, lo, hi))
            name = f"finger_{side}_{label}_collision_mesh"
            gripper.append(mesh_xml(name, hull.points[hull.vertices]))
    yield OUTPUT / "arm.xml", include_xml(arm)
    yield OUTPUT / "gripper.xml", include_xml(gripper)
    yield ARM, xml.encode("utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing files")
    args = parser.parse_args()
    files = dict(contact_files())
    count = sync_files(files, args.check)
    print(f"DM contacts: {len(files)} files, {count} changed")


if __name__ == "__main__":
    main()
