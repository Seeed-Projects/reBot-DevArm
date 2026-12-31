"""Switch wrist visuals, contact hulls and the RGB optical pose without reloading."""
from pathlib import Path
from xml.etree import ElementTree as ET
import json

import mujoco

CAMERA_MODELS = ("d405", "d435i", "gemini2", "uvc32")


def load_with_wrist_camera(model_path, *, assets=None):
    """Mount the shared D405 assembly on a standard or soft-gripper MJCF.

    Override only the arm XML in MuJoCo's in-memory filesystem. The original
    entry point still resolves meshes, scene objects and optional STL overrides.
    """
    path = Path(model_path)
    arm_path = path
    arm = ET.parse(arm_path).getroot()
    # The packaged grasp scenes include the arm at the top level.
    entry = arm.find("include")
    if entry is not None and arm.find(".//site[@name='tcp']") is None:
        arm_path = path.parent / entry.attrib["file"]
        arm = ET.parse(arm_path).getroot()
    palm = arm.find(".//site[@name='tcp']/..")
    # Preserve custom scenes that already provide their own camera assembly.
    if (palm is None or palm.find("camera[@name='wrist_rgb']") is not None
            or any(i.get("file", "").endswith("/wrist_rgb.xml") for i in palm.findall("include"))):
        return mujoco.MjModel.from_xml_path(str(path), assets=assets)

    asset = arm.find("asset")
    for fragment in ("meshes/collision/cameras.xml", "mjcf/assets.xml"):
        ET.SubElement(asset, "include", file="../../Camera/" + fragment)
    # Retain the original ordering of visual and contact groups in the twin.
    first_contact = next((i for i, geom in enumerate(palm)
                          if geom.tag == "geom" and geom.get("group") == "3"), len(palm))
    palm[first_contact:first_contact] = [
        ET.Element("include", file="../../Camera/mjcf/geoms.xml"),
        ET.Element("include", file="../../Camera/mjcf/wrist_rgb.xml"),
    ]
    vfs = dict(assets or {})
    vfs[arm_path.name] = ET.tostring(arm, encoding="utf-8")
    return mujoco.MjModel.from_xml_path(str(path), assets=vfs)


class WristCameraAssemblies:
    @classmethod
    def load(cls, model_path, name="d405"):
        """Return a switchable assembly. Use .model for simulation and rendering."""
        obj = cls(load_with_wrist_camera(model_path), model_path)
        obj.select(name)
        return obj

    def __init__(self, model, model_path):
        self.model = model
        folder = Path(model_path).parent
        config = folder.parent.parent / "Camera/config/wrist_cameras.json"
        if not config.is_file():
            config = folder.parent / "config/wrist_cameras.json"  # earlier project layout
        if not config.is_file():
            config = folder / "wrist_cameras.json"  # existing standalone exports
        self.definitions = json.loads(config.read_text(encoding="utf8"))
        self.camera_id = self._id(mujoco.mjtObj.mjOBJ_CAMERA, "wrist_rgb")
        self.geoms = {
            name: [self._id(mujoco.mjtObj.mjOBJ_GEOM, geom) for geom in self.definitions[name]["geoms"]]
            for name in CAMERA_MODELS
        }
        self.materials = {
            name: [self._id(mujoco.mjtObj.mjOBJ_MATERIAL, material) for material in self.definitions[name]["materials"]]
            for name in CAMERA_MODELS
        }
        self.contacts = {
            name: [self._id(mujoco.mjtObj.mjOBJ_GEOM, geom) for geom in self.definitions[name]["contacts"]]
            for name in CAMERA_MODELS
        }
        self.active = "d405"

    def _id(self, kind, name):
        value = mujoco.mj_name2id(self.model, kind, name)
        if value < 0:
            raise ValueError(f"Missing {name!r}. Use WristCameraAssemblies.load(model_path) to mount a wrist camera.")
        return value

    def select(self, name):
        if name not in CAMERA_MODELS:
            raise ValueError("wrist_camera_model must be d405, d435i, gemini2 or uvc32")
        for variant in CAMERA_MODELS:
            selected = variant == name
            for geom_id in self.contacts[variant]:
                self.model.geom_contype[geom_id] = int(selected)
                self.model.geom_conaffinity[geom_id] = int(selected)
            for geom_id in self.geoms[variant]:
                self.model.geom_group[geom_id] = 1 if selected else 4
                self.model.geom_rgba[geom_id, 3] = 1 if selected else 0
            for material_id in self.materials[variant]:
                self.model.mat_rgba[material_id, 3] = 1 if selected else 0
        camera = self.definitions[name]["camera"]
        self.model.cam_pos[self.camera_id] = camera["pos"]
        self.model.cam_quat[self.camera_id] = camera["quat"]
        self.model.cam_fovy[self.camera_id] = camera["fovy"]
        self.active = name

    @property
    def label(self):
        return self.definitions[self.active]["label"]


if __name__ == "__main__":
    import argparse
    import mujoco.viewer

    parser = argparse.ArgumentParser(description="Open a B601 arm or grasp scene with a wrist camera.")
    parser.add_argument("model", type=Path, help="Path to the MJCF entry point")
    parser.add_argument("camera", choices=CAMERA_MODELS)
    args = parser.parse_args()
    mujoco.viewer.launch(WristCameraAssemblies.load(args.model, args.camera).model)
