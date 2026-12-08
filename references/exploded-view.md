# 工业爆炸分解视图 / Industrial Exploded View

用于产品手册、专利附图、结构设计展示的**装配逻辑爆炸图**。与电商场景图、艺术概念图互斥：进入本模板时关闭场景叙事、道具、氛围光与品牌包装。

This template produces assembly-logic exploded views for product manuals, patent figures and structural presentations. When active, scene storytelling, props, mood lighting and packaging are disabled.

## 1. 自动路由 / Auto-Routing

### 触发词 Trigger words

`爆炸图`、`爆炸分解`、`拆解图`、`分解视图`、`装配图`、`结构图`、`结构分解`、`专利附图`、`产品手册图`、`exploded view`、`assembly diagram`、`disassembly diagram`、`teardown render`

命中即调用本模板，不再询问风格；默认 `16:9`、纯白背景、正交 45° 等轴测。

### 品类识别 → 零件分层 / Category → part layers

`scripts/exploded_view.py --product <品类>` 输出可直接投喂的完整提示词。内置层级：

| 品类 | 必备分层（由外到内） |
|---|---|
| 笔记本 laptop | 上盖A面 → 屏幕总成（盖板/液晶/背光/边框）→ 转轴 → 键盘总成（键帽/剪刀脚/背光膜）→ 触控板 → 中框 → 主板（CPU/内存/风扇/热管/接口）→ 电池 → 扬声器 → 底盖 → 脚垫与螺丝 |
| 手机 phone | 屏幕总成 → 中框 → 主板 → 摄像头模组 → 电池 → 扬声器 → 振动马达 → 尾插排线 → 后盖 → 卡托 → 螺丝 |
| 耳机 earbuds | 耳塞硅胶套 → 前腔 → 动圈单元 → 后腔 → 电池 → 主板 → 麦克风 → 充电触点 → 充电盒（外壳/内衬/电池/PCB/顶针） |
| 相机 camera | 镜头前组 → 光圈组 → 镜筒 → 传感器组件 → 快门组 → 主板 → 取景器 → 电池仓 → 外壳 → 卡口 → 螺丝 |
| 键盘 keyboard | 键帽 → 轴体 → 定位板 → PCB → 消音棉 → 底壳 → 脚撑 → 数据线 |
| 小家电 appliance | 外壳 → 装饰件 → 电机 → 叶轮/工作头 → 控制板 → 电源板 → 密封圈 → 底座 → 紧固件 |
| 通用 fallback | 外壳 → 结构支架 → 核心功能模块 → 电路板 → 电源 → 连接件 → 紧固件 |

分层必须**真实可装配**：先拆外部件，再拆固定件，最后拆功能模块；不得把同一零件复制成两层，不得漏掉紧固件。

### 自动参数 / Auto parameters

| 参数 | 默认值 | 说明 |
|---|---|---|
| 比例 | 16:9（2048×1152） | 手册/专利横版；竖版手册用 3:4，需显式指定 |
| 视角 | 正交 45° 斜俯视等轴测 | 正交投影，不用透视广角，避免近大远小 |
| 背景 | 纯白 #FFFFFF | 无渐变、无地面、无反射台 |
| 光源 | 柔和均匀三向布光 | 无彩色光、无强反差，保留结构层次 |
| 阴影 | 极淡接触影或全无 | 不溢出到背景 |
| 标注 | 可选细线编号 01–NN | 仅数字序号，不写长名称，避免文字错漏；名称放版外 |

## 2. 提示词母版 / Master prompt

### 构图分支 / Composition branch（实测结论）

| 层数 × 画幅 | 排布 | 写法 |
|---|---|---|
| ≥9 层 + 16:9 | **阶梯 staircase** | 01 在右上，逐层向左下退一档，11 在左下；每层等距步进，铺满约 85% 宽 / 80% 高 |
| ≤8 层 + 16:9 | 单列横排或轻微斜列 | 沿一条斜轴等距排开，不留大面积单侧空白 |
| 任意层数 + 3:4 | 垂直单列 | 各层水平平行，自上而下按装配顺序，标签在左侧单列 |

不要写“沿对角线爆炸”这类抽象指令——实测模型会退化成竖直堆叠、画面左重右空。必须写清**哪一层在哪个角、每层向哪个方向退、占画面多少比例**。

```text
DELIVERABLE: industrial exploded-view technical illustration of a <PRODUCT>, orthographic 45-degree isometric top-down, 16:9, pure white background #FFFFFF, for product manual and patent figure use.

STYLE: professional industrial CGI, C4D-style hard-surface render, matte materials, realistic PBR, mechanical design standards, no artistic exaggeration, no stylization, no glossy toy look.

ASSEMBLY LOGIC: explode all components along the real assembly axis from outside to inside, in this exact order: <LAYER LIST>. Every part separated by a uniform, even gap; parts centered on the assembly axis; layered in clean horizontal bands; no duplicated parts, no missing parts, no invented components.

COMPOSITION: all parts aligned on one common center axis, even white space between layers, nothing overlapping, every part fully visible and unobstructed, balanced top-to-bottom stacking, generous margins.

DETAIL: ultra-fine surface detail, accurate material texture (anodized aluminium / matte plastic / PCB green / copper heat pipe / rubber / glass), crisp structural silhouettes, clean edges with no aliasing, visible screw holes, connectors, ribs and chamfers.

LIGHT: soft, even three-point studio lighting, neutral 5500-6000K, gentle ambient occlusion in crevices only, no colored gels, no specular hotspots, no shadow spill onto the background.

TEXT: optional thin leader lines with small numeric labels 01, 02, 03 ... placed in white space, aligned to a single column; no long text, no brand name, no logo, no watermark.

CONSTRAINTS: true orthographic projection, no perspective distortion, no motion blur, no grain, no noise, no decorative props, no background gradient, no floor, no reflections, no packaging. Product identity consistent across all parts.
```

### 可选增强 / Optional add-ons

- **专利附图**：追加 `line-art variant: black line drawing on white, uniform 1.5pt stroke, no shading, hatching only for section cuts`。
- **装配方向**：追加 `thin dashed assembly guide lines along the explosion axis, arrowheads pointing to the mating direction`。
- **材质对照**：追加 `each layer keeps its production material, no material substitution for visual effect`。

## 3. 硬规则 / Hard rules

1. **一件一层，不遮挡**：任何零件被压住即判不合格，重排该层。
2. **不臆造结构**：内部结构未知时按该类产品通用工程结构绘制，并在交付说明标“结构示意，非拆机实测”。
3. **不复制第三方商标**：品牌 logo、丝印、序列号一律留白或写 `neutral blank surface`；需要品牌时由用户提供授权素材后合成。
4. **文字最小化**：图上只放数字序号；名称、说明放版外，避免生图文字错漏。
5. **比例一致**：同一零件在不同屏之间尺寸、颜色、材质必须一致，换角度不换件。
6. **正交而非透视**：出现近大远小、地平线、景深虚化即判失败。
