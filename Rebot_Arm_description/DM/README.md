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
    └── mujoco_collision/   # Arm and gripper contact geometry
```

- `urdf/ReBot_Arm_DM.urdf` is the current main DM model and defines both the arm and gripper.
- `meshes/visual/` contains 32 material-separated parts for URDF and MJCF rendering.
- `meshes/collision/` contains 10 complete URDF collision meshes.
- `meshes/shared/` contains four finger-carriage and travel-stop meshes shared by URDF rendering and MuJoCo collision.
- `meshes/mujoco_collision/` contains nine generated contact XML files and six archived pad STLs. The scenes reuse the front and rear STLs and split the middle section in XML.
- The URDF uses `../meshes/...` relative paths and does not depend on ROS package URIs. Copy the complete `DM/` directory to use it.
- The ROS 2 runtime model remains in `reBotArm_ros2_DM/src/rebotarm_bringup/description/`. Compare and synchronize the two locations after model updates.

For example, load it from the repository root with:

```python
from pathlib import Path

urdf_path = Path("Rebot_Arm_description/DM/urdf/ReBot_Arm_DM.urdf")
```

## MJCF / MuJoCo

The complete model and scene XML files are in [`mjcf/`](mjcf/). Copy this entire arm directory to preserve relative mesh references. See the parent [MuJoCo instructions](../README.md#mujoco) for model selection, loading and validation. Source commits and hashes are in [`../source.json`](../source.json). Existing DigitalTwin runtime projects are unchanged.

### Contacts and tool frames

The colored and STL scenes use 251 convex pieces for the base and six moving links, 25 for the palm and seven per moving finger. Each finger has four pad sections, a carriage, a travel stop and a rack. The ground and table participate in contact. The fixed base and link1 share the J1 mounting interface and are excluded from each other. The colored scene keeps its existing finger-to-finger exclusion and 0.15 mm pad margin. The STL pads meet at zero travel and use zero margin. Its tighter `ccd_tolerance` resolves near-coincident pad edges. All arm masses, centers of mass and full tensors follow the URDF.

| Site | X in `end_link` | Use |
| --- | ---: | --- |
| `tcp` | 0 mm | URDF end frame at the fingertips |
| `grasp_center` | −32 mm | Center of the 50 mm cube in the grasp test |
| `tcp_legacy` | −105 mm | Previous `tcp` position inside the palm |

All three sites share the orientation of `end_link`, with Y and Z at zero. For targets saved with the old site, use `tcp_legacy` or transform the target by +105 mm along its local X axis before using `tcp`. The test cube position is specific to this fixture. The primitive examples have separate geometry.

Use `finger_left - finger_right` (slide positions in metres) for the nominal opening. On MuJoCo 3.8.1, `mj_geomDistance` can return zero for separated mesh pairs. The tests check transformed vertices and the contact list throughout the stroke.

Run these optional checks from `Rebot_Arm_description/`. The builder uses NumPy and SciPy. The surface comparison uses MuJoCo and python-fcl. It reports conservative hull contacts separately from missed triangle intersections.

```bash
python3 tools/build_dm_contacts.py --check
python3 tools/check_dm_contacts.py --samples 20000 --seed 31337
```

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
