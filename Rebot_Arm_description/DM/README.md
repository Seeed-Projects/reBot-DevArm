# ReBot Arm DM Mechanical Description Package

<p align="center">
  <strong>
    <a href="./README_zh.md">简体中文</a> &nbsp;|&nbsp;
    <a href="./README.md">English</a>
  </strong>
</p>

This directory contains the self-contained B601-DM mechanical description resources. See the parent [`README.md`](../README.md) for the overall RS/DM differences and cross-engine reuse guidance.

```text
DM/
├── images/               # MuJoCo transmission preview
├── mjcf/                 # MJCF XML and source metadata
├── urdf/
│   └── ReBot_Arm_DM.urdf
└── meshes/
    ├── visual/             # URDF and MJCF visuals
    ├── collision/          # Complete URDF collision meshes
    ├── shared/             # Shared by URDF rendering and MuJoCo collision
    └── mujoco_collision/   # Segmented MuJoCo finger-collision meshes
```

- `urdf/ReBot_Arm_DM.urdf` is the current main DM model and defines both the arm and gripper.
- `meshes/visual/` contains 32 material-separated parts for URDF and MJCF rendering.
- `meshes/collision/` contains 10 complete URDF collision meshes.
- `meshes/shared/` contains four finger-carriage and travel-stop meshes shared by URDF rendering and MuJoCo collision.
- `meshes/mujoco_collision/` contains six MuJoCo collision meshes for the front, middle, and rear segments of both fingers.
- The URDF uses `../meshes/...` relative paths and does not depend on ROS package URIs. Copy the complete `DM/` directory to use it.
- The ROS 2 runtime model remains in `reBotArm_ros2_DM/src/rebotarm_bringup/description/`. Compare and synchronize the two locations after model updates.

For example, load it from the repository root with:

```python
from pathlib import Path

urdf_path = Path("Rebot_Arm_description/DM/urdf/ReBot_Arm_DM.urdf")
```

## MJCF / MuJoCo

The complete model and scene XML files are in [`mjcf/`](mjcf/). Copy this entire arm directory to preserve relative mesh references. See the parent [MuJoCo instructions](../README.md#mujoco) for model selection, loading and validation. Source commits and hashes are in [`../source.json`](../source.json). Existing DigitalTwin runtime projects are unchanged.

## Rack and pinion

![MuJoCo cutaway with a white pointer marking the DM pinion angle](images/dm-pinion.gif)

The colored and single-material STL scenes use the same 16-tooth transmission as the URDF. Each finger travels 0–50 mm. Moving `finger_left` by `s` metres moves `finger_right` by `-s` and turns the pinion by `118.110641345 * s` radians about −X. The rotor and shaft fasteners follow the gear.

URDF uses `mimic` and MuJoCo uses two equality constraints. The extra `pinion_joint` coordinate is passive. Access joints by name. When writing a pose directly, set all three coordinates before calling `mj_forward`. This example runs from the repository root and sets a nominal 50 mm opening.

```python
import mujoco as mj

model = mj.MjModel.from_xml_path("Rebot_Arm_description/DM/mjcf/rebotarm_b601_colored.xml")
data = mj.MjData(model)
travel = 0.025
data.joint("finger_left").qpos[0] = travel
data.joint("finger_right").qpos[0] = -travel
data.joint("pinion_joint").qpos[0] = travel * model.equality("rack_pinion").data[1]
mj.mj_forward(model, data)
```

The URDF and both mesh-based MuJoCo models use a **500 g gripper assembly**. The palm accounts for 388.2 g including the gear, and each finger accounts for 55.9 g. The centers of mass and full inertia tensors match across these models. Check them with [`verify_models.py`](../tools/verify_models.py).

For Pinocchio dynamics, lock the massless follower with `pin.buildReducedModel` or pass the DM URDF path to [`load_robot_model`](../RS/tools/pinocchio_model.py) to retain six axes and two slides.

From `Rebot_Arm_description/`, run `python3 tools/build_dm_gripper.py --check` with NumPy and SciPy to verify the split palm and both crossed racks. Rebuilding uses the packaged meshes and the shared tooth profile in `RS/tools/`.
