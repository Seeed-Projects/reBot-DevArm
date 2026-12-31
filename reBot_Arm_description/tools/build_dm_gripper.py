"""Rebuild the phase-matched DM pinion and finger contact STLs."""
import argparse
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from scipy.spatial.transform import Rotation

DESCRIPTION = Path(__file__).resolve().parents[1]
DM = DESCRIPTION / "DM"

# Only rebuilding needs the shared 16-tooth profile. Both models load standalone.
from model_files import sync_files
from mesh_pack import STL, binary_stl
from gripper_geometry import clusters, relieve_pinion


def palm_parts(robot):
    # The complete palm collision STL retains every original solid, in order.
    # Fail closed if a future CAD export changes those solid boundaries.
    source = (DM / "meshes/collision/gripper_base.stl").read_bytes()
    if hashlib.sha256(source).hexdigest() != "5e7b0473acaf31fc5c511a3591311e6561ad6066af8e135e21e18c096e1e7da5":
        raise ValueError("Check the palm component boundaries against the new source mesh")
    triangles = np.frombuffer(source, dtype=STL, offset=84)["points"].astype(float)
    gear, _rail, rotor, _housing, screws = np.split(triangles, [2338, 4550, 6734, 9362])

    # The upper rack opens along +Y. Face its nearest tooth with a valley
    # at zero travel and rotate the entire shaft assembly by the same phase.
    joint = robot.find("joint[@name='pinion_joint']")
    center = np.fromstring(joint.find("origin").get("xyz"), sep=" ")
    ratio = float(joint.find("mimic").get("multiplier"))
    rack = DM / "meshes/visual/colored_left_finger_rack_metal.stl"
    _, y, z = np.fromfile(rack, dtype=STL, offset=84)["points"].reshape(-1, 3).astype(float).T
    tips = clusters(y[z < z.min() + .00005], .001)
    nearest = tips[np.argmin(abs(tips))]
    _, y, z = (gear.reshape(-1, 3) - center).T
    angles = np.arctan2(y, z)[np.hypot(y, z) > .008995]
    first = clusters(angles[abs(angles) < np.pi / 16], .1).item()
    phase = nearest * ratio - np.pi / 16 - first
    rotation = Rotation.from_rotvec([-phase, 0, 0]).as_matrix()

    out = DM / "meshes/visual"
    header = b"B601-DM gripper visual"
    for name, part in (("pinion", relieve_pinion(gear)),
                       ("rotor", rotor), ("pinion_hardware", screws)):
        yield out / f"colored_gripper_{name}.stl", binary_stl((part - center) @ rotation.T, header)


def finger_parts():
    # CAD-only sliders and fasteners must never enter the collision hulls.
    # Use the same four link-local solids as the original contact model.
    assets = ET.parse(DM / "mjcf/dm_arm.xml").find("asset")
    for side in ("left", "right"):
        files = []
        for part in ("body", "carriage", "travel_stop", "crossed_rack"):
            name = f"finger_{side}_{part}_collision_mesh"
            mesh = assets.find(f"mesh[@name='{name}']")
            files.append(DM / mesh.attrib["file"])
        records = b"".join(file.read_bytes()[84:] for file in files)
        target = DM / "meshes/collision" / f"{side}_finger.stl"
        header = b"B601-DM finger with its own crossed rack".ljust(80, b"\0")
        yield target, header + (len(records) // STL.itemsize).to_bytes(4, "little") + records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing files")
    args = parser.parse_args()
    robot = ET.parse(DM / "urdf/reBot_Arm_DM.urdf")
    files = dict([*palm_parts(robot), *finger_parts()])
    count = sync_files(files, args.check)
    print(f"DM gripper: {len(files)} files, {count} changed")


if __name__ == "__main__":
    main()
