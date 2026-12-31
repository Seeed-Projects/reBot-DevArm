# reBot Arm B601 models

[简体中文](README_zh.md) · [DM specifications](#b601-dm) · [RS specifications](#b601-rs) · [Collision models](#collision-models) · [Grippers](#grippers) · [Wrist cameras](#wrist-cameras) · [MuJoCo example](#mujoco)

| B601-DM | B601-RS |
|:--:|:--:|
| [![DM arm](DM/images/dm-arm.png)](DM/README.md) | [![RS arm](RS/images/rs-arm.png)](RS/README.md) |

These specifications apply to the standard gripper with no wrist camera installed. Choose one file for your task.

## B601-DM

| File | Use |
| --- | --- |
| [reBot_Arm_DM.urdf](DM/urdf/reBot_Arm_DM.urdf) | ROS 2, RViz, MoveIt and kinematics |
| [dm_arm.xml](DM/mjcf/dm_arm.xml) | MuJoCo arm, standard gripper, collision geometry and seven motors |
| [dm_grasp_scene.xml](DM/mjcf/dm_grasp_scene.xml) | Loads the arm and adds a table, three grasp objects, an IK target and an overhead camera |

### DM appearance and standard gripper

| Item | Specification |
| --- | --- |
| Visual meshes | 45 shared by URDF and MuJoCo |
| URDF materials | 13 |
| Motors and housings | Black motors, matte black covers and silver-grey metal parts |
| seeed studio wordmark | Black lettering on lime inlays on both sides of the forearm, following the STEP outlines |
| Fingers | Matte black |
| Carriages | Graphite grey |
| Rails and racks | Silver |
| Pinion and fasteners | Steel |
| Gripper motor rotor | Black |
| Rail bracket | Lime green |
| Gripper travel | 0–50 mm per finger, 0–100 mm total opening |
| MuJoCo lighting | Headlight, key light with shadows and rim light |

### DM motor inputs

Both XML entry points define seven `motor` actuators (`model.nu == 7`). The first six inputs command joint torque. The seventh commands gripper force. Use `data.qfrc_applied` for external forces.

| Input | Target | Actuator | Simulation range |
| --- | --- | --- | --- |
| `data.ctrl[0]` | J1 | `joint1_motor` | ±27 N·m |
| `data.ctrl[1]` | J2 | `joint2_motor` | ±27 N·m |
| `data.ctrl[2]` | J3 | `joint3_motor` | ±27 N·m |
| `data.ctrl[3]` | J4 | `joint4_motor` | ±7 N·m |
| `data.ctrl[4]` | J5 | `joint5_motor` | ±7 N·m |
| `data.ctrl[5]` | J6 | `joint6_motor` | ±7 N·m |
| `data.ctrl[6]` | Gripper | `joint7_motor` | ±64 N |

The seventh motor drives both fingers through the fixed tendon `gripper_drive`. An input `F` applies `F/2` to the left slide and `−F/2` to the right. Positive values open the gripper and negative values close it. For direct pose assignment, set the slides to `q` and `−q`.

### DM grasp scene settings

| Parameter | Value |
| --- | --- |
| `overhead_rgb` vertical field of view | 50° |
| Overhead camera world position (X, Y, Z) | (0.42, 0, 0.86) m |
| Time step `timestep` | 0.001 s |
| Integrator `integrator` | Euler |
| Solver `solver` | Newton |
| Iteration limit `iterations` | 100 |
| No-slip iterations `noslip_iterations` | 20 |
| Friction cone `cone` | `pyramidal` (MuJoCo default) |
| `impratio` | 1 (MuJoCo default) |
| Object `friction` | `1.5 0.04 0.01` |
| Object `solref` | `0.002 1` |
| Object `solimp` | `0.98 0.995 0.0005` |

Object settings apply to the red cube, blue block and yellow cylinder.

[DM model guide](DM/README.md)

## B601-RS

| File | Use |
| --- | --- |
| [reBot_Arm_RS.urdf](RS/urdf/reBot_Arm_RS.urdf) | ROS 2, RViz, MoveIt and kinematics |
| [rs_arm.xml](RS/mjcf/rs_arm.xml) | MuJoCo arm, standard gripper, collision geometry and seven motors |
| [rs_grasp_scene.xml](RS/mjcf/rs_grasp_scene.xml) | Loads the arm and adds a table, three grasp objects, an IK target and an overhead camera |

### RS appearance and standard gripper

| Item | Specification |
| --- | --- |
| Visual meshes | 42 shared by URDF and MuJoCo |
| URDF materials | 9 |
| Motors and housings | Black motors, anodized silver housings and silver end caps |
| seeed studio wordmark | Black lettering on a lime inlay |
| Fingers | Matte black |
| Carriages | Graphite grey |
| Rails and racks | Silver |
| Pinion and fasteners | Steel |
| Gripper motor rotor | Black |
| Rail bracket | Lime green |
| Gripper travel | 0–50 mm per finger, 0–100 mm total opening |
| MuJoCo lighting | Headlight, key light and rim light, plus a directional light in the grasp scene |

### RS motor inputs

Both XML entry points define seven `motor` actuators (`model.nu == 7`). The first six inputs command joint torque. The seventh commands gripper force. Use `data.qfrc_applied` for external forces.

| Input | Target | Actuator | Simulation range |
| --- | --- | --- | --- |
| `data.ctrl[0]` | J1 | `joint1_motor` | ±36 N·m |
| `data.ctrl[1]` | J2 | `joint2_motor` | ±36 N·m |
| `data.ctrl[2]` | J3 | `joint3_motor` | ±36 N·m |
| `data.ctrl[3]` | J4 | `joint4_motor` | ±14 N·m |
| `data.ctrl[4]` | J5 | `joint5_motor` | ±14 N·m |
| `data.ctrl[5]` | J6 | `joint6_motor` | ±14 N·m |
| `data.ctrl[6]` | Gripper | `joint7_motor` | ±64 N |

The seventh motor drives the slide joint `joint7`. Equality constraints couple it to `joint_left` and `joint_right`. Positive values open the gripper and negative values close it. For direct pose assignment, set all three slides to `q`.

### RS grasp scene settings

| Parameter | Value |
| --- | --- |
| `overhead_rgb` vertical field of view | 70° |
| Overhead camera world position (X, Y, Z) | (0.34, 0, 0.78) m |
| Time step `timestep` | 0.001 s |
| Integrator `integrator` | Euler |
| Solver `solver` | Newton |
| Iteration limit `iterations` | 100 |
| No-slip iterations `noslip_iterations` | 0 (MuJoCo default) |
| Friction cone `cone` | `elliptic` |
| `impratio` | 100 |
| Object `friction` | `3.5 0.08 0.01` |
| Object `solref` | `0.002 1` |
| Object `solimp` | `0.4 0.995 0.0005` |

Object settings apply to the red cube, blue block and yellow cylinder.

[RS model guide](RS/README.md)

## Collision models

The images show only the geometry MuJoCo uses for contact detection. Colors identify the parts. Separate visual meshes retain details such as bolt holes and lettering on the [DM arm](DM/images/dm-arm.png) and [RS arm](RS/images/rs-arm.png).

Each pair uses the same joint angles, 52 mm gripper opening and camera view. Counts include active collision geoms on the arm and standard gripper only. Wrist cameras and scene objects are excluded. Select a column heading to open the corresponding MJCF.

### DM collision geometry

| [Before · 11 collision geoms](https://github.com/Seeed-Projects/reBot-DevArm/blob/bec21f7d00116fcfd536cf728dd6c63c392b06dd/Rebot_Arm_description/DM/mjcf/rebotarm_b601_colored.xml) | [Current · 290 collision geoms](DM/mjcf/dm_arm.xml) |
|:--:|:--:|
| [![Earlier DM model showing only the palm and two fingers in the collision layer](DM/images/dm-contacts-before.png)](DM/images/dm-contacts-before.png) | [![Current DM collision geometry covering the base, six links, palm and fingers](DM/images/dm-contacts-after.png)](DM/images/dm-contacts-after.png) |
| Base and six links 0 · Palm 1 · Each finger 5 | Base and six links 251 · Palm 25 · Each finger 7 |

The empty space on the left shows where the base and arm links had no active collision geometry. Only the palm and fingers could make contact. The [DM builder](tools/build_dm_contacts.py) separates disconnected parts of the STL meshes, then cuts along the side plates, flanges and wrist recesses. A convex hull for each piece lets the arm detect contact while preserving clearance for joint motion.

### RS collision geometry

| [Before · 18 collision geoms](https://github.com/Seeed-Projects/reBot-DevArm/blob/bb8561f5902a826d7fa5ba6424e7485aa3aa6aa8/Rebot_Arm_description/RS/mjcf/rs_arm.xml) | [Current · 492 collision geoms](RS/mjcf/rs_arm.xml) |
|:--:|:--:|
| [![Earlier RS model with single hulls spanning recesses in the brackets and wrist](RS/images/rs-contacts-before.png)](RS/images/rs-contacts-before.png) | [![Current RS hulls preserving the gap between the turquoise upper arm and orange wrist](RS/images/rs-contacts-after.png)](RS/images/rs-contacts-after.png) |
| Base and six links 7 · Palm 1 · Each finger 5 | Base and six links 379 · Palm 27 · Each finger 43 |

Look at the gap between the turquoise upper arm and the orange wrist. A single hull per link can bridge recesses and report contact before the parts touch. The [RS builder](tools/rs_geometry.py) reads the official STEP assembly tree and [splits the parts](tools/contact_geometry.py) at the base slots, motor mounts and wrist flanges to preserve these clearances.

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

For external forces alone, set `data.ctrl[:] = 0` to avoid adding motor force. The scenes contain free objects, so address joints by name, for example `data.joint("joint1").qfrc_applied[0] = 1.0`. Position targets require a controller.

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
