"""Rebuild the DM split palm visuals and full-finger STLs from packaged meshes."""
import argparse
import hashlib
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import numpy as np
from scipy.spatial.transform import Rotation

DESCRIPTION = Path(__file__).resolve().parents[1]
DM = DESCRIPTION / "DM"

# Only rebuilding needs the shared 16-tooth profile. Both models load standalone.
sys.path.insert(0, str(DESCRIPTION / "RS/tools"))
from mesh_pack import STL, binary_stl
from rs_gripper import clusters, relieve_pinion


def palm_parts(robot):
    # The complete palm collision STL retains every original solid, in order.
    # Fail closed if a future CAD export changes those solid boundaries.
    source = (DM / "meshes/collision/gripper_base.stl").read_bytes()
    if hashlib.sha256(source).hexdigest() != "5e7b0473acaf31fc5c511a3591311e6561ad6066af8e135e21e18c096e1e7da5":
        raise ValueError("Check the palm component boundaries against the new source mesh")
    triangles = np.frombuffer(source, dtype=STL, offset=84)["points"].astype(float)
    gear, rail, rotor, _housing, screws = np.split(triangles, [2338, 4550, 6734, 9362])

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
    yield out / "colored_gripper_base_seeed_yellow.stl", binary_stl(rail, header)
    for name, part in (("pinion_seeed_yellow", relieve_pinion(gear)),
                       ("rotor_seeed_yellow", rotor), ("pinion_hardware_black", screws)):
        yield out / f"colored_gripper_{name}.stl", binary_stl((part - center) @ rotation.T, header)


def finger_parts(robot):
    for side in ("left", "right"):
        link = robot.find(f"link[@name='finger_{side}_link']")
        visuals = link.findall("visual")
        if len(visuals) != 4 or any(v.find("origin").get(k) != "0 0 0"
                                    for v in visuals for k in ("xyz", "rpy")):
            raise ValueError(f"Expected four link-local components in {side} finger")
        # Preserve original facets. Each extended rack belongs to the slide
        # carrying it, even though most of it sits across the centre line.
        files = [DM / "urdf" / v.find("geometry/mesh").get("filename") for v in visuals]
        records = b"".join(file.read_bytes()[84:] for file in files)
        target = DM / "meshes/collision" / f"{side}_finger.stl"
        header = b"B601-DM finger with its own crossed rack".ljust(80, b"\0")
        yield target, header + (len(records) // STL.itemsize).to_bytes(4, "little") + records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing files")
    args = parser.parse_args()
    robot = ET.parse(DM / "urdf/ReBot_Arm_DM.urdf")
    files = dict([*palm_parts(robot), *finger_parts(robot)])
    changed = [path for path, data in files.items() if not path.exists() or path.read_bytes() != data]
    if args.check and changed:
        raise SystemExit(f"Outdated DM meshes: {[p.name for p in changed]}")
    for path in changed:
        path.write_bytes(files[path])
    print(f"DM gripper: {len(files)} files, {len(changed)} changed")


if __name__ == "__main__":
    main()
