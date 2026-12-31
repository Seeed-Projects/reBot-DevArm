# ReBot Arm B601 机械描述复用包

<p align="center">
  <strong>
    <a href="./README_zh.md">简体中文</a> &nbsp;|&nbsp;
    <a href="./README.md">English</a>
  </strong>
</p>

`Rebot_Arm_description/` 汇总了 B601-RS 与 B601-DM 当前使用的 URDF、MJCF、STL，以及 32×32 UVC（ET-S231）、D405、D435i、Gemini 2 腕部相机装配资源，供 Web、RViz、ROS 2、MuJoCo 或其他机器人项目复用。

[B601-RS 模型与示例](RS/README_zh.md) · [B601-DM 模型](DM/README_zh.md) · [独立相机装配](Camera/README.md)

三个目录都可单独复制。保留所选型号下的相对路径。已有程序需要显式切换到本目录的模型，参见[来源与同步](#来源与同步)。

## 目录结构

```text
Rebot_Arm_description/
├── README.md
├── README_zh.md
├── source.json               # 来源版本与分发文件的 SHA-256 摘要
├── tests/                    # DM 与 RS 夹爪回归测试
├── tools/
│   ├── verify_models.py      # 引用、哈希及可选 MuJoCo 检查
│   ├── build_dm_gripper.py   # 重建 DM 齿轮、导轨和交叉齿条
│   └── rviz_urdf_compat.py  # ROS 2 Jazzy RViz 多材质显示兼容处理
├── Camera/
│   ├── README.md             # 简体中文 / English
│   ├── images/               # MuJoCo screenshots
│   ├── urdf/                 # UVC32 / D405 / D435i / Gemini 2 相机装配 URDF
│   ├── meshes/               # 支架、相机本体 STL / Collada
│   ├── textures/             # 光学表面和 ET-S231 板卡贴图
│   ├── source/               # 上游装配和厂家 Xacro
│   ├── source.json           # 来源版本和文件哈希
│   ├── licenses/
│   └── scripts/              # 离线重新生成 URDF
├── RS/
│   ├── README.md / README_zh.md
│   ├── urdf/                 # ReBot_Arm_RS.urdf 和原始 SolidWorks CSV
│   ├── mjcf/                 # 整臂、抓取场景与腕部 XML 片段
│   ├── config/               # 关节、惯量、STEP 清单、相机切换配置
│   ├── meshes/
│   │   ├── visual/           # 42 个按装配树分色的 STL
│   │   └── collision/        # 机械臂、夹爪、相机凸包 XML
│   ├── cameras/              # 四款腕部装配、STL / OBJ 网格和贴图
│   ├── tools/                # 导出、加载和碰撞复核
│   ├── tests/                # 机构、抓放、相机和导出回归
│   ├── images/
│   ├── THIRD_PARTY_MODELS.md
│   └── licenses/
└── DM/
    ├── README.md
    ├── README_zh.md
    ├── mjcf/                 # 彩色、STL、运动学及简化 XML
    ├── urdf/
    │   └── ReBot_Arm_DM.urdf
    └── meshes/
        ├── visual/             # 32 个 DM 显示和配色网格
        ├── collision/          # 10 个 DM URDF 碰撞整件
        ├── shared/             # 4 个：DM 显示与 MuJoCo 碰撞共用
        └── mujoco_collision/   # 9 个 DM 碰撞 XML 文件及 6 个指垫 STL
```

独立 [Camera/](Camera/README.md) 包提供安装位姿、Xacro 和装配说明。RS 的 [cameras/](RS/cameras/README.md) 随整臂分发，包含匹配当前 MJCF 的网格与装配参数。单独复制 `RS/` 就能运行。

## 分类含义

RS 的 [visual/](RS/meshes/visual/) 存放 URDF 和 MuJoCo 共用的显示网格，其中 40 个也用于 URDF 表面碰撞。MuJoCo 用 [collision/](RS/meshes/collision/) 下的 XML 加载独立凸包。DM 沿用 `visual/`、`collision/`、`shared/` 和 `mujoco_collision/` 四类网格。

## RS 与 DM 方案对比

当前 RS URDF 使用实测质量和质心。模型总质量为 6.5503 kg，每侧夹爪手指为 55.9 g，滑动行程各为 0–50 mm。 [URDF 源文件](RS/urdf/ReBot_Arm_RS.urdf)

| 项目 | B601-RS | B601-DM |
| --- | --- | --- |
| 主 URDF | `RS/urdf/ReBot_Arm_RS.urdf` | `DM/urdf/ReBot_Arm_DM.urdf` |
| 机械臂本体 | 官方 RS STEP 装配树分色，黑色底板和八片银色装饰片 | DM 专用连杆及按材质拆分的网格 |
| 夹爪 | RS 齿条、两侧滑块、硅胶垫及从动小齿轮 | DM 指爪、滑块、限位块、交叉齿条及从动小齿轮 |
| URDF 碰撞 | 40 个精细表面，内部小齿轮和转子只参与显示 | 10 个独立整件碰撞网格 |
| MuJoCo 夹爪碰撞 | 113 个凸包，来自 RS 装配 | 25 个掌部凸包，每根夹指 7 个碰撞体 |
| 腕部相机 | 四款可切换装配，默认 D405 | 按末端参考系接入独立相机包 |

RS 的 J1 轴线通过底板孔组中心，J2 至 J6 与 STEP 电机轴线对齐。J2、J3 的下限均为 0 rad。直接按旧版基座坐标保存的任务建议重新核对，详见[关节坐标与限位](RS/README_zh.md#关节坐标与限位)。两个型号按各自的几何、连杆名称和局部坐标系维护。

两种夹爪采用相同的 16 齿齿形。为避免换向时齿条尖角与齿面穿插，[网格导出工具](RS/tools/rs_gripper.py)只对显示网格的齿面做切向修整，最大修整量为 50 微米，在齿根和齿顶逐渐减至零。STEP 装配、接触凸包和关节限位保持原样。

## 夹爪限值

两款 URDF 在规划和仿真中都采用**单指 32 N、0.024 m/s**。每指行程 50 mm，最大总开口 100 mm，双指对称运动时总开口变化速度上限为 0.048 m/s。这些数值不设置电机限流，也不代表实机额定值。

DM 彩色版、简化 STL 版和 RS 的 MJCF 通过自定义数值 `finger_force_limit` 和 `finger_speed_limit` 提供单指限值。控制器每次更新单指目标位置时，应将变化量限制在 `finger_speed_limit × 控制周期` 以内。MuJoCo 不会自动执行该速度限制。

- DM 由外部施力，左右滑块的力分别限制在 ±32 N，方向相反。单色 STL 版的指垫贴合夹指轮廓，在零位相接。
- RS 由一个滑块驱动两条齿条。每条齿条的位移都等于滑块位移，因此 `joint7_motor` 的控制范围为 ±64 N。[原始 SolidWorks CSV](RS/urdf/ReBot_Arm_RS.csv) 保留用于导入校验，当前限值见 [rs_model.json](RS/config/rs_model.json)。

## URDF 路径约定

两个主 URDF 都使用相对路径，例如：

```xml
<mesh filename="../meshes/visual/example.stl" />
```

因此：

- 必须保留 `urdf/` 与 `meshes/` 的相对层级；
- 移动或重命名网格目录时，必须同步修改 URDF；
- Linux 文件名区分大小写，`.STL` 与 `.stl` 不应随意互换；
- 模型尺寸以米为单位，关节角以弧度为单位，不要在加载器中重复缩放。

## 如何复用

### Web / Three.js

将整个 `RS/` 或 `DM/` 目录放到静态服务器可访问的位置，从对应的 `urdf/ReBot_Arm_*.urdf` 加载。服务器必须允许继续访问相邻的 `meshes/` 子目录。

显示时按 URDF 的 `visual` 引用加载。16 齿小齿轮的 `pinion_joint` 在 RS 上跟随 `gripper_joint1`，在 DM 上跟随 `finger_left`。加载器若未实现从动关节，可读取 `mimic` 中的倍率与偏移计算转角。

### ROS 2 / RViz / MoveIt

建议把所选版本复制到 ROS package 的 `description/` 下，并将相对路径改成：

```text
package://<package_name>/description/meshes/...
```

同时确认 `setup.py` 或 `CMakeLists.txt` 会安装所有 URDF 和 STL。RViz 只负责显示；MoveIt 是否使用碰撞网格取决于加载的 robot description。

> [!IMPORTANT]
> ROS 2 Jazzy 的 RViz 在显示“同一 link 包含多个不同材质的 visual”时，可能把该 link 的所有网格渲染成第一个材质的颜色。启动 RViz 或 MoveIt 前，请用 [`tools/rviz_urdf_compat.py`](tools/rviz_urdf_compat.py) 处理传给 `robot_description` 的 URDF。脚本只向标准输出写入转换结果，不会修改源 URDF。

该脚本会将额外的 visual 移到零偏移的 fixed 子 link，保留网格位姿、材质和碰撞定义。它还会针对 RViz/Ogre 单独提亮 RS 的黑色材质，不会改动源 URDF 及 Web/MuJoCo 使用的颜色。DM 没有匹配这些 `rs_*` 材质名，因此只会应用多 visual 拆分。

可先在命令行查看转换结果：

```bash
python3 tools/rviz_urdf_compat.py RS/urdf/ReBot_Arm_RS.urdf > /tmp/ReBot_Arm_RS_rviz.urdf
python3 tools/rviz_urdf_compat.py DM/urdf/ReBot_Arm_DM.urdf > /tmp/ReBot_Arm_DM_rviz.urdf
```

在 Python ROS 2 launch 中，应将脚本的输出直接作为 `robot_description`：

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

接入 MoveIt 时，在创建 `move_group` 和 RViz 节点之前处理 `MoveItConfigsBuilder` 生成的配置：

```python
from importlib.machinery import SourceFileLoader

compat = SourceFileLoader("rviz_urdf_compat", compat_script_path).load_module()
description_key = "robot_description"
source_urdf = moveit_config.robot_description[description_key]
moveit_config.robot_description[description_key] = (
    compat.make_rviz_compatible(source_urdf)
)
```

请把 `tools/rviz_urdf_compat.py` 随 ROS package 一起安装，并确保 `robot_state_publisher`、MoveIt `move_group` 和 RViz 收到同一份处理后的 `robot_description`。

### MuJoCo

两个型号都可以直接载入 MuJoCo。复制整个 `RS/` 或 `DM/` 后打开下表的入口，保留 XML、网格和相机文件的相对位置。

| 机械臂 | MJCF 文件 | 用途 |
| --- | --- | --- |
| RS | [rs_arm.xml](RS/mjcf/rs_arm.xml) | 六轴、齿轮齿条夹爪、腕部相机和碰撞分片 |
| RS | [rs_grasp_scene.xml](RS/mjcf/rs_grasp_scene.xml) | 引用 `rs_arm.xml`，增加抓取物体及俯视相机 |
| DM | [rebotarm_b601_colored.xml](DM/mjcf/rebotarm_b601_colored.xml) | 默认彩色模型与抓取场景 |
| DM | [rebotarm_b601_stl.xml](DM/mjcf/rebotarm_b601_stl.xml) | 原有单材质 STL 模型 |
| DM | [rebotarm_b601_kinematic.xml](DM/mjcf/rebotarm_b601_kinematic.xml) | 原有基础几何运动学模型 |
| DM | [simple_rebotarm.xml](DM/mjcf/simple_rebotarm.xml) | 原有简化模型 |

在本目录下用 Python 加载所需模型：

```python
import mujoco

model = mujoco.MjModel.from_xml_path("RS/mjcf/rs_grasp_scene.xml")
data = mujoco.MjData(model)
mujoco.mj_step(model, data)
```

RS 的相机外观、碰撞几何和光学位姿记录在 [wrist_cameras.json](RS/config/wrist_cameras.json)。[切换工具](RS/tools/wrist_cameras.py)可在运行中切换型号。默认 D405，未启用的型号不参与碰撞。加载旧配置时，请同步更新模型和相机清单。

RS 两个模型和 DM 的彩色版、单色 STL 版均由 `rack_pinion` 约束带动小齿轮。直接写入 `qpos` 时需同步两个滑块和齿轮，可参考 [DM 示例](DM/README_zh.md#齿轮齿条联动)和 [RS 示例](RS/README_zh.md#快速试用)。

DM 彩色版和单色 STL 版的底座及六根活动连杆均参与碰撞。`tcp` 与 URDF 的 `end_link` 原点重合。旧位姿的用法和方块抓取点见 [DM 工具坐标系](DM/README_zh.md#碰撞与工具坐标系)。

在仓库根目录检查引用路径与文件哈希：

```bash
python3 Rebot_Arm_description/tools/verify_models.py
# 可选：同时加载全部六个模型并进行短时仿真，需要 mujoco 和 numpy。
python3 Rebot_Arm_description/tools/verify_models.py --mujoco
# 使用 pytest 测试整臂碰撞、夹爪联动与抓放，安装 python-fcl 后还会检查齿面三角网格。
python3 -m pytest -q Rebot_Arm_description/tests Rebot_Arm_description/RS/tests/test_step_gripper.py
```

基础检查覆盖模型哈希、URDF 网格、嵌套 MJCF 引用、贴图、质量、惯量、关节范围和夹爪联动。还会逐一核对独立相机包与 RS 内四款相机的装配和预览图。添加 `--mujoco` 后会加载全部六个入口，每个仿真 200 步并检查状态。

## 修改与同步规则

1. 调整 RS 关节、惯量或配色时，修改 [rs_model.json](RS/config/rs_model.json)，从同一份配置导出 URDF 和 MJCF。
2. 改动轴线或零位装配后，用官方 STEP 重建局部显示和碰撞几何，参见[更新与校验](RS/README_zh.md#更新与校验)。
3. 变更夹爪或相机后，对应检查全行程、接触与抓放、四款相机的切换及标定参考系。
4. 发布前核对文件名大小写、来源记录与哈希，再用上方命令复核两个型号。

## 来源与同步

RS 来自 [ReBot_Arm_DigitalTwin_RS](https://github.com/Yang-Ci/ReBot_Arm_DigitalTwin_RS)。两边保留相同的模型入口，独立包的测试与工具无需运行 ROS。运行工程中的位置如下。

```text
# RS
Rebot_Arm_description/RS/

# DM（位于 DM 仓库）
reBotArm_ros2_DM/src/rebotarm_bringup/description/
reBotArm_ros2_DM/src/rebotarm_mujoco/models/
```

[source.json](source.json) 保留来源、上游基准版本与分发文件的 SHA-256 摘要。RS 的装配树和 STEP 校验值见 [rs_step.json](RS/config/rs_step.json)。[第三方说明](RS/THIRD_PARTY_MODELS.md)与[许可证](RS/licenses/)随模型分发。更新分发包不会自动替换已安装的运行时资源。

## 选择建议

- 需要 B601-RS 外观、ROS 模型或 RS 工程集成：使用整个 `RS/`。
- 需要 B601-DM 材质分件、ROS 模型或 DM 工程集成：使用整个 `DM/`。
- 只使用相机时可单独复制 `Camera/`。复用夹爪时请按对应型号的关节和碰撞几何接入。
