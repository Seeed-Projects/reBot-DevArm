#!/usr/bin/env python3
"""Convert the shared wrist URDFs to MuJoCo visuals and contact hulls.

Developer dependencies: numpy, scipy, pycollada. Runtime needs none of the
conversion tools. The arm includes the generated camera fragments by name.
"""
import argparse
import xml.etree.ElementTree as ET

import collada
import numpy as np
from scipy.spatial.transform import Rotation

from camera_visuals import FINISHES
from mesh_pack import STL, binary_stl, include_xml, mesh_xml
from contact_geometry import cut, hull, slab
from model_files import ROOT, json_bytes, sync_files

SOURCE = ROOT / "Camera"
D435 = SOURCE / "meshes/d435i"
CAMERAS = {
    "d405": "RealSense D405",
    "d435i": "RealSense D435i",
    "gemini2": "Orbbec Gemini 2",
    "uvc32": "UVC 32×32 · ET-S231",
}


def transform(origin):
    result = np.eye(4)
    if origin is not None:
        result[:3, 3] = np.fromstring(origin.get("xyz", "0 0 0"), sep=" ")
        result[:3, :3] = Rotation.from_euler("xyz", np.fromstring(origin.get("rpy", "0 0 0"), sep=" ")).as_matrix()
    return result


def pose(matrix):
    xyzw = Rotation.from_matrix(matrix[:3, :3]).as_quat()
    return {"pos": matrix[:3, 3].tolist(), "quat": xyzw[[3, 0, 1, 2]].tolist()}


def numbers(values):
    return " ".join(f"{value:.12g}" for value in values)


def textured_obj(path, kind):
    """Keep STL triangles and give MuJoCo the same local UVs as the web viewer."""
    stl = np.fromfile(path, dtype=STL, offset=84)
    vertices, faces = np.unique(stl["points"].reshape(-1, 3), axis=0, return_inverse=True)
    faces = faces.reshape(-1, 3)
    coords = faces.copy()
    xy = vertices[:, :2]
    if kind in ("glass", "projector"):
        # The apex of each crown marks its centre. Fit each lens separately.
        axes = vertices[vertices[:, 2] == vertices[:, 2].max(), 0]
        lens = np.abs(xy[:, :1] - axes).argmin(axis=1)
        radii = np.array([np.max(np.abs(xy[lens == i, 1])) for i in range(len(axes))])
        uv = .5 + (xy - np.column_stack((axes[lens], np.zeros(len(xy))))) / (2 * radii[lens, None])
    else:
        uv = (xy - xy.min(axis=0)) / np.ptp(xy, axis=0)
        if kind == "board":
            # Sample blank solder mask along the edges and on the rear.
            coords[stl["normal"][:, 2] < .99] = len(uv)
            uv = np.vstack((1 - uv, [.5, .5]))
    lines = [f"v {numbers(p)}" for p in vertices]
    lines.extend(f"vt {numbers(p)}" for p in uv)
    for face, mapping in zip(faces + 1, coords + 1):
        lines.append("f " + " ".join(f"{v}/{t}" for v, t in zip(face, mapping)))
    return ("\n".join(lines) + "\n").encode("ascii")


def clamp_pieces(layer, variant, lo, hi, width):
    """Keep the two ears separate below the shoulder of each camera mount."""
    wide = variant in ("d435i", "gemini2")
    steps = [26, 30, 34] if variant == "d405" else [38] if wide else []
    heights = [lo, *steps, hi]
    for k, (a, b) in enumerate(zip(heights, heights[1:])):
        section = slab(layer, 2, a, b)
        if a >= 30:  # solid shoulder above the two ears
            for j, sign in enumerate((-1, 1)):
                yield f"mount_shoulder_{k}_{j}", cut(section, 1, 0., sign)
            continue
        for side, tag in ((-1, "back"), (1, "front")):
            ear = cut(section, 0, -96., side)
            # The wide bracket's concave rear seat crosses the centre line.
            # Follow its crown with 1 mm strips instead of filling the arc.
            edges = [-width, -2, -1, 1, 2, width] if wide and side < 0 else [-width, 0, width]
            for j, (left, right) in enumerate(zip(edges, edges[1:])):
                yield f"mount_{tag}_{k}_{j}", slab(ear, 1, left, right)


