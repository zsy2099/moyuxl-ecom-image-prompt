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

## 2. 材质光影体系 / Material & Light System

爆炸图不再只有白底。按**产品材质 + 使用场景 + 发布用途**选影调；同一套零件清单换风格不换结构。

Exploded views are no longer white-only. Pick a look from product material, usage context and publishing purpose; the part stack stays identical across looks.

### 2.1 六种影调预设 / Six look presets

| 代号 | 名称 | 背景 | 光 | 适用 | 气质 |
|---|---|---|---|---|---|
| `white` | 纯白技术版 | #FFFFFF 无渐变 | 三向均匀 5500–6000K，几乎无影 | 产品手册、专利附图、BOM 校图 | 克制、可印刷 |
| `graphite` | 深石墨高级版 | #1B1B1D→#2B2B2E 微渐变 | 冷主光 5600K + 单侧轮廓光，深压暗部 | 3C 旗舰、笔记本、手机、耳机 | 高级、精密、发布会级 |
| `warm_studio` | 暖灰影棚版 | #E9E3D8→#DCD3C4 渐变 | 4000K 柔主光 + 大面积反光板，长软影 | 相机、皮具、家具、咖啡器具 | 温润、材质感强 |
| `colorfield` | 色域编辑版 | 单一低饱和色场（墨绿/沙色/藏青/砖红） | 45° 单向光，硬边轮廓，留白大 | 社媒、海报、品牌视觉 | 编辑感、强识别 |
| `blueprint` | 蓝图 / 线稿版 | 深蓝 #0E2A47 或纯白 | 无写实光，线宽统一，剖面加排线 | 专利、结构说明、教学 | 工程、权威 |
| `material_scene` | 材质对位版 | 台面即产品材质（拉丝钢/混凝土/胡桃木/亚麻） | 低角度掠射光，突出纹理 | 家居、工具、硬件、乐器 | 真实、可触 |

用法：`scripts/exploded_view.py --product 笔记本 --style graphite`。不给 `--style` 时按 2.2 自动选。

### 2.2 品类 → 影调路由 / Category → look

| 品类 | 默认 | 备选 | 理由 |
|---|---|---|---|
| 笔记本 laptop | `graphite` | `white`（手册）、`colorfield`（海报） | 阳极氧化铝/镁合金在深底上轮廓最清晰 |
| 手机 phone | `graphite` | `colorfield`、`white` | 玻璃与金属需要暗场压反射 |
| 耳机 earbuds | `warm_studio` | `graphite`、`white` | 小件需要柔光避免高光炸点 |
| 相机 camera | `warm_studio` | `material_scene`（皮革/黄铜） | 皮革、镁合金、玻璃混合材质 |
| 键盘 keyboard | `material_scene` | `colorfield`、`white` | 键帽与木/铝桌面形成材质对照 |
| 小家电 appliance | `white` | `warm_studio` | 厨房语境偏明亮干净 |
| 家具/工具 furniture | `material_scene` | `warm_studio` | 木纹、混凝土、金属需要掠射光 |

### 2.3 材质响应规则 / Material response

| 材质 | 粗糙度 | 高光 | 注意事项 |
|---|---|---|---|
| 阳极氧化铝 | 0.35–0.45 | 窄长条高光，沿棱边连续 | 不要镜面反射环境，避免塑料感 |
| 镁合金/哑光黑 | 0.5–0.6 | 极宽柔光，弱高光 | 靠轮廓光分离层，不靠提亮 |
| 玻璃/屏幕 | 0.05–0.1 | 一条暗反射带，不是白斑 | 反射里不放环境物，保持纯净 |
| 铜/热管 | 0.25 | 暖金属高光，面积小 | 不能比主体更亮，否则抢视觉 |
| PCB | 0.6 | 几乎无高光 | 保留阻焊绿与丝印层次，不镀亮 |
| 橡胶/脚垫 | 0.8–0.9 | 无高光 | 用接触影说明存在 |
| 皮革 | 0.55 | 掠射光下显出粒面 | 不要磨皮，保留使用痕迹 |

### 2.4 2026 审美基线 / 2026 baseline

- 低饱和、单主光 + 大面积反光，暗部保留细节不糊死；
- 背景只做**微渐变或单色场**，不加光斑、烟雾、镜头光晕、粒子；
- 色板取自产品自身材质（铝银/石墨黑/铜金/皮革棕），最多一个强调色；
- 高光受控：宁可少一个亮点，也不要一片反光；
- 留白 ≥25%，标签区独立成列，不压零件；
- 禁：`cyberpunk neon`、`holographic`、`floating glow rings`、`energy lines` 这类装饰性特效。

## 3. 提示词母版 / Master prompt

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
