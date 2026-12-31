# ReBot Arm DM 机械描述包

<p align="center">
  <strong>
    <a href="./README_zh.md">简体中文</a> &nbsp;|&nbsp;
    <a href="./README.md">English</a>
  </strong>
</p>

本目录是可独立复制的 B601-DM 机械描述资源。RS/DM 总体差异及跨引擎复用说明见上一级 [`README_zh.md`](../README_zh.md)。

```text
DM/
├── images/               # MuJoCo 夹爪联动预览
├── mjcf/                 # MJCF XML 与来源元数据
├── urdf/
│   └── ReBot_Arm_DM.urdf
└── meshes/
    ├── visual/             # URDF 和 MJCF 显示网格
    ├── collision/          # URDF 碰撞整件
    ├── shared/             # URDF 渲染与 MuJoCo 碰撞共用
    └── mujoco_collision/   # 整臂和夹爪的 MuJoCo 碰撞几何
```

- `urdf/ReBot_Arm_DM.urdf` 是当前 DM 主模型，包含机械臂与夹爪定义。
- `meshes/visual/` 包含 32 个用于 URDF 和 MJCF 渲染与配色的分件。
- `meshes/collision/` 包含 10 个 URDF 碰撞整件。
- `meshes/shared/` 包含 4 个由 URDF 渲染和 MuJoCo 碰撞共用的夹指滑块、限位块网格。
- `meshes/mujoco_collision/` 包含 9 个生成的碰撞 XML 文件和 6 个存档指垫 STL。场景沿用前、后段 STL，中段由 XML 细分。
- URDF 使用 `../meshes/...` 相对路径，不依赖 ROS package URI，复制整个 `DM/` 目录即可使用。
- ROS 2 运行时模型仍位于 `reBotArm_ros2_DM/src/rebotarm_bringup/description/`，两处模型更新后应同步核对。

例如，从仓库根目录加载：

```python
from pathlib import Path

urdf_path = Path("Rebot_Arm_description/DM/urdf/ReBot_Arm_DM.urdf")
```

## MJCF / MuJoCo

完整模型和场景 XML 位于 [`mjcf/`](mjcf/)。复制整个机械臂目录即可保留网格相对路径。模型选择、加载和校验方法见上一级 [MuJoCo 说明](../README_zh.md#mujoco)，来源提交与哈希见 [`../source.json`](../source.json)。现有数字孪生运行工程保持原样。

### 碰撞与工具坐标系

彩色版和单色 STL 版用 251 个凸包覆盖底座及六根活动连杆，另有 25 个掌部凸包。每根夹指有四段指垫、滑块、限位块和齿条，共 7 个碰撞体。地面和桌面均参与碰撞。固定底座和 link1 共用 J1 安装面，两者之间排除接触。彩色版沿用双指间的接触排除和 0.15 mm 指垫裕量。单色 STL 版的指垫在零位相接，裕量保持为零，通过提高 `ccd_tolerance` 的求解精度来分辨接缝处的接触。各连杆的质量、质心和完整惯量张量与 URDF 一致。

| 站点 | 在 `end_link` 中的 X 坐标 | 用途 |
| --- | ---: | --- |
| `tcp` | 0 mm | 指尖处的 URDF 末端坐标系 |
| `grasp_center` | −32 mm | 抓取测试中 50 mm 方块的中心 |
| `tcp_legacy` | −105 mm | 原 `tcp` 在掌内的位置 |

三个站点的方向均与 `end_link` 相同，Y、Z 坐标均为零。沿用旧目标位姿时，可改用 `tcp_legacy`，也可将旧目标沿自身 X 轴正方向平移 105 mm 后再使用 `tcp`。抓取点只针对示例方块。另两个基础几何示例沿用各自的模型。

标称开口可用 `finger_left` 减去 `finger_right` 的滑块位置计算，单位为米。MuJoCo 3.8.1 的 `mj_geomDistance` 偶尔会对已分离的网格返回零。回归测试通过实际顶点与接触列表核对整个行程。

在 `Rebot_Arm_description/` 下运行以下可选检查。重建工具依赖 NumPy 和 SciPy，表面比对依赖 MuJoCo 和 python-fcl。检查结果分别列出凸包提前接触和三角网格相交漏检。

```bash
python3 tools/build_dm_contacts.py --check
python3 tools/check_dm_contacts.py --samples 20000 --seed 31337
```

## 齿轮齿条联动

![MuJoCo 剖视图，白色指针标示 DM 小齿轮的转角](images/dm-pinion.gif)

彩色版、单色 STL 版和 URDF 使用相同的 16 齿传动结构。单指行程为 0–50 mm。当 `finger_left` 移动 `s` 米时，`finger_right` 移动 `-s` 米，小齿轮绕 −X 轴旋转 `118.110641345 * s` 弧度。转子和轴端紧固件随齿轮转动。

URDF 通过 `mimic` 实现联动，MuJoCo 通过两个等式约束实现联动。新增的 `pinion_joint` 是从动关节。建议按名称访问关节。直接设置位姿时，在 `mj_forward` 前写入三个坐标。以下示例从仓库根目录运行，将标称总开口设为 50 mm。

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

URDF、彩色版和单色 STL 版的**夹爪总质量均为 500 g**。掌部含齿轮共 388.2 g，左右夹指各 55.9 g。三个模型的质心和完整惯量张量一致，可用 [`verify_models.py`](../tools/verify_models.py) 校验。

用 Pinocchio 做动力学计算时，可用 `pin.buildReducedModel` 锁定零质量从动关节，或将 DM 的 URDF 路径传给 [`load_robot_model`](../RS/tools/pinocchio_model.py)，保留机械臂六轴和两侧滑块。

安装 NumPy 和 SciPy 后，在 `Rebot_Arm_description/` 运行 `python3 tools/build_dm_gripper.py --check`，可校验掌部分件及两侧交叉齿条。重建时使用包内网格和 `RS/tools/` 中的共用齿形算法。
