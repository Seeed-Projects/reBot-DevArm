# B601-RS arm model

[简体中文](README_zh.md) · [English](README.md) · [URDF](urdf/reBot_Arm_RS.urdf) · [MuJoCo arm](mjcf/rs_arm.xml) · [Grasp scene](mjcf/rs_grasp_scene.xml) · [Sources and licenses](THIRD_PARTY_MODELS.md)

![B601-RS with the standard gripper above the grasp table](images/rs-step.png)

The standard arm and grasp scene work with just `RS/`. URDF and MJCF share 42 arm meshes. All four wrist cameras are optional. You can load the models without ROS or CAD tools.

| Task | Entry point | What to expect |
| --- | --- | --- |
| Inspect the arm in MuJoCo | [mjcf/rs_arm.xml](mjcf/rs_arm.xml) | Seven actuators, no wrist camera attached |
| Test contact, grasp and release | [mjcf/rs_grasp_scene.xml](mjcf/rs_grasp_scene.xml) | The same arm with a table, objects and an overhead camera |
| Load RViz, MoveIt or a web viewer | [urdf/reBot_Arm_RS.urdf](urdf/reBot_Arm_RS.urdf) | 40 visual meshes also provide collision surfaces. Preserve paths and filename case |
| Compute kinematics and dynamics | [../tools/pinocchio_model.py](../tools/pinocchio_model.py) | Six arm axes and two slides, `nq = nv = 8` |
| Switch the wrist camera | [../tools/wrist_cameras.py](../tools/wrist_cameras.py) | Switches visuals, contact geometry and the `wrist_rgb` optical pose together |

## Quick start

Run `python3 -m pip install mujoco numpy` from `reBot_Arm_description/`. The example sets a 50 mm total opening and updates the pinion. You can also open either XML model directly in the MuJoCo viewer.

```python
import mujoco as mj
from tools.gripper import Pinion

path = "RS/mjcf/rs_grasp_scene.xml"
model = mj.MjModel.from_xml_path(path)
data = mj.MjData(model)
travel = 0.025
for joint in ("joint7", "joint_left", "joint_right"):
    data.joint(joint).qpos[0] = travel
Pinion(model).sync(data, travel)
mj.mj_forward(model, data)
print(data.site("tcp").xpos, data.joint("pinion_joint").qpos[0])
```

