#!/usr/bin/env python3
"""Check archived model references and provenance; optionally load/step MuJoCo."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET


def contained(base, relative):
    path = (base / relative).resolve()
    if not path.is_relative_to(base.resolve()) or not path.is_file():
        raise ValueError(f'Missing or external asset: {relative} (under {base})')
    return path


def load_mjcf(base, path, parents=()):
    """Expand model and asset fragments for the offline path checks."""
    if path in parents:
        raise ValueError(f'Recursive MJCF include: {path}')
    root = ET.parse(path).getroot()
    # MuJoCo inserts the included root's children in place. A scene can
    # inherit its compiler (including meshdir) from the arm definition.
    for parent in list(root.iter()):
        for index in reversed(range(len(parent))):
            include = parent[index]
            if include.tag == 'include':
                fragment = contained(base, path.parent / include.attrib['file'])
                parent[index:index + 1] = list(load_mjcf(base, fragment, (*parents, path)))
    return root


def vector(element, key):
    return tuple(map(float, element.attrib[key].split()))


def verify_rs_transmission(urdf, mjcf):
    """A massless URDF follower and two MJCF proxies represent one rack drive."""
    mimic = urdf.find("./joint[@name='pinion_joint']/mimic")
    coupling = mjcf.find("./equality/joint[@name='rack_pinion']")
    if mimic is None or coupling is None:
        raise ValueError('Missing RS pinion mimic or rack equality')
    ratio = float(mimic.attrib['multiplier'])
    if (ratio <= 0 or mimic.get('joint') != 'gripper_joint1' or float(mimic.get('offset', 0)) != 0
            or coupling.get('joint1') != 'pinion_joint' or coupling.get('joint2') != 'joint_left'
            or list(map(float, coupling.get('polycoef').split())) != [0., ratio, 0., 0., 0.]):
        raise ValueError('RS pinion does not follow the left rack in both formats')
    pinion = urdf.find("./link[@name='gripper_pinion']")
    if pinion is None or pinion.find('inertial') is not None:
        raise ValueError('RS pinion inertia is already included in the measured palm')
    for name in ('gripper_coupler', 'gripper_pinion'):
        proxy = mjcf.find(f".//body[@name='{name}']/inertial")
        if proxy is None or not math.isclose(float(proxy.attrib['mass']), 0.0005, abs_tol=1e-12):
            raise ValueError(f'Expected a 0.5 g RS transmission proxy: {name}')


def verify_link_inertials(urdf, mjcf, names, model):
    """Compare mass, center of mass and the six tensor entries in MJCF order."""
    for name in names:
        expected = urdf.find(f'./link[@name="{name}"]/inertial')
        actual = mjcf.find(f'.//body[@name="{name}"]/inertial')
        if expected is None or actual is None:
            raise ValueError(f'Missing URDF or MJCF inertial in {model}: {name}')
        tensor = expected.find('inertia').attrib
        expected_values = [
            float(expected.find('mass').attrib['value']),
            *vector(expected.find('origin'), 'xyz'),
            *(float(tensor[key]) for key in ('ixx', 'iyy', 'izz', 'ixy', 'ixz', 'iyz')),
        ]
        values = [float(actual.attrib['mass']), *vector(actual, 'pos')]
        if 'fullinertia' in actual.attrib:
            values.extend(vector(actual, 'fullinertia'))
        else:
            values.extend([*vector(actual, 'diaginertia'), 0.0, 0.0, 0.0])
        if len(values) != len(expected_values) or not all(
            math.isclose(a, b, rel_tol=0.0, abs_tol=1e-8)
            for a, b in zip(expected_values, values)
        ):
            raise ValueError(f'URDF and MJCF inertials differ in {model}: {name}')


def verify_dm_models(arm):
    urdf = ET.parse(arm / 'urdf/reBot_Arm_DM.urdf')
    names = [link.attrib['name'] for link in urdf.findall('./link') if link.find('inertial') is not None]
    filename = 'dm_arm.xml'
    scene = ET.parse(arm / 'mjcf' / filename)
    # The plain MuJoCo viewer loads no ROS palette overrides.
    for material in urdf.findall('./material'):
        name = material.get('name')
        actual = scene.find(f'./asset/material[@name="{name}_mat"]')
        if actual is None or vector(actual, 'rgba') != vector(material.find('color'), 'rgba'):
            raise ValueError(f'DM material color differs from URDF: {name}')
    for visual in urdf.findall('./link/visual'):
        name = visual.get('name')
        geom = scene.find(f'.//geom[@name="{name}_visual"]')
        if geom is None or geom.get('material') != visual.find('material').get('name') + '_mat':
            raise ValueError(f'DM material assignment differs from URDF: {name}')
    grasp = ET.parse(arm / 'mjcf/dm_grasp_scene.xml')
    if [i.get('file') for i in grasp.findall('./include')] != [filename]:
        raise ValueError('The DM grasp scene must include dm_arm.xml once')
    motors = [m.get('name') for m in scene.findall('./actuator/motor')]
    if motors != [f'joint{i}_motor' for i in range(1, 8)] or grasp.find('actuator') is not None:
        raise ValueError('Define the seven DM motors in dm_arm.xml only')
    verify_link_inertials(urdf, scene, names, filename)
    for name in names:
        inertia = scene.find(f'.//body[@name="{name}"]/inertial')
        if 'fullinertia' not in inertia.attrib:
            raise ValueError(f'Missing full inertia tensor in {filename}: {name}')
    tcp = scene.find('.//body[@name="end_link"]/site[@name="tcp"]')
    if tcp is None or vector(tcp, 'pos') != (0, 0, 0):
        raise ValueError(f'TCP must be at the end_link origin in {filename}')
    for joint in urdf.findall('./joint'):
        limit = joint.find('limit')
        if limit is None:
            continue
        name = joint.attrib['name']
        expected = tuple(float(limit.attrib[k]) for k in ('lower', 'upper'))
        actual = scene.find(f'.//worldbody//joint[@name="{name}"]')
        if actual is None or vector(actual, 'range') != expected:
            raise ValueError(f'URDF and MJCF joint ranges differ in {filename}: {name}')


def verify_rs_inertials(arm):
    urdf = ET.parse(arm / 'urdf/reBot_Arm_RS.urdf')
    mjcf = ET.parse(arm / 'mjcf/rs_arm.xml')
    verify_rs_transmission(urdf, mjcf)
    # The passive follower is already accounted for in the palm.
    names = [link.get('name') for link in urdf.findall('link') if link.get('name') != 'gripper_pinion']
    verify_link_inertials(urdf, mjcf, names, 'rs_arm.xml')
    for i in range(1, 7):
        name = f'joint{i}'
        joint = urdf.find(f"./joint[@name='{name}']")
        link = mjcf.find(f".//body[@name='link{i}']")
        hinge = mjcf.find(f".//body[@name='link{i}']/joint[@name='{name}']")
        if joint is None or hinge is None:
            raise ValueError(f'Missing RS joint: {name}')
        bounds = [float(joint.find('limit').get(end)) for end in ('lower', 'upper')]
        if (list(map(float, hinge.get('range').split())) != bounds
                or vector(hinge, 'axis') != vector(joint.find('axis'), 'xyz')
                or vector(link, 'pos') != vector(joint.find('origin'), 'xyz')):
            raise ValueError(f'RS joint origin, direction or limits differ: {name}')
    for name in ('gripper_joint1', 'gripper_joint2'):
        limit = urdf.find(f"./joint[@name='{name}']/limit")
        if limit is None or [float(limit.attrib[key]) for key in ('lower', 'upper')] != [0.0, 0.05]:
            raise ValueError(f'Invalid RS URDF finger range: {name}')
    for name in ('joint7', 'joint_left', 'joint_right'):
        joint = mjcf.find(f'.//joint[@name="{name}"]')
        if joint is None or list(map(float, joint.attrib['range'].split())) != [0.0, 0.05]:
            raise ValueError(f'Invalid RS MJCF finger range: {name}')


def verify_rs_snapshot(description, manifest):
    """Check the distributed RS file set even when the hardware tree is absent."""
    source = manifest['sources']['RS']
    entries = sorted((e for e in manifest['files'] if e['path'].startswith('RS/')),
                     key=lambda e: e['path'])
    records = ''.join(f"{e['sha256']}  {e['path']}\n" for e in entries)
    if hashlib.sha256(records.encode('utf8')).hexdigest() != source['snapshot_sha256']:
        raise ValueError('RS snapshot and file list differ')
    step = source['step']
    geometry = json.loads((description / 'RS/config/rs_step.json').read_text(encoding='utf8'))
    if geometry['source'] != Path(step['path']).name or geometry['sha256'] != step['sha256']:
        raise ValueError('RS assembly and provenance refer to different STEP files')
    # The hardware tree is optional for a standalone copy of the description.
    if (description.parent / step['path']).is_file():
        path = contained(description.parent, step['path'])
        if hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != step['sha256']:
            raise ValueError(f'RS STEP differs from the source used to build the package: {path}')


def verify_cameras(description):
    shared = description / 'Camera'
    config = json.loads((shared / 'config/wrist_cameras.json').read_text(encoding='utf8'))
    # Verify optional fragments independently of the bare arm definitions.
    views = load_mjcf(description, shared / "mjcf/wrist_rgb.xml")
    if [c.get("name") for c in views.iter("camera")] != ["wrist_rgb"]:
        raise ValueError("Expected one switchable wrist frame")
    if set(config) != {"d405", "d435i", "gemini2", "uvc32"}:
        raise ValueError("Incomplete wrist camera configuration")
    assets = load_mjcf(description, shared / "mjcf/assets.xml")
    for mesh in assets.iter("mesh"):
        if mesh.get("file"):
            contained(description, shared / mesh.get("file"))
    for tex in assets.iter("texture"):
        if tex.get("file"):
            contained(description, shared / "mjcf" / tex.get("file"))
    hulls = load_mjcf(description, shared / "meshes/collision/cameras.xml")
    geoms = load_mjcf(description, shared / "mjcf/geoms.xml")
    mesh_names = {m.get("name") for src in (assets, hulls) for m in src.iter("mesh")}
    geom_names = {g.get("name") for g in geoms.iter("geom")}
    for geom in geoms.iter("geom"):
        if geom.get("mesh") not in mesh_names:
            raise ValueError(f'Missing camera mesh for {geom.get("name")}')
    for name, assembly in config.items():
        urdf = contained(shared, f'urdf/{name}.urdf')
        for asset in ET.parse(urdf).findall('.//*[@filename]'):
            contained(shared, urdf.parent / asset.attrib['filename'])
        contained(shared, f'images/{name}-mujoco.png')
        reference = assembly['camera']
        if (len(reference["pos"]) != 3 or len(reference["quat"]) != 4
                or not all(math.isfinite(x) for x in reference["pos"] + reference["quat"])
                or not math.isclose(math.hypot(*reference["quat"]), 1, abs_tol=1e-8)
                or not 0 < reference["fovy"] < 180):
            raise ValueError(f'Invalid wrist optics: {name}')
        missing = set(assembly["geoms"] + assembly["contacts"]) - geom_names
        if missing:
            raise ValueError(f'Missing geometry for {name}: {sorted(missing)}')
        if name != "d405":
            continue  # The other poses are applied from the configuration on selection.
        sensor = views.find(".//camera[@name='wrist_rgb']")
        if sensor is None or any(
            len(vector(sensor, key)) != len(values)
            or any(not math.isclose(a, b, rel_tol=0, abs_tol=1e-11)
                   for a, b in zip(vector(sensor, key), values))
            for key, values in (('pos', reference['pos']), ('quat', reference['quat']),
                                ('fovy', [reference['fovy']]))
        ):
            raise ValueError(f'Wrist camera differs from the shared optics: {name}')


def verify(description, simulate=False):
    manifest = json.loads((description / 'source.json').read_text(encoding='utf8'))
    for entry in manifest['files']:
        path = contained(description, entry['path'])
        content = path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        # A Windows checkout can convert the archived DM text files to CRLF.
        if digest != entry['sha256'] and path.suffix in ('.xml', '.txt', '.md', '.json', '.urdf'):
            digest = hashlib.sha256(content.replace(b'\r\n', b'\n')).hexdigest()
        if digest != entry['sha256']:
            raise ValueError(f"Hash mismatch: {entry['path']}; update provenance after an intentional change")
    verify_rs_snapshot(description, manifest)
    verify_cameras(description)
    models = []
    for arm in ('RS', 'DM', 'Soft_Gripper'):
        base = description / arm
        if arm == 'Soft_Gripper':
            import build_soft_gripper
            build_soft_gripper.build(description, check=True)
        else:
            contained(base, f'urdf/reBot_Arm_{arm}.urdf')
            for filename in (f'{arm.lower()}_arm.xml', f'{arm.lower()}_grasp_scene.xml'):
                contained(base, f'mjcf/{filename}')
        for urdf in sorted(base.rglob('*.urdf')):
            for mesh in ET.parse(urdf).findall('.//mesh'):
                filename = mesh.get('filename')
                if filename:
                    asset = (urdf.parent / filename).resolve()
                    if not asset.is_relative_to(description.resolve()) or not asset.is_file():
                        raise ValueError(f'Missing URDF mesh: {urdf}: {filename}')
        for model in sorted((base / 'mjcf').glob('*.xml')):
            tree = load_mjcf(description, model)
            if tree.tag != 'mujoco':
                raise ValueError(f'Not an MJCF model: {model}')
            expected = ['overhead_rgb'] if 'grasp_scene' in model.stem else []
            if [c.get('name') for c in tree.iter('camera')] != expected or any(
                    item.get('name', '').startswith('wrist_') for item in tree.iter()):
                raise ValueError(f'Unexpected wrist assembly or camera in default model: {model}')
            compiler = tree.find('compiler')
            meshdir = compiler.get('meshdir', '') if compiler is not None else ''
            for mesh in tree.iter('mesh'):
                if mesh.get('file'):
                    contained(description, model.parent / meshdir / mesh.attrib['file'])
            texturedir = compiler.get('texturedir', '') if compiler is not None else ''
            for texture in tree.iter('texture'):
                if texture.get('file'):
                    contained(description, model.parent / texturedir / texture.attrib['file'])
            models.append(model)
    verify_rs_inertials(description / 'RS')
    verify_dm_models(description / 'DM')
    if simulate:
        import mujoco
        import numpy as np
        for path in models:
            model = mujoco.MjModel.from_xml_path(str(path))
            data = mujoco.MjData(model)
            for _ in range(200):
                mujoco.mj_step(model, data)
            if not np.isfinite(data.qpos).all() or not np.isfinite(data.qvel).all():
                raise ValueError(f'Non-finite simulation state: {path}')
            print(f'{path.relative_to(description)}: loaded and stepped 200 times')
    print(f'PASS: 2 arms and optional soft grippers, {len(models)} MJCF files, {len(manifest["files"])} pinned resources')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mujoco', action='store_true', help='also load and step each model; requires mujoco and numpy')
    args = parser.parse_args()
    verify(Path(__file__).resolve().parents[1], args.mujoco)
