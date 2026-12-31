"""Serialize shared STL surfaces and the individual convex meshes used by MuJoCo."""
import numpy as np

STL = np.dtype([("normal", "<f4", 3), ("points", "<f4", (3, 3)), ("attr", "<u2")])


def binary_stl(points, header, *, drop_degenerate=False):
    """Write a binary STL with an 80-byte header, preserving the source face order."""
    points = np.asarray(points, dtype="<f4")
    normals = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    length = np.linalg.norm(normals, axis=1)
    if drop_degenerate:
        valid = length > 0
        points, normals, length = points[valid], normals[valid], length[valid]
    records = np.zeros(len(points), dtype=STL)
    records["normal"] = normals / np.where(length > 0, length, 1)[:, None]
    records["points"] = points
    return header.ljust(80, b"\0") + len(records).to_bytes(4, "little") + records.tobytes()


def mesh_xml(name, triangles):
    # Keep the STL's float32 precision and first-use vertex order. Nine decimal
    # digits round-trip every float32, including the thin silicone contact faces.
    vertices = np.asarray(triangles, dtype=np.float32).reshape(-1, 3)
    _, first, inverse = np.unique(vertices, axis=0, return_index=True, return_inverse=True)
    order = first.argsort()
    points = vertices[first[order]]
    faces = order.argsort()[inverse.ravel()]
    xyz = " ".join(f"{v:.9g}" for v in points.ravel())
    indices = " ".join(map(str, faces))
    return f'  <mesh name="{name}" vertex="{xyz}" face="{indices}"/>'


def include_xml(lines):
    return ("<mujocoinclude>\n" + "\n".join(lines) + "\n</mujocoinclude>\n").encode()


def contact_files(hulls):
    """Pack triangles per moving part, without fusing the convex collision shapes."""
    groups = {"arm.xml": [], "gripper.xml": []}
    for link, pieces in hulls.items():
        group = "gripper.xml" if link.startswith("gripper_") else "arm.xml"
        groups[group].extend(mesh_xml(name, triangles) for name, triangles in pieces)
    return {name: include_xml(lines) for name, lines in groups.items()}
