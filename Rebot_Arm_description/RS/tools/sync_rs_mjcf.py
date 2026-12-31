"""Export the RS MJCF from the shared mechanism, finishes and STEP manifest."""
import argparse
from decimal import Decimal
from math import copysign, cos, pi, sin, sqrt
from xml.etree import ElementTree as ET

from rs_model import MANIFEST, MJCF, RSModel, description, read_json, sync_files, visual_path

FINGERS = {"gripper_left": "joint_left", "gripper_right": "joint_right"}
INERTIA_ORDER = ("ixx", "iyy", "izz", "ixy", "ixz", "iyz")


def pose(joint):
    """Keep the source translation and convert fixed-axis XYZ angles to MuJoCo wxyz."""
    def half_angle(angle):
        # Exact quarter turns have equal component magnitudes. libm can
        # round sin(pi/4) and cos(pi/4) a bit apart on different platforms.
        if abs(angle) == pi / 2:
            return sqrt(.5), copysign(sqrt(.5), angle)
        return cos(angle / 2), sin(angle / 2)

    x, y, z = map(float, joint["rpy"].split())
    (cx, sx), (cy, sy), (cz, sz) = map(half_angle, (x, y, z))
    quat = (cx*cy*cz + sx*sy*sz, sx*cy*cz - cx*sy*sz,
            cx*sy*cz + sx*cy*sz, cx*cy*sz - sx*sy*cz)

    attrs = {"pos": joint["xyz"]}
    if any((x, y, z)):
        attrs["quat"] = " ".join(f"{v:.16g}" if abs(v) > 1e-16 else "0" for v in quat)
    return attrs


def full_inertia(link):
    """MuJoCo expects the tensor in the body frame, even for rotated inertial axes."""
    inertia = link["inertia"]
    if "inertial_rpy" not in link:
        return " ".join(inertia[key] for key in INERTIA_ORDER)
    x, y, z = map(float, link["inertial_rpy"].split())
    cx, cy, cz = cos(x), cos(y), cos(z)
    sx, sy, sz = sin(x), sin(y), sin(z)
    rotation = ((cz*cy, cz*sy*sx - sz*cx, cz*sy*cx + sz*sx),
                (sz*cy, sz*sy*sx + cz*cx, sz*sy*cx - cz*sx),
                (-sy, cy*sx, cy*cx))
    xx, yy, zz, xy, xz, yz = (float(inertia[key]) for key in INERTIA_ORDER)
    tensor = ((xx, xy, xz), (xy, yy, yz), (xz, yz, zz))
    # R I R^T, ordered xx yy zz xy xz yz.
    return " ".join(str(sum(rotation[i][a] * tensor[a][b] * rotation[j][b]
                            for a in range(3) for b in range(3)))
                    for i, j in ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)))


def visuals(body, items):
    for item in items:
        ET.SubElement(body, "geom", group="1", contype="0", conaffinity="0", mass="0",
                      material=item["material"] + "_mat", type="mesh", mesh=item["mesh"])


def contacts(body, items):
    for item in items:
        mesh = item["mesh"]
        geom = ET.SubElement(body, "geom", name=mesh, type="mesh", mesh=mesh,
                             rgba="0 0 0 0", group="3", contype="1", conaffinity="1")
        if item["link"].startswith("gripper_"):
            geom.set("condim", "6")
            if item["source"].endswith("/6-SILICONE-L30W9H2"):
                geom.set("margin", "0.00015")
            friction = "1.2 0.10 0.02" if item["link"] == "gripper_end" else "1.5 0.04 0.01"
            geom.attrib.update(friction=friction, solref="0.002 1", solimp="0.98 0.995 0.0005")
        else:
            geom.set("mass", "0")


def joint_range(limit):
    return f'{limit["lower"]} {limit["upper"]}'


def motor(actuators, name, effort):
    ET.SubElement(actuators, "motor", name=name + "_motor", joint=name,
                  ctrlrange=f"-{effort} {effort}", gear="1")


