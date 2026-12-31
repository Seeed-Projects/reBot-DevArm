# reBot Arm DM 机械描述包

<p align="center">
  <strong>
    <a href="./README_zh.md">简体中文</a> &nbsp;|&nbsp;
    <a href="./README.md">English</a>
  </strong>
</p>

默认本体和抓取场景只需 `DM/` 目录。[腕部相机](../Camera/README.md)为选配件。两款型号的加载方法见[总览](../README_zh.md)。

| 目录 | 内容 |
| --- | --- |
| `config/` | DM v1.1 STEP 文件校验值和浮雕分件参数 |
| `urdf/` | [机械臂和夹爪](urdf/reBot_Arm_DM.urdf)，网格相对路径为 `../meshes/` |
| `mjcf/` | 彩色整臂和抓取场景 |
| `meshes/visual/` | URDF 和 MJCF 共用的 45 个显示分件 |
| `meshes/collision/` | URDF 整件、指垫网格、MuJoCo 的 `arm.xml` 和 `gripper.xml` |
| `images/`、`licenses/` | 装配预览和来源许可 |

在 `reBot_Arm_description/` 中可直接读取 URDF。

```python
from pathlib import Path

urdf_path = Path("DM/urdf/reBot_Arm_DM.urdf")
```

## 外观与重建

