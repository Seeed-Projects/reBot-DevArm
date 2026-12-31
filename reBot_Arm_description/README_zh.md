# reBot Arm B601 机械臂模型

[English](README.md) · [DM 参数](#b601-dm) · [RS 参数](#b601-rs) · [碰撞模型](#碰撞模型) · [夹爪](#夹爪) · [腕部相机](#腕部相机) · [MuJoCo 示例](#mujoco)

| B601-DM | B601-RS |
|:--:|:--:|
| [![DM 彩色整臂](DM/images/dm-arm.png)](DM/README_zh.md) | [![RS 彩色整臂](RS/images/rs-arm.png)](RS/README_zh.md) |

以下参数适用于标准夹爪、未安装腕部相机的模型。使用时只需打开一个入口文件。

## B601-DM

| 文件 | 用途 |
| --- | --- |
| [reBot_Arm_DM.urdf](DM/urdf/reBot_Arm_DM.urdf) | ROS 2、RViz、MoveIt 和运动学计算 |
| [dm_arm.xml](DM/mjcf/dm_arm.xml) | MuJoCo 机械臂本体、标准夹爪、碰撞体和 7 路电机 |
| [dm_grasp_scene.xml](DM/mjcf/dm_grasp_scene.xml) | 自动加载本体，加入桌面、三个抓取物、IK 目标和俯视相机 |

### DM 外观与标准夹爪

| 项目 | 参数 |
| --- | --- |
| 显示分件 | 45 个，URDF 与 MuJoCo 共用 |
| URDF 材质 | 13 种 |
| 电机与外壳 | 黑色电机、哑黑外壳、银灰色金属件 |
| seeed studio 字标 | 前臂两侧按 STEP 字形轮廓分色，黄绿色底、黑色字 |
| 夹指 | 哑黑色 |
| 滑块 | 石墨灰 |
| 导轨与齿条 | 银色 |
| 齿轮与紧固件 | 钢色 |
| 夹爪电机转子 | 黑色 |
| 导轨支架 | 黄绿色 |
| 夹爪行程 | 单指 0–50 mm，总开口 0–100 mm |
| MuJoCo 灯光 | 头灯、主光、轮廓光，主光投射阴影 |

### DM 七路执行器

本体和抓取场景均有 7 个 `motor`（`model.nu == 7`）。前六路输入关节力矩，第七路输入夹爪驱动力。也可通过 `data.qfrc_applied` 施加外力。

| 输入 | 控制对象 | 执行器 | 仿真范围 |
| --- | --- | --- | --- |
| `data.ctrl[0]` | J1 | `joint1_motor` | ±27 N·m |
| `data.ctrl[1]` | J2 | `joint2_motor` | ±27 N·m |
| `data.ctrl[2]` | J3 | `joint3_motor` | ±27 N·m |
| `data.ctrl[3]` | J4 | `joint4_motor` | ±7 N·m |
| `data.ctrl[4]` | J5 | `joint5_motor` | ±7 N·m |
| `data.ctrl[5]` | J6 | `joint6_motor` | ±7 N·m |
| `data.ctrl[6]` | 夹爪 | `joint7_motor` | ±64 N |

第七路通过固定肌腱 `gripper_drive` 驱动双指。输入 `F` 时，左右滑块分别受力 `F/2` 和 `−F/2`。正值张开，负值闭合。直接设置单指行程 `q` 时，左右滑块位移分别为 `q` 和 `−q`。

### DM 抓取场景参数

| 参数 | 数值 |
| --- | --- |
| 俯视相机 `overhead_rgb` 垂直视场角 | 50° |
| 俯视相机世界坐标 (X, Y, Z) | (0.42, 0, 0.86) m |
| 仿真步长 `timestep` | 0.001 s |
| 积分器 `integrator` | Euler |
| 求解器 `solver` | Newton |
| 最大迭代次数 `iterations` | 100 |
| 无滑移迭代次数 `noslip_iterations` | 20 |
| 摩擦锥 `cone` | `pyramidal`（MuJoCo 默认值） |
| `impratio` | 1（MuJoCo 默认值） |
| 抓取物 `friction` | `1.5 0.04 0.01` |
| 抓取物 `solref` | `0.002 1` |
| 抓取物 `solimp` | `0.98 0.995 0.0005` |

抓取物参数适用于红色方块、蓝色长方体和黄色圆柱。

[DM 详细说明](DM/README_zh.md)

## B601-RS

| 文件 | 用途 |
| --- | --- |
| [reBot_Arm_RS.urdf](RS/urdf/reBot_Arm_RS.urdf) | ROS 2、RViz、MoveIt 和运动学计算 |
| [rs_arm.xml](RS/mjcf/rs_arm.xml) | MuJoCo 机械臂本体、标准夹爪、碰撞体和 7 路电机 |
| [rs_grasp_scene.xml](RS/mjcf/rs_grasp_scene.xml) | 自动加载本体，加入桌面、三个抓取物、IK 目标和俯视相机 |

### RS 外观与标准夹爪

| 项目 | 参数 |
| --- | --- |
| 显示分件 | 42 个，URDF 与 MuJoCo 共用 |
| URDF 材质 | 9 种 |
| 电机与外壳 | 黑色电机、阳极氧化银色外壳和银色端盖 |
| seeed studio 字标 | 黄绿色嵌件上的黑色字标 |
| 夹指 | 哑黑色 |
| 滑块 | 石墨灰 |
| 导轨与齿条 | 银色 |
| 齿轮与紧固件 | 钢色 |
| 夹爪电机转子 | 黑色 |
| 导轨支架 | 黄绿色 |
| 夹爪行程 | 单指 0–50 mm，总开口 0–100 mm |
| MuJoCo 灯光 | 头灯、主光、轮廓光，抓取场景另有一盏定向灯 |

### RS 七路执行器

本体和抓取场景均有 7 个 `motor`（`model.nu == 7`）。前六路输入关节力矩，第七路输入夹爪驱动力。也可通过 `data.qfrc_applied` 施加外力。

| 输入 | 控制对象 | 执行器 | 仿真范围 |
| --- | --- | --- | --- |
| `data.ctrl[0]` | J1 | `joint1_motor` | ±36 N·m |
| `data.ctrl[1]` | J2 | `joint2_motor` | ±36 N·m |
| `data.ctrl[2]` | J3 | `joint3_motor` | ±36 N·m |
| `data.ctrl[3]` | J4 | `joint4_motor` | ±14 N·m |
| `data.ctrl[4]` | J5 | `joint5_motor` | ±14 N·m |
| `data.ctrl[5]` | J6 | `joint6_motor` | ±14 N·m |
| `data.ctrl[6]` | 夹爪 | `joint7_motor` | ±64 N |

第七路驱动滑动关节 `joint7`，通过等式约束联动 `joint_left` 和 `joint_right`。正值张开，负值闭合。直接设置单指行程 `q` 时，三个滑动关节的位移均为 `q`。

### RS 抓取场景参数

| 参数 | 数值 |
| --- | --- |
| 俯视相机 `overhead_rgb` 垂直视场角 | 70° |
| 俯视相机世界坐标 (X, Y, Z) | (0.34, 0, 0.78) m |
| 仿真步长 `timestep` | 0.001 s |
| 积分器 `integrator` | Euler |
| 求解器 `solver` | Newton |
| 最大迭代次数 `iterations` | 100 |
| 无滑移迭代次数 `noslip_iterations` | 0（MuJoCo 默认值） |
| 摩擦锥 `cone` | `elliptic` |
| `impratio` | 100 |
| 抓取物 `friction` | `3.5 0.08 0.01` |
| 抓取物 `solref` | `0.002 1` |
| 抓取物 `solimp` | `0.4 0.995 0.0005` |

抓取物参数适用于红色方块、蓝色长方体和黄色圆柱。

[RS 详细说明](RS/README_zh.md)

## 碰撞模型

下图只显示 MuJoCo 用于接触计算的碰撞体，颜色区分不同部件。[DM 外观](DM/images/dm-arm.png)和 [RS 外观](RS/images/rs-arm.png)使用独立的显示网格，保留螺孔、字标等细节。

每组左右图使用相同的关节角度、夹爪开口（52 mm）和视角。数量按机械臂本体与标准夹爪启用的 `geom` 统计，不含腕部相机和场景物体。点击表头查看对应版本的 MJCF。

### DM 碰撞模型

| [优化前 · 11 个碰撞体](https://github.com/Seeed-Projects/reBot-DevArm/blob/bec21f7d00116fcfd536cf728dd6c63c392b06dd/Rebot_Arm_description/DM/mjcf/rebotarm_b601_colored.xml) | [优化后 · 290 个碰撞体](DM/mjcf/dm_arm.xml) |
|:--:|:--:|
| [![DM 优化前仅掌座和两指参与碰撞，臂身位置留空](DM/images/dm-contacts-before.png)](DM/images/dm-contacts-before.png) | [![DM 分片后的碰撞体覆盖底座、六段连杆、掌座和两指](DM/images/dm-contacts-after.png)](DM/images/dm-contacts-after.png) |
| 底座及六段连杆 0 个，掌座 1 个，每根夹指 5 个 | 底座及六段连杆 251 个，掌座 25 个，每根夹指 7 个 |

左图中底座和连杆的位置留空，因为旧版只为掌座和两指启用了碰撞。当前 [DM 生成脚本](tools/build_dm_contacts.py)先分离 STL 网格中互不相连的部分，再沿侧板、法兰和腕部凹槽切分，分别生成凸包。这样既能检测臂身接触，也能保留关节活动所需的间隙。

### RS 碰撞模型

| [优化前 · 18 个碰撞体](https://github.com/Seeed-Projects/reBot-DevArm/blob/bb8561f5902a826d7fa5ba6424e7485aa3aa6aa8/Rebot_Arm_description/RS/mjcf/rs_arm.xml) | [优化后 · 492 个碰撞体](RS/mjcf/rs_arm.xml) |
|:--:|:--:|
| [![RS 优化前每段连杆用单个凸包，凸包跨过支架与腕部的凹槽](RS/images/rs-contacts-before.png)](RS/images/rs-contacts-before.png) | [![RS 分片后保留青色上臂和橙色腕部之间的间隙](RS/images/rs-contacts-after.png)](RS/images/rs-contacts-after.png) |
| 底座及六段连杆 7 个，掌座 1 个，每根夹指 5 个 | 底座及六段连杆 379 个，掌座 27 个，每根夹指 43 个 |

看青色上臂与橙色腕部之间的间隙。旧版每段连杆用一个凸包，容易填平凹槽，导致零件还未接触就被判定为碰撞。当前 [RS 生成脚本](tools/rs_geometry.py)按官方 STEP 装配树提取零件，再沿底板安装槽、电机座和腕部法兰[分片](tools/contact_geometry.py)，保留这些间隙。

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

两款机械臂均可选装这四款腕部相机。点击名称查看装配 URDF，点击图片放大。在 `reBot_Arm_description/` 下任选一条命令即可预览。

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

仅使用外力控制时，设置 `data.ctrl[:] = 0`，避免力叠加。抓取场景含自由物体，建议按关节名施力，例如 `data.joint("joint1").qfrc_applied[0] = 1.0`。位置控制需要配合控制器使用。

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
