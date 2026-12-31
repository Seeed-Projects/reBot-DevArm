# reBot Arm DM Mechanical Description Package

<p align="center">
  <strong>
    <a href="./README_zh.md">简体中文</a> &nbsp;|&nbsp;
    <a href="./README.md">English</a>
  </strong>
</p>

The standard arm and grasp scene load directly from `DM/`. The [wrist cameras](../Camera/README.md) are optional. See the [overview](../README.md) for both arms.

| Directory | Contents |
| --- | --- |
| `config/` | DM v1.1 STEP checksum, datum and relief parameters |
| `urdf/` | [Arm and gripper](urdf/reBot_Arm_DM.urdf) with paths relative to `../meshes/` |
| `mjcf/` | Colored arm and grasp scene |
| `meshes/visual/` | 45 shared URDF and MJCF display meshes |
| `meshes/collision/` | Full URDF parts, pads and the MuJoCo `arm.xml` and `gripper.xml` assets |
| `images/` and `licenses/` | Previews and license |

Use the URDF from `reBot_Arm_description/`.

```python
from pathlib import Path

urdf_path = Path("DM/urdf/reBot_Arm_DM.urdf")
```

## Visual geometry

The URDF and MuJoCo share 45 DM meshes. The [official DM v1.1 STEP](https://github.com/Seeed-Projects/reBot-DevArm/blob/a5dc7d8b2c822d90ede0bb0dd4796822a998216d/hardware/reBot_B601_DM/reBot_B601_DM_v1.1_20260625.step) provides the housing, fasteners and original relief for the seeed studio lettering and stripes. The DM gripper follows the RS finishes with matte black fingers, graphite carriages, silver rails and racks, steel fasteners and pinion, black rotor and a lime rail bracket.

To regenerate STEP surfaces, run `python tools/build_dm_visuals.py ../hardware/reBot_B601_DM/reBot_B601_DM_v1.1_20260625.step` from `reBot_Arm_description/` with NumPy, SciPy and cadquery-ocp-novtk. The offline exporter reuses the RS STEP reader. The distributed models run independently of CAD tools and retain the existing contact geometry and gear phase.

## MJCF / MuJoCo

| Entry point | Purpose | `nq / nv / nu` |
| --- | --- | --- |
| [`dm_arm.xml`](mjcf/dm_arm.xml) | Colored robot, gripper and seven motors for forward kinematics or custom scenes | 9 / 9 / 7 |
| [`dm_grasp_scene.xml`](mjcf/dm_grasp_scene.xml) | Includes the arm and adds the floor, table, three objects, IK target and `overhead_rgb`. Default for DigitalTwin_DM. | 30 / 27 / 7 |

The arm embeds the 13 URDF material definitions so standalone viewers and DigitalTwin_DM use the same palette. Keep the mesh and contact paths inside `DM/` intact. Point existing full-scene scripts to `dm_grasp_scene.xml`. Its three free objects still precede the robot in the state arrays. The standalone arm has no free objects, so use named joints to transfer poses. See the [loading instructions](../README.md#mujoco) and [resource manifest](../source.json).

### Wrist cameras

Both XML files open without a wrist camera. To mount a D405 on the `end_link` frame, run `python -m tools.wrist_cameras DM/mjcf/dm_arm.xml d405` from the repository root. The [camera loader](../Camera/README.md#mount-a-camera) also supports the grasp scene and the soft gripper.

DigitalTwin_DM adds the following optical views at startup without adding a housing, bracket, mass or collision geometry.

| Camera | MuJoCo name |
| --- | --- |
| RealSense D405 | `wrist_rgb` |
| RealSense D435i | `wrist_d435i_rgb` |
| Orbbec Gemini 2 | `wrist_gemini2_rgb` |
| 32×32 UVC ET-S231 | `wrist_uvc32_rgb` |

In DigitalTwin_DM, select a view with `renderer.update_scene(data, camera="wrist_rgb")`. The fixed `overhead_rgb` camera remains in the grasp scene even when no wrist camera is attached.

### Seven motor controls

`dm_arm.xml` defines the gripper tendon and all seven motors. Both entries have `model.nu == 7` and use the RS channel names and order.

| Input | Motor | DM simulation command range |
| --- | --- | --- |
| `data.ctrl[0:3]` | `joint1_motor` through `joint3_motor` | ±27 N·m each |
| `data.ctrl[3:6]` | `joint4_motor` through `joint6_motor` | ±7 N·m each |
| `data.ctrl[6]` | `joint7_motor` | ±64 N, positive opens and negative closes |

The seventh motor drives the existing slides via a fixed tendon. A command `F` applies `F/2` to `finger_left` and `-F/2` to `finger_right`. The pinion remains passive. This example applies 10 N of closing force to each slide. Zero arm torque does not hold the arm against gravity.

```python
import mujoco as mj

model = mj.MjModel.from_xml_path("DM/mjcf/dm_grasp_scene.xml")
data = mj.MjData(model)
data.ctrl[:] = [0, 0, 0, 0, 0, 0, -20]
mj.mj_step(model, data)
```

**For existing external-force controllers**, keep `data.ctrl[:] = 0`. Use named joints, for example `data.joint("joint1").qfrc_applied[0] = 1.0`. The free objects precede the arm in the grasp scene, so `qfrc_applied[:6]` acts on an object. The two inputs add together. Clear the previous input on each controlled joint when switching modes. Motor limits only clamp `ctrl`. External controllers must limit their own torques and finger forces. In both modes the controller must limit the target speed to 0.024 m/s per finger.

### Contacts and tool frames

The arm uses 251 convex pieces for the base and six moving links, 25 for the palm and seven per moving finger. Each finger has four pad sections, a carriage, a travel stop and a rack. The ground and table participate in contact in the grasp scene. The fixed base and link1 share the J1 mounting interface and are excluded from each other. The fingers are excluded from contact with one another. Pad margins are 0.15 mm. All arm masses, centers of mass and full tensors follow the URDF.

| Site | X in `end_link` | Use |
| --- | ---: | --- |
| `tcp` | 0 mm | URDF end frame at the fingertips |
| `grasp_center` | −32 mm | Center of the 50 mm cube in the grasp test |
| `tcp_legacy` | −105 mm | Previous `tcp` position inside the palm |

All three sites share the orientation of `end_link`, with Y and Z at zero. For targets saved with the old site, use `tcp_legacy` or transform the target by +105 mm along its local X axis before using `tcp`. The test cube position is specific to this fixture.

Use `finger_left - finger_right` (slide positions in metres) for the nominal opening. On MuJoCo 3.8.1, `mj_geomDistance` can return zero for separated mesh pairs. The tests check transformed vertices and the contact list throughout the stroke.

Run these optional checks from `reBot_Arm_description/`. The builder uses NumPy and SciPy. The surface comparison uses MuJoCo and python-fcl. It reports conservative hull contacts separately from missed triangle intersections.

```bash
python3 tools/build_dm_contacts.py --check
python3 tools/check_dm_contacts.py --samples 20000 --seed 31337
```

## Rack and pinion

![MuJoCo cutaway with a white pointer marking the DM pinion angle](images/dm-pinion.gif)

The arm uses the same 16-tooth transmission as the URDF. Each finger travels 0–50 mm. Moving `finger_left` by `s` metres moves `finger_right` by `-s` and turns the pinion by `118.110641345 * s` radians about −X. The rotor and shaft fasteners follow the gear.

URDF uses `mimic` and MuJoCo uses two equality constraints. The extra `pinion_joint` coordinate is passive. Access joints by name. When writing a pose directly, set all three coordinates before calling `mj_forward`. This example runs from the repository root and sets a nominal 50 mm opening.

```python
import mujoco as mj

model = mj.MjModel.from_xml_path("DM/mjcf/dm_arm.xml")
data = mj.MjData(model)
travel = 0.025
data.joint("finger_left").qpos[0] = travel
data.joint("finger_right").qpos[0] = -travel
data.joint("pinion_joint").qpos[0] = travel * model.equality("rack_pinion").data[1]
mj.mj_forward(model, data)
```

The URDF and MJCF use a **500 g gripper assembly**. The palm accounts for 388.2 g including the gear, and each finger accounts for 55.9 g. The centers of mass and full inertia tensors match in both formats. Check them with [`verify_models.py`](../tools/verify_models.py).

For Pinocchio dynamics, lock the massless follower with `pin.buildReducedModel` or pass the DM URDF path to [`load_robot_model`](../tools/pinocchio_model.py) to retain six axes and two slides.

From `reBot_Arm_description/`, run `python3 tools/build_dm_gripper.py --check` with NumPy and SciPy to verify the split palm and both crossed racks. Rebuilding uses the packaged meshes and the shared tooth profile in `tools/gripper_geometry.py`.
