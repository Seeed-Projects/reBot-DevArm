"""Build the RS link-local surfaces and convex pieces in one STEP pass."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib

import numpy as np
from scipy.spatial.transform import Rotation

from mesh_pack import binary_stl
from contact_geometry import arm_pieces, hull
from gripper_geometry import finger_pieces, palm_pieces, relieve_pinion, transmission
from step_reader import Part, read_parts


@dataclass
class StepGeometry:
    manifest: dict
    surfaces: dict[str, bytes]  # binary STL by mesh name
    hulls: dict[str, list[tuple[str, np.ndarray]]]  # convex parts by link


ASSEMBLIES = {"01-BASE_ASM": "base_link", "07-RS-GRIPPER_ASM": "gripper_end",
              **{f"0{i + 1}-RS-LINK-{i}_ASM": f"link{i}" for i in range(1, 6)}}
FINGER_PARTS = {"6-SILICONE-L30W9H2", "6-SLIDER", "1-CLIP", "2-SLIDER-FIX", "2-RACK-1M"}
INLAYS = {"1-DOWN-DL", "1-DOWN-DR", "1-UP-DL", "1-UP-DR"}
FINISH = {
    "1-BASE-PLATE": "base_black", "1-RSM1-STATOR-1": "base_black",
    "2-RSM1-STATOR-2": "base_black", "2-CD": "cd_silver",
    "1-COVER": "seeed_green", "1-STOPPER-1": "seeed_green", "1-RAIL-BASE-2": "seeed_green",
    "2-SLIDER-FIX": "mount_graphite", "6-SLIDER": "mount_graphite",
    "6-SILICONE-L30W9H2": "wordmark_black", "1-CLIP": "pla_black",
    "2-RSM2-STATOR-1": "motor_black", "2-RSM2-STATOR-2": "motor_black",
    "2-SPACE-M4-STATOR": "motor_black", "1-O-CLIP": "motor_black",
    "2-M7-STATOR": "motor_black", "2-M6-ROTOR": "motor_black",
    "2-M7-ROTOR": "motor_black", "5-GEAR-1M16C": "fastener_steel",
}


def link_for(part):
    if part.name in {"2-LINK-4_5-R", "2-LINK-4_5-L"}:  # siblings of the assemblies
        return "link4"
    link = ASSEMBLIES[part.path[1]]
    if link != "gripper_end":
        return link
    if part.name in {"2-M6-ROTOR", "2-M7-STATOR"}:
        return "link6"
    if part.name in {"5-GEAR-1M16C", "2-M7-ROTOR"}:
        return "gripper_pinion"
    if part.name in FINGER_PARTS:
        # RS left travels along -Z in STEP. A rack extends across the centre
        # line, so the slider is on the opposite side from its midpoint.
        z = part.center[2]
        if part.name == "2-RACK-1M":
            z = -z
        return "gripper_left" if z < 0 else "gripper_right"
    return link


def solid_finishes(part):
    name = part.name
    if name in INLAYS or name == "6-SLIDER":
        # Each named insert contains its own plate and decoration/fasteners.
        # Use the largest enclosed volume as the carrier, independent of export order.
        def volume(t):
            a, b, c = (t - t[0, 0]).transpose(1, 0, 2)
            return abs(np.einsum("ij,ij->", a, np.cross(b, c)))

        carrier = max(part.solids, key=volume)
        main, trim = (("mount_graphite", "fastener_steel") if name == "6-SLIDER"
                      else ("pla_black", "seeed_green"))
        for solid in part.solids:
            yield main if solid is carrier else trim, solid
        return
    finish = FINISH.get(name)
    if not finish:
        if name.startswith("7-"):
            finish = "fastener_steel"
        elif name.startswith("9-"):
            finish = "motor_black"
        elif name.startswith("1-") or part.path[-2].endswith("_3D_Printed_Parts"):
            finish = "pla_black"
        elif name.startswith(("2-", "6-")) or part.path[-2].endswith("_Metal_Parts"):
            finish = "anodized_silver"
        else:
            raise ValueError(f"Unknown finish for {part.path}")
    for solid in part.solids:
        yield finish, solid


def zero_frames(links):
    # STEP X,Y,Z -> ROS -X,Z,Y. The folded STEP pose matches the RS joint zeros.
    frames = {"base_link": np.array([[-1., 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])}

    def resolve(link):
        if link not in frames:
            joint = links[link]["joint"]
            t = np.eye(4)
            t[:3, :3] = Rotation.from_euler("xyz", np.fromstring(joint["rpy"], sep=" ")).as_matrix()
            t[:3, 3] = np.fromstring(joint["xyz"], sep=" ")
            frames[link] = resolve(joint["parent"]) @ t
        return frames[link]

    for link in links:
        resolve(link)
    return frames


def align_link2_plate(part):
    """Seat the reversed negative-Z side plate in the v1.0 STEP assembly."""
    if part.name != "2-LINK-2_3" or part.center[2] >= 0:
        return part

    # The J2 and J3 bores are at (-20, 145) and (216, 145) in STEP mm.
    # Only flip the misplaced web: a corrected export already spans Y=130.5..170.5.
    midpoint = np.array([98., 145., 0.])
    points = np.concatenate(part.solids).reshape(-1, 3)
    web_y = points[abs(points[:, 0] - midpoint[0]) < 33., 1]
    if not web_y.size or not np.allclose([web_y.min(), web_y.max()], [119.5, 159.5], atol=.01):
        return part
    # A half-turn about STEP Z preserves the countersinks and triangle winding.
    return Part(part.path, [2 * midpoint + solid * [-1, -1, 1] for solid in part.solids])


def build_geometry(source, links):
    parts = [align_link2_plate(part) for part in read_parts(source)]
    frames = zero_frames(links)
    palm = frames["gripper_end"]
    pinion = transmission(parts, palm)
    frame = palm.copy()
    frame[:3, 3] += palm[:3, :3] @ pinion["origin"]
    frames["gripper_pinion"] = frame
    # Keep joint zero at the closed pose. Bake the tooth alignment into both meshes.
    phase = Rotation.from_rotvec(np.array(pinion["axis"]) * pinion["phase_rad"]).as_matrix()
    frame[:3, :3] = palm[:3, :3] @ phase.T
    groups = defaultdict(list)
    origins = defaultdict(Counter)
    tree = Counter()
    by_link = defaultdict(list)
    for part in parts:
        path = "/".join(part.path[1:])
        tree[path] += 1
        link = link_for(part)
        by_link[link].append(part)
        t = frames[link]
        for finish, solid in solid_finishes(part):
            key = (link, finish)
            local = (solid * .001 - t[:3, 3]) @ t[:3, :3]
            if part.name == "5-GEAR-1M16C":
                local = relieve_pinion(local)
            groups[key].append(local)
            origins[key][path] += 1
    if set(link for link, _ in groups) != set(frames):
        raise ValueError("The STEP assembly does not cover all RS links")
    surfaces = {}
    visuals = []
    for (link, finish), solids in sorted(groups.items()):
        name = f"step_{link}_{finish}"
        data = binary_stl(np.concatenate(solids), b"B601-RS STEP visual".ljust(80), drop_degenerate=True)
        surfaces[name] = data
        visuals.append(dict(link=link, mesh=name, material="rs_" + finish,
                            triangles=(len(data) - 84) // 50, solids=dict(origins[link, finish])))
    contacts = []
    hulls = defaultdict(list)
    generators = {"gripper_end": palm_pieces, "gripper_left": finger_pieces,
                  "gripper_right": finger_pieces}
    for link in sorted(frames.keys() - {"gripper_pinion"}):
        assigned = by_link[link]
        pieces = generators[link](assigned) if link in generators else arm_pieces(link, assigned)
        t = frames[link]
        for label, part, triangles in pieces:
            name = f"{link}_{label}_collision"
            faces = (hull(triangles) * .001 - t[:3, 3]) @ t[:3, :3]
            # Match the binary STL exporter: quantization can collapse thin
            # triangles at the seam of two adjacent sectors.
            faces = faces.astype(np.float32)
            a, b, c = faces.transpose(1, 0, 2)
            faces = faces[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 0]
            hulls[link].append((name, faces))
            contacts.append(dict(link=link, mesh=name, source="/".join(part.path[1:]),
                                 triangles=len(faces)))
    # Hash the same ASCII STEP text on LF and CRLF Git checkouts.
    source_bytes = source.read_bytes().replace(b"\r\n", b"\n")
    manifest = dict(source=source.name, sha256=hashlib.sha256(source_bytes).hexdigest(),
                    instances=dict(tree), visuals=visuals, contacts=contacts, pinion=pinion)
    return StepGeometry(manifest, surfaces, hulls)
