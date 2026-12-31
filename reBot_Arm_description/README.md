# reBot Arm B601 models

[简体中文](README_zh.md) · [DM guide](DM/README.md) · [RS guide](RS/README.md) · [Grippers](#grippers) · [Wrist cameras](#wrist-cameras)

| B601-DM | B601-RS |
|:--:|:--:|
| [![DM arm](DM/images/dm-arm.png)](DM/README.md) | [![RS arm](RS/images/rs-arm.png)](RS/README.md) |

## Choose one entry point

| Task | DM | RS |
| --- | --- | --- |
| ROS 2, RViz, MoveIt, web and kinematics | [reBot_Arm_DM.urdf](DM/urdf/reBot_Arm_DM.urdf) | [reBot_Arm_RS.urdf](RS/urdf/reBot_Arm_RS.urdf) |
| MuJoCo arm with the standard gripper and seven motors | [dm_arm.xml](DM/mjcf/dm_arm.xml) | [rs_arm.xml](RS/mjcf/rs_arm.xml) |
| MuJoCo tabletop, grasp objects and overhead camera | [dm_grasp_scene.xml](DM/mjcf/dm_grasp_scene.xml) | [rs_grasp_scene.xml](RS/mjcf/rs_grasp_scene.xml) |

**Open one entry point.** Both arms ship without a wrist camera. The grasp scenes include the corresponding arm and a fixed overhead camera. The standard models work with just the selected arm directory.

## Grippers

| Standard gripper | Soft gripper |
|:--:|:--:|
| [![Standard gripper](RS/images/rs-standard-gripper.jpg)](RS/images/rs-standard-gripper.jpg) | [![Soft gripper](Soft_Gripper/images/rs-soft-gripper.jpg)](Soft_Gripper/images/rs-soft-gripper.jpg) |

The arm and grasp scene load the standard gripper by default. The soft fingers on the right attach to the sliders with separate mounts. The [soft gripper kit](Soft_Gripper/README.md) includes complete models, mounting dimensions and STEP files.

The simulation treats the soft fingers as rigid in their unloaded shape. It uses the standard gripper’s mass, inertia and TCP. Recalibrate these values for the physical kit.

## Wrist cameras

| [RealSense D405](Camera/urdf/d405.urdf) | [RealSense D435i](Camera/urdf/d435i.urdf) |
|:--:|:--:|
| [![RealSense D405 wrist mount and close-up](Camera/images/d405-mujoco.png)](Camera/images/d405-mujoco.png) | [![RealSense D435i wrist mount and close-up](Camera/images/d435i-mujoco.png)](Camera/images/d435i-mujoco.png) |

| [Orbbec Gemini 2](Camera/urdf/gemini2.urdf) | [UVC 32 × 32 mm](Camera/urdf/uvc32.urdf) |
|:--:|:--:|
| [![Orbbec Gemini 2 wrist mount and close-up](Camera/images/gemini2-mujoco.png)](Camera/images/gemini2-mujoco.png) | [![UVC 32 × 32 mm wrist mount and close-up](Camera/images/uvc32-mujoco.png)](Camera/images/uvc32-mujoco.png) |

The four wrist cameras are optional for both arms. Select a name to open the assembly URDF or an image for the full-size view. To preview a camera in MuJoCo, run either command from `reBot_Arm_description/`.

```bash
python -m tools.wrist_cameras DM/mjcf/dm_arm.xml d405
python -m tools.wrist_cameras RS/mjcf/rs_grasp_scene.xml d435i
```

Use `d405`, `d435i`, `gemini2` or `uvc32` with any arm or grasp scene, including the soft gripper. The [camera loader](tools/wrist_cameras.py) adds the housing, mount, contacts and `wrist_rgb` view in memory. The XML on disk stays unchanged. [Python example](Camera/README.md#mount-a-camera)

Both digital twins start without a wrist camera. After installation, `wrist_rgb` follows the selected assembly. Removing it stops the wrist stream and disables camera contacts while the overhead view stays available.

[Camera files and their uses](Camera/README.md#camera-files) · [Mount comparison](Camera/images/wrist-mounts.png) · [Camera parameters](Camera/config/wrist_cameras.json)

## MuJoCo

Run from `reBot_Arm_description/` with `mujoco` installed. Change `RS` to `DM` for the other arm.

```python
from pathlib import Path
import mujoco as mj

arm = "RS"
scene = Path(arm) / "mjcf" / f"{arm.lower()}_grasp_scene.xml"
model = mj.MjModel.from_xml_path(str(scene))
data = mj.MjData(model)
print([model.actuator(i).name for i in range(model.nu)])
mj.mj_step(model, data)
```

- `data.ctrl[0:6]` commands arm torques and `data.ctrl[6]` commands gripper force. Use a controller for position targets. Each arm keeps its own motor limits.
- DM still supports `data.qfrc_applied`. For external-force control alone, keep `data.ctrl[:] = 0` to avoid double actuation. Use joint names to locate DOFs since scenes include free objects.
- Each slide travels 0–50 mm. For direct pose assignment use `q` and `-q` for the two DM fingers and `q` for both RS slides. See the arm guides for pinion coupling.
- The RS scene matches [the RS digital twin](https://github.com/Yang-Ci/reBot_Arm_DigitalTwin_RS/commit/130c65075cfe0116a961e622ef39539331539a1e). It uses a 70° vertical overhead field of view, an elliptic friction cone, `impratio="100"` and `solimp="0.4 0.995 0.0005"` on all three grasp objects.

## Models and shared assets

```text
reBot_Arm_description/
├── DM/              config/  images/  licenses/  meshes/  mjcf/  urdf/
├── RS/              config/  images/  licenses/  meshes/  mjcf/  urdf/
├── Camera/          Optional wrist cameras, mounts, textures, contacts and optical poses
├── Soft_Gripper/    Optional kit, source CAD, shared meshes and entry points
├── tools/           Exporters, contact builders, camera selection and verification
├── tests/           Developer regression tests
└── source.json      Sources, revisions and file digests
```

- **Copying models** requires just `DM/` or `RS/` for the standard arm and scene. Add the sibling `Camera/` and `tools/wrist_cameras.py` for the optional MuJoCo assembly. Standard URDF alone needs only `urdf/` and `meshes/` inside the arm directory. URDF mesh paths are relative to the URDF file. The ROS 2 packages generate `package://rebotarm_description/…` paths at build time.
- **Contacts** use `meshes/collision/arm.xml` and `meshes/collision/gripper.xml` per arm. Display meshes live in `meshes/visual/`. Each model retains its own dimensions, joints, inertial data and collision geometry.

## Development and synchronization

Maintain models and exporters here. Each standalone digital twin carries its own runtime subset. Synchronize the arm and its camera dependencies together. Use `python tools/verify_models.py` to check references and digests. See the [DM](DM/README.md), [RS](RS/README.md) and [camera](Camera/README.md) guides for rebuilding.

[Provenance](source.json) · [RS third-party assets](RS/THIRD_PARTY_MODELS.md) · [DM license](DM/licenses/CERN-OHL-W-2.0.txt) · [Camera sources](Camera/source.json) · [Soft gripper sources](Soft_Gripper/source.json)
