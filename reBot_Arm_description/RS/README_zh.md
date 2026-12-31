# B601-RS 机械臂模型

[简体中文](README_zh.md) · [English](README.md) · [URDF](urdf/reBot_Arm_RS.urdf) · [MuJoCo 整臂](mjcf/rs_arm.xml) · [抓取场景](mjcf/rs_grasp_scene.xml) · [来源与许可](THIRD_PARTY_MODELS.md)

![B601-RS 默认夹爪和桌面抓取场景](images/rs-step.png)

标准本体与抓取场景只需 `RS/` 目录。URDF 和 MJCF 共用 42 个机械臂显示网格。四款腕部相机均为选配件，加载标准模型无需 ROS 或 CAD 工具。

| 要做什么 | 打开哪个文件 | 关键点 |
| --- | --- | --- |
| 在 MuJoCo 中看整臂 | [mjcf/rs_arm.xml](mjcf/rs_arm.xml) | 7 路驱动，默认不带腕部相机 |
| 试夹取、接触与释放 | [mjcf/rs_grasp_scene.xml](mjcf/rs_grasp_scene.xml) | 引用同一份整臂，增加桌面、物块和俯视相机 |
| 用于 RViz、MoveIt 或网页 | [urdf/reBot_Arm_RS.urdf](urdf/reBot_Arm_RS.urdf) | 40 个显示网格也用作表面碰撞。保留网格相对路径与大小写 |
| 计算正解和动力学 | [../tools/pinocchio_model.py](../tools/pinocchio_model.py) | 六轴加两指，`nq = nv = 8` |
| 切换腕部相机 | [../tools/wrist_cameras.py](../tools/wrist_cameras.py) | 联动切换外观、碰撞体和 `wrist_rgb` 光学位姿 |

## 快速试用

在 `reBot_Arm_description/` 目录运行 `python3 -m pip install mujoco numpy`，然后用下面的示例检查 50 mm 总开口和小齿轮。直接加载 XML 时，MuJoCo 查看器也可以打开上表中的两个场景。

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