def contact_pieces(surfaces, variant):
    """Split the clamp, angled support and camera cradle in the palm frame (mm)."""
    mount, = surfaces.pop("mount")
    levels = [mount[:, :, 2].min(), 42, 49, 70, 81, 91, 95, mount[:, :, 2].max()]
    for i, (lo, hi) in enumerate(zip(levels, levels[1:])):
        layer = slab(mount, 2, lo, hi)
        # Preserve the gap beneath the clamp and between the two bracket arms.
        width = abs(layer[:, :, 1]).max()
        edges = [-width, 0, width]
        if width > 40:  # the wide RealSense/Gemini cradle has two projecting ears
            edges = [-width, -40, -20, 0, 20, 40, width]
        if i == 0:
            yield from clamp_pieces(layer, variant, lo, hi, width)
            continue
        for j, (left, right) in enumerate(zip(edges, edges[1:])):
            piece = slab(layer, 1, left, right)
            label = f"mount_{i}_{j}"
            if lo >= 91 and (left >= 40 or right <= -40):
                # Separate the two inclined rails on each side of the wide
                # cradle. A single hull closes the slot between the rails.
                piece[:, :, 0] -= .6 * piece[:, :, 2]
                for suffix, side in (("", -1), ("_front", 1)):
                    rail = cut(piece, 0, -189, side)
                    rail[:, :, 0] += .6 * rail[:, :, 2]
                    yield label + suffix, rail
            else:
                yield label, piece
    for label, pieces in surfaces.items():
        yield label, np.concatenate(pieces)


def contact_xml(path, hulls):
    """Keep the original face order if Qhull only reordered triangles across platforms."""
    generated = include_xml(xml for _, xml in hulls.values())
    if not path.is_file():
        return generated
    current = path.read_bytes().replace(b"\r\n", b"\n")
    if generated == current:
        return generated

    def ordered(content):
        root = ET.fromstring(content)
        for mesh in root.findall("mesh"):
            indices = mesh.attrib["face"].split()
            if len(indices) % 3:
                raise ValueError("Invalid triangular face list")
            faces = sorted(zip(*[iter(indices)] * 3))
            mesh.set("face", " ".join(" ".join(face) for face in faces))
        return ET.tostring(root)

    try:
        return current if ordered(current) == ordered(generated) else generated
    except (ET.ParseError, KeyError, ValueError):
        return generated


