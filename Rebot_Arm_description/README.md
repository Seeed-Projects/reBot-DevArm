# ReBot Arm B601 Mechanical Description Package

<p align="center">
  <strong>
    <a href="./README_zh.md">简体中文</a> &nbsp;|&nbsp;
    <a href="./README.md">English</a>
  </strong>
</p>

`Rebot_Arm_description/` collects the URDF, MJCF and STL resources currently used by the B601-RS and B601-DM, together with 32×32 UVC (ET-S231), D405, D435i and Gemini 2 wrist camera assemblies, for reuse in Web applications, RViz, ROS 2, MuJoCo, and other robotics projects.

[B601-RS model and examples](RS/README.md) · [B601-DM model](DM/README.md) · [Standalone cameras](Camera/README.md)

Each directory can be copied independently. Keep the relative paths within the selected package. Applications must explicitly select the new model. See [Sources and synchronization](#sources-and-synchronization).

## Directory structure

```text
Rebot_Arm_description/
├── README.md
├── README_zh.md
├── source.json               # origin and SHA-256 digests of distributed resources
├── tests/                    # DM and RS gripper regressions
├── tools/
│   ├── verify_models.py      # reference, hash and optional MuJoCo checks
│   ├── build_dm_gripper.py   # rebuild the DM gear, rail and crossed racks
│   └── rviz_urdf_compat.py  # ROS 2 Jazzy RViz multi-material compatibility helper
├── Camera/
│   ├── README.md             # 简体中文 / English
│   ├── images/               # MuJoCo screenshots
│   ├── urdf/                 # UVC32 / D405 / D435i / Gemini 2 camera assembly URDFs
│   ├── meshes/               # bracket and camera STL / Collada meshes
│   ├── textures/             # optical surfaces and ET-S231 board artwork
│   ├── source/               # upstream assembly and vendor Xacros
│   ├── source.json           # source revisions and file hashes
│   ├── licenses/
│   └── scripts/              # offline URDF regeneration
├── RS/
│   ├── README.md / README_zh.md
│   ├── urdf/                 # ReBot_Arm_RS.urdf and original SolidWorks CSV
│   ├── mjcf/                 # arm, scene and wrist XML fragments
│   ├── config/               # joints, inertias, STEP manifest and camera configuration
│   ├── meshes/
│   │   ├── visual/           # 42 assembly-based colour meshes
│   │   └── collision/        # hull XML for the arm, gripper and cameras
│   ├── cameras/              # four wrist assemblies, STL/OBJ meshes and textures
│   ├── tools/                # export, loading and collision checks
│   ├── tests/                # joint, grasp, camera and export regressions
│   ├── images/
│   ├── THIRD_PARTY_MODELS.md
│   └── licenses/
└── DM/
    ├── README.md
    ├── README_zh.md
    ├── mjcf/                 # colored, STL, kinematic and simple XML
    ├── urdf/
    │   └── ReBot_Arm_DM.urdf
    └── meshes/
        ├── visual/             # 32 meshes for DM rendering and colors
        ├── collision/          # 10 full-part meshes for DM URDF collisions
        ├── shared/             # 4 meshes: shared by DM rendering and MuJoCo collision
        └── mujoco_collision/   # 9 DM contact XML files and 6 pad STLs
```

The standalone [Camera/](Camera/README.md) package contains mounting poses, Xacros and assembly notes. The RS [cameras/](RS/cameras/README.md) directory supplies the meshes and transforms required by the current MJCF. Copying the RS directory alone is sufficient.

## Mesh categories

RS [visual/](RS/meshes/visual/) meshes are shared by URDF and MuJoCo, with 40 of them also providing URDF collision surfaces. MuJoCo loads separate convex hulls from XML in [collision/](RS/meshes/collision/). DM retains the `visual/`, `collision/`, `shared/` and `mujoco_collision/` categories.

## RS and DM comparison

The current RS URDF uses measured masses and centers of mass. The model totals 6.5503 kg. Each gripper finger weighs 55.9 g and has 0–50 mm of travel. [URDF source](RS/urdf/ReBot_Arm_RS.urdf)

| Item | B601-RS | B601-DM |
| --- | --- | --- |
| Main URDF | `RS/urdf/ReBot_Arm_RS.urdf` | `DM/urdf/ReBot_Arm_DM.urdf` |
| Arm | Official STEP assembly finishes, black base plate and eight silver trim discs | DM links and material-separated meshes |
| Gripper | RS racks, two slides, silicone pads and a passive pinion | DM fingers, carriages, travel stops, crossed racks and a passive pinion |
| URDF collision | 40 detailed surfaces. The enclosed rotor and pinion are visual only | 10 separate full-part collision meshes |
| MuJoCo gripper collision | 113 convex hulls from the RS assembly | 25 palm hulls and 7 contact shapes per finger |
| Wrist cameras | Four switchable assemblies with D405 as the default | Attach a standalone assembly using the end-link reference frame |

J1 passes through the base hole-pattern centre on RS. J2–J6 align with the STEP motor axes. The J2 and J3 lower limits are 0 rad. Recheck tasks saved in the previous base frame. See [Joint frames and limits](RS/README.md#joint-frames-and-limits). Use each model’s own geometry, link names and local frames.

The two grippers share a 16-tooth profile. To clear the rack corners during direction changes, the [mesh exporter](RS/tools/rs_gripper.py) moves each visual tooth flank tangentially by up to 50 µm. The relief tapers to zero at the roots and tips. It leaves the STEP assembly, contact hulls and joint limits unchanged.

## Gripper limits

Both URDFs use **32 N and 0.024 m/s per finger** for planning and simulation. Each finger travels 50 mm, so the full opening is 100 mm and changes at up to 0.048 m/s in a symmetric motion. These values do not set motor current or establish hardware ratings.

The DM colored and STL models and the RS MJCF expose `finger_force_limit` and `finger_speed_limit` as custom numeric values. Limit the change in each finger's target to `finger_speed_limit × control_period` per update. MuJoCo does not enforce this speed automatically.

- DM uses external forces. Clamp each slide to ±32 N and apply opposite signs. The STL pads follow the finger profile and meet at zero travel.
- RS drives both racks through one slide. The `joint7_motor` control range is ±64 N because each rack moves as far as the slide. The [original SolidWorks CSV](RS/urdf/ReBot_Arm_RS.csv) is archived for import checks. Use [rs_model.json](RS/config/rs_model.json) for current limits.

## URDF path conventions

Both main URDF files use relative paths, for example:

```xml
<mesh filename="../meshes/visual/example.stl" />
```

Therefore:

- Keep the relative hierarchy between `urdf/` and `meshes/`.
- Update the URDF whenever moving or renaming a mesh directory.
- Linux filenames are case-sensitive; do not interchange `.STL` and `.stl` casually.
- Model dimensions are in meters and joint angles are in radians. Do not apply the scale again in the loader.

## Reusing the package

### Web / Three.js

Place the complete `RS/` or `DM/` directory somewhere accessible to the static server, then load the corresponding `urdf/ReBot_Arm_*.urdf`. The server must also serve the adjacent `meshes/` directory.

Load the meshes referenced by the URDF `visual` elements. The 16-tooth `pinion_joint` follows `gripper_joint1` on RS and `finger_left` on DM. A viewer without native mimic support can use the multiplier and offset on the `mimic` element to compute the angle.

### ROS 2 / RViz / MoveIt

Copy the selected model into the ROS package's `description/` directory and consider changing its relative paths to:

```text
package://<package_name>/description/meshes/...
```

Also make sure `setup.py` or `CMakeLists.txt` installs every URDF and STL file. RViz handles visualization only; whether MoveIt uses the collision meshes depends on the loaded robot description.

> [!IMPORTANT]
> ROS 2 Jazzy's RViz may render every mesh in a link with multiple differently colored visuals using only that link's first material. Before starting RViz or MoveIt, process the URDF passed to `robot_description` with [`tools/rviz_urdf_compat.py`](tools/rviz_urdf_compat.py). The script writes the converted result to stdout and never modifies the source URDF.

The script moves extra visuals into zero-offset fixed child links, preserving the original mesh poses, materials, and collision definitions. It also lightens the RS black materials for RViz/Ogre display without changing the source URDF or the colors used by Web/MuJoCo. DM does not match those `rs_*` material names, so it only applies the multi-visual split.

Preview the converted output from the command line:

```bash
python3 tools/rviz_urdf_compat.py RS/urdf/ReBot_Arm_RS.urdf > /tmp/ReBot_Arm_RS_rviz.urdf
python3 tools/rviz_urdf_compat.py DM/urdf/ReBot_Arm_DM.urdf > /tmp/ReBot_Arm_DM_rviz.urdf
```

In a Python ROS 2 launch file, feed the script output directly as the `robot_description`:

```python
from launch.substitutions import Command, FindPackageShare, PathJoinSubstitution
from launch_ros.parameter_descriptions import ParameterValue

package_share = FindPackageShare("<package_name>")
urdf_file = PathJoinSubstitution(
    [package_share, "description", "urdf", "ReBot_Arm_RS.urdf"]
)
compat_script = PathJoinSubstitution(
    [package_share, "tools", "rviz_urdf_compat.py"]
)
robot_description = ParameterValue(
    Command(["python3 ", compat_script, " ", urdf_file]),
    value_type=str,
)
```

For MoveIt integration, process the `MoveItConfigsBuilder` output before creating the `move_group` and RViz nodes:

```python
from importlib.machinery import SourceFileLoader

compat = SourceFileLoader("rviz_urdf_compat", compat_script_path).load_module()
description_key = "robot_description"
source_urdf = moveit_config.robot_description[description_key]
moveit_config.robot_description[description_key] = (
    compat.make_rviz_compatible(source_urdf)
)
```

Install `tools/rviz_urdf_compat.py` together with the ROS package, and make sure `robot_state_publisher`, the MoveIt `move_group`, and RViz all receive the same processed `robot_description`.

### MuJoCo

Open any entry point below in MuJoCo. Copy the complete `RS/` or `DM/` package, preserving the relative paths to XML, meshes and cameras.

| Arm | MJCF file | Purpose |
| --- | --- | --- |
| RS | [rs_arm.xml](RS/mjcf/rs_arm.xml) | Six axes, rack-and-pinion gripper, wrist cameras and contact hulls |
| RS | [rs_grasp_scene.xml](RS/mjcf/rs_grasp_scene.xml) | Includes `rs_arm.xml`; adds grasp objects and an overhead camera |
| DM | [rebotarm_b601_colored.xml](DM/mjcf/rebotarm_b601_colored.xml) | Default colored model and grasp scene |
| DM | [rebotarm_b601_stl.xml](DM/mjcf/rebotarm_b601_stl.xml) | Existing single-material STL model |
| DM | [rebotarm_b601_kinematic.xml](DM/mjcf/rebotarm_b601_kinematic.xml) | Existing primitive-geometry kinematic model |
| DM | [simple_rebotarm.xml](DM/mjcf/simple_rebotarm.xml) | Existing simplified model |

From this directory, load the selected model in Python:

```python
import mujoco

model = mujoco.MjModel.from_xml_path("RS/mjcf/rs_grasp_scene.xml")
data = mujoco.MjData(model)
mujoco.mj_step(model, data)
```

RS [wrist_cameras.json](RS/config/wrist_cameras.json) records visuals, collision geometry and optical poses. Use the [switching helper](RS/tools/wrist_cameras.py) to change the active camera. D405 is active by default. Hidden variants do not collide. Update the model and camera configuration together.

The DM colored and STL scenes use collision geometry on the base and all six links. Their `tcp` now coincides with the URDF `end_link` origin. For saved poses and the cube fixture see [DM tool frames](DM/README.md#contacts-and-tool-frames).

The `rack_pinion` equality drives the gear on both RS models and the colored and STL DM models. When setting `qpos` directly, synchronize both slides and the gear as shown in the [DM example](DM/README.md#rack-and-pinion) and [RS example](RS/README.md#quick-start).

Validate paths and pinned file hashes from the repository root:

```bash
python3 Rebot_Arm_description/tools/verify_models.py
# Optional: also load and step all six models (requires mujoco and numpy).
python3 Rebot_Arm_description/tools/verify_models.py --mujoco
# Arm contacts, gripper motion and grasp tests with pytest. Install python-fcl for the triangle sweep.
python3 -m pytest -q Rebot_Arm_description/tests Rebot_Arm_description/RS/tests/test_step_gripper.py
```

The standard check covers hashes, URDF meshes, nested MJCF includes, textures, masses, inertia tensors, joint limits and gripper coupling. It also compares the four standalone camera assemblies and their previews with the copies in RS. With `--mujoco` it also loads all six entry points, steps each model 200 times and checks that the states remain finite.

## Modification and synchronization rules

1. Edit [rs_model.json](RS/config/rs_model.json) to adjust RS joints, inertia or finishes. Export URDF and MJCF from this shared configuration.
2. After changing joint frames or the home assembly, rebuild link-local geometry and collisions from STEP. See [Updating and checking the package](RS/README.md#updating-and-checking-the-package).
3. After gripper or camera changes, check travel, contact, grasp and release, camera switching and optical frames.
4. Before distributing, check filename case, provenance and hashes, then run the verification commands above for both arms.

## Sources and synchronization

RS is synchronized with [ReBot_Arm_DigitalTwin_RS](https://github.com/Yang-Ci/ReBot_Arm_DigitalTwin_RS). Both use the same model entry points. The standalone tools and tests run without ROS. The corresponding runtime directories are listed below.

```text
# RS
Rebot_Arm_description/RS/

# DM (in the DM repository)
reBotArm_ros2_DM/src/rebotarm_bringup/description/
reBotArm_ros2_DM/src/rebotarm_mujoco/models/
```

[source.json](source.json) records upstream revisions and SHA-256 digests of distributed resources. [rs_step.json](RS/config/rs_step.json) records STEP occurrences and the assembly checksum. Keep the [third-party notices](RS/THIRD_PARTY_MODELS.md) and [licenses](RS/licenses/) with the model. Updating this package leaves already installed application assets unchanged.

## Choosing a model

- For the B601-RS appearance, ROS model, or RS project integration, use the complete `RS/` directory.
- For the B601-DM material-separated parts, ROS model, or DM project integration, use the complete `DM/` directory.
- For a camera-only installation, copy `Camera/`. For gripper reuse, use the matching arm’s joint definitions and collision geometry.