def add_link(parent, name, link, model, actuators):
    joint = link.get("joint")
    body = ET.SubElement(parent, "body", name=name, **(pose(joint) if joint else {"pos": "0 0 0"}))
    if joint and joint["type"] != "fixed":
        if name in FINGERS:
            joint_name = FINGERS[name]
            damping, friction = "5.461942", "0.5"
        else:
            joint_name = joint["name"]
            damping, friction = ("2.0", "0.1") if name == "link6" else ("0.5", "0")
            motor(actuators, joint_name, joint["limit"]["effort"])
        kind = {"revolute": "hinge", "prismatic": "slide"}[joint["type"]]
        ET.SubElement(body, "joint", name=joint_name, type=kind, axis=joint["axis"],
                      limited="true", range=joint_range(joint["limit"]),
                      damping=damping, frictionloss=friction)
    ET.SubElement(body, "inertial", pos=link["com"], mass=link["mass"], fullinertia=full_inertia(link))
    visuals(body, model.surfaces[name])
    if name == "gripper_end":
        ET.SubElement(body, "include", file="wrist/geoms.xml")
    contacts(body, model.hulls[name])
    if name == "gripper_end":
        ET.SubElement(body, "site", name="tcp", pos="0 0 0", size="0.01", rgba="1 0 0 0", group="2")
        # The 1 g numerical proxy is split between the coupler and the pinion.
        # Damping is distributed by equivalent mass to avoid lag at low inertia.
        coupler = ET.SubElement(body, "body", name="gripper_coupler", pos="0 0 0")
        ET.SubElement(coupler, "joint", name="joint7", type="slide", axis="0 1 0", limited="true",
                      range=joint_range(model.finger_limit), damping="0.048855", frictionloss="0.1")
        ET.SubElement(coupler, "inertial", pos="0 0 0", mass="0.0005",
                      diaginertia="0.000001 0.000001 0.000001")
        # Each rack travels as far as joint7. Their forces add at the coupler.
        effort = len(FINGERS) * Decimal(model.finger_limit["effort"])
        motor(actuators, "joint7", effort)
    return body


def transmission(palm, equality, model):
    gear = model.pinion
    pinion = ET.SubElement(palm, "body", name="gripper_pinion", pos=" ".join(map(str, gear["origin"])))
    ET.SubElement(pinion, "joint", name="pinion_joint", type="hinge",
                  axis=" ".join(map(str, gear["axis"])), damping="1.95418e-6")
    ET.SubElement(pinion, "inertial", pos="0 0 0", mass="0.0005", diaginertia="2e-8 2e-8 2e-8")
    visuals(pinion, model.surfaces["gripper_pinion"])
    for finger in FINGERS.values():
        ET.SubElement(equality, "joint", joint1="joint7", joint2=finger, polycoef="0 1 0 0 0",
                      solref="0.001 1", solimp="0.9999 0.9999 0.001")
    ET.SubElement(equality, "joint", name="rack_pinion", joint1="pinion_joint",
                  joint2=FINGERS["gripper_left"], polycoef=f'0 {gear["rad_per_m"]} 0 0 0',
                  solref="0.001 1", solimp="0.9999 0.9999 0.001")


def render_mjcf(model):
    root = ET.Element("mujoco", model="00_arm_rs_asm_v3")
    root.append(ET.Comment(" Generated by ../tools/sync_rs_mjcf.py from config/rs_model.json and rs_step.json. "))
    ET.SubElement(root, "compiler", angle="radian", meshdir="../")
    custom = ET.SubElement(root, "custom")
    ET.SubElement(custom, "numeric", name="finger_force_limit", data=model.finger_limit["effort"])
    ET.SubElement(custom, "numeric", name="finger_speed_limit", data=model.finger_limit["velocity"])
    asset = ET.SubElement(root, "asset")
    for item in model.visuals:
        ET.SubElement(asset, "mesh", name=item["mesh"], file=visual_path(item))
    for group in ("arm", "gripper"):
        ET.SubElement(asset, "include", file=f"../meshes/collision/{group}.xml")
    for name, finish in model.materials.items():
        ET.SubElement(asset, "material", name=name + "_mat", **finish)
    ET.SubElement(asset, "include", file="../meshes/collision/cameras.xml")
    ET.SubElement(asset, "include", file="wrist/assets.xml")

    ET.SubElement(ET.SubElement(root, "visual"), "headlight", ambient="0.36 0.36 0.36",
                  diffuse="0.36 0.36 0.36", specular="0.47 0.47 0.47")
    world = ET.SubElement(root, "worldbody")
    ET.SubElement(world, "light", name="rs_key", pos="0.4 -0.7 1.2", dir="-0.35 0.65 -1",
                  directional="true", castshadow="false", diffuse="0.41 0.40 0.39", specular="0.86 0.84 0.81")
    ET.SubElement(world, "light", name="rs_rim", pos="-0.6 0.5 0.7", dir="0.8 -0.6 -0.45",
                  directional="true", castshadow="false", diffuse="0.20 0.22 0.24", specular="0.62 0.68 0.74")
    equality = ET.SubElement(root, "equality")
    contact = ET.SubElement(root, "contact")
    ET.SubElement(contact, "exclude", body1="base_link", body2="link1")
    ET.SubElement(contact, "exclude", body1="gripper_left", body2="gripper_right")
    actuators = ET.SubElement(root, "actuator")
    bodies = {}

    def body(name):
        if name not in bodies:
            link = model.links[name]
            parent = body(link["joint"]["parent"]) if "joint" in link else world
            bodies[name] = add_link(parent, name, link, model, actuators)
        return bodies[name]

    for name in model.links:
        body(name)
    transmission(bodies["gripper_end"], equality, model)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8") + b"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    model = RSModel(description(), read_json(MANIFEST))
    sync_files({MJCF: render_mjcf(model)}, args.check)