To try a D435i, run `python -m tools.wrist_cameras RS/mjcf/rs_grasp_scene.xml d435i` from `reBot_Arm_description/`. The [Python API](../Camera/README.md#mount-a-camera) switches among `d405`, `d435i`, `gemini2` and `uvc32`. DigitalTwin_RS starts without a wrist camera. Press `C` or use the camera selector to mount, switch or remove it.

## Joint frames and limits

The mounting-hole pattern in the [official STEP assembly](https://github.com/Seeed-Projects/reBot-DevArm/blob/a5dc7d8b2c822d90ede0bb0dd4796822a998216d/hardware/reBot_B601_RS/reBot_B601_RS_v1.0_20260625.step) defines the base XY origin. J1 rotates about −Z through `(0, 0, 75) mm`. The previous axis was about 1.045 mm off the motor centre. The corrected frame includes the transformed `link1` centre of mass, J2 origin and local meshes. Measured masses and inertia tensors about the centres of mass are unchanged. J2–J6 use the refined assembly dimensions and rotations. Both formats set the J2 and J3 lower limits to 0 rad.

In the v1.0 STEP assembly, four holes on the negative-Z `link2` plate (`2-LINK-2_3`) sit 11 mm below their screw axes. The [exporter](../tools/rs_geometry.py) turns this plate 180° about the STEP Z axis through the midpoint between J2 and J3 before building the visual and collision meshes. The printed cover and opposite plate stay in place. The correction is skipped for an aligned plate. The [regression test](../tests/test_rs_joint_frames.py) checks both hole patterns, the cover fit and the collision surfaces.

- At zero joint angles the TCP is at `(301.710, 0, 217.746134) mm` in the base frame. Recheck saved Cartesian targets and hand–eye calibration, particularly for large J1 rotations.
- URDF mass totals 6.5503 kg. Each 55.9 g finger includes 43.9 g of metal and 12.0 g of printed parts. MuJoCo splits the existing 1 g of numerical proxy mass evenly between the coupler and the pinion.
- Viewers supporting `mimic` can render the moving gear directly. For dynamics, import `load_robot_model` from `tools.pinocchio_model` and call `load_robot_model()` to keep eight independent coordinates. The massless `pinion_joint` has no separate command channel.

## Gripper and contact

![A marked 16-tooth pinion driving two opposed racks](images/rs-pinion.gif)

Each finger moves 0–50 mm, giving a nominal 0–100 mm opening. URDF uses `pinion_joint` to follow `gripper_joint1`. MJCF couples the gear to `joint_left` through `rack_pinion`. The physics solver drives the passive gear. When writing poses directly, call `Pinion.sync` as shown above.

**Keep the geometric pinion angle separate from motor feedback.** The STEP assembly gives a pitch of about 3.324841 mm over a 16-tooth gear, or about 5.906 rad at 50 mm of travel per finger. The RS DigitalTwin controller retains the provisional mapping of 5 rad to a 100 mm total opening. The actual motor-to-opening relationship awaits measurement.

| MuJoCo contact group | Hulls | Geometry |
| --- | ---: | --- |
| Base and six links | 379 | [arm.xml](meshes/collision/arm.xml) |
| Palm, fingers and racks | 113 | [gripper.xml](meshes/collision/gripper.xml) |
| Optional wrist camera assemblies | 120 | [cameras.xml](../Camera/meshes/collision/cameras.xml), with 25 / 38 / 38 / 19 active by model |

[Gripper hulls](images/rs-gripper-contacts.png) · [Wrist camera hulls](images/rs-wrist-contacts.png)

D435i and Gemini 2 share the mount meshes. The [FCL scan](../tools/check_rs_contacts.py) compares MuJoCo hull contacts with triangle intersections between pairs of parts.

| Static poses | Pair checks | Hull only | Surface only |
| --- | ---: | ---: | ---: |
| 22,500 used for tuning and regression | 1,327,500 | 0 | 0 |
| 10,000 used to check the J3 clamp | 590,000 | 11 | 0 |

**J3 clamp clearance** The hulls follow the 1 mm fillets at both tab roots in the STEP assembly. At the former false positive, the clamp now clears the base plate by about 0.155 mm. Decreasing J3 by 0.001 rad brings the two into contact, as checked by the [regression test](../tests/test_rs_arm_contacts.py).

The remaining 11 pair differences occur in 10 poses with other intersecting parts. The overall self-collision decisions agreed for each of the four cameras. Static surface checks do not cover full containment, continuous motion or manufacturing tolerances.

With `python-fcl`, `mujoco` and `numpy` installed, run `python3 tools/check_rs_contacts.py --tools --seed 1227016 --samples 10000` from `reBot_Arm_description/` to repeat the J3 scan.

## Updating and checking the package

<details>
<summary><strong>How the model is built and loaded</strong></summary>

```mermaid
flowchart TD
    S[Official STEP assembly] --> G[Finishes and contact geometry]
    U[Upstream URDF and export record] --> P[rs_model.json joints and inertias]
    S -.->|Check axes| P
    P --> G
    G --> V[42 visual meshes]
    G --> C[Arm and gripper hulls]
    P --> A[URDF]
    P --> B[MJCF]
    V --> A
    V --> B
    C --> B
    W[Optional cameras and mounts] -.-> M
    A --> R[RViz / MoveIt / Pinocchio]
    B --> M[MuJoCo arm and grasp scene]
```

</details>

`config/rs_model.json` stores joint frames, inertial data and colours. `config/rs_step.json` records occurrences, hulls, pitch and the STEP checksum. Both exporters read this shared data directly. The original [SolidWorks CSV](urdf/reBot_Arm_RS.csv) retains the upstream coordinates to identify legacy fields on URDF import.

Run these commands in `reBot_Arm_description/`. The first check uses only the Python standard library.

```bash
python3 tools/build_rs_finishes.py --check
python3 -m pip install mujoco numpy scipy pytest
python3 -m pytest -q tests
```

The following checks use the CAD and camera build dependencies. Omit `--check` to write the outputs. Rebuild from STEP whenever a joint frame changes so the mesh coordinates stay aligned.

```bash
python3 -m pip install cadquery-ocp-novtk==8.0.1.1.0 numpy scipy pycollada
python3 tools/build_rs_finishes.py ../hardware/reBot_B601_RS/reBot_B601_RS_v1.0_20260625.step --check
python3 tools/build_wrist_cameras.py --check
```

See [Camera/config/wrist_cameras.json](../Camera/config/wrist_cameras.json) for the shared calibration. The grasp scene matches the RS digital twin’s 70° overhead view, elliptic friction cone and grasp object contact parameters. Keep `RS/` and `Camera/` in sync when using a wrist camera. Use named joints.