在 `reBot_Arm_description/` 下执行 `python -m tools.wrist_cameras RS/mjcf/rs_grasp_scene.xml d435i` 可选装 D435i。也可以用 [Python 接口](../Camera/README.md#mount-a-camera)切换 `d405`、`d435i`、`gemini2`、`uvc32`。DigitalTwin_RS 默认不装腕部相机。按 `C` 或使用相机选择窗口可装配、更换和卸下腕部相机。

## 关节坐标与限位

[官方 STEP](https://github.com/Seeed-Projects/reBot-DevArm/blob/a5dc7d8b2c822d90ede0bb0dd4796822a998216d/hardware/reBot_B601_RS/reBot_B601_RS_v1.0_20260625.step) 的底板孔组中心定义基座 XY 原点。J1 轴通过 `(0, 0, 75) mm`，沿 −Z 旋转。旧版轴心偏离电机中心约 1.045 mm。新版同步换算了 `link1` 质心、J2 原点和局部网格，保留实测质量与质心处惯量。J2 至 J6 使用校正后的装配尺寸和高精度旋转。J2、J3 的下限在两种格式中均为 0 rad。

官方 v1.0 STEP 中，`link2` 在 STEP 负 Z 侧的金属板 `2-LINK-2_3` 装反，四个安装孔比螺钉轴线低 11 mm。[生成脚本](../tools/rs_geometry.py) 在分色和碰撞分片前识别这个偏差，绕经过 J2、J3 孔心连线中点的 STEP Z 向轴旋转该板 180°。打印件和对侧板保持原位。已修正的 STEP 会跳过这一步。[回归测试](../tests/test_rs_joint_frames.py) 核对两侧孔位以及折边、打印件和碰撞体的高度。

- 六轴零位的 TCP 在基座坐标系中为 `(301.710, 0, 217.746134) mm`。旧版按基座坐标保存的抓取点和手眼标定建议复核，尤其是大角度转动 J1 的任务。
- URDF 总质量为 6.5503 kg。单指 55.9 g，由 43.9 g 金属件和 12.0 g 打印件组成。MuJoCo 将原有的 1 g 数值代理质量均分给联动滑块和齿轮。
- 支持 `mimic` 的显示端可直接跟随小齿轮。做动力学计算时，安装 Pinocchio 后调用 [`load_robot_model()`](../tools/pinocchio_model.py)，保留 8 个独立坐标。零质量的 `pinion_joint` 没有独立控制通道。

## 夹爪和接触

![16 齿小齿轮带动两根反向齿条，黑点标示旋转相位](images/rs-pinion.gif)

每侧夹指行程 0–50 mm，总开口按 0–100 mm 表示。URDF 的 `pinion_joint` 跟随 `gripper_joint1`。MJCF 通过 `rack_pinion` 跟随 `joint_left`。物理仿真由约束带动齿轮，直接写入位姿时用上面的 `Pinion.sync`。

**小齿轮几何角和电机反馈角分开使用。** STEP 中的 16 齿小齿轮按约 3.324841 mm 齿距计算，单指移动 50 mm 时转动约 5.906 rad。RS 数字孪生控制端暂沿用 100 mm 对应 5 rad 的电机映射，实际净开口与电机角度的关系仍待测量。

| MuJoCo 接触部位 | 凸包数量 | 几何文件 |
| --- | ---: | --- |
| 底座和六段连杆 | 379 | [arm.xml](meshes/collision/arm.xml) |
| 掌座、两指和齿条 | 113 | [gripper.xml](meshes/collision/gripper.xml) |
| 选配相机及支架 | 120 | [cameras.xml](../Camera/meshes/collision/cameras.xml)，按型号启用 25 / 38 / 38 / 19 个 |

[查看夹爪碰撞体](images/rs-gripper-contacts.png) · [查看腕部相机碰撞体](images/rs-wrist-contacts.png)

D435i 和 Gemini 2 共用支架网格。[FCL 扫描工具](../tools/check_rs_contacts.py)按部件对比较 MuJoCo 凸包接触与显示网格的三角面相交结果。

| 静态样本 | 部件对比次数 | 仅凸包接触 | 仅三角面相交 |
| --- | ---: | ---: | ---: |
| 用于调整和回归的 22,500 组姿态 | 1,327,500 | 0 | 0 |
| J3 卡箍复核的 10,000 组姿态 | 590,000 | 11 | 0 |

**J3 卡箍**　按 STEP 的 R1 圆角细分耳片根部后，原误报姿态下底板与卡箍的间隙约为 0.155 mm。将 J3 减小 0.001 rad，[回归测试](../tests/test_rs_arm_contacts.py)仍能检出真实接触。

剩余 11 对差异分布在 10 个还有其他部件相交的姿态中。四款相机分别复核后，整臂自碰撞判断一致。静态三角面测试不覆盖完全包容、连续运动或实物公差。

安装 `python-fcl`、`mujoco` 和 `numpy` 后，在 `reBot_Arm_description/` 目录执行 `python3 tools/check_rs_contacts.py --tools --seed 1227016 --samples 10000` 可复核第二批样本。

## 更新与校验

<details>
<summary><strong>模型生成和加载路径</strong></summary>

```mermaid
flowchart TD
    S[官方 STEP 装配树] --> G[分色与碰撞分片]
    U[上游 URDF 与导出记录] --> P[rs_model.json 关节与惯量]
    S -.->|核对轴心| P
    P --> G
    G --> V[42 个显示网格]
    G --> C[机械臂与夹爪凸包]
    P --> A[URDF]
    P --> B[MJCF]
    V --> A
    V --> B
    C --> B
    W[选配相机与支架] -.-> M
    A --> R[RViz / MoveIt / Pinocchio]
    B --> M[MuJoCo 整臂与抓取场景]
```

</details>

`config/rs_model.json` 保存关节、惯量和配色，`config/rs_step.json` 保存装配实例、分片、齿距与 STEP 摘要。两个导出器直接读取共享参数。原始 [SolidWorks CSV](urdf/reBot_Arm_RS.csv) 保留上游坐标，导入旧 URDF 时用于识别需要换算的字段。

从 `reBot_Arm_description/` 目录执行。第一条命令只使用 Python 标准库。

```bash
python3 tools/build_rs_finishes.py --check
python3 -m pip install mujoco numpy scipy pytest
python3 -m pytest -q tests
```

以下两项需要开发依赖。`--check` 只比较输出，去掉它才会写入文件。更改关节坐标系后要用 STEP 重建局部网格。

```bash
python3 -m pip install cadquery-ocp-novtk==8.0.1.1.0 numpy scipy pycollada
python3 tools/build_rs_finishes.py ../hardware/reBot_B601_RS/reBot_B601_RS_v1.0_20260625.step --check
python3 tools/build_wrist_cameras.py --check
```

相机参数见 [Camera/config/wrist_cameras.json](../Camera/config/wrist_cameras.json)。抓取场景与 RS 数字孪生共用 70° 的俯视视场角、椭圆摩擦锥和三个抓取物的接触参数。使用选配相机时同步更新 `RS/` 和 `Camera/`，按关节名称访问状态。