def build():
    assets, geoms, definitions = [], [], {}
    files = {}
    hulls = {}
    for variant, camera_label in CAMERAS.items():
        urdf = SOURCE / "urdf" / f"{variant}.urdf"
        root = ET.parse(urdf).getroot()
        links = {link.get("name"): link for link in root.findall("link")}
        joints = {joint.find("child").get("link"): joint for joint in root.findall("joint")}
        frames = {"gripper_end": np.eye(4)}

        def frame(name):
            if name not in frames:
                joint = joints[name]
                frames[name] = frame(joint.find("parent").get("link")) @ transform(joint.find("origin"))
            return frames[name]

        names, materials, contacts = [], [], []
        surfaces = {}
        for link_name, link in links.items():
            for index, visual in enumerate(link.findall("visual")):
                mesh = visual.find("geometry/mesh")
                if mesh is None:
                    continue
                src = (urdf.parent / mesh.get("filename")).resolve()
                scale = mesh.get("scale", "1 1 1")
                local = frame(link_name) @ transform(visual.find("origin"))
                pieces = []
                if src.suffix.lower() == ".dae":
                    # Collada meshes retain their native Z-up coordinates, as
                    # used by ROS/RViz. URDF visual origins supply the rotation.
                    document = collada.Collada(str(src))
                    for geometry in document.scene.objects("geometry"):
                        for primitive in geometry.primitives():
                            triangles = primitive.triangleset() if hasattr(primitive, "triangleset") else primitive
                            color = primitive.material.effect.diffuse
                            vertices = triangles.vertex[triangles.vertex_index] * (document.assetInfo.unitmeter or 1)
                            # MuJoCo's STL decoder limits each mesh to 200k
                            # triangles. Preserve all triangles in smaller parts.
                            for start in range(0, len(vertices), 150000):
                                filename = f"wrist_{variant}_body_{len(pieces):02d}.stl"
                                files[D435 / filename] = binary_stl(
                                    vertices[start:start + 150000], b"Converted from RealSense d435.dae")
                                pieces.append((D435 / filename, color if isinstance(color, tuple) else (0.7, 0.7, 0.7, 1)))
                else:
                    color_node = visual.find("material/color")
                    color = np.fromstring(color_node.get("rgba"), sep=" ") if color_node is not None else [0.7, 0.73, 0.75, 1]
                    pieces.append((src, color))
                material_node = visual.find("material")
                kind = material_node.get("name", "").removeprefix("camera_") if material_node is not None else ""
                texture = visual.find("material/texture")
                for piece_index, (path, color) in enumerate(pieces):
                    filename = "../" + path.relative_to(ROOT).as_posix()
                    mesh_name = path.stem if path.parent == D435 else f"wrist_{path.parent.name}_{path.stem}"
                    tex_attr = ""
                    if texture is not None:
                        # STL has no UV channel. Preserve the original STL for
                        # collision generation and export the textured visual.
                        obj = SOURCE / "meshes/textured" / f"{path.stem}.obj"
                        files[obj] = textured_obj(path, kind)
                        filename = "../" + obj.relative_to(ROOT).as_posix()
                        image = (urdf.parent / texture.get("filename")).resolve()
                        tex_path = "../../" + image.relative_to(ROOT).as_posix()
                        tag = f'  <texture name="wrist_{kind}" type="2d" file="{tex_path}" />'
                        if tag not in assets:
                            assets.append(tag)
                        tex_attr = f' texture="wrist_{kind}"'
                    asset = f'  <mesh name="{mesh_name}" file="{filename}" scale="{scale}" />'
                    if asset not in assets:
                        assets.append(asset)
                    name = f"wrist_{variant}_{link_name}_{index}_{piece_index}"
                    material = f"{name}_mat"
                    rgb, specular, shine = FINISHES.get(kind, (color[:3], .35, .5))
                    tint = (1, 1, 1) if texture is not None else rgb
                    rgba = [*tint, 1 if variant == "d405" else 0]
                    assets.append(f'  <material name="{material}"{tex_attr} rgba="{numbers(rgba)}" '
                                  f'specular="{specular}" shininess="{shine}" />')
                    location = pose(local)
                    geoms.append(f'  <geom name="{name}" type="mesh" mesh="{mesh_name}" '
                                 f'pos="{numbers(location["pos"])}" quat="{numbers(location["quat"])}" '
                                 f'material="{material}" group="{1 if variant == "d405" else 4}" '
                                 'contype="0" conaffinity="0" mass="0" />')
                    names.append(name)
                    materials.append(material)
                    # Gemini's additional IR/optical frame markers are inside
                    # its casing. Include only the housing and the mount.
                    if link_name in ("camera_mount_link", "camera_link") and path.parent.name != "details":
                        label = "mount" if link_name == "camera_mount_link" else "body"
                        if variant == "uvc32" and label == "body":
                            label = src.stem  # separate PCB, lens barrel and glass
                        raw = files[path] if path in files else path.read_bytes()
                        records = np.frombuffer(raw, offset=84, dtype=STL)
                        points = records["points"] * np.fromstring(scale, sep=" ")
                        points = (points @ local[:3, :3].T + local[:3, 3]) * 1000
                        surfaces.setdefault(label, []).append(points)
        for label, triangles in contact_pieces(surfaces, variant):
            name = f"wrist_{variant}_{label}_collision"
            # The D435i and Gemini 2 share one bracket. Each keeps its own
            # switchable geoms, but identical hulls only need one mesh asset.
            faces = np.asarray(hull(triangles) / 1000, dtype="<f4")
            key = faces.tobytes()
            if key not in hulls:
                hulls[key] = (name, mesh_xml(name, faces))
            mesh_name = hulls[key][0]
            # MuJoCo omits 0/0 geoms from the compiled BVH. Reserve bit 2 for
            # parked variants, which never matches this scene's affinity 1.
            masks = (1, 1) if variant == "d405" else (2, 0)
            geoms.append(f'  <geom name="{name}" type="mesh" mesh="{mesh_name}" '
                         f'group="3" rgba="0 0 0 0" mass="0" contype="{masks[0]}" conaffinity="{masks[1]}" />')
            contacts.append(name)
        optical = frame("camera_color_optical_frame")
        # ROS optical +Z looks forward / +Y down; MuJoCo camera -Z looks
        # forward / +Y up. Reverse Y and Z without changing the optical centre.
        optical[:3, :3] = optical[:3, :3] @ np.diag([1, -1, -1])
        definitions[variant] = {
            "label": camera_label, "geoms": names, "materials": materials, "contacts": contacts,
            "camera": {**pose(optical), "fovy": 62.82},
        }

    def view(name):
        camera = definitions[name]["camera"]
        label = "wrist_rgb" if name == "d405" else f"wrist_{name}_rgb"
        pos, quat = (" ".join(f"{v:.13g}" for v in camera[key]) for key in ("pos", "quat"))
        return (f'  <camera name="{label}" mode="fixed" pos="{pos}" '
                f'quat="{quat}" fovy="{camera["fovy"]}"/>')

    collision = SOURCE / "meshes/collision/cameras.xml"
    files[collision] = contact_xml(collision, hulls)
    files[SOURCE / "mjcf/assets.xml"] = include_xml(assets)
    files[SOURCE / "mjcf/geoms.xml"] = include_xml(geoms)
    files[SOURCE / "mjcf/wrist_rgb.xml"] = include_xml([view("d405")])
    files[SOURCE / "mjcf/extra_views.xml"] = include_xml(view(k) for k in ("d435i", "gemini2", "uvc32"))
    files[SOURCE / "config/wrist_cameras.json"] = json_bytes(definitions)
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    count = sync_files(build(), args.check)
    print(f"Wrist cameras: {count} changed files")