DM 沿用自己的机械结构，按官方 [B601-DM v1.1 STEP](https://github.com/Seeed-Projects/reBot-DevArm/blob/a5dc7d8b2c822d90ede0bb0dd4796822a998216d/hardware/reBot_B601_DM/reBot_B601_DM_v1.1_20260625.step) 的装配层级划分零件。45 个显示网格由 URDF 和 MuJoCo 共用。两侧的 seeed studio 字标和斜纹按原厂几何分色。夹指为哑黑，滑块为石墨灰，导轨和齿条为银色，齿轮与紧固件为钢色，转子为电机黑，导轨支架为黄绿色。

如需从 STEP 再导出显示网格，在 `reBot_Arm_description/` 下执行 `python tools/build_dm_visuals.py ../hardware/reBot_B601_DM/reBot_B601_DM_v1.1_20260625.step`。导出器复用 RS 的 STEP 读取器，需要 NumPy、SciPy 和 cadquery-ocp-novtk。运行已导出的模型无需 CAD 依赖，夹指接触和齿轮相位沿用原来的独立网格。

## MJCF / MuJoCo

| 入口 | 用途 | `nq / nv / nu` |
| --- | --- | --- |
| [`dm_arm.xml`](mjcf/dm_arm.xml) | 彩色机械臂、夹爪和七路电机，适合正运动学与自定义场景 | 9 / 9 / 7 |
| [`dm_grasp_scene.xml`](mjcf/dm_grasp_scene.xml) | 引用本体，加入地面、桌面、三个物体、IK 目标和 `overhead_rgb`，供 DigitalTwin_DM 默认加载 | 30 / 27 / 7 |

本体直接写入 URDF 中 13 个材质定义的颜色，独立查看器和 DigitalTwin_DM 使用相同配色。保留 `DM/` 内部网格和碰撞文件的相对路径。原来直接加载彩色整场景的脚本请改用 `dm_grasp_scene.xml`。抓取场景保留了原来的状态顺序，三个物体在前，机械臂在后。本体入口不含自由物体，不能直接复用整场景的状态数组。加载和校验方法见[上一级说明](../README_zh.md#mujoco)，来源与哈希见 [`source.json`](../source.json)。

### 腕部相机

直接打开两个 XML 时均不加载腕部相机。在仓库根目录执行 `python -m tools.wrist_cameras DM/mjcf/dm_arm.xml d405` 即可在 `end_link` 上安装 D405。[相机加载工具](../Camera/README.md#mount-a-camera)也支持抓取场景和柔性夹爪。

DigitalTwin_DM 启动时单独加入下列四个光学视角，保持原有机身外观、质量和碰撞参数。

| 相机 | MuJoCo 相机名 |
| --- | --- |
| RealSense D405 | `wrist_rgb` |
| RealSense D435i | `wrist_d435i_rgb` |
| Orbbec Gemini 2 | `wrist_gemini2_rgb` |
| 32×32 UVC ET-S231 | `wrist_uvc32_rgb` |

在 DigitalTwin_DM 中用 `renderer.update_scene(data, camera="wrist_rgb")` 选择视角。抓取场景始终保留固定的 `overhead_rgb` 俯视相机。

### 七路电机控制

`dm_arm.xml` 定义夹爪传动和七路 `motor` 执行器。两个入口均为 `model.nu == 7`，通道名称和顺序与 RS 一致。

| 输入 | 电机 | DM 仿真控制范围 |
| --- | --- | --- |
| `data.ctrl[0:3]` | `joint1_motor` 至 `joint3_motor` | 各 ±27 N·m |
| `data.ctrl[3:6]` | `joint4_motor` 至 `joint6_motor` | 各 ±7 N·m |
| `data.ctrl[6]` | `joint7_motor` | ±64 N，正值张开，负值闭合 |

第七路通过固定肌腱驱动原有滑块。输入 `F` 时，`finger_left` 受力 `F/2`，`finger_right` 受力 `-F/2`，小齿轮仍然从动。例如下面的命令向两指各施加 10 N 的闭合驱动力。零力矩不会让机械臂自动保持姿态。

```python
import mujoco as mj

model = mj.MjModel.from_xml_path("DM/mjcf/dm_grasp_scene.xml")
data = mj.MjData(model)
data.ctrl[:] = [0, 0, 0, 0, 0, 0, -20]
mj.mj_step(model, data)
```

**沿用外部施力时**，保持 `data.ctrl[:] = 0`。通过关节名写入，例如 `data.joint("joint1").qfrc_applied[0] = 1.0`。抓取场景中，物块的自由关节排在机械臂之前，`qfrc_applied[:6]` 会作用于物块。两种输入的力会相加，切换时请清零同一关节上原来的输入。电机限幅只约束 `ctrl`，外部控制器需自行限制力矩和单指驱动力。两种模式都要在控制器中将单指目标速度限制在 0.024 m/s 以内。

### 碰撞与工具坐标系

本体用 251 个凸包覆盖底座及六根活动连杆，另有 25 个掌部凸包。每根夹指有四段指垫、滑块、限位块和齿条，共 7 个碰撞体。抓取场景中的地面和桌面均参与碰撞。固定底座和 link1 共用 J1 安装面，两者之间排除接触。双指之间排除接触，指垫裕量为 0.15 mm。各连杆的质量、质心和完整惯量张量与 URDF 一致。

| 站点 | 在 `end_link` 中的 X 坐标 | 用途 |
| --- | ---: | --- |
| `tcp` | 0 mm | 指尖处的 URDF 末端坐标系 |
| `grasp_center` | −32 mm | 抓取测试中 50 mm 方块的中心 |
| `tcp_legacy` | −105 mm | 原 `tcp` 在掌内的位置 |

三个站点的方向均与 `end_link` 相同，Y、Z 坐标均为零。沿用旧目标位姿时，可改用 `tcp_legacy`，也可将旧目标沿自身 X 轴正方向平移 105 mm 后再使用 `tcp`。抓取点只针对示例方块。

标称开口可用 `finger_left` 减去 `finger_right` 的滑块位置计算，单位为米。MuJoCo 3.8.1 的 `mj_geomDistance` 偶尔会对已分离的网格返回零。回归测试通过实际顶点与接触列表核对整个行程。

在 `reBot_Arm_description/` 下运行以下可选检查。重建工具依赖 NumPy 和 SciPy，表面比对依赖 MuJoCo 和 python-fcl。检查结果分别列出凸包提前接触和三角网格相交漏检。

```bash
python3 tools/build_dm_contacts.py --check
python3 tools/check_dm_contacts.py --samples 20000 --seed 31337
```

## 齿轮齿条联动

![MuJoCo 剖视图，白色指针标示 DM 小齿轮的转角](images/dm-pinion.gif)

本体和 URDF 使用相同的 16 齿传动结构。单指行程为 0–50 mm。当 `finger_left` 移动 `s` 米时，`finger_right` 移动 `-s` 米，小齿轮绕 −X 轴旋转 `118.110641345 * s` 弧度。转子和轴端紧固件随齿轮转动。

URDF 通过 `mimic` 实现联动，MuJoCo 通过两个等式约束实现联动。新增的 `pinion_joint` 是从动关节。建议按名称访问关节。直接设置位姿时，在 `mj_forward` 前写入三个坐标。以下示例从仓库根目录运行，将标称总开口设为 50 mm。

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

URDF 和MJCF的**夹爪总质量均为 500 g**。掌部含齿轮共 388.2 g，左右夹指各 55.9 g。两者的质心和完整惯量张量一致，可用 [`verify_models.py`](../tools/verify_models.py) 校验。

用 Pinocchio 做动力学计算时，可用 `pin.buildReducedModel` 锁定零质量从动关节，或将 DM 的 URDF 路径传给 [`load_robot_model`](../tools/pinocchio_model.py)，保留机械臂六轴和两侧滑块。

安装 NumPy 和 SciPy 后，在 `reBot_Arm_description/` 运行 `python3 tools/build_dm_gripper.py --check`，可校验掌部分件及两侧交叉齿条。重建时使用包内网格和 `tools/gripper_geometry.py` 中的共用齿形算法。
