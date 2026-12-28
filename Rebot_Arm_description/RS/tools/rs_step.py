"""Read the B601-RS STEP occurrence tree and tessellate each definition only once."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Cone
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool as ShapeTool
from OCP.collections import Sequence_TDF_Label as Labels


@dataclass
class Part:
    path: tuple[str, ...]
    solids: list[np.ndarray]  # triangle vertices in world millimetres

    @property
    def name(self):
        return self.path[-1]

    @property
    def center(self):
        points = np.concatenate(self.solids).reshape(-1, 3)
        return (points.min(0) + points.max(0)) / 2


def transform(points, location):
    if location.IsIdentity():
        return points
    t = location.Transformation()
    a = np.array([[t.Value(i, j) for j in range(1, 5)] for i in range(1, 4)])
    return points @ a[:, :3].T + a[:, 3]


def children(shape, kind):
    it = TopExp_Explorer(shape, kind)
    while it.More():
        yield it.Current()
        it.Next()


def cone_tip(face, triangles):
    """OCC can skip singular cone tips in blind motor bores. Reuse their rim vertices."""
    surface = BRepAdaptor_Surface(face)
    if surface.GetType() != GeomAbs_Cone:
        raise ValueError(f"Unmeshed STEP surface: {surface.GetType()}")
    apex = np.array(surface.Cone().Apex().Coord())
    curves = (BRepAdaptor_Curve(TopoDS.Edge(e)) for e in children(face, TopAbs_EDGE))
    circles = [c.Circle() for c in curves if c.GetType() == GeomAbs_Circle]
    circle = max(circles, key=lambda c: c.Radius())
    center = np.array(circle.Location().Coord())
    axis = np.array(circle.Axis().Direction().Coord())
    rel = triangles - center
    rim = (abs(rel @ axis) < 1e-4) & (abs(np.linalg.norm(rel, axis=2) - circle.Radius()) < 1e-4)
    # Reverse the adjacent triangle edge to keep outward winding.
    i, j = np.where(rim & np.roll(rim, -1, axis=1))
    if len(i) < 3 or len(set(map(tuple, triangles[i, j]))) != len(i):
        raise ValueError("Cannot identify the closed rim of a motor bore")
    return np.stack((triangles[i, (j + 1) % 3], triangles[i, j],
                     np.broadcast_to(apex, (len(i), 3))), axis=1)


def triangulate(solid):
    faces, missing = [], []
    for shape in children(solid, TopAbs_FACE):
        face = TopoDS.Face(shape)
        loc = TopLoc_Location()
        mesh = BRep_Tool.Triangulation_s(face, loc)
        if mesh is None:
            missing.append(face)
            continue
        points = np.array([mesh.Node(i).Coord() for i in range(1, mesh.NbNodes() + 1)])
        ids = np.array([mesh.Triangle(i).Get() for i in range(1, mesh.NbTriangles() + 1)])
        if ids.size:
            if face.Orientation() == TopAbs_REVERSED:
                ids = ids[:, ::-1]
            faces.append(transform(points, loc)[ids - 1])
    triangles = np.concatenate(faces)
    if missing:
        triangles = np.concatenate([triangles] + [cone_tip(f, triangles) for f in missing])
    return triangles


def read_parts(path: Path):
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    reader.SetColorMode(False)  # v1.0 carries a single generic steel colour.
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.Transfer(doc):
        raise ValueError(f"STEP import failed: {path}")
    roots = Labels()
    tool.GetFreeShapes(roots)
    cache = {}

    def visit(labels, parent, path):
        for i in range(1, labels.Length() + 1):
            label = labels.Value(i)
            loc = parent
            if ShapeTool.IsReference_s(label):
                loc = parent.Multiplied(ShapeTool.GetLocation_s(label))
                ref = TDF_Label()
                ShapeTool.GetReferredShape_s(label, ref)
                label = ref
            attr = TDataStd_Name()
            if not label.FindAttribute(TDataStd_Name.GetID_s(), attr):
                raise ValueError(f"Missing part name under {path}")
            name = attr.Get().ToExtString()
            branch = path + (name,)
            nested = Labels()
            ShapeTool.GetComponents_s(label, nested)
            if nested.Length():
                yield from visit(nested, loc, branch)
                continue
            # Shape definitions are siblings under the XCAF shapes label.
            key = label.Tag()
            if key not in cache:
                shape = ShapeTool.GetShape_s(label)
                # Chord error in mm. Keep the turned CD detail and small letters.
                error, angle = ((0.025, 0.22) if name in {"2-CD", "1-UP-DL", "1-UP-DR"}
                                else (0.14, 0.52) if name.startswith("9-M-")
                                else (0.08, 0.36))
                BRepMesh_IncrementalMesh(shape, error, False, angle, True)
                solids = [triangulate(s) for s in children(shape, TopAbs_SOLID)]
                if not solids:
                    raise ValueError(f"No solids in {branch}")
                cache[key] = solids
            yield Part(branch, [transform(t, loc) for t in cache[key]])

    yield from visit(roots, TopLoc_Location(), ())
