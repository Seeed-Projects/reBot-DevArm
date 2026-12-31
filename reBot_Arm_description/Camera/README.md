# B601 wrist cameras · 通用腕部相机

This directory provides 32×32 UVC, RealSense D405, RealSense D435i and Orbbec Gemini 2 camera assemblies shared by B601-RS and B601-DM. Both arms share the camera bodies, brackets and meshes and can reuse the same camera assembly URDFs after aligning their wrist mounting reference frames. The assets include mounting poses, screw reference frames and optical frames and match the tested version in `reBot_Arm_DigitalTwin_RS`.

本目录提供 B601-RS 与 B601-DM 通用的 32×32 UVC、RealSense D405、RealSense D435i 和 Orbbec Gemini 2 四套相机装配资源。两款机械臂共用相机本体、支架及网格，可复用同一套相机装配 URDF；接入各自机械臂时需对齐腕部安装参考系。资源包含安装位置、安装螺钉参考系及光学坐标系，与 `reBot_Arm_DigitalTwin_RS` 中已验证的版本一致。

<a id="mount-a-camera"></a>
## Mount a camera · 选装腕部相机

Direct URDF and MJCF loading leaves the wrist empty. The grasp scenes retain `overhead_rgb`. The same [loader](../tools/wrist_cameras.py) works with standard and soft grippers on either arm. Run from the repository root with MuJoCo installed.

直接打开 URDF 或 MJCF 时默认不带腕部相机。抓取场景保留 `overhead_rgb`。两款机械臂的标准和柔性夹爪均可选装。安装 MuJoCo 后，在仓库根目录任选一条命令预览。

```bash
python -m tools.wrist_cameras DM/mjcf/dm_arm.xml d405
python -m tools.wrist_cameras RS/mjcf/rs_grasp_scene.xml d435i
```

```python
import mujoco as mj
from tools.wrist_cameras import WristCameraAssemblies

path = "DM/mjcf/dm_grasp_scene.xml"
cameras = WristCameraAssemblies.load(path, "d405")
model = cameras.model
data = mj.MjData(model)
cameras.select("gemini2")
mj.mj_forward(model, data)
print(model.camera("wrist_rgb").fovy)
```

Use `d405`, `d435i`, `gemini2` or `uvc32`. The loader attaches the assembly at the TCP and switches visible geometry, contact hulls and `wrist_rgb` together. Call `mj_forward` after a switch before rendering. Load the original XML directly to return to the bare arm. The loader leaves files on disk unchanged.

可选 `d405`、`d435i`、`gemini2` 或 `uvc32`。加载器在 TCP 所在的掌座上安装相机，同步切换机身、支架、碰撞和 `wrist_rgb` 视角。切换后先调用 `mj_forward` 再渲染。选装只影响当前内存中的模型，重新打开原 XML 即可恢复裸机。

## Cameras and mounts · 相机与支架

![三种支架及 UVC 板卡正反面 / Three bracket designs and both sides of the UVC module](images/wrist-mounts.png)

[四款相机的同角度改造前后对比 / Before and after, from matching viewpoints](images/wrist-camera-comparison.png)

支架沿用原装配的安装面和孔位。数字孪生网页模拟黑色 PLA 的打印层纹。四颗十字沉头螺钉位于腕部夹座两侧。D405 和 D435i / Gemini 2 的相机座背面各有两颗内六角螺钉，原网格缺失的沉孔斜面按孔缘补齐。UVC 板卡从正面四角固定。

The original mount poses and hole patterns are preserved. The DigitalTwin web viewer adds fine print layers to the black PLA. Four cross-recessed screws secure each wrist clamp. The D405 and D435i / Gemini 2 cradles have two rear socket heads each. The missing chamfer in each imported cradle is reconstructed from its open edges. The UVC board fastens at its four front corners.

[camera_visuals.py](../tools/camera_visuals.py) 生成前窗、镜组、螺钉、沉孔补面和板载元件。新增网格只用于显示，不增加质量或碰撞体。网页与 MuJoCo 共用镜片、前窗和丝印贴图。支架与机身保留上游装配关系，D405 外壳背部与托架内部仍有局部重叠。请以实物复核加工和装配间隙。

[camera_visuals.py](../tools/camera_visuals.py) builds the windows, optics, fasteners, chamfers and board components. These additions carry no mass or contact geometry. The browser and MuJoCo share textures for the lenses, front windows and silkscreen. The original assembly poses retain some internal overlap between the rear of the D405 housing and its cradle. Check physical clearances before fabrication.

