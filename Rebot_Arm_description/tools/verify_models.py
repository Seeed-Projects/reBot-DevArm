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
    for include in list(root.iter('include')):
        fragment = contained(base, path.parent / include.attrib['file'])
        include.extend(load_mjcf(base, fragment, (*parents, path)))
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
    urdf = ET.parse(arm / 'urdf/ReBot_Arm_DM.urdf')
    names = [link.attrib['name'] for link in urdf.findall('./link') if link.find('inertial') is not None]
    for filename in ('rebotarm_b601_colored.xml', 'rebotarm_b601_stl.xml'):
        scene = ET.parse(arm / 'mjcf' / filename)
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
    urdf = ET.parse(arm / 'urdf/ReBot_Arm_RS.urdf')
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


def camera_assembly(package, name):
    """Compare assemblies by asset contents, including the aliased Gemini frame meshes."""
    path = contained(package, f'urdf/{name}.urdf')
    root = ET.parse(path).getroot()
    for asset in root.findall('.//*[@filename]'):
        file = contained(package, path.parent / asset.attrib['filename'])
        asset.set('filename', hashlib.sha256(file.read_bytes()).hexdigest())
    return ET.canonicalize(ET.tostring(root), strip_text=True)


def verify_cameras(description):
    standalone = description / 'Camera'
    bundled = description / 'RS/cameras'
    config = json.loads((description / 'RS/config/wrist_cameras.json').read_text(encoding='utf8'))
    for name in config:
        if camera_assembly(standalone, name) != camera_assembly(bundled, name):
            raise ValueError(f'Standalone and RS wrist assemblies differ: {name}')
        preview = f'images/{name}-mujoco.png'
        if contained(standalone, preview).read_bytes() != contained(bundled, preview).read_bytes():
            raise ValueError(f'Standalone and RS camera previews differ: {name}')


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
    for arm in ('RS', 'DM'):
        base = description / arm
        contained(base, f'urdf/ReBot_Arm_{arm}.urdf')
        required = ('rs_arm.xml', 'rs_grasp_scene.xml') if arm == 'RS' else (
            'rebotarm_b601_colored.xml', 'rebotarm_b601_stl.xml',
            'rebotarm_b601_kinematic.xml', 'simple_rebotarm.xml',
        )
        for filename in required:
            contained(base, f'mjcf/{filename}')
        for urdf in sorted(base.rglob('*.urdf')):
            for mesh in ET.parse(urdf).findall('.//mesh'):
                filename = mesh.get('filename')
                if filename:
                    asset = (urdf.parent / filename).resolve()
                    if not asset.is_relative_to(base.resolve()) or not asset.is_file():
                        raise ValueError(f'Missing URDF mesh: {urdf}: {filename}')
        for model in sorted((base / 'mjcf').glob('*.xml')):
            tree = load_mjcf(base, model)
            if tree.tag != 'mujoco':
                raise ValueError(f'Not an MJCF model: {model}')
            compiler = tree.find('compiler')
            meshdir = compiler.get('meshdir', '') if compiler is not None else ''
            for mesh in tree.iter('mesh'):
                if mesh.get('file'):
                    contained(base, model.parent / meshdir / mesh.attrib['file'])
            texturedir = compiler.get('texturedir', '') if compiler is not None else ''
            for texture in tree.iter('texture'):
                if texture.get('file'):
                    contained(base, model.parent / texturedir / texture.attrib['file'])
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
    print(f'PASS: 2 arm packages, {len(models)} MJCF files, {len(manifest["files"])} pinned resources')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mujoco', action='store_true', help='also load and step each model; requires mujoco and numpy')
    args = parser.parse_args()
    verify(Path(__file__).resolve().parents[1], args.mujoco)
