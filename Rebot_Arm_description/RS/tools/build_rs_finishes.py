"""Export RS URDF and MJCF together. Supply the official STEP to rebuild the meshes."""
import argparse
from pathlib import Path

from rs_model import (DESCRIPTION, MANIFEST, MJCF, ROOT, URDF, RSModel,
                      description, json_bytes, read_json, sync_files)
from sync_rs_mjcf import render_mjcf
from sync_rs_urdf import render_urdf


def build(data, step=None):
    files = {}
    if step is None:
        manifest = read_json(MANIFEST)
    else:
        # Only CAD regeneration requires Open CASCADE, NumPy and SciPy.
        from mesh_pack import contact_files
        from rs_geometry import build_geometry

        geometry = build_geometry(step, data["links"])
        manifest = geometry.manifest
        files[MANIFEST] = json_bytes(manifest)
        files.update({ROOT / "meshes/visual" / f"{name}.stl": stl
                      for name, stl in geometry.surfaces.items()})
        for name, xml in contact_files(geometry.hulls).items():
            files[ROOT / "meshes/collision" / name] = xml

    model = RSModel(data, manifest)
    files[URDF] = render_urdf(model)
    files[MJCF] = render_mjcf(model)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", type=Path, nargs="?", help="Official B601-RS STEP assembly")
    parser.add_argument("--urdf", type=Path, help="Import joint and inertia data from an upstream URDF")
    parser.add_argument("--check", action="store_true", help="Compare without writing files")
    args = parser.parse_args()
    data = description(args.urdf)
    files = build(data, args.step)
    if args.urdf:
        files[DESCRIPTION] = json_bytes(data)
    count = sync_files(files, args.check)
    print(f"RS model: {len(files)} files, {count} changed")


if __name__ == "__main__":
    main()