## MuJoCo assembly previews · 装配预览

以下四张 MuJoCo 仿真截图以 B601-RS 为展示平台，展示 RS、DM 共用的四款相机及支架装配。

These four MuJoCo simulation screenshots use B601-RS to illustrate the camera and bracket assemblies shared by RS and DM.

### UVC 32×32 · ET-S231

![32×32 UVC：MuJoCo 腕部相机装配截图 / MuJoCo wrist camera assembly](images/uvc32-mujoco.png)

UVC 表示 USB 视频设备类别，32×32 mm 指去掉工艺边后的板卡尺寸。[Seeed 的 UVC 支架](https://www.seeedstudio.com/reBot-UVC-32x32-Wrist-camera-bracket-kit-p-7043.html) 兼容多款相机。本项目按 [B601 配件表](../README_zh.md) 列出的 [ET-S231 120°](https://www.seeedstudio.com/ET-S231-120-USB-Camera-p-6683.html) 建模，切换标识仍为 `uvc32`。

按 [ET-S231 尺寸图](https://media-cdn.seeedstudio.com/media/wysiwyg/111-photo/S231.hard.png)，板卡为 32×32×1.6 mm，孔中心距 28×28 mm，板上通孔直径 2.2 mm。官方 `UVC32_mount.step` 给出相同的孔距和直径 1.9 mm 的支架底孔。相机外观包括方形镜座、M12 镜筒、调焦环和背面四针接口。镜筒轮廓和元件布局根据照片近似还原，未装防尘盖和外接线缆。见 [UVC 装配 URDF](urdf/uvc32.urdf)。

UVC identifies a USB video device class. The 32×32 mm size refers to the board after removal of its breakaway rails. The bracket supports several cameras. The `uvc32` visual follows the ET-S231 120° shown in the B601 parts list. The drawing specifies a 1.6 mm board and 2.2 mm clearance holes on a 28 mm square. The official bracket CAD has 1.9 mm pilot holes on the same pattern. The square holder, M12 barrel, focus ring, components and rear four-pin header follow product photos. The barrel profile and component placement are approximate. The dust cap and external cable are omitted.

### RealSense D405

![RealSense D405：MuJoCo 腕部相机装配截图 / MuJoCo wrist camera assembly](images/d405-mujoco.png)

D405 相机及 D405 / 305 支架。装配描述：[`urdf/d405.urdf`](urdf/d405.urdf)。

D405 camera with the D405 / 305 bracket. Assembly description: [`urdf/d405.urdf`](urdf/d405.urdf).

### RealSense D435i

![RealSense D435i：MuJoCo 腕部相机装配截图 / MuJoCo wrist camera assembly](images/d435i-mujoco.png)

D435i 相机及 D435 / Gemini 2 支架。装配描述：[`urdf/d435i.urdf`](urdf/d435i.urdf)。

D435i camera with the D435 / Gemini 2 bracket. Assembly description: [`urdf/d435i.urdf`](urdf/d435i.urdf).

### Orbbec Gemini 2

![Orbbec Gemini 2：MuJoCo 腕部相机装配截图 / MuJoCo wrist camera assembly](images/gemini2-mujoco.png)

Gemini 2 相机及 D435 / Gemini 2 支架。装配描述：[`urdf/gemini2.urdf`](urdf/gemini2.urdf)。

Gemini 2 camera with the D435 / Gemini 2 bracket. Assembly description: [`urdf/gemini2.urdf`](urdf/gemini2.urdf).

<a id="camera-files"></a>
## Camera files · 相机目录

```text
Camera/
├── config/
│   └── wrist_cameras.json     Optical poses, fields of view and switchable groups
├── images/                    Assembly previews for the documentation
├── licenses/                  Third-party license texts
├── meshes/
│   ├── collision/             Camera and bracket collision hulls
│   ├── d435i/                 D435i body split into 19 STL parts for MuJoCo
│   ├── details/               Lenses, screws, windows and board components
│   ├── gemini2/               Gemini 2 housing
│   ├── mounts/                Three brackets, including one shared by D435i and Gemini 2
│   ├── realsense/             D405 STL and D435 Collada body for the D435i URDF
│   ├── textured/              OBJ meshes with UV coordinates for MuJoCo
│   └── uvc32/                 UVC board and lens barrel
├── mjcf/
│   ├── assets.xml             Mesh, texture and material definitions
│   ├── geoms.xml              Camera bodies, brackets and contact geometry
│   ├── wrist_rgb.xml          D405 optics for the optional assembly and twin views
│   └── extra_views.xml        Three additional fixed views for DigitalTwin_DM
├── source/                    Original Xacro and CAD files for rebuilding
├── textures/                  Optical coatings, front panels and PCB artwork
├── urdf/                      One mounting assembly per camera
├── .gitattributes             Preserve mesh and source bytes across platforms
├── README.md                  Mounts, optical frames and rebuild instructions
└── source.json                Source revisions and file digests
```

| Consumer / 使用方 | Files loaded / 使用内容 |
| --- | --- |
| Standard models / 标准模型 | Both arms and their grasp scenes load without `Camera/`. 默认本体和抓取场景不读取本目录。 |
| DigitalTwin_DM | [wrist_rgb.xml](mjcf/wrist_rgb.xml) and [extra_views.xml](mjcf/extra_views.xml) provide four fixed optical views. 保留四个固定视角，无相机外壳。 |
| Optional assembly / 选装相机与 DigitalTwin_RS | [assets.xml](mjcf/assets.xml), [geoms.xml](mjcf/geoms.xml), [cameras.xml](meshes/collision/cameras.xml) and [wrist_rgb.xml](mjcf/wrist_rgb.xml) define the assemblies and default view. The [switching configuration](config/wrist_cameras.json) selects one at runtime. 加载机身、支架、碰撞和默认视角，运行时按配置切换。 |
| URDF and web / 网页 | The selected [assembly URDF](urdf/) references meshes and textures. 网页按所选相机读取网格与贴图。 |
| Rebuilding / 重建 | [source/](source/) contains the original mounting CAD and Xacro files. 原始文件供开发工具重新生成模型使用。 |
| Documentation / 说明 | [images/](images/) contains previews. [licenses/](licenses/) and [source.json](source.json) record licensing and provenance. 预览图、许可和来源记录不参与仿真。 |

## Usage · 使用方式

四个 URDF 都以空的 `gripper_end` link 为根，保留相机装配的腕部安装参考系。机械臂本体分别见 [RS URDF](../RS/urdf/reBot_Arm_RS.urdf) 和 [DM URDF](../DM/urdf/reBot_Arm_DM.urdf)。RS 可挂到现有的 `gripper_end` link；本仓库 DM 描述的末端 link 名为 `end_link`，接入时需建立对应的固定安装变换，将相机根参考系对齐到实际安装位置。

All four URDFs use an empty `gripper_end` link as the camera assembly root and wrist mounting reference. Arm descriptions are available in the [RS URDF](../RS/urdf/reBot_Arm_RS.urdf) and [DM URDF](../DM/urdf/reBot_Arm_DM.urdf). RS can attach the camera to its existing `gripper_end` link. The DM description in this repository uses `end_link`; integrate it with a fixed mounting transform that aligns the camera root reference frame with the physical mounting location.

合并到 RS URDF 时，删除相机描述中作为占位的空 `gripper_end` link，再合入其余 link、joint 和 material，避免重复定义。合并到 DM URDF 时，可保留相机根参考 link，并用固定 joint 连接到 `end_link`，在该 joint 中设置安装参考系变换。合并到其他目录时，需要同步调整网格路径。

When merging into the RS URDF, remove the empty placeholder `gripper_end` link from the camera description, then merge the remaining links, joints and materials without duplicate definitions. For the DM URDF, retain the camera root reference link and connect it to `end_link` with a fixed joint specifying the mounting reference transform. Update mesh paths if the merged file is stored in another directory.

网格和贴图路径相对于 `urdf/` 目录，复制时请保留整个 `Camera/` 目录。ROS / RViz 使用时，可将路径转换为所在 ROS package 的 `package://` URI，并安装所有资源。D435i 使用 D435 的 Collada（`.dae`）外壳，加载器需要支持该格式。

Mesh and texture paths are relative to the `urdf/` directory, so copy the entire `Camera/` directory. For ROS / RViz, convert paths to `package://` URIs for the destination ROS package and install all assets. D435i uses the D435 Collada (`.dae`) body mesh, which requires Collada support in the loader.

加载已生成的 URDF 不需要厂家描述包、Xacro 或联网。四套描述共用部分 link 名称，使用时选择其中一套。

Loading the generated URDFs requires no vendor description packages, Xacro or network access. Select one assembly at a time because the descriptions share some link names.

## Mounting Parameters · 安装参数

D405、D435i、Gemini 2 保留上游装配 Xacro 的值，UVC 参数由 CAD 安装接口生成。XYZ 单位为米，RPY 单位为弧度。支架坐标相对于相机装配的 `gripper_end` 根参考系，相机坐标相对于支架 link；D405、D435i 的相机位置指底部安装螺钉参考系，Gemini 2 的相机位置指 `camera_link`。

D405, D435i and Gemini 2 values are preserved from upstream assembly Xacros; UVC parameters are derived from the CAD mounting interfaces. XYZ is in metres and RPY is in radians. Bracket poses are relative to the camera assembly’s `gripper_end` root reference frame; camera poses are relative to the bracket link. D405 and D435i camera poses refer to their bottom mounting screw frames, while the Gemini 2 pose refers to `camera_link`.

| 型号 / Model | 支架 / Bracket XYZ | 支架 / Bracket RPY | 相机 / Camera XYZ | 相机 / Camera RPY |
| --- | --- | --- | --- | --- |
| 32×32 UVC | -0.09405919 -0.00025356929 0.029971822 | 1.5827 0.0024 1.5515 | 1.4555e-06 0.075070257 -0.027403049 | -0.60145586 0 3.1415927 |
| D405 | -0.1201 0.0003 0.0507 | 1.5827 0.0024 1.5515 | -0.0003 0.0443 -0.0093 | -0.0225 -1.0448 -1.5460 |
| D435i | -0.1201 0.0003 0.0450 | 1.5827 0.0024 1.5515 | -0.0003 0.0445 -0.0095 | 0.0126 -1.0489 -1.5981 |
| Gemini 2 | -0.1201 0.0003 0.0450 | 1.5827 0.0024 1.5515 | 0.0249 0.0487 0.0090 | 0.0042 -1.0502 -1.5718 |

UVC 支架的 `camera_mount_link` 参考系位于夹持接口中心，相机坐标指相机板背面中心。光学原点保留在板背面向前 9.9 mm 处，四款相机沿用 62.82° 的仿真垂直视场。ET-S231 商品页的 120° 指对角视场。实机应用需单独标定。

The UVC mount frame is at the clamp center. The camera pose refers to the center of the board's back face. Its nominal optical origin remains 9.9 mm forward of that face. All four variants retain a 62.82° simulation vertical field of view. The 120° product specification is diagonal. Calibrate the physical camera separately.

## Sources and Licensing · 来源与许可

| 资源 / Assets | 来源及版本 / Source and Revision | 许可 / License |
| --- | --- | --- |
| 装配 Xacro 和转换后的支架 STL / Assembly Xacros and converted bracket meshes | [`xiehuangbao888/rebot_visual_grasp`](https://github.com/xiehuangbao888/rebot_visual_grasp/tree/dd28d65598deec767cf95fa45521d69b38155833/description), `dd28d65598deec767cf95fa45521d69b38155833` | 包声明 / Package declares Apache-2.0 |
| 支架 CAD 来源 / Bracket CAD provenance | [`Yang-Ci/Camera-Mounts`](https://github.com/Yang-Ci/Camera-Mounts)，注明设计来自 / attributes the designs to Seeed-Projects/reBot-DevArm | CERN-OHL-W-2.0 |
| UVC 支架 CAD 和用于接口对齐的 D435 支架 CAD / UVC bracket CAD and D435 reference clamp CAD | [`Seeed-Projects/reBot-DevArm`](https://github.com/Seeed-Projects/reBot-DevArm/tree/875f274/hardware/camera-mounts/b601-camera-mounts) | CERN-OHL-W-2.0 |
| RealSense Xacro 和相机网格 / RealSense Xacros and camera meshes | [`realsenseai/realsense-ros`](https://github.com/realsenseai/realsense-ros/tree/9215f26e8348ad5922a608b77882a9bfe05940f0/realsense2_description), `9215f26e8348ad5922a608b77882a9bfe05940f0` | Apache-2.0 |
| Gemini 2 Xacro 和网格 / Gemini 2 Xacro and meshes | [`orbbec/OrbbecSDK_ROS2`](https://github.com/orbbec/OrbbecSDK_ROS2/tree/c153462518ad674650bafa4464fda72c27ab797a/orbbec_description), `c153462518ad674650bafa4464fda72c27ab797a` | Apache-2.0 |

前三款相机资源从 [`reBot_Arm_DigitalTwin_RS`](https://github.com/Yang-Ci/reBot_Arm_DigitalTwin_RS/tree/8e153cb248e30ae2f82275f26ec3f94768852784/reBotArm_simulator-RS/public/models/wrist-cameras) 的提交 `8e153cb248e30ae2f82275f26ec3f94768852784` 同步。支架 STL 是 `rebot_visual_grasp` 提供的转换版本。许可文本位于 `licenses/`；`source.json` 记录原始路径、版本、字节数和 SHA-256。上游原始文件按 `assets` 中的哈希保留。UVC 支架网格、板卡、镜头内芯及装配 Xacro 是生成文件，其哈希单独记录于 `generated_assets`；生成脚本采用 Apache-2.0，支架派生几何沿用 CERN-OHL-W-2.0。

The original three camera assemblies were imported from [`reBot_Arm_DigitalTwin_RS`](https://github.com/Yang-Ci/reBot_Arm_DigitalTwin_RS/tree/8e153cb248e30ae2f82275f26ec3f94768852784/reBotArm_simulator-RS/public/models/wrist-cameras) at commit `8e153cb248e30ae2f82275f26ec3f94768852784`. The bracket STLs are the converted versions supplied by `rebot_visual_grasp`. License texts are in `licenses/`; `source.json` records original paths, revisions, byte sizes and SHA-256 hashes. Original upstream files retain the hashes recorded in `assets`. Generated UVC bracket/body meshes and assembly Xacro are recorded separately in `generated_assets`; the generator uses Apache-2.0 and the derived bracket geometry retains CERN-OHL-W-2.0.

四款腕部相机和预览图同步自 [RS DigitalTwin 的相机目录](https://github.com/Yang-Ci/reBot_Arm_DigitalTwin_RS/commit/1bec88decc5bf7e28d5449b03805e5b4f39e6d5b)。

The four camera assemblies and previews follow [RS DigitalTwin at `1bec88d`](https://github.com/Yang-Ci/reBot_Arm_DigitalTwin_RS/commit/1bec88decc5bf7e28d5449b03805e5b4f39e6d5b).

## Regenerate URDFs · 重新生成 URDF

重新生成时需要 Python 的 `xacro` 和 `numpy` 模块。在 `reBot_Arm_description/` 目录执行：

Regeneration requires the Python modules `xacro` and `numpy`. Run from `reBot_Arm_description/`:

```bash
python3 tools/build-wrist-camera-urdfs.py
```

脚本只使用本目录附带的源文件，将上游机械臂 include 替换为空的安装参考 link，展开相机宏，并把网格 package URI 转换为相对路径。

The script uses only the bundled source files. It replaces the upstream arm include with an empty mounting reference link, expands camera macros and converts mesh package URIs to relative paths.

重新生成 UVC 网格和装配源文件时，需额外安装开发依赖 `cadquery==2.5.2`、`numpy`、`scipy`，然后在 `reBot_Arm_description/` 目录执行以下两步。运行仿真或加载 URDF 不需要 CAD 开发依赖。

To regenerate the UVC meshes and assembly source, install the developer dependencies `cadquery==2.5.2`, `numpy` and `scipy`, then run both commands from `reBot_Arm_description/`. Running the simulation or loading URDFs does not require CAD dependencies.

```bash
python3 tools/build-uvc32-assets.py
python3 tools/build-wrist-camera-urdfs.py
```

## Update MuJoCo · 同步 MuJoCo

更新相机 URDF 后，在 `reBot_Arm_description/` 目录执行下方命令。转换工具使用 NumPy、SciPy 和 pycollada。它独立生成[相机资源](mjcf/assets.xml)、[掌座上的几何体](mjcf/geoms.xml)、[碰撞网格](meshes/collision/cameras.xml)和[切换配置](config/wrist_cameras.json)，并导出 D435i 机身的分块 STL 和带纹理坐标的 OBJ。选装时，相机工具在内存中引用这些资源。

After updating the camera URDFs, run the following commands from `reBot_Arm_description/` with NumPy, SciPy and pycollada installed. The converter generates the wrist includes, D435i meshes, textured OBJ files, collision hulls and switch configuration. It leaves the arm XML unchanged.

```bash
python3 tools/build_wrist_cameras.py
python3 tools/build_wrist_cameras.py --check
```

The browser [ColladaLoader](https://github.com/Yang-Ci/reBot_Arm_DigitalTwin_RS/blob/1bec88decc5bf7e28d5449b03805e5b4f39e6d5b/reBotArm_simulator-RS/public/lib/ColladaLoader.js) is from Three.js r128,
MIT; its license is included in `licenses/Three-MIT.txt`.
