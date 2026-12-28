"""Serialize camera visual meshes as binary STL."""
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
