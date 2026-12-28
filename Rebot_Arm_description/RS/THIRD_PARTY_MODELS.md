# Third-party model assets

## B601-RS arm and gripper geometry

[rs_model.json](config/rs_model.json) stores the joint limits and inertial data
imported from the [measured RS URDF](https://github.com/Yang-Ci/Rebot_Arm_description/blob/f0243460beaf7a76298ef412d61f00a3df15d520/RS/urdf/ReBot_Arm_RS.urdf)
alongside the shared finish palette. Both exporters use the same [STEP-aligned
joint frames](README.md#joint-frames-and-limits). The J1 origin is
on the motor axis. The centre of mass of `link1` and the J2 origin are expressed
in this corrected frame. The original [SolidWorks CSV](urdf/ReBot_Arm_RS.csv)
identifies the legacy transforms when importing an upstream URDF.

The `step_*` visual meshes and the arm and gripper contact hulls are derived from
[Seeed's B601-RS v1.0 assembly](https://github.com/Seeed-Projects/reBot-DevArm/blob/ca8fa17e5e8b2581dcf0c4d31f8ef95064e66f13/hardware/reBot_B601_RS/reBot_B601_RS_v1.0_20260625.step).
The source checksum, part paths, contact pieces and rack measurements are recorded
in [rs_step.json](config/rs_step.json). The rotating gear and M7 rotor are phased together
to align the teeth at closure. Each rigid pad ends at the jaw midplane.
The [exporter](tools/rs_geometry.py) corrects the reversed negative-Z `2-LINK-2_3`
plate in the v1.0 assembly before generating visual and contact geometry.

## RS model lineage

The [previous MJCF archive](https://github.com/Seeed-Projects/reBot-DevArm/tree/bb8561f5902a826d7fa5ba6424e7485aa3aa6aa8/Rebot_Arm_description/RS)
tracked the [RS DigitalTwin](https://github.com/Yang-Ci/ReBot_Arm_DigitalTwin_RS)
and credited `LAN-GER/reBot-B601-RS-for-mujoco_sim` at
`1249cb6efdf393ba636056fc41df30dc6ba389aa`. The [original source record](https://github.com/Yang-Ci/ReBot_Arm_DigitalTwin_RS/blob/aa807cf2affe85b13b86221159871aae7742c01b/rebotarm_ros2_RS/src/rebotarm_mujoco_rs/README.md)
reported no LICENSE file in that upstream revision. This package retains that
attribution. Its RS meshes and contact pieces are regenerated from the assembly
identified above. The package-level [source manifest](../source.json) records the
distribution hashes.

## B601-RS UVC32 / D405 / D435i / Gemini 2 wrist assemblies

The former 30-degree D405 mount and primitive camera proxy have been removed.
The `wrist_*` mesh assets and [MJCF wrist includes](mjcf/wrist/) use the same
four assemblies as the RS web console. The original three use vendor bodies.
UVC32 uses the official bracket CAD and an ET-S231 visual reference.

- Mounts and assembly positions: `xiehuangbao888/rebot_visual_grasp`, commit
  `dd28d65598deec767cf95fa45521d69b38155833` (package declares Apache-2.0).
- Mount CAD: Seeed-Projects/reBot-DevArm via Yang-Ci/Camera-Mounts,
  CERN-OHL-W-2.0.
- RealSense camera bodies: realsenseai/realsense-ros, commit
  `9215f26e8348ad5922a608b77882a9bfe05940f0`, Apache-2.0.
- Gemini 2 body: orbbec/OrbbecSDK_ROS2, commit
  `c153462518ad674650bafa4464fda72c27ab797a`, Apache-2.0.

Original sources, hashes, upstream links and full attribution are retained in
[the camera guide](cameras/README.md) and [source manifest](cameras/source.json).
License texts are in [licenses](licenses/).

`tools/build_wrist_cameras.py` converts those URDF visual origins into fixed
geoms on `gripper_end`, retaining the source mount and camera transforms.
Textured surfaces are exported as OBJ with explicit UV coordinates. The D435
Collada body is converted to binary STL parts with a shared silver finish.
Large parts are split to respect MuJoCo's 200,000-triangle STL limit.
The optical and silkscreen artwork is locally authored. The bracket chamfer
patches use the boundary vertices of the original bracket meshes.

The wrist RGB camera uses the selected model's color optical frame, converted
from ROS optical axes to MuJoCo camera axes. The common 62.82-degree simulation
vertical field of view is retained for all variants; it is not a calibration
of a physical device. Separate group 3 contact hulls follow the housing and
bracket meshes in the palm frame. UVC32 has separate PCB, lens and glass hulls.
The camera adds no mass or joints. Hidden variants use group 4 for visuals.
The XML defaults to D405. Inactive hulls use masks 2/0 so the compiler retains
them in the BVH without contacting the supplied scene (affinity 1). Reserve bit
2 when embedding the raw XML in a custom scene. Calling `WristCameraAssemblies.select`
sets the selected hulls to 1/1 and all others to 0/0.

To regenerate, install developer dependencies `numpy`, `scipy` and `pycollada`,
then run `python tools/build_wrist_cameras.py` from this RS directory.

## UVC32 generated assembly

The bracket mesh is tessellated from Seeed-Projects/reBot-DevArm
`hardware/camera-mounts/b601-camera-mounts/UVC32_mount.step`, CERN-OHL-W-2.0.
The camera-board mounting plane and 28×28 mm hole spacing are extracted from
CAD. The common clamp interface is aligned using the official D435 reference
CAD and the existing wrist attachment. The 32×32×1.6 mm board and its
2.2 mm clearance holes follow the [ET-S231 drawing](https://media-cdn.seeedstudio.com/media/wysiwyg/111-photo/S231.hard.png).
The lens assembly and components approximate the [120° module](https://www.seeedstudio.com/ET-S231-120-USB-Camera-p-6683.html).
The optical origin and shared field of view remain nominal.

Original STEP files, generated mesh hashes and the CAD generation script are
retained with the canonical wrist camera assets.
