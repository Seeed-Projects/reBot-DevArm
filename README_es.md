<div align="center">

# 🦾 reBot Arm Base Series

**El brazo robótico de código abierto para todos los desarrolladores**

<img src="./media/RS5_56.webp" alt="reBot-DevArm Banner" width="1000">

<a href="https://certification.oshwa.org/cn000024.html"><img src="./media/certification-mark-CN000024-wide.png" alt="Certificación OSHWA" width="180"></a>

[![Licencia de hardware: CERN-OHL-W-2.0](https://img.shields.io/badge/License-CERN--OHL--W--2.0--Hardware-green.svg)](./LICENSE)
[![Licencia de software: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0--Software-pink.svg)](./LICENSE)
[![ROS](https://img.shields.io/badge/ROS-Noetic%20%7C%20Humble-orange.svg)](#%EF%B8%8F-hoja-de-ruta)
[![LeRobot](https://img.shields.io/badge/Framework-LeRobot-yellow.svg)](#%EF%B8%8F-hoja-de-ruta)
[![Isaac Sim](https://img.shields.io/badge/Framework-Isaac%20Sim-yellow.svg)](#%EF%B8%8F-hoja-de-ruta)
[![Comercial](https://img.shields.io/badge/Commercial-Contact%20Us-red.svg)](mailto:yaohui.zhu@seeed.cc)

**100% código abierto · IA corpórea · Stack completo de hardware + software**

🌐 [Página de inicio](https://279070161-sketch.github.io/reBot/) · 📚 [Centro de tutoriales](https://wiki.seeedstudio.com/robotics_page/) · ▶ [Demo en línea](https://seeed-projects.github.io/reBot_RS_Sim) · 🤖 [Nuevo: reBot Arm T701 bimanual](https://github.com/Seeed-Projects/reBot-Arm-T701)

[![Discord](https://img.shields.io/discord/1409155673572249672?color=7289DA&label=Discord&logo=discord&logoColor=white)](https://discord.gg/AbGuqJhDpQ)
[![Documentación](https://img.shields.io/badge/Documentation-%F0%9F%93%95-blue)](https://wiki.seeedstudio.com/robotics_page/)

[简体中文](README_zh.md) · [English](README.md) · [日本語](README_JP.md) · [français](README_Fr.md) · [Español](README_es.md)

</div>

---

## 📑 Contenido

- [📖 Introducción](#-introducción)
- [🤖 Conoce el reBot Arm T701 bimanual](#-conoce-el-rebot-arm-t701-bimanual)
- [🛒 Consigue tu reBot Arm](#-consigue-tu-rebot-arm)
- [🚀 Prueba la simulación en línea](#-prueba-la-simulación-en-línea)
- [🗺️ Hoja de ruta](#%EF%B8%8F-hoja-de-ruta)
- [⚙️ Especificaciones de hardware](#%EF%B8%8F-especificaciones-de-hardware)
- [🌟 Proyectos de la comunidad](#-proyectos-de-la-comunidad)
- [🧹 Hardware opcional](#-hardware-opcional)
- [🎓 Ecosistema de robótica integral](#-ecosistema-de-robótica-integral)
- [🙌 Agradecimientos y contribuidores](#-agradecimientos-y-contribuidores)
- [📄 Licencia](#-licencia)
- [☎ Contacto](#-contacto)

---

## 📖 Introducción

**reBot-DevArm** —— **reBot Arm B601-DM** y **reBot Arm B601-RS** —— es un proyecto de brazo robótico dedicado a reducir la barrera de aprendizaje de la IA corpórea (Embodied AI). Creemos en el «verdadero código abierto»: no solo el código, sino todo, liberado sin reservas.

- 🦾 **Dos modelos de brazo** —— Todos los archivos de diseño del **B601-DM (Damiao)** y el **B601-RS (Robstride)**, dos brazos con la misma apariencia.
- 🛠️ **Planos de hardware** —— Archivos fuente de las piezas de chapa metálica y de las piezas impresas en 3D.
- 🔩 **Lista BOM** —— Detallada hasta la especificación y el enlace de compra de cada tornillo.
- 💻 **Software y algoritmos** —— SDK de Python, ROS1/2, Isaac Sim, LeRobot y más.

## 🤖 Conoce el reBot Arm T701 bimanual

<p align="center">
  <a href="https://github.com/Seeed-Projects/reBot-Arm-T701"><img src="https://raw.githubusercontent.com/Seeed-Projects/reBot-Arm-T701/main/media/T701_banner_beta.png" alt="reBot Arm T701 —— plataforma robótica bimanual de código abierto" width="640"></a>
</p>

Tras el B601, la comunidad hizo la siguiente pregunta obvia: «¿Puede tener dos brazos?» El **[reBot Arm T701](https://github.com/Seeed-Projects/reBot-Arm-T701)** es nuestra respuesta —— una plataforma bimanual de código abierto para IA física, aprendizaje robótico y recolección de datos del mundo real, que continúa el legado de código abierto del B601.

- 🦾 **Dos brazos de 7 GDL + pinzas en un solo torso** —— Una mano sujeta, la otra opera.
- 📷 **Listo para visión y cómputo** —— Soportes para cámaras de muñeca RealSense D405, cámara de cabeza D435 y Jetson Orin.
- 🔓 **La misma promesa de código abierto** —— CAD, BOM, SDK y tutoriales, publicados paso a paso.

> 🧪 El T701 está en **vista previa beta** y se publica de forma abierta. ⭐ **[Dale una estrella al repositorio del T701 y síguelo](https://github.com/Seeed-Projects/reBot-Arm-T701)** para no perderte ningún lanzamiento.

## 🛒 Consigue tu reBot Arm

| Modelo | Tienda oficial | Otros canales |
| :--- | :--- | :--- |
| **reBot Arm B601-DM** | [SeeedStudio Bazaar](https://www.seeedstudio.com/reBot-Arm-B601-DM-Assembled-Kit-with-Power-Supply-Bundle.html) | [Amazon](https://www.amazon.com/dp/B0H2TWVFSW) · [AliExpress](https://de.aliexpress.com/item/1005012108314029.html) |
| **reBot Arm B601-RS** | [SeeedStudio Bazaar](https://www.seeedstudio.com/reBot-Arm-B601-RS-Bundle-p-6898.html) | [AliExpress](https://www.aliexpress.us/item/3256812343811970.html?gatewayAdapt=deu2usa4itemAdapt) |

### Opciones de kit B601-DM

Hay cinco opciones de kit disponibles en [SeeedStudio.com](https://www.seeedstudio.com/reBot-Arm-B601-DM-Bundle.html):

- **[Kit de motores del cuerpo del brazo](https://www.seeedstudio.com/reBot-Arm-B601-DM-Body-Motor-Kit-p-6752.html)** —— Solo motores y mazos de cables.
- **[Kit estructural del cuerpo del brazo](https://www.seeedstudio.com/reBot-Arm-B601-DM-Body-Structure-Kit-p-6753.html)** —— Solo componentes estructurales mecánicos.
- **[Kit completo de pinza (gripper)](https://www.seeedstudio.com/reBot-Arm-B601-DM-Gripper-Kit-p-6751.html)** —— Motores, cableado y estructura de la pinza.
- **[Kit completo](https://www.seeedstudio.com/reBot-Arm-B601-DM-Bundle.html)** —— Cuerpo del brazo y pinza completos.
- **[Brazo robótico premontado](https://www.seeedstudio.com/reBot-Arm-B601-DM-Assembled-Kit-with-Power-Supply-Bundle.html)** —— Totalmente ensamblado, listo para usar.

> 💡 El kit no incluye adaptador de corriente ni abrazaderas en C de serie, ya que puedes alimentarlo con baterías o montarlo sobre una base DIY. Consigue el [kit de adaptador de corriente oficial del B601-DM](https://www.seeedstudio.com/Power-Adapter-Kit-for-reBot-Arm-B601-DM-p-6874.html), compra por separado una [fuente de alimentación](https://www.seeedstudio.com/AC-DC-Power-Adapter-IEC-60320-C14-XT30-Female-24V-4-5A-1200mm-L190-W92-5-H36mm-p-6764.html) y un [cable de alimentación](https://www.seeedstudio.com/reServer-AC-US-p-5052.html), o consulta la solución Mean Well al final de la [BOM](./hardware/reBot_B601_DM/readme.md#about-power-supply).

### Opciones de kit B601-RS

Hay cinco opciones de kit disponibles en [SeeedStudio.com](https://www.seeedstudio.com/reBot-Arm-B601-RS-Disassembly-Kit-Version-with-Power-Supply-Bundle.html):

- **[Kit de motores del cuerpo del brazo](https://www.seeedstudio.com/reBot-Arm-B601-RS-Body-Motor-Kit-p-6867.html)** —— Solo motores y mazos de cables.
- **[Kit estructural del cuerpo del brazo](https://www.seeedstudio.com/reBot-Arm-B601-RS-Body-Structure-Kit-p-6866.html)** —— Solo componentes estructurales mecánicos.
- **[Kit completo de pinza (gripper)](https://www.seeedstudio.com/reBot-Arm-B601-RS-Gripper-Kit-p-6868.html)** —— Motores, cableado y estructura de la pinza.
- **[Kit completo](https://www.seeedstudio.com/reBot-Arm-B601-RS-Disassembly-Kit-Version-with-Power-Supply-Bundle.html)** —— Cuerpo del brazo y pinza completos sin ensamblar.
- **[Brazo robótico premontado](https://www.seeedstudio.com/reBot-Arm-B601-RS-Bundle-p-6898.html)** —— Totalmente ensamblado, listo para usar.

> 💡 Recomendamos la fuente [Mean Well 48V 12.5A](https://www.amazon.com/sspa/click?ie=UTF8&spc=MTo0NzgzODk2NzUxNTQ0NzEyOjE3ODE2MTA2NTU6c3BfYXRmOjIwMDExNjA5NjQwMTc5ODo6MDo6&url=%2FLRS-350-48-Price-Switching-Supply-MeanWell%2Fdp%2FB0BP6S5DYR%2Fref%3Dsr_1_1_sspa%3Fcrid%3D27VPQOWNPN9UG%26dib%3DeyJ2IjoiMSJ9.qK84sGJa4-74kbCEX11MOFBju8sSQUdFsbHw6PNvmaEHnhzjX2T7dyhRNJY01mXxpWk8lccGOwnezxmqLKUjqglX_FI26mrxlvZf0KNiLdJ8QnhKsber4KDoyyLHNxWGV451uHCzZbCDXxM0iYXVnubuVourRaRURlyMorRavuLd2a32kABx-BKqyF5Dfr7dV453ecE6QULFqG-UVLBaBRijbxQGTJ2YiNyXAqn3bkM.Bt5mAPOJNAWGnXCC2mwvjdDdccZd1_0-WRXZpP4mR4M%26dib_tag%3Dse%26keywords%3DLRS-350-48%26qid%3D1781610655%26sprefix%3Dlrs-350-%252Caps%252C331%26sr%3D8-1-spons%26sp_csd%3Dd2lkZ2V0TmFtZT1zcF9hdGY%26psc%3D1) para el modelo RS. Para un rendimiento total, opta por un adaptador de 48V 25A. Para una opción lista para usar, consigue el [kit de adaptador de corriente oficial del B601-RS](https://www.seeedstudio.com/Power-Adapter-Kit-for-reBot-Arm-B601-RS-p-6873.html).

### Accesorios opcionales

Accesorios disponibles en [SeeedStudio.com](https://www.seeedstudio.com):

- **[Kit de adaptador de corriente (B601-DM)](https://www.seeedstudio.com/Power-Adapter-Kit-for-reBot-Arm-B601-DM-p-6874.html)** —— Adaptador de corriente oficial para el modelo DM.
- **[Kit de adaptador de corriente (B601-RS)](https://www.seeedstudio.com/Power-Adapter-Kit-for-reBot-Arm-B601-RS-p-6873.html)** —— Adaptador de corriente oficial para el modelo RS.
- **[Módulo de descarga de potencia (B601-DM)](https://www.seeedstudio.com/Rebotic-Power-Discharge-Module-for-reBot-Arm-B601-DM-p-6988.html)** —— Protección de circuito y paro de emergencia para el modelo DM.
- **[Módulo de descarga (B601-RS)](https://www.seeedstudio.com/Rebotic-Bleeder-Module-for-reBot-Arm-B601-RS-p-6987.html)** —— Protección de circuito y paro de emergencia para el modelo RS.
- **[Pinza blanda (Soft Gripper)](https://www.seeedstudio.com/reBot-Soft-Gripper-p-6989.html)** —— Pinza flexible compatible con ambos modelos.

### Brazo líder (Leader Arm, opcional)

Compra el [Leader Arm](https://www.seeedstudio.com/Star-Arm-102-p-6765.html?qid=P2U7IG_yskyak5m_1776415593315) y una [fuente de 12V 10A](https://www.seeedstudio.com/FY1209900-12V-10A-Power-Adapter-12V-10A-p-6496.html); el adaptador de 12V DC del SO-ARM101 también sirve.

## 🚀 Prueba la simulación en línea

Experimenta el gemelo digital MuJoCo del reBot Arm B601-RS directamente en tu navegador, sin instalación. Alterna entre el brazo estándar y la configuración AGV, controla las articulaciones y el TCP, consulta las cámaras cenital y de muñeca D405, y ejecuta las demos automáticas de recogida y apilado. La primera carga del modelo puede tardar unos instantes; se recomienda Chrome o Edge.

<p align="center">
  <a href="https://seeed-projects.github.io/reBot_RS_Sim"><strong>▶ Iniciar la demo interactiva de reBot Arm</strong></a>
</p>

## 🗺️ Hoja de ruta

Mantenemos y adaptamos continuamente los principales ecosistemas de desarrollo robótico. A continuación, nuestro progreso y plan de lanzamiento.

### reBot Arm B601-DM

| Ecosistema | Estado | Descripción | Documentación |
| :--- | :---: | :--- | :--- |
| Uso básico de motores | ✅ Completado | Control de movimiento y encapsulación de API | [Damiao Technology](https://wiki.seeedstudio.com/cn/damiao_series/) |
| Piezas STEP 3D y BOM | ✅ Completado | Archivos STEP, BOM y precios de referencia | [BOM del reBot Arm B601-DM](./hardware/reBot_B601_DM/readme.md) |
| Pruebas de rendimiento en máquina real | ✅ Completado | Rendimiento en condiciones normales y extremas | [Performance Testing](./hardware/reBot_B601_DM/performance_testing/Performance_Testing.md) |
| Vídeo de montaje | ✅ Completado | Pasos de montaje ultradetallados y vídeo | [Getting Started](https://wiki.seeedstudio.com/rebot_b601_dm_getting_started/) |
| SDK de Python | ✅ Completado | Lectura/escritura y control todo en uno de motores Robstride, Damiao, Mota, Gaoqing, Hexfellow… | [Motorbridge](https://motorbridge.seeedstudio.com) · [Web UI](https://rebot-devarm.w0x7ce.eu/) |
| Integración ROS2 | ✅ Completado | Cinemática, planificación de trayectorias y compensación de gravedad | [Guía ROS2](https://wiki.seeedstudio.com/rebot_arm_b601_dm_ros2_integration/) |
| Integración Pinocchio | ✅ Completado | Cinemática directa/inversa y compensación de gravedad | [Guía Pinocchio](https://wiki.seeedstudio.com/rebot_arm_b601_dm_pinocchio_meshcat/) · [Repositorio](https://github.com/Seeed-Projects/reBotArm_control_py) |
| Simulación Isaac Sim | ✅ Completado | Modelos USD y teleoperación simulada | [Wiki](https://wiki.seeedstudio.com/rebot_arm_b601_dm_isaacsim/) |
| Teleoperación VR | ✅ Completado | Teleoperación bilateral basada en PICO 4 VR | [Repositorio](https://github.com/Eaglewzw/lerobot-teleoperator-rebot-vr) |
| Integración LeRobot | ✅ Completado | Framework de entrenamiento LeRobot de Hugging Face | [Guía LeRobot](https://wiki.seeedstudio.com/rebot_arm_b601_dm_lerobot/) |
| Integración de cámara de profundidad | ✅ Completado | Demo de agarre visual con YOLO y cámara de profundidad | [Demo de agarre](https://wiki.seeedstudio.com/rebot_arm_b601_dm_grasping_demo/) |
| Integración de voz reSpeaker | ✅ Completado | Matriz de 4 micrófonos reSpeaker Flex, control por voz con percepción espacial | [Control por voz](https://wiki.seeedstudio.com/control_rebot_arm_using_voice_with_respeaker_flex/) |
| Últimos algoritmos | ⏳ Planificado | Algoritmos principales actualizados progresivamente | En curso |
| Serie de cursos gratuitos | ⏳ Planificado | Una serie de cursos completamente gratuitos | En curso |

#### Contribuciones de la comunidad

| Ecosistema | Autor | Descripción | Repositorio |
| :--- | :---: | :--- | :--- |
| ROS2 (Humble), integración de terceros, URDF / rebotarm_bringup | [@danieldoradotalaveron-rb](https://github.com/danieldoradotalaveron-rb) | 1. **Monitor pasivo de diagnósticos** (`rebotarm_monitor_ros2`) —— superposición `/diagnostics` para `rqt_robot_monitor`, agregador serial/CAN;<br>2. **Aparcamiento y apagado seguros** —— captura la pose de reposo y retorno lento al apagar o con `/rebotarm/park`;<br>3. **Compensación de gravedad (parada suave)** —— rampa MIT para eliminar golpes y tirones en la transición pos/vel;<br>4. **Teleoperación con gamepad (IK/FK + seguridad)** —— control del efector final por IK, visualización en RViz (solo simulación);<br>5. **TF de la D405 eye-in-hand** —— Xacro bajo `end_link` para visualización RViz y TF. | [rebotarm_monitor_ros2](https://github.com/danieldoradotalaveron-rb/rebotarm_monitor_ros2) · [reBotArmController_ROS2](https://github.com/danieldoradotalaveron-rb/reBotArmController_ROS2) |

### reBot Arm B601-RS

El URDF RS actual utiliza las masas y los centros de masa medidos. La masa total del modelo es de 6,5503 kg. Cada dedo de la pinza pesa 55,9 g y tiene un recorrido de 0 a 50 mm. [Archivo URDF](reBot_Arm_description/RS/urdf/reBot_Arm_RS.urdf) · [Modelos DM y RS · URDF y MuJoCo](reBot_Arm_description/README.md)

| Ecosistema | Estado | Descripción | Documentación |
| :--- | :---: | :--- | :--- |
| Uso básico de motores | ✅ Completado | Control de movimiento y encapsulación de API | [Robstride](https://wiki.seeedstudio.com/cn/robstride_control/) |
| Piezas STEP 3D y BOM | ✅ Completado | Archivos STEP, BOM y precios de referencia | [BOM del reBot Arm B601-RS](./hardware/reBot_B601_RS/README.md) |
| Puesta en marcha | ✅ Completado | Inicio rápido del B601-RS | [Getting Started](https://wiki.seeedstudio.com/rebot_b601_rs_getting_started/) |
| Vídeo de montaje | ✅ Completado | Pasos de montaje ultradetallados y vídeo | [Vídeo de montaje](https://wiki.seeedstudio.com/rebot_b601_rs_getting_started/) |
| ROS2 (Humble) | ✅ Completado | Cinemática, planificación de trayectorias, compensación de gravedad y MoveIt2 | [Guía ROS2](https://wiki.seeedstudio.com/rebot_arm_b601_rs_ros2_integration/) |
| Integración LeRobot | ✅ Completado | Framework de entrenamiento LeRobot de Hugging Face | [Guía LeRobot](https://wiki.seeedstudio.com/rebot_arm_b601_rs_lerobot/) |
| Integración Pinocchio | ✅ Completado | Cinemática directa/inversa y compensación de gravedad | [Guía Pinocchio](https://wiki.seeedstudio.com/rebot_arm_b601_rs_pinocchio_meshcat/) · [Repositorio](https://github.com/Seeed-Projects/reBotArm_control_py) |
| Integración de cámara de profundidad | ✅ Completado | Demo de agarre visual con YOLO y cámara de profundidad | [Demo de agarre](https://wiki.seeedstudio.com/rebot_arm_b601_rs_grasping_demo/) |
| Arquitectura de agente corpóreo | ✅ Completado | Recibe comandos en lenguaje natural (p. ej. «pick up the red block»), planifica y ejecuta el agarre automáticamente | [Diseño](https://wiki.seeedstudio.com/wrc_demo_tutorial/) · [Código fuente](https://github.com/TheMoonAstronaut/wrc.git) |
| Simulación Isaac Sim | ✅ Completado | Modelos USD y teleoperación simulada | [Curso DLI](https://www.seeedstudio.com/sim-to-real-with-seeed-rebot-and-nvidia-isaac) · [Repositorio](https://github.com/Seeed-Projects/reBot-Isaacsim) |
| Últimos algoritmos | ⏳ Planificado | Algoritmos principales actualizados progresivamente | En curso |
| Serie de cursos gratuitos | ⏳ Planificado | Una serie de cursos completamente gratuitos | En curso |

#### Contribuciones de la comunidad

| Ecosistema | Autor | Descripción | Repositorio |
| :--- | :---: | :--- | :--- |
| Teleoperación con iPhone, HEBI Mobile I/O y Meta Quest | [@ammarjmahmood](https://github.com/ammarjmahmood) | Mueve un teléfono o un mando de Quest y la pinza lo sigue, con el mapeo de pose relativa de TidyBot++ (CoRL 2024): app nativa para iPhone con SwiftUI y ARKit, HEBI Mobile I/O, WebXR con passthrough en Quest, controlador MIT a 200 Hz con compensación de gravedad, cinemática inversa sobre el URDF oficial del RS y bloqueos de seguridad. Probado en un B601-RS con un iPhone 16 Pro Max. | [rebot-phone-teleop](https://github.com/ammarjmahmood/rebot-phone-teleop) |
| HMI portátil, Zephyr RTOS / CAN / ROS 2 | [@xiayip](https://github.com/xiayip) | Un terminal portátil para reBot Arm RS con telemetría articular en tiempo real, control de posición por codificador, modos de amortiguación/impedancia, grabación y reproducción de trayectorias guiadas a mano, almacenamiento persistente en Flash y solicitudes de cambio de controlador ROS 2. | [reBot_Arm_HMI](https://github.com/xiayip/reBot_Arm_HMI) · [Vídeo de demostración](https://www.bilibili.com/video/BV1MNnw6gEEe/) |
| Recopilación de datos de LeRobot v3 en Windows | [@ken-ab](https://github.com/ken-ab) | Permite grabar demostraciones mediante guiado manual o teleoperación líder-seguidor con un B601-RS y PCAN-USB. En una interfaz web local se pueden comparar, fotograma a fotograma, las vistas cenital y de muñeca con los ángulos articulares. | [Abai All In Lab](https://github.com/ken-ab/abai-all-in-embodied/tree/main/skills/abai-allin-lab/b601) |

## ⚙️ Especificaciones de hardware

Diseñado para aplicaciones de IA corpórea de sobremesa, equilibrando carga útil y flexibilidad.

| Parámetro | reBot Arm B601-DM | reBot Arm B601-RS |
| :--- | :--- | :--- |
| Carga útil | 1.5 kg | **2.5 kg** |
| Espacio de trabajo recomendado | 70% del alcance del brazo | 70% del alcance del brazo |
| Alcance máximo | 767 mm | **754 mm** |
| Peso | **≈ 4.5 kg** | ≈ 6.7 kg |
| Repetibilidad  | < ±0.2 mm | < ±0.1 mm |
| Grados de libertad | 6 DOF + 1 pinza | 6 DOF + 1 pinza |
| Ecosistemas compatibles | ROS1, ROS2, LeRobot, Pinocchio, Isaac Sim, SDK de Python | ROS1, ROS2, LeRobot, Pinocchio, Isaac Sim, SDK de Python |
| Tensión de alimentación | DC 24V | DC 48V |

## 🌟 Proyectos de la comunidad

**62 proyectos de la comunidad y siguen creciendo** —— ¡un gran agradecimiento a todos los creadores que comparten su trabajo! 🙌

|  |  |  |  |  |
| :---: | :---: | :---: | :---: | :---: |
| <a href="https://www.kaggle.com/competitions/gemma-4-good-hackathon/writeups/new-writeup-1778618527713"><img src="/community/GEM-4.png" height="80" alt="GEM-4"></a><br><sub>[De GEM-4](https://www.kaggle.com/competitions/gemma-4-good-hackathon/writeups/new-writeup-1778618527713)</sub> | <a href="https://x.com/Linyan_Fu/status/2056383947341525180"><img src="/community/from_Linyan.png" height="80" alt="Linyan Fu"></a><br><sub>[De Linyan Fu](https://x.com/Linyan_Fu/status/2056383947341525180) · [Apheth D Almeida](https://x.com/Apheth_DAlmeida/status/2053503164507476096)</sub> | <a href="https://x.com/DhruvDiddi/status/2046605015008383284"><img src="/community/from_Diddi.png" height="80" alt="Dhruv Diddi"></a><br><sub>[De Dhruv Diddi](https://x.com/DhruvDiddi/status/2046605015008383284)</sub> | <a href="https://x.com/ed0henderson/status/2055076839002095743"><img src="/community/from_Henderson.jpg" height="80" alt="Ed Henderson"></a><br><sub>[De Ed Henderson](https://x.com/ed0henderson/status/2055076839002095743)</sub> | <img src="/community/from_Sameer.png" height="80" alt="Sameer"><br><sub>Sameer</sub> |
| <a href="https://x.com/pham_blnh/status/2061994096374505710"><img src="/community/from_Binh_Pham.png" height="80" alt="Binh Pham"></a><br><sub>[De Binh Pham](https://x.com/pham_blnh/status/2061994096374505710)</sub> | <a href="https://www.instagram.com/reel/DY7Ny8OPjVu/?utm_source=ig_web_copy_link&igsh=NTc4MTIwNjQ2YQ=="><img src="/community/from_fangtianchonghui.png" height="80" alt="FangTianChongHui"></a><br><sub>[De FangTianChongHui](https://www.instagram.com/reel/DY7Ny8OPjVu/?utm_source=ig_web_copy_link&igsh=NTc4MTIwNjQ2YQ==)</sub> | <a href="https://x.com/dong1505lin"><img src="/community/from_xensedyl.png" height="80" alt="Xense YaoLin Dong"></a><br><sub>[Xense YaoLin Dong](https://x.com/dong1505lin)</sub> | <a href="https://x.com/ed0henderson/status/2055076839002095743"><img src="/community/from_Henderson_2.png" height="80" alt="Ed Henderson"></a><br><sub>[De Ed Henderson](https://x.com/ed0henderson/status/2055076839002095743)</sub> | <a href="https://x.com/yoshikai_man/status/2079938975398244705"><img src="/community/YOR_Car.png" height="80" alt="yoshikai_man"></a><br><sub>[De yoshikai_man](https://x.com/yoshikai_man/status/2079938975398244705)</sub> |
| <a href="https://github.com/lipengdong/hei-rebot-lift"><img src="/community/hei-robot-lift-play.gif" height="80" alt="hei-rebot-lift"></a><br><sub>[De hei-rebot-lift](https://github.com/lipengdong/hei-rebot-lift)</sub> | <a href="https://www.linkedin.com/posts/activity-7484390995862781952-TX4m?utm_source=share&utm_medium=member_desktop&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo"><img src="/community/VR_with_reBot.png" height="80" alt="Martin Kemka"></a><br><sub>[De Martin Kemka](https://www.linkedin.com/posts/activity-7484390995862781952-TX4m?utm_source=share&utm_medium=member_desktop&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo)</sub> | <a href="https://www.linkedin.com/posts/kamil-buczy%C5%84ski-102843301_seeedstudio-rebotarm-seeedprojectofthemonth-ugcPost-7485297094715461633-RV_6/?utm_source=share&utm_medium=member_desktop&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo"><img src="/community/reBot_grasp_fruit.png" height="80" alt="Kamil Buczyński"></a><br><sub>[De Kamil Buczyński](https://www.linkedin.com/posts/kamil-buczy%C5%84ski-102843301_seeedstudio-rebotarm-seeedprojectofthemonth-ugcPost-7485297094715461633-RV_6/?utm_source=share&utm_medium=member_desktop&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo)</sub> | <a href="https://www.linkedin.com/posts/doradodaniel_computervision-spatialai-sim2real-share-7474727487374184448-NhwX/?utm_source=share&utm_medium=member_desktop&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo"><img src="/community/Daniel_Dorado.jpg" height="80" alt="Daniel Dorado"></a><br><sub>[De Daniel Dorado](https://www.linkedin.com/posts/doradodaniel_computervision-spatialai-sim2real-share-7474727487374184448-NhwX/?utm_source=share&utm_medium=member_desktop&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo)</sub> | <a href="https://www.linkedin.com/posts/asierarranz_nvidia-physicalai-isaaclab-ugcPost-7480271721942417408-YNwu/?utm_source=share&utm_medium=member_desktop&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo"><img src="/community/Groot_N1.7.png" height="80" alt="Asier"></a><br><sub>[De Asier](https://www.linkedin.com/posts/asierarranz_nvidia-physicalai-isaaclab-ugcPost-7480271721942417408-YNwu/?utm_source=share&utm_medium=member_desktop&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo)</sub> |
| <a href="https://x.com/thermalpastor/status/2103842737032458567"><img src="/community/thermalpastor.png" height="80" alt="H"></a><br><sub>[De H](https://x.com/thermalpastor/status/2103842737032458567)</sub> | <a href="https://x.com/Alpha10six/status/2103860758559994216"><img src="/community/alpha_rover.png" height="80" alt="alpha_rover"></a><br><sub>[De alpha_rover](https://x.com/Alpha10six/status/2103860758559994216)</sub> | <a href="https://x.com/DilumSanjaya/status/2102806161728885145"><img src="/community/DilumSanjaya.png" height="80" alt="Dilum Sanjaya"></a><br><sub>[De Dilum Sanjaya](https://x.com/DilumSanjaya/status/2102806161728885145)</sub> | <a href="https://x.com/pham_blnh/status/2101003855731593544"><img src="/community/pham_blnh.png" height="80" alt="Binh"></a><br><sub>[De Binh](https://x.com/pham_blnh/status/2101003855731593544)</sub> | <a href="https://x.com/LeRobotHF/status/2104519372333048112"><img src="/community/LeRobot.png" height="80" alt="LeRobot"></a><br><sub>[De LeRobot](https://x.com/LeRobotHF/status/2104519372333048112)</sub> |
| <a href="https://x.com/raghav2956/status/2104659668375339475"><img src="/community/Raghav_Kumar.png" height="80" alt="Raghav Kumar"></a><br><sub>[De Raghav Kumar](https://x.com/raghav2956/status/2104659668375339475)</sub> | <a href="https://www.linkedin.com/posts/kamil-buczy%C5%84ski-102843301_seeedstudio-ai-agent-ugcPost-7510738285707776000-1SMQ/?utm_source=social_share_send&utm_medium=android_app&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo"><img src="/community/Kamil_Buczynski.png" height="80" alt="Kamil Buczyński"></a><br><sub>[De Kamil Buczyński](https://www.linkedin.com/posts/kamil-buczy%C5%84ski-102843301_seeedstudio-ai-agent-ugcPost-7510738285707776000-1SMQ/?utm_source=social_share_send&utm_medium=android_app&rcm=ACoAAE6WUL4BWkFeyUj0TJ5JlGf6IG4iRHAicUo)</sub> | <a href="https://www.linkedin.com/feed/update/urn:li:activity:7510701008885309440/"><img src="/community/Fictionlab.png" height="80" alt="Fictionlab"></a><br><sub>[De Fictionlab](https://www.linkedin.com/feed/update/urn:li:activity:7510701008885309440/)</sub> | <a href="https://x.com/seeedstudio/status/2101965998954107303"><img src="/community/box2bridge.png" height="80" alt="box2bridge"></a><br><sub>[De box2bridge](https://x.com/seeedstudio/status/2101965998954107303)</sub> | <a href="https://x.com/seeedstudio/status/2095469352976003482"><img src="/community/Fangtian.png" height="80" alt="FangTianChongHui"></a><br><sub>[De FangTianChongHui](https://x.com/seeedstudio/status/2095469352976003482)</sub> |
| <a href="https://www.youtube.com/watch?v=hZRDGHnXDnk"><img src="/community/Kamil_Buczynski_2.png" height="80" alt="Kamil Buczynski"></a><br><sub>[De Kamil Buczynski](https://www.youtube.com/watch?v=hZRDGHnXDnk)</sub> | <a href="https://gxchris95.github.io/BetaGo/"><img src="/community/BetaGo.jpg" height="80" alt="BetaGo"></a><br><sub>[De BetaGo](https://gxchris95.github.io/BetaGo/)</sub> | <a href="https://x.com/dimentary/status/2104094838035820607"><img src="/community/Dmytro_Hrybov.png" height="80" alt="Dmytro Hrybov"></a><br><sub>[De Dmytro Hrybov](https://x.com/dimentary/status/2104094838035820607)</sub> | <a href="https://x.com/aamarsbarr/status/2106242900426449204"><img src="/community/Ammar.png" height="80" alt="Ammar"></a><br><sub>[De Ammar](https://x.com/aamarsbarr/status/2106242900426449204)</sub> | <a href="https://x.com/KlausPetersen_X/status/2110514809318023386"><img src="/community/Klaus_Petersen.png" height="80" alt="Klaus Petersen"></a><br><sub>[De Klaus Petersen](https://x.com/KlausPetersen_X/status/2110514809318023386)</sub> |
| <a href="https://dreamlabs.ai/playground/#sim"><img src="/community/dreamlabs.png" height="80" alt="dreamlabs"></a><br><sub>[De dreamlabs](https://dreamlabs.ai/playground/#sim)</sub> | <a href="https://www.bilibili.com/video/BV1MNnw6gEEe/"><img src="/community/追风少年Patrick.png" height="80" alt="追风少年Patrick"></a><br><sub>[De 追风少年Patrick](https://www.bilibili.com/video/BV1MNnw6gEEe/)</sub> | <a href="https://www.bilibili.com/video/BV1zPnq6oEhm/"><img src="/community/虾烤实验室.png" height="80" alt="虾烤实验室"></a><br><sub>[De 虾烤实验室](https://www.bilibili.com/video/BV1zPnq6oEhm/)</sub> | <a href="https://www.bilibili.com/video/BV1YRnH6qE8B/"><img src="/community/Goat_wzz.png" height="80" alt="Goat_wzz"></a><br><sub>[De Goat_wzz](https://www.bilibili.com/video/BV1YRnH6qE8B/)</sub> | <a href="https://www.bilibili.com/video/BV1Tipb6DEn5/"><img src="/community/W_Love_D.png" height="80" alt="W_Love_D"></a><br><sub>[De W_Love_D](https://www.bilibili.com/video/BV1Tipb6DEn5/)</sub> |
| <a href="https://www.bilibili.com/video/BV1EvJR6iEuZ/"><img src="/community/W_Love_D_1.png" height="80" alt="W_Love_D"></a><br><sub>[De W_Love_D](https://www.bilibili.com/video/BV1EvJR6iEuZ/)</sub> | <a href="https://x.com/yoshikai_man/status/2112946345548111958"><img src="/community/Yoshikai.png" height="80" alt="yoshikai_man"></a><br><sub>[De yoshikai_man](https://x.com/yoshikai_man/status/2112946345548111958)</sub> | <a href="https://x.com/Mikeintech/status/2112604823170281688"><img src="/community/Mike_In_Tech.png" height="80" alt="Mike In Tech"></a><br><sub>[De Mike In Tech](https://x.com/Mikeintech/status/2112604823170281688)</sub> | <a href="https://x.com/stisov16/status/2114267861518868538"><img src="/community/Amogh_Shrivastava.png" height="80" alt="Amogh Shrivastava"></a><br><sub>[De Amogh Shrivastava](https://x.com/stisov16/status/2114267861518868538)</sub> | <a href="https://x.com/akanekikuchi4/status/2078486766944928011"><img src="/community/菊地あかね.jpg" height="80" alt="菊地あかね"></a><br><sub>[De 菊地あかね](https://x.com/akanekikuchi4/status/2078486766944928011)</sub> |
| <a href="https://x.com/natsuku_lab/status/2130840667966283959"><img src="/community/natsuku_batchplan_weld.png" height="80" alt="Five reBot B601 arms tack-welding a bicycle frame, planned with batchplan"></a><br><sub>[natsuku](https://x.com/natsuku_lab/status/2130840667966283959)</sub> | <a href="https://www.youtube.com/watch?v=AGNG7WiC6ds"><img src="/community/Zimeng_Xiong.png" height="80" alt="Zimeng Xiong"></a><br><sub>[De Zimeng Xiong](https://www.youtube.com/watch?v=AGNG7WiC6ds)</sub> | <a href="https://www.douyin.com/video/7717295247450067689"><img src="/community/冬初.png" height="80" alt="冬初"></a><br><sub>[De 冬初](https://www.douyin.com/video/7717295247450067689)</sub> | <a href="https://www.youtube.com/watch?v=274x-BDJF5o"><img src="/community/WePlayRobot.jpg" height="80" alt="WePlayRobot"></a><br><sub>[De WePlayRobot](https://www.youtube.com/watch?v=274x-BDJF5o)</sub> | <a href="https://www.bilibili.com/video/BV1fwCVzhEfw/"><img src="/community/一气冲天的单调色.png" height="80" alt="一气冲天的单调色"></a><br><sub>[De 一气冲天的单调色](https://www.bilibili.com/video/BV1fwCVzhEfw/)</sub> |
| <a href="https://x.com/HaashimRehan/status/2122011746949009811"><img src="/community/Haashim_Rehan.png" height="80" alt="Haashim Rehan"></a><br><sub>[De Haashim Rehan](https://x.com/HaashimRehan/status/2122011746949009811)</sub> | <a href="https://x.com/sumukhbett/status/2127431245365907894"><img src="/community/sumukh.png" height="80" alt="sumukh"></a><br><sub>[De sumukh](https://x.com/sumukhbett/status/2127431245365907894)</sub> | <a href="https://x.com/NVIDIARobotics/status/2122404831226687949"><img src="/community/Nvidia_Robotics.png" height="80" alt="Nvidia Robotics"></a><br><sub>[De Nvidia Robotics](https://x.com/NVIDIARobotics/status/2122404831226687949)</sub> | <a href="https://www.linkedin.com/posts/william-notaro_alienbazaar-robotics-ar-ugcPost-7512986390771712000-7ems/"><img src="/community/William_Notaro.png" height="80" alt="William Notaro"></a><br><sub>[De William Notaro](https://www.linkedin.com/posts/william-notaro_alienbazaar-robotics-ar-ugcPost-7512986390771712000-7ems/)</sub> | <a href="https://x.com/seeedstudio/status/2120797747779658188"><img src="/community/Seeedstudio.png" height="80" alt="Seeed Studio"></a><br><sub>[De Seeed Studio](https://x.com/seeedstudio/status/2120797747779658188)</sub> |
| <a href="https://www.youtube.com/shorts/ChR43Hnf-O0"><img src="/community/KuphDev.png" height="80" alt="KuphDev"></a><br><sub>[De KuphDev](https://www.youtube.com/shorts/ChR43Hnf-O0)</sub> | <a href="https://x.com/KlausPetersen_X/status/2118470964187132163"><img src="/community/Klaus_Petersen_2.png" height="80" alt="Klaus Petersen"></a><br><sub>[De Klaus Petersen](https://x.com/KlausPetersen_X/status/2118470964187132163)</sub> | <a href="https://www.douyin.com/note/7696831750571605881"><img src="/community/LoBO.png" height="80" alt="LoBO"></a><br><sub>[De LoBO](https://www.douyin.com/note/7696831750571605881)</sub> | <a href="https://x.com/riensoup/status/2112082878591103390"><img src="/community/Ryan_Campbell.png" height="80" alt="Ryan Campbell"></a><br><sub>[De Ryan Campbell](https://x.com/riensoup/status/2112082878591103390)</sub> | <a href="https://www.youtube.com/watch?v=AedP_7rSauo"><img src="/community/Stefan.png" height="80" alt="Stefan"></a><br><sub>[De Stefan](https://www.youtube.com/watch?v=AedP_7rSauo)</sub> |
| <a href="https://x.com/yoshikai_man/status/2112946345548111958"><img src="/community/Yoshikai_2.png" height="80" alt="yoshikai_man"></a><br><sub>[De yoshikai_man](https://x.com/yoshikai_man/status/2112946345548111958)</sub> | <a href="https://x.com/binghao_huang/status/2114805833796124870"><img src="/community/Binghao_Huang.png" height="80" alt="Binghao Huang"></a><br><sub>[De Binghao Huang](https://x.com/binghao_huang/status/2114805833796124870)</sub> | <a href="https://x.com/praneethsamine/status/2117447732176830940"><img src="/community/Praneeth_Samineni.png" height="80" alt="Praneeth Samineni"></a><br><sub>[De Praneeth Samineni](https://x.com/praneethsamine/status/2117447732176830940)</sub> | <a href="https://www.douyin.com/video/7716542852214455144"><img src="/community/小小应用工程师.png" height="80" alt="小小应用工程师"></a><br><sub>[De 小小应用工程师](https://www.douyin.com/video/7716542852214455144)</sub> | <a href="https://www.douyin.com/video/7712156932484009871"><img src="/community/小小应用工程师_2.png" height="80" alt="小小应用工程师"></a><br><sub>[De 小小应用工程师](https://www.douyin.com/video/7712156932484009871)</sub> |
| <a href="https://github.com/ken-ab/b601-insertion-eval"><img src="https://raw.githubusercontent.com/ken-ab/b601-insertion-eval/a1ee5d7bdf52d2d22fa5cd0be9c90ff9a5b51165/media/wrist.jpg" height="80" alt="Inserción de un perno con B601-RS y 0,5 mm de holgura radial, vistas de la cámara de muñeca"></a><br><sub>[ken-ab](https://github.com/ken-ab/b601-insertion-eval)</sub> | <a href="https://rackel-robotics.de/"><img src="/community/Rackel.jpg" height="80" alt="reBot B601-RS jugando al ajedrez en un tablero completo con dedos Fin Ray impresos en 3D"></a><br><sub>[De Rackel](https://rackel-robotics.de/)</sub> |  |  |  |

<p align="center">
  <a href="https://www.seeedstudio.com/sim-to-real-with-seeed-rebot-and-nvidia-isaac"><img src="/community/sim-to-real-vla.gif" height="90" alt="Curso Sim-to-Real VLA"></a><br>
  <sub><a href="https://www.seeedstudio.com/sim-to-real-with-seeed-rebot-and-nvidia-isaac">Seeed reBot Arm × NVIDIA Isaac —— Curso Sim-to-Real VLA</a></sub>
</p>

## 🧹 Hardware opcional

### Soporte de cámara para la muñeca

Estos soportes de cámara de muñeca son comunes a **B601-RS y B601-DM**. Consulta el [catálogo completo de soportes y recursos de recopilación de datos (en inglés)](hardware/camera-mounts/README.md) para ver los modelos, las vistas previas y las descargas.

| UVC 32×32 · ET-S231 | Intel D435i | Intel D405 & Gemini 305 | Gemini 2 |
| :--- | :--- | :--- | :--- |
| [<img src="./reBot_Arm_description/Camera/images/uvc32-mujoco.png" width="190" alt="ET-S231 32×32 UVC MuJoCo wrist camera assembly">](./reBot_Arm_description/Camera/images/uvc32-mujoco.png) | [<img src="./reBot_Arm_description/Camera/images/d435i-mujoco.png" width="190" alt="RealSense D435i MuJoCo wrist camera assembly">](./reBot_Arm_description/Camera/images/d435i-mujoco.png) | [<img src="./reBot_Arm_description/Camera/images/d405-mujoco.png" width="190" alt="RealSense D405 MuJoCo wrist camera assembly">](./reBot_Arm_description/Camera/images/d405-mujoco.png) | [<img src="./reBot_Arm_description/Camera/images/gemini2-mujoco.png" width="190" alt="Orbbec Gemini 2 MuJoCo wrist camera assembly">](./reBot_Arm_description/Camera/images/gemini2-mujoco.png) |
| [STEP](hardware/camera-mounts/b601-camera-mounts/UVC32_mount.step) | [STEP](hardware/camera-mounts/b601-camera-mounts/D435_Gemini2_Mount.step) | [STEP](hardware/camera-mounts/b601-camera-mounts/D405_305_Mount.step) · [notas de diseño](https://github.com/bowenszhu/rebot-b601-rs-d405-wrist-mount/tree/v1.0.0) | [STEP](hardware/camera-mounts/b601-camera-mounts/D435_Gemini2_Mount.step) |

Cada imagen muestra el montaje en el B601-RS y un primer plano de la cámara. UVC32 combina el soporte oficial con un modelo de la placa ET-S231. [URDF e instrucciones de montaje](reBot_Arm_description/Camera/README.md) · [Comparativa de las cuatro cámaras](reBot_Arm_description/Camera/images/wrist-camera-comparison.png)

### Compatible con el Leader Arm

| Star Arm 102-LD | Abierto a integraciones de compatibilidad |
| :--- | :--- |
| <img src="./hardware/reBot_B601_DM/3D_Printed_Parts/images/star_arm_102.jpg" height="100"> | [Centro de la serie](https://fashionstar.com.hk/robot-arm/star-arm-102/) · [Repositorio GitHub](https://github.com/servodevelop/Star-Arm-102) |

### Dedo blando DIY

| Dedo blando | Abierto a integraciones de compatibilidad |
| :--- | :--- |
| <img src="./hardware/reBot_B601_DM/3D_Printed_Parts/images/Soft_Finger.png" height="100"> | Próximamente |
| [Soporte del dedo (ABS/PLA)](hardware/reBot_B601_DM/3D_Printed_Parts/Soft_Gripper/Soft_Gripper_Mount.step) · [Dedo (TPU 95+)](hardware/reBot_B601_DM/3D_Printed_Parts/Soft_Gripper/Soft_Gripper_Finger.step) | Próximamente |
| <img src="https://raw.githubusercontent.com/StefanRohringer/Touch-Sensing-Fin-Ray-Gripper/main/bilder/spot.gif" height="100" alt="Touch-Sensing Fin-Ray Gripper"> | **[Touch-Sensing Fin-Ray Gripper](https://github.com/StefanRohringer/Touch-Sensing-Fin-Ray-Gripper)** · [Repositorio GitHub](https://github.com/StefanRohringer/Touch-Sensing-Fin-Ray-Gripper) |
| [<img src="./hardware/reBot_B601_DM/3D_Printed_Parts/images/gripper-wbot-studio.jpg" height="100" alt="Vista completa de la pinza gripper-wbot montada">](https://github.com/wangzhangup/gripper-wbot/blob/e2538949522f795327ef74a9bccb6d4a668a2059/render/gripper-studio.png) [<img src="./hardware/reBot_B601_DM/3D_Printed_Parts/images/gripper-wbot.jpg" height="100" alt="Dedos de gripper-wbot con almohadillas de fricción naranjas">](https://github.com/wangzhangup/gripper-wbot/blob/e2538949522f795327ef74a9bccb6d4a668a2059/render/gripper-detail.png) | **[gripper-wbot](https://github.com/wangzhangup/gripper-wbot)** · por [@wangzhangup](https://github.com/wangzhangup) |

### Hardware opcional recomendado

| Categoría | Tipo | Vista previa | Producto | Enlace |
| :--- | :--- | :--- | :--- | :--- |
| **Cámara** | Cámara de profundidad | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/0/-/0-101090144--orbbec-gemini-2-3d-camera.jpg" alt="Orbbec Gemini 2" width="120"> | **Orbbec Gemini 2 3D Camera** | [Seeed Studio](https://www.seeedstudio.com/Orbbec-Gemini-2-3D-Camera-p-6464.html) |
| **Cámara** | Cámara de profundidad | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/1/0/1000000774.png" alt="Orbbec Gemini 336" width="120"> | **Orbbec Gemini 336 Depth Camera** | [Seeed Studio](https://www.seeedstudio.com/Orbbec-Gemini-336-3D-Camera-3D-p-6662.html) |
| **Cámara** | Cámara de profundidad | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/1/-/1-100010971-orbbec-gemini-335-lg.jpg" alt="Orbbec Gemini 335LG" width="120"> | **Orbbec Gemini 335LG 3D Camera** | [Seeed Studio](https://www.seeedstudio.com/Orbbec-Gemini-335LG-3D-Camera-p-6541.html) |
| **Cámara** | Cámara de profundidad | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/0/0/0035718.png" alt="SLAMTEC Aurora S" width="120"> | **SLAMTEC Aurora S** | [Seeed Studio](https://www.seeedstudio.com/SLAMTEC-Aurora-S-AI-Integrated-Spatial-Perception-System-p-6669.html) |
| **Cámara** | Cámara de profundidad | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/i/n/intel_realsense_d435i_34_1_1.jpg" alt="Intel RealSense D435i" width="120"> | **Intel RealSense Depth Camera D435i** | [Seeed Studio](https://www.seeedstudio.com/Intel-RealSense-Depth-Camera-D435i-p-4423.html) |
| **Cámara** | Cámara de profundidad | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/1/-/1-100000540-realsense-d405-3d-camera.jpg" alt="RealSense D405" width="120"> | **RealSense Depth Camera D405** | [Seeed Studio](https://www.seeedstudio.com/RealSense-D405-3D-Camera-p-6758.html) |
| **Cámara** | Cámara monocular | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/0/-/0-101090101-3mp-gmsl2-camera-module-190-degree.jpg" alt="Sensing SG3S-ISX031C-GMSL2F" width="120"> | **Sensing SG3S-ISX031C-GMSL2F 3MP GMSL2 Camera** | [Seeed Studio](https://www.seeedstudio.com/SG3S-ISX031C-GMSL2F-p-6245.html) |
| **Cámara** | Cámara monocular | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/s/2/s231.1.jpg" alt="ET-S231" width="120"> | **ET-S231 Megapixel 120° gran angular 1080P USB** | [Seeed Studio](https://www.seeedstudio.com/ET-S231-120-USB-Camera-p-6683.html) |
| **Micrófono** | Matriz de micrófonos | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/1/-/1-100070894-respeaker-flex-xvf3800-circular-4-with-xiao-esp32s3_1_.jpg" alt="reSpeaker Flex XVF3800" width="120"> | **reSpeaker Flex XVF3800 Circular-4 with XIAO ESP32S3** | [Seeed Studio](https://www.seeedstudio.com/reSpeaker-Flex-XVF3800-Circular-4-with-XIAO-ESP32S3-p-6739.html) |
| **Micrófono** | Matriz de micrófonos | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/1/-/1-respeaker-xvf3800-4-mic-array.jpg" alt="reSpeaker XMOS XVF3800" width="120"> | **reSpeaker XMOS XVF3800** | [Seeed Studio](https://www.seeedstudio.com/ReSpeaker-XVF3800-USB-Mic-Array-p-6488.html) |
| **Controlador** | Controlador de borde | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/1/1/110110147.jpg" alt="reComputer J3011" width="120"> | **reComputer J3011-Orin Nano 8GB** | [Seeed Studio](https://www.seeedstudio.com/reComputer-J3011-p-5590.html) |
| **Controlador** | Controlador de borde | <img src="https://media-cdn.seeedstudio.com/media/catalog/product/cache/7f7f32ef807b8c2c2215b49801c56084/i/m/image-kit-3.png" alt="Jetson AGX Thor" width="120"> | **NVIDIA Jetson AGX Thor Developer Kit** | [Seeed Studio](https://www.seeedstudio.com/NVIDIAr-Jetson-AGX-Thortm-Developer-Kit-Bundle.html) |

## 🎓 Ecosistema de robótica integral

reBot-DevArm no es solo un brazo robótico, sino una comunidad de aprendizaje de robótica. Compartimos gratis los siguientes tutoriales generales:

**🖥️ Computación en el borde y control maestro**

- [![Jetson](https://img.shields.io/badge/NVIDIA-reComputer%20Jetson-76B900?style=for-the-badge&logo=nvidia&logoColor=white)](https://wiki.seeedstudio.com/NVIDIA_Jetson/) —— Inferencia de IA y núcleo de computación
- [![Raspberry Pi](https://img.shields.io/badge/Raspberry%20Pi-4B%20%2F%205-C51A4A?style=for-the-badge&logo=Raspberry%20Pi&logoColor=white)](https://wiki.seeedstudio.com/raspberry-pi-devices/) —— Entorno general de desarrollo Linux
- [![ESP32](https://img.shields.io/badge/MCU-Seeed%20XIAO%20(ESP32)-0091BD?style=for-the-badge&logo=espressif&logoColor=white)](https://wiki.seeedstudio.com/SeeedStudio_XIAO_Series_Introduction/) —— Nodo de control inalámbrico de bajo consumo

**📡 Sensores y periféricos**

- **Motores y servos** —— [Damiao / Gogo / Robstride / Mita / Feite / Fashion Star](https://wiki.seeedstudio.com/robotics_page/)
- **Percepción visual** —— [Cámaras de profundidad / LiDAR / algoritmos de visión](https://wiki.seeedstudio.com/robotics_page/)
- **Interacción por voz** —— [Matrices de micrófonos reSpeaker / control por voz / percepción espacial (DoA)](https://wiki.seeedstudio.com/control_rebot_arm_using_voice_with_respeaker_flex/)
- **Movimiento y actitud** —— [IMU (6/9 ejes) / giroscopios / magnetómetros](https://wiki.seeedstudio.com/Sensor_accelerometer/)
- **Kits completos** —— [Más sensores de robótica y ejemplos de drivers](https://wiki.seeedstudio.com/robotics_page/)

> 👉 **[Entra en la base de conocimientos de la Wiki](https://wiki.seeedstudio.com/)** —— todos los tutoriales se consultan gratis.

## 🙌 Agradecimientos y contribuidores

El camino del código abierto nunca es solitario. El proyecto reBot-DevArm no existiría sin el apoyo de Seeed Studio, la comunidad global de código abierto y nuestros socios de hardware.

**🌍 Ecosistema y soporte de software**

- [Seeed Studio](https://www.seeedstudio.com/) —— Cadena de suministro de hardware y soporte técnico
- [Hugging Face LeRobot](https://github.com/huggingface/lerobot) —— Framework de aprendizaje robótico de extremo a extremo
- [NVIDIA Isaac Sim](https://developer.nvidia.com/isaac/sim) —— Plataforma de simulación robótica y datos sintéticos

**⚙️ Socios principales de hardware**

- [Damiao Technology](https://www.damiaokeji.com/)
- [Robstride](https://robstride.com/)
- [Fashion Star](https://fashionstar.com.hk/wiki/)

**💡 Inspiración**

- [SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100/tree/main)
- [Mobile ALOHA](https://github.com/tonyzhaozh/aloha)
- [Dummy-Robot (Zhihui Jun)](https://github.com/peng-zhihui/Dummy-Robot)
- [OpenArm](https://openarm.dev/)
- [I2RT](https://i2rt.com/)
- [TRLC-DK1](https://github.com/robot-learning-co/trlc-dk1)

**🎃 Contribuidores del prototipo**

- Equipo de IA y robótica de SeeedStudio —— Yaohui Zhu (yaohui.zhu@seeed.cc)
- SeeedStudio STU —— Wentao Dong
- SeeedStudio STU —— Weiwei Xu
- Departamento de compras de SeeedStudio —— Fengqun Peng

**👥 Contribuidores**

<p align="center"><a href="https://github.com/Seeed-Projects/reBot-DevArm/graphs/contributors">
  <img src="https://contributors-img.web.app/image?repo=Seeed-Projects/reBot-DevArm" />
</a></p>

*Próximamente… ¡Anímate a enviar PR para convertirte en contribuidor!*

### ⭐ Historial de estrellas

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/star-history/star-history-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/star-history/star-history-light.svg">
  <img src="assets/star-history/star-history-light.svg">
</picture>
</p>

## 📄 Licencia

- **Diseño de hardware** © 2026 Seeed Studio Co., Ltd. —— publicado bajo [CERN-OHL-W-2.0](https://ohwr.org/cern_ohl_w_v2.txt)
- **Código del firmware** © 2026 Seeed Studio Co., Ltd. —— publicado bajo [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0)

### Derechos y restricciones

El proyecto reBot Arm siempre se ha regido por la filosofía de **agilidad, apertura, responsabilidad y simbiosis** al servicio de la comunidad. Nuestra visión es que cada entusiasta domine la arquitectura de hardware y los principios de software de los brazos robóticos, y experimente los algoritmos de vanguardia de la inteligencia corpórea a través de reBot.

Durante los primeros cinco meses el proyecto usó la licencia **CC BY-SA NC (no comercial)**, para que los desarrolladores pudieran centrarse en iterar y mejorar el producto en su fase inicial. Tras meses de pulido, **desde el 11 de mayo de 2026** el proyecto pasó a la licencia **CERN-OHL-W 2.0**, logrando un **código abierto 100% integral (hardware y software) con plenos derechos de uso comercial en todos los escenarios**.

El hardware y el software usan licencias diferentes; confirma los términos aplicables a la parte que utilices.

| Elemento | Hardware (CERN-OHL-W-2.0) | SDK de software (Apache-2.0) |
| :--- | :--- | :--- |
| ✅ Uso comercial | ✅ Permitido | ✅ Permitido |
| ✅ Modificación | ✅ Permitida | ✅ Permitida |
| ✅ Redistribución | ✅ Permitida | ✅ Permitida |
| ✅ Integración en código cerrado | ❌ Condicional (ver [CERN-OHL-W-2.0](https://ohwr.org/cern_ohl_w_v2.txt)) | ✅ Permitida (sin obligación de divulgar) |
| ⚠️ Conservación del copyright | ✅ Obligatoria | ✅ Obligatoria |
| ⚠️ Conservación del texto de licencia | ✅ Obligatoria | ✅ Obligatoria |
| ⚠️ Aviso de modificación | ✅ Obligatorio (fecha + descripción) | ✅ Obligatorio (descripción) |
| ⚠️ Concesión de patentes | ✅ Explícita | ✅ Explícita |
| ⚠️ Entrega de fuentes al distribuir | ✅ Se **debe** proporcionar la «fuente completa» | ❌ No obligatorio |
| ⚠️ Compatibilidad con módulos externos/cerrados | ✅ Permitida (Weakly Reciprocal) | ✅ Totalmente permitida |
| 🔗 Relación con otros componentes | Los módulos de interfaz independientes (External Material) pueden permanecer cerrados | Sin restricciones |
| 📄 Texto oficial completo | [CERN-OHL-W-2.0](https://ohwr.org/cern_ohl_w_v2.txt) | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) |

## ☎ Contacto

- **Progreso del código abierto y soporte técnico** —— Yaohui: yaohui.zhu@seeed.cc
- **Colaboraciones futuras y personalización** —— Elaine: elaine.wu@seeed.cc
