"""Compare MuJoCo contacts with visual mesh intersections. Requires optional python-fcl."""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path

import fcl
import mujoco as mj
import numpy as np

MODELS = Path(__file__).resolve().parents[1] / "RS" / "mjcf"
ARM = ("base_link", *(f"link{i}" for i in range(1, 7)))
GRIPPER = ("gripper_end", "gripper_left", "gripper_right")
CAMERAS = ("d405", "d435i", "gemini2", "uvc32")


def surfaces(model, name):
    """FCL uses mesh-local triangles, transformed at each pose by the MuJoCo geom."""
    objects = {}
    camera = name in CAMERAS
    body = model.body("gripper_end" if camera else name).id
    prefix = f"wrist_{name}_" if camera else "step_"
    for i in np.flatnonzero(model.geom_bodyid == body):
        if model.geom_type[i] != mj.mjtGeom.mjGEOM_MESH:
            continue
        mesh = model.mesh(model.geom_dataid[i])
        if camera:
            if not model.geom(i).name.startswith(prefix) or model.geom_group[i] == 3:
                continue
        elif not mesh.name.startswith(prefix):
            continue
        v, f = mesh.vertadr[0], mesh.faceadr[0]
        shape = fcl.BVHModel()
        shape.beginModel(mesh.facenum[0], mesh.vertnum[0])
        shape.addSubModel(model.mesh_vert[v:v + mesh.vertnum[0]].astype(float),
                          model.mesh_face[f:f + mesh.facenum[0]])
        shape.endModel()
        objects[i] = fcl.CollisionObject(shape)
    if not objects:
        raise ValueError(f"No visual mesh for {name}")
    return objects


def scan(model, samples, seed, tools=False):
    masks = model.geom_contype.copy(), model.geom_conaffinity.copy()
    try:
        return _scan(model, samples, seed, tools)
    finally:
        model.geom_contype[:] = masks[0]
        model.geom_conaffinity[:] = masks[1]


def _scan(model, samples, seed, tools):
    pairs = [(ARM[i], ARM[j]) for i, j in combinations(range(len(ARM)), 2) if j > i + 1]
    groups = [model.body(i).name for i in model.geom_bodyid]
    if tools:
        # Inspect all variants at the same pose in this offline model. The geoms
        # are welded to the palm, so distinguish their contacts by geom ID.
        for name in GRIPPER + CAMERAS:
            links = ARM if name in GRIPPER[1:] else ARM[:-1]
            pairs.extend((link, name) for link in links)
        for i in range(model.ngeom):
            geom = model.geom(i)
            if geom.name.startswith("wrist_") and geom.name.endswith("_collision"):
                groups[i] = geom.name.split("_")[1]
                model.geom_contype[i] = model.geom_conaffinity[i] = 1
    data = mj.MjData(model)
    names = ARM + GRIPPER + CAMERAS if tools else ARM
    objects = {name: surfaces(model, name) for name in names}
    joints = [model.joint(f"joint{i}") for i in range(1, 8)]
    lower, upper = np.array([j.range for j in joints]).T
    rng = np.random.default_rng(seed)
    tally = {pair: Counter() for pair in pairs}
    examples = []
    request = fcl.CollisionRequest()
    for q in rng.uniform(lower, upper, (samples, 7)):
        for joint, value in zip(joints, q):
            data.qpos[joint.qposadr[0]] = value
        for name in ("joint_left", "joint_right"):
            data.joint(name).qpos[0] = q[-1]
        data.joint("pinion_joint").qpos[0] = q[-1] * model.equality("rack_pinion").data[1]
        mj.mj_fwdPosition(model, data)
        contacts = {frozenset(groups[i] for i in c.geom) for c in data.contact if c.dist <= 0}
        for group in objects.values():
            for i, obj in group.items():
                obj.setTransform(fcl.Transform(data.geom_xmat[i].reshape(3, 3), data.geom_xpos[i]))
        for a, b in pairs:
            intersects = any(fcl.collide(x, y, request, fcl.CollisionResult())
                             for x in objects[a].values() for y in objects[b].values())
            contact = frozenset((a, b)) in contacts
            if contact != intersects:
                kind = "hull_only" if contact else "surface_only"
                examples.append((a, b, kind, q.copy()))
            else:
                kind = "both" if contact else "clear"
            tally[a, b][kind] += 1
    return tally, examples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=MODELS / "rs_grasp_scene.xml")
    parser.add_argument("--samples", type=int, default=2500)
    parser.add_argument("--seed", type=int, default=523)
    parser.add_argument("--tools", action="store_true", help="Also check palm, fingers and all wrist cameras")
    args = parser.parse_args()
    if args.tools:
        from wrist_cameras import load_with_wrist_camera
        model = load_with_wrist_camera(args.model)
    else:
        model = mj.MjModel.from_xml_path(str(args.model))
    tally, examples = scan(model, args.samples, args.seed, args.tools)
    print("pair                   both  hull_only  surface_only  clear")
    total = Counter()
    for (a, b), counts in tally.items():
        pair = a + "/" + b
        print(f"{pair:22} {counts['both']:4} {counts['hull_only']:10} "
              f"{counts['surface_only']:13} {counts['clear']:6}")
        total.update(counts)
    print("Total", dict(total))
    for a, b, kind, q in examples:
        print(a, b, kind, "J1-J6 (rad), slide (m)", q.round(8).tolist())


if __name__ == "__main__":
    main()
