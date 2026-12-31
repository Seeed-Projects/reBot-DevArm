"""Compare DM self contacts with the URDF triangle surfaces. Requires python-fcl."""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import fcl
import mujoco as mj
import numpy as np

DESCRIPTION = Path(__file__).resolve().parents[1]
DM = DESCRIPTION / "DM"
ARM = ("base_link", *(f"link{i}" for i in range(1, 7)))
HAND = ("end_link", "finger_left_link", "finger_right_link")
sys.path.insert(0, str(DESCRIPTION / "RS/tools"))
from mesh_pack import STL


def surfaces():
    """The packaged collision STLs are expressed in their URDF link frames."""
    path = DM / "urdf/ReBot_Arm_DM.urdf"
    robot = ET.parse(path)
    objects = {}
    for name in ARM + HAND:
        collision, = robot.findall(f"./link[@name='{name}']/collision")
        origin = collision.find("origin")
        mesh = collision.find("geometry/mesh")
        if (mesh.get("scale") or any(float(x) for key in ("xyz", "rpy")
                                     for x in origin.get(key, "").split())):
            raise ValueError(f"Check the collision transform of {name}")
        tris = np.fromfile(path.parent / mesh.get("filename"), dtype=STL, offset=84)["points"]
        vertices, indices = np.unique(tris.reshape(-1, 3), axis=0, return_inverse=True)
        shape = fcl.BVHModel()
        shape.beginModel(len(tris), len(vertices))
        shape.addSubModel(vertices.astype(float), indices.reshape(-1, 3))
        shape.endModel()
        objects[name] = fcl.CollisionObject(shape)
    return objects


def scan(model, samples, seed):
    # Skip adjacent mounting interfaces. Both moving fingers can touch link6.
    pairs = [(ARM[i], ARM[j]) for i, j in combinations(range(len(ARM)), 2) if j > i + 1]
    pairs.extend((link, part) for part in HAND for link in (ARM[:-1] if part == "end_link" else ARM))
    ids = {frozenset((model.body(a).id, model.body(b).id)): (a, b) for a, b in pairs}
    joints = [model.joint(f"joint{i}") for i in range(1, 7)] + [model.joint("finger_left")]
    lower, upper = np.array([joint.range for joint in joints]).T
    indices = [joint.qposadr[0] for joint in joints]
    data = mj.MjData(model)
    objects = surfaces()
    request = fcl.CollisionRequest()
    counts = Counter()
    for row, q in enumerate(np.random.default_rng(seed).uniform(lower, upper, (samples, 7))):
        data.qpos[indices] = q
        data.joint("finger_right").qpos[0] = -q[-1]
        data.joint("pinion_joint").qpos[0] = q[-1] * model.equality("rack_pinion").data[1]
        mj.mj_fwdPosition(model, data)
        if data.warning.number.any():
            raise RuntimeError(f"MuJoCo warning at sample {row}: {data.warning.number}")
        # Count surface intersections only. A positive margin can create a
        # contact constraint even while the two surfaces are still separated.
        hits = set()
        for c in data.contact:
            if c.dist <= 0:
                pair = ids.get(frozenset(model.geom_bodyid[c.geom]))
                if pair:
                    hits.add(pair)
        for name, obj in objects.items():
            body = data.body(name)
            obj.setTransform(fcl.Transform(body.xmat.reshape(3, 3), body.xpos))
        reference = {(a, b) for a, b in pairs
                     if fcl.collide(objects[a], objects[b], request, fcl.CollisionResult())}
        counts["pairs"] += len(pairs)
        counts["both"] += len(reference & hits)
        counts["hull_only"] += len(hits - reference)
        counts["surface_only"] += len(reference - hits)
        counts["colliding_poses"] += bool(reference)
        counts["pose_mismatches"] += bool(hits) != bool(reference)
        if hits != reference:
            print(row, "hull only", sorted(hits - reference), "surface only", sorted(reference - hits),
                  "J1-J6 (rad), slide (m)", q.tolist())
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=2500)
    parser.add_argument("--seed", type=int, default=31337)
    parser.add_argument("--variant", choices=("colored", "stl", "both"), default="both")
    args = parser.parse_args()
    if args.samples <= 0:
        parser.error("--samples must be positive")
    for variant in (("colored", "stl") if args.variant == "both" else [args.variant]):
        model = mj.MjModel.from_xml_path(str(DM / f"mjcf/rebotarm_b601_{variant}.xml"))
        print(f"MuJoCo {mj.__version__}, {variant}, {args.samples} samples, seed {args.seed}")
        counts = scan(model, args.samples, args.seed)
        print(variant, dict(counts))
        if counts["surface_only"]:
            raise SystemExit("Some URDF surface intersections have no MuJoCo contact")


if __name__ == "__main__":
    main()
