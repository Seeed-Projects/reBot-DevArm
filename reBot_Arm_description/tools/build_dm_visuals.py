"""Generate only the DM display meshes from the official v1.1 STEP in millimetres."""
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
from scipy.spatial.transform import Rotation
import argparse
import hashlib
import json

DESCRIPTION = Path(__file__).resolve().parents[1]
DM = DESCRIPTION / 'DM'
from model_files import sync_files
from mesh_pack import binary_stl
from step_reader import read_parts
CONFIG = json.loads((DM / "config/dm_step.json").read_text(encoding="utf8"))


def frames(robot):
    # The official DM assembly faces -X and sits on a 3.3 mm datum.
    out = {'base_link': np.eye(4)}
    for joint in robot.findall('joint'):
        origin = joint.find('origin')
        t = np.eye(4)
        t[:3, 3] = np.fromstring(origin.get('xyz'), sep=' ') * 1000
        rpy = np.fromstring(origin.get('rpy'), sep=' ')
        t[:3, :3] = Rotation.from_euler('xyz', rpy).as_matrix()
        out[joint.find('child').get('link')] = out[joint.find('parent').get('link')] @ t
    return out

def relief(solid, top, depth):
    """Separate native raised lettering/stripes at the base of the relief."""
    sign = np.sign(solid[0, 0, 1])
    y = solid[:, :, 1] * sign
    cap = solid[np.all(abs(y - top) < 1e-4, axis=1)]
    assert len(cap)
    flat = solid.copy()
    flat[:, :, 1] = np.minimum(y, top-depth) * sign
    if top == CONFIG["relief_mm"]["forearm"][0]:
        # The two Seeed plates have separate, correctly handed STEP lettering.
        # Paint the glyphs up to 0.04 mm below the lime rim, retaining the
        # original counters and an inset lip even from a grazing camera.
        x, _, z = solid.transpose(2, 0, 1)
        glyphs = np.all((abs(y - 27.6) < 1e-4) & (x > 58.) & (x < 111.) &
                        (z > 197.) & (z < 205.), axis=1)
        ink_depth = depth - CONFIG["letter_inset_mm"]
        front = solid[glyphs] + [0., sign * ink_depth, 0.]
        if len(front) < 500:
            raise ValueError('Missing DM lettering on the forearm inlay')
        flat = np.concatenate([flat, extrude(front, sign * ink_depth)])
    return flat, extrude(cap, sign * depth)


def extrude(cap, offset):
    # Extrude the actual outline. The letter counters and islands stay intact.
    vertices, ids = np.unique(cap.reshape(-1, 3).round(6), axis=0, return_inverse=True)
    f = ids.reshape(-1, 3)
    edges = np.stack([f, np.roll(f, -1, axis=1)], axis=2).reshape(-1, 2)
    _, start, counts = np.unique(np.sort(edges, axis=1), axis=0, return_index=True, return_counts=True)
    a, b = vertices[edges[start[counts == 1]]].transpose(1, 0, 2)
    d = np.array([0., offset, 0.])
    top_faces = vertices[f]
    sides = np.concatenate((np.stack([b, a, a-d], 1), np.stack([b, a-d, b-d], 1)))
    return np.concatenate((top_faces, top_faces[:, ::-1] - d, sides))

