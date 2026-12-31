"""Tessellate the B601 soft fingers. Only the optional --cad build imports OCP."""
import numpy as np
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.STEPControl import STEPControl_Reader

# Reuse the STEP, STL and convex-hull utilities shipped with the standard arm.
from mesh_pack import binary_stl, include_xml, mesh_xml
from contact_geometry import hull, slab
from step_reader import (BRepAdaptor_Surface, BRepMesh_IncrementalMesh, IFSelect_RetDone,
                     TopAbs_FACE, TopAbs_SOLID, TopoDS, children, triangulate)


def solid(path):
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.TransferRoots():
        raise ValueError(f"Cannot read {path}")
    shape, = children(reader.OneShape(), TopAbs_SOLID)
    if not BRepCheck_Analyzer(shape).IsValid():
        raise ValueError(f"Invalid solid: {path}")
    return shape


def bores(shape, radius, axis):
    """Fixed diameter cylindrical bores, expressed in the source millimetres."""
    points = set()
    for face in children(shape, TopAbs_FACE):
        surface = BRepAdaptor_Surface(TopoDS.Face(face))
        if surface.GetType() != GeomAbs_Cylinder:
            continue
        cylinder = surface.Cylinder()
        direction = cylinder.Axis().Direction().Coord()
        if abs(cylinder.Radius() - radius) < 1e-6 and abs(direction[axis]) > .999999:
            points.add(tuple(round(v, 9) for v in cylinder.Location().Coord()))
    return np.array(sorted(points))


def surface(shape):
    # Relative linear deflection, angular deflection in radians.
    BRepMesh_IncrementalMesh(shape, .00005, True, .12, True)
    return triangulate(shape)


def check_closed(points):
    """Every directed edge in the exported float32 STL needs one reverse edge."""
    _, ids = np.unique(points.astype("<f4").reshape(-1, 3), axis=0, return_inverse=True)
    edges = ids.reshape(-1, 3)[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
    unique, count = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    if (not np.all(count == 2) or np.any(unique[:, 0] == unique[:, 1])
            or len(np.unique(edges, axis=0)) != len(edges)):
        raise ValueError("Open boundary or inconsistent winding in the soft gripper")


def build(source):
    mount = solid(source / "Soft_Gripper_Mount.step")
    finger = solid(source / "Soft_Gripper_Finger.step")
    seat = bores(mount, 1.75, 1)
    expected = np.array([[x, -15., z] for x in (-5.15, 4.85) for z in (-7.5, 7.5)])
    np.testing.assert_allclose(seat, expected, rtol=0, atol=1e-6)

    # Flip the finger about X, then align the three through-hole axes.
    target = bores(mount, 1.65, 2)[:, :2]
    flipped = bores(finger, 1.35, 2)[:, :2] * [1, -1]
    if target.shape != (3, 2) or flipped.shape != (3, 2):
        raise ValueError("Expected the three-hole finger interface")
    offset = (target - flipped).mean(axis=0)
    np.testing.assert_allclose(sorted(map(tuple, flipped + offset)), target, rtol=0, atol=1e-6)
    aligned = surface(finger) * [1, -1, -1] + [*offset, 0]

    # The kit frame is centred on the four carriage bores. +X points to
    # the tip, +Y opens the jaw and Z runs through the mounting cheeks.
    def kit(points):
        return (points - seat.mean(axis=0))[:, :, [1, 0, 2]] * [1, -1, 1]

    # Separate the raised tip and ramp so the hull cannot cover the pad.
    # Split the mount at its shoulder. The contact envelope fills the slots.
    parts = {
        "mount": (kit(surface(mount)), [15., 27.]),
        "finger": (kit(aligned), [82.60923, 83.4, 84.2, 85.88928]),
    }
    meshes, contacts = {}, []
    for part, (points, cuts) in parts.items():
        check_closed(points * .001)
        meshes[part + ".stl"] = binary_stl(points * .001, f"B601 soft {part} (m)".encode())
        edges = [points[:, :, 0].min(), *cuts, points[:, :, 0].max()]
        for index, (lo, hi) in enumerate(zip(edges, edges[1:])):
            faces = hull(slab(points, 0, lo, hi))
            contacts.append(mesh_xml(f"soft_{part}_{index}", faces * .001))
    meshes["collision.xml"] = include_xml(contacts)
    return meshes
