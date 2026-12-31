# reBot Arm B601 机械臂模型

[English](README.md) · [DM 说明](DM/README_zh.md) · [RS 说明](RS/README_zh.md) · [夹爪](#夹爪) · [腕部相机](#腕部相机)

| B601-DM | B601-RS |
|:--:|:--:|
| [![DM 彩色整臂](DM/images/dm-arm.png)](DM/README_zh.md) | [![RS 彩色整臂](RS/images/rs-arm.png)](RS/README_zh.md) |

## 选一个入口

| 用途 | DM | RS |
| --- | --- | --- |
| ROS 2、RViz、MoveIt、网页和运动学 | [reBot_Arm_DM.urdf](DM/urdf/reBot_Arm_DM.urdf) | [reBot_Arm_RS.urdf](RS/urdf/reBot_Arm_RS.urdf) |
| MuJoCo 整臂，含标准夹爪和 7 路电机 | [dm_arm.xml](DM/mjcf/dm_arm.xml) | [rs_arm.xml](RS/mjcf/rs_arm.xml) |
| MuJoCo 抓取，含桌面、物体和俯视相机 | [dm_grasp_scene.xml](DM/mjcf/dm_grasp_scene.xml) | [rs_grasp_scene.xml](RS/mjcf/rs_grasp_scene.xml) |

**每次只需打开一个入口。** 两款本体默认都不带腕部相机。抓取场景会加载对应本体，并保留固定的俯视相机。使用标准模型只需对应型号目录。

## 夹爪

| 默认夹爪 | 柔性夹爪 |
|:--:|:--:|
| [![默认夹爪](RS/images/rs-standard-gripper.jpg)](RS/images/rs-standard-gripper.jpg) | [![柔性夹爪](Soft_Gripper/images/rs-soft-gripper.jpg)](Soft_Gripper/images/rs-soft-gripper.jpg) |

标准整臂和抓取场景默认使用左侧夹爪。右侧的柔性夹指通过独立安装座固定在滑块上。[柔性夹爪套件](Soft_Gripper/README.md)提供装配模型、安装尺寸和 STEP 源文件。

仿真将柔性夹指近似为未变形的刚体，沿用默认夹爪的质量、惯量和 TCP。实机使用前需重新标定。

## 腕部相机

| [RealSense D405](Camera/urdf/d405.urdf) | [RealSense D435i](Camera/urdf/d435i.urdf) |
|:--:|:--:|
| [![RealSense D405 腕部装配与机身特写](Camera/images/d405-mujoco.png)](Camera/images/d405-mujoco.png) | [![RealSense D435i 腕部装配与机身特写](Camera/images/d435i-mujoco.png)](Camera/images/d435i-mujoco.png) |

| [Orbbec Gemini 2](Camera/urdf/gemini2.urdf) | [UVC 32 × 32 mm](Camera/urdf/uvc32.urdf) |
|:--:|:--:|
| [![Orbbec Gemini 2 腕部装配与机身特写](Camera/images/gemini2-mujoco.png)](Camera/images/gemini2-mujoco.png) | [![UVC 32 × 32 mm 腕部装配与机身特写](Camera/images/uvc32-mujoco.png)](Camera/images/uvc32-mujoco.png) |

两款机械臂均可选装下列四款腕部相机。点击名称查看装配 URDF，点击图片放大。在 `reBot_Arm_description/` 下任选一条命令即可预览。

```bash
python -m tools.wrist_cameras DM/mjcf/dm_arm.xml d405
python -m tools.wrist_cameras RS/mjcf/rs_grasp_scene.xml d435i
```

相机参数可选 `d405`、`d435i`、`gemini2`、`uvc32`。标准和柔性夹爪的本体、抓取场景均可使用。[加载工具](tools/wrist_cameras.py)在内存中加入机身、支架、碰撞体和 `wrist_rgb` 视角，不修改原始 XML。[Python 调用示例](Camera/README.md#mount-a-camera)

DM 和 RS 数字孪生默认不安装腕部相机。选装后，`wrist_rgb` 随当前相机切换。切回「无相机」会关闭腕部画面和相机碰撞，俯视相机继续工作。

[相机目录与文件用途](Camera/README.md#camera-files) · [支架对比图](Camera/images/wrist-mounts.png) · [相机参数](Camera/config/wrist_cameras.json)

## MuJoCo

在 `reBot_Arm_description/` 目录下运行。把 `RS` 换成 `DM` 即可切换型号。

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

- 两款都用 `data.ctrl[0:6]` 控制六个手臂关节，`data.ctrl[6]` 控制夹爪。`motor` 接收力矩或驱动力指令。目标位置需要配合控制器使用。
- DM 继续支持 `data.qfrc_applied`。用外力单独控制时保持 `data.ctrl[:] = 0`，避免同一自由度重复施力。抓取场景含自由物体，按关节名称查找速度索引。
- 两款夹爪单侧行程均为 0–50 mm。直接设置位姿时，DM 左右指位移分别为 `q`、`-q`，RS 的两个滑块均为 `q`。齿轮关系见各自说明。
- RS 抓取场景沿用 [RS 数字孪生的场景](https://github.com/Yang-Ci/reBot_Arm_DigitalTwin_RS/commit/130c65075cfe0116a961e622ef39539331539a1e)，俯视相机垂直视场角为 70°，采用椭圆摩擦锥和 `impratio="100"`，三个抓取物共用 `solimp="0.4 0.995 0.0005"`。

## 模型和共用资源

```text
reBot_Arm_description/
├── DM/              config/  images/  licenses/  meshes/  mjcf/  urdf/
├── RS/              config/  images/  licenses/  meshes/  mjcf/  urdf/
├── Camera/          选配腕部相机、安装支架、贴图、碰撞和标定参数
├── Soft_Gripper/    选装夹爪的源文件、共用网格与独立入口
├── tools/           导出、重建碰撞、切换相机和检查模型
├── tests/           开发回归测试
└── source.json      模型来源、版本与文件校验值
```

- **复制模型**时，标准本体和抓取场景只需 `DM/` 或 `RS/`。选装 MuJoCo 腕部相机时，再保留同级的 `Camera/` 和 `tools/wrist_cameras.py`。只使用标准 URDF 时，保留该型号的 `urdf/` 与 `meshes/` 即可。相对路径以 URDF 所在目录为准。ROS 2 安装过程会自动生成 `package://rebotarm_description/…` 路径。
- **碰撞**统一在 `meshes/collision/` 下，`arm.xml` 和 `gripper.xml` 分别提供机身和夹爪碰撞网格。显示网格在 `meshes/visual/`。两个型号保留各自的尺寸、关节、惯量和接触几何。

## 开发与同步

本仓库集中维护模型和生成工具。两个数字孪生分别携带运行所需的型号和相机资源，更新时一起同步，避免只替换 XML。仅使用 MuJoCo 时安装 `mujoco` 即可。模型维护可执行 `python tools/verify_models.py` 检查文件与引用。重建说明见 [DM](DM/README_zh.md)、[RS](RS/README_zh.md) 和 [Camera](Camera/README.md)。

[模型来源](source.json) · [RS 第三方资源](RS/THIRD_PARTY_MODELS.md) · [DM 许可](DM/licenses/CERN-OHL-W-2.0.txt) · [相机来源](Camera/source.json) · [柔性夹爪来源](Soft_Gripper/source.json)