def classify(p):
    n, section = p.name, p.path[1]
    if section == 'Gripper':
        # The original moving gear and crossed racks are phase matched. Keep
        # those particular meshes, and their existing contact twins, untouched.
        if n in {'02_Rack','01_Finger','02_Slider_Extension','GEAR-1M16C',
                 '02_Gear_Connector','S-M4-5-JIMI'}:
            return
        if n in {'SLIDER','KM3-16','HM3-6'}:
            side = 'left' if p.center[1] < 0 else 'right'
            link = 'finger_'+side+'_link'
            if n == 'SLIDER':
                shell = max(p.solids, key=lambda x: np.prod(np.ptp(x,axis=(0,1))))
                for s in p.solids:
                    if s is shell:
                        yield link, 'finger_'+side+'_travel_stop', 'gripper_carriage_grey', s
                    else:
                        yield link, 'finger_'+side+'_fasteners', 'fastener_steel', s
            else:
                for s in p.solids:
                    yield link, 'finger_'+side+'_fasteners', 'fastener_steel', s
            return
        # The six inner bolts already turn with the original pinion.
        if n == 'KM3-7' and np.linalg.norm(p.center[1:] - [0,195]) < 16:
            return
        if n == '01_Rail_Bracket':
            name, finish = 'gripper_base_seeed_yellow', 'gripper_seeed_yellow'
        elif n in {'RAIL-170','02_Slider_Bracket'}:
            name, finish = 'gripper_base_metal', 'gripper_base_metal'
        else:
            name, finish = 'gripper_fasteners', 'fastener_steel'
        for s in p.solids:
            yield 'end_link', name, finish, s
        return
    link = {'Base':'base_link','01_Lower_Arm_Filler_M':'link3',
            '02_Wrist_Bracket':'link4'}.get(section, section.lower())
    for s in p.solids:
        if n in {'01_Lower_Arm_Filler_L','01_Lower_Arm_Filler_R',
                 '01_Upper_Arm_Fuller_L','01_Upper_Arm_Fuller_R'}:
            plate, inlay = relief(s, *CONFIG["relief_mm"]["forearm" if link == "link3" else "upper_arm"])
            yield link, link+'_matte_black', 'matte_black', plate
            yield link, link+'_seeed_yellow', 'seeed_yellow', inlay
            continue
        if n in {'01_Upper_Arm_Cover','01_Lower_Arm_Cover'}:
            finish = 'seeed_yellow'
        elif n in {'01_BASE_Link','01_BASE_Plate'}:
            finish = 'base_black'
        elif n == '02_Base_Reinforcement_Part':
            finish = 'silver_trim'
        elif n.startswith('DM-J') or n in {'02_Gripper_Connector_A','02_Gripper_Connector_B',
                                            '02_Motor_Back_Spacer','02_Motor_Front_Spacer',
                                            '02_FLANGE','02_Arm_Yaw_Limit'}:
            finish = 'hardware_black'
        elif n.startswith(('01_','SILICONE-')):
            finish = 'matte_black'
        elif n.startswith(('02_','03_')):
            finish = 'anodized_grey'
        else:
            finish = 'fastener_steel'
        yield link, link+'_'+finish, finish, s

def surfaces(parts, robot):
    transforms = frames(robot)
    groups = defaultdict(list)
    for part in parts:
        for link, name, mat, triangles in classify(part):
            t = transforms[link]
            world = triangles * [-1., -1., 1.] - [0., 0., CONFIG["datum_mm"]]
            groups[(link, name, mat)].append((world - t[:3,3]) @ t[:3,:3] * .001)
    for (link, name, mat), chunks in sorted(groups.items()):
        data = binary_stl(np.concatenate(chunks), b'B601-DM v1.1 STEP / '+name.encode(), drop_degenerate=True)
        yield link, name, mat, data

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", type=Path, help="B601-DM v1.1 assembly, 2026-06-25")
    parser.add_argument("--check", action="store_true", help="Report drift without writing files")
    args = parser.parse_args()
    source = args.step.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(source).hexdigest() != CONFIG["sha256"]:
        raise ValueError("Unexpected STEP revision. Review the assembly and relief planes first.")
    robot = ET.parse(DM / "urdf/reBot_Arm_DM.urdf").getroot()
    outputs = {}
    for link, name, finish, data in surfaces(read_parts(args.step), robot):
        part = robot.find(f"link[@name='{link}']/visual[@name='{name}']")
        if part is None or part.find("material").get("name") != finish:
            raise ValueError(f"Unexpected visual assignment for {link}/{name}")
        target = DM / "meshes/visual" / f"colored_{name}.stl"
        if part.find("geometry/mesh").get("filename") != f"../meshes/visual/{target.name}":
            raise ValueError(f"Unexpected mesh path for {name}")
        outputs[target] = data
    count = sync_files(outputs, args.check)
    print(f"DM STEP: {len(outputs)} display meshes, {count} changed")


if __name__ == "__main__":
    main()
