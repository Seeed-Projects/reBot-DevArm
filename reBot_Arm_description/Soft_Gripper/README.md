# B601 soft gripper · 柔性夹爪

[Arm models](../README.md) · [简体中文](../README_zh.md) · [Mounting details](#using-the-soft-gripper) · [Source files](source.json) · [CERN-OHL-W-2.0](LICENSE.txt)

| Standard gripper · 默认夹爪 | Soft gripper · 柔性夹爪 |
|:--:|:--:|
| [![Standard gripper · 默认夹爪](../RS/images/rs-standard-gripper.jpg)](../RS/images/rs-standard-gripper.jpg) | [![Soft gripper · 柔性夹爪](images/rs-soft-gripper.jpg)](images/rs-soft-gripper.jpg) |

The left image shows the standard fingers. The right image shows the soft fingers fitted to the same mechanism. Open the model for your arm below. Keep `Soft_Gripper/` beside the selected arm directory. Add `Camera/` and the [loader](../Camera/README.md#mount-a-camera) only for a wrist camera.

左图为默认夹爪，右图为同一机构换装柔性夹指后的效果。请按型号选择下表中的文件，保留 `Soft_Gripper/` 和对应的机械臂目录。选装腕部相机时再加入 `Camera/` 和[加载工具](../Camera/README.md#mount-a-camera)。

| Arm / 型号 | Assembly / 装配图 | URDF | MuJoCo | Grasp scene / 抓取场景 |
| --- | --- | --- | --- | --- |
| B601-DM | [Preview](images/dm-soft-gripper.jpg) | [URDF](urdf/reBot_Arm_DM_soft_gripper.urdf) | [Arm](mjcf/dm_arm_soft_gripper.xml) | [Scene](mjcf/dm_grasp_scene_soft_gripper.xml) |
| B601-RS | [Preview](images/rs-soft-gripper.jpg) | [URDF](urdf/reBot_Arm_RS_soft_gripper.urdf) | [Arm](mjcf/rs_arm_soft_gripper.xml) | [Scene](mjcf/rs_grasp_scene_soft_gripper.xml) |

## 零件与安装

| 每侧零件 | 原始 STEP，毫米 | 装配网格，米 |
| --- | --- | --- |
| 手指安装座 · Mount | [Soft_Gripper_Mount.step](source/Soft_Gripper_Mount.step) | [mount.stl](meshes/mount.stl) |
| 柔性夹指 · Finger | [Soft_Gripper_Finger.step](source/Soft_Gripper_Finger.step) | [finger.stl](meshes/finger.stl) |

两款机械臂共用上表零件，每侧各一件。制作零件请用原始 STEP。STL 已按米导出，导入 URDF 时保持比例 1。STL 本身不记录单位，按毫米读取时需放大 1000 倍。

- 网格原点为滑块 15 × 10 mm 四孔阵列中心。局部 +X 指向指尖，+Y 指向张开方向，Z 轴穿过安装座两侧。夹指按安装座上的三个孔定位。
- 两侧使用同一对网格，安装位姿写在各自的 `visual` 和 `collision` 中。RS 沿用滑块、齿条、紧固件和从动齿轮。DM 保留滑块、限位块和齿条，按左右对称的名义安装面定位。DM 原右滑块的局部网格略有偏差。
- **模型表示未受力的夹指。** 两侧滑块均在零位时，指尖净距约为 RS 3.87 mm、DM 3.77 mm。单侧移动 `q` 米后，指尖净距增加约 `2q` 米。带纹路的夹持面比指尖再内缩 2.3 mm，不能直接用滑块行程代替实测开口。

| 位移 `0 ≤ q ≤ 0.05 m` | URDF | MuJoCo 直接设置位姿 |
| --- | --- | --- |
| RS | `gripper_joint1 = gripper_joint2 = q`，齿轮跟随左指 | `joint7 = joint_left = joint_right = q`，同步 [Pinion](../tools/gripper.py) |
| DM | `finger_left = q`，`finger_right` 通过 `mimic` 取 `-q` | `finger_left = q`，`finger_right = -q`，两侧需分别设置 |

URDF 使用安装座和夹指的实际网格做表面碰撞。MuJoCo 每侧使用 [3 个安装座凸包和 5 个夹指凸包](meshes/collision.xml)，分开处理平面、过渡段和凸起的指尖。该近似会填平内部槽孔，按刚体处理接触，不模拟材料形变。质量、质心、惯量、接触参数和 TCP 参考点沿用各自的标准模型。换装后的动力学、夹持力、工具中心和实物间隙尚未标定。

## Using the soft gripper

Both views show 25 mm of slide travel per side, rendered from the URDFs without the wrist or camera. The original entry points still load the standard fingers.

Each jaw uses one mount and one finger. Use the original STEP files in millimetres for fabrication. The assembled STL files use metres and share the centre of the 15 × 10 mm carriage hole pattern as their origin. +X points towards the tip, +Y opens the jaw and Z runs across the mount. Each model supplies the two local placements. The DM model uses nominal symmetric interfaces because its original right carriage mesh has minor local deviations.

Use the joint table above for direct positioning. The DM URDF mimics the left finger with the opposite sign. When writing DM joint positions directly, update both slides and the pinion. In the RS model, the rack drives the pinion during simulation. Synchronize the gear when writing positions directly.

The unloaded tip gap at zero travel is about 3.87 mm on RS and 3.77 mm on DM. Add twice the per-side travel to get the nominal gap. Each ribbed surface sits 2.3 mm behind the tip. URDF collision follows the STL surfaces. MuJoCo uses three mount and five finger hulls per jaw, filling the slots and treating the fingers as rigid bodies. The models retain the standard inertials, contact parameters and TCP reference. Load-dependent deformation, gripping force, physical clearances and the new tool centre have not been measured.

## 验证与重建 · Verification and rebuild

在仓库根目录运行。前两项只需要 Python 3.9 或更新版本。Run from the repository root. The first two checks use only the Python standard library.

```bash
python tools/build_soft_gripper.py --check
python tools/verify_models.py
python tools/verify_models.py --mujoco
python -m pytest -q tests/test_soft_gripper.py
```

仿真测试使用 MuJoCo 4.2.0、NumPy、SciPy 和 pytest。覆盖两种安装方向、开合与碰撞，RS 四款相机各取 101 个开度检查间隙，RS 夹放 45 mm 方块，DM 做双侧接触与分离检查。

Tests use MuJoCo 4.2.0, NumPy, SciPy and pytest. They check both mounting directions, travel, visual and contact alignment, 101 slide positions for each RS camera, a 45 mm RS cube grasp and release, and bilateral DM contact and separation.

[整臂生成器](../tools/build_soft_gripper.py)默认从已收录的网格重建两个型号的柔性版本。加 `--cad` 时，[CAD 工具](../tools/soft_gripper_cad.py)先核对四个滑块孔和三个夹指孔，重新生成网格并检查封闭性。仅重建时需要 Open CASCADE，分发网格使用 `cadquery-ocp-novtk==8.0.1.1.0`、NumPy 和 SciPy 生成。

The generator uses the packaged meshes by default. With `--cad` it checks all seven hole locations, tessellates both solids and checks the closed surfaces. Only CAD regeneration needs Open CASCADE. Omit `--check` to write the generated files.

```bash
python tools/build_soft_gripper.py --cad --check
```

原始 STEP 来自 Seeed-Projects/reBot-DevArm 的 [RS 套件](https://github.com/Seeed-Projects/reBot-DevArm/tree/12bd0fb5fc7aeb0eb3539bb0bf3e4b8de6fb0b4e/hardware/reBot_B601_RS/3D_Printed_Parts/Soft_Gripper)和 [DM 套件](https://github.com/Seeed-Projects/reBot-DevArm/tree/12bd0fb5fc7aeb0eb3539bb0bf3e4b8de6fb0b4e/hardware/reBot_B601_DM/3D_Printed_Parts/Soft_Gripper)。两个来源的 STEP 逐字节相同。Both kits use identical STEP sources. This package adds the common interface frame, metric meshes, rigid collision hulls and arm variants.
