"""Shared B601-RS data for the CAD pipeline and both XML exporters (standard library)."""
from collections import defaultdict
import csv
from decimal import Decimal
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DESCRIPTION = ROOT / "config/rs_model.json"
MANIFEST = ROOT / "config/rs_step.json"
URDF = ROOT / "urdf/ReBot_Arm_RS.urdf"
MJCF = ROOT / "mjcf/rs_arm.xml"


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def json_bytes(data):
    return (json.dumps(data, indent=2) + "\n").encode()


def import_mechanism(source):
    """Extract only measured data. Keep original decimal strings and link order."""
    robot = ET.parse(source).getroot()
    joints = {j.find("child").get("link"): j for j in robot.findall("joint")}
    links = {}
    for link in robot.findall("link"):
        name = link.attrib["name"]
        if name == "gripper_pinion":  # derived from STEP, even on re-import
            continue
        inertia = link.find("inertial")
        data = {
            "mass": inertia.find("mass").attrib["value"],
            "com": inertia.find("origin").attrib["xyz"],
            "inertia": inertia.find("inertia").attrib,
        }
        rpy = inertia.find("origin").get("rpy", "0 0 0")
        if any(map(float, rpy.split())):
            data["inertial_rpy"] = rpy
        if name in joints:
            joint = joints[name]
            origin = joint.find("origin")
            data["joint"] = {
                "name": joint.attrib["name"],
                "type": joint.attrib["type"],
                "parent": joint.find("parent").attrib["link"],
                "xyz": origin.attrib["xyz"],
                "rpy": origin.get("rpy", "0 0 0"),
            }
            if joint.find("axis") is not None:
                data["joint"]["axis"] = joint.find("axis").attrib["xyz"]
            if joint.find("limit") is not None:
                data["joint"]["limit"] = joint.find("limit").attrib
        links[name] = data
    return {"name": robot.attrib["name"], "links": links}


def retain_calibration(links, calibrated):
    """Preserve corrected joint frames and finger limits on legacy SW imports."""
    with URDF.with_suffix(".csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = {row["Link Name"]: row for row in csv.DictReader(stream)}

    def vector(value):
        return tuple(map(Decimal, value.split()))

    def restore(name, field):
        # Only replace an unmodified export field. In particular, a measured
        # change to xyz does not preclude correcting a rounded right angle.
        row, joint = rows[name], links[name]["joint"]
        if joint["parent"] != row["Parent"] or joint["name"] != row["Joint Name"]:
            return False
        columns = "XYZ" if field == "xyz" else ("Roll", "Pitch", "Yaw")
        if vector(joint[field]) != tuple(Decimal(row["Joint Origin " + k]) for k in columns):
            return False
        joint[field] = calibrated[name]["joint"][field]
        return True

    link1 = links["link1"]
    j2 = links["link2"]["joint"]
    old = vector(link1["joint"]["xyz"])
    if restore("link1", "xyz"):
        # COM and J2 are both expressed in link1. Changing its origin must
        # preserve their world positions, including any new J2 measurement.
        offset = [a - b for a, b in zip(old, vector(link1["joint"]["xyz"]))]

        def translated(value):
            return " ".join(str(x + d) for x, d in zip(vector(value), offset))

        link1["com"] = translated(link1["com"])
        if not restore("link2", "xyz") and j2["parent"] == "link1":
            j2["xyz"] = translated(j2["xyz"])
    elif old == vector(calibrated["link1"]["joint"]["xyz"]):
        restore("link2", "xyz")

    restore("link4", "xyz")
    for name in ("link2", "link5", "link6", "gripper_end"):
        restore(name, "rpy")

    # The original SolidWorks effort/speed pair was a placeholder. Keep
    # independently supplied limits and the imported travel bounds intact.
    for name in ("gripper_left", "gripper_right"):
        row, joint = rows[name], links[name]["joint"]
        # Finger joint names differ between SolidWorks and the SDK.
        if joint["parent"] != row["Parent"] or joint["type"] != "prismatic":
            continue
        limit = joint["limit"]
        if (Decimal(limit["effort"]) == Decimal(row["Limit Effort"])
                and Decimal(limit["velocity"]) == Decimal(row["Limit Velocity"])):
            for field in ("effort", "velocity"):
                limit[field] = calibrated[name]["joint"]["limit"][field]


def description(source=None):
    data = read_json(DESCRIPTION)
    if source is not None:
        imported = import_mechanism(source)
        # Keep the SDK coordinate order even if the CAD exporter reorders links.
        if imported["links"].keys() == data["links"].keys():
            imported["links"] = {name: imported["links"][name] for name in data["links"]}
            retain_calibration(imported["links"], data["links"])
        data.update(imported)
    return data


class RSModel:
    """One set of link-local surfaces, convex pieces and measured transmission."""

    def __init__(self, data, step):
        self.name = data["name"]
        self.links = data["links"]
        self.materials = data["materials"]
        self.pinion = step["pinion"]
        self.visuals = step["visuals"]
        self.surfaces = defaultdict(list)
        self.hulls = defaultdict(list)
        for item in self.visuals:
            self.surfaces[item["link"]].append(item)
        for item in step["contacts"]:
            self.hulls[item["link"]].append(item)

        # The enclosed pinion and rotor follow the rack visually. Only the
        # physical links have external collision surfaces and convex parts.
        physical = set(self.links)
        if set(self.surfaces) != physical | {"gripper_pinion"} or set(self.hulls) != physical:
            raise ValueError("The RS mechanism and STEP geometry cover different links")
        right = self.links["gripper_right"]["joint"]["limit"]
        for field in ("effort", "velocity"):
            if Decimal(self.finger_limit[field]) != Decimal(right[field]):
                raise ValueError(f"Coupled RS fingers must have the same {field} limit")

    @property
    def finger_limit(self):
        return self.links["gripper_left"]["joint"]["limit"]


def visual_path(item):
    return f'meshes/visual/{item["mesh"]}.stl'


def sync_files(files, check=False):
    """Compare all outputs before writing. A check never creates a missing file."""
    changed = []
    for path, expected in files.items():
        current = path.read_bytes() if path.exists() else None
        if current is not None and path.suffix.lower() != ".stl":
            current = current.replace(b"\r\n", b"\n")
        if current != expected:
            changed.append(path)
            print(path.relative_to(ROOT))
    if check and changed:
        raise SystemExit(f"{len(changed)} RS file(s) out of date")
    for path in changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(files[path])
    return len(changed)
