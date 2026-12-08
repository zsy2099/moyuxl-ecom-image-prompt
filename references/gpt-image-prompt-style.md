# GPT-Image 提示词范式与审美基线 / GPT-Image prompt grammar & aesthetic baseline

本文件把 `gpt-image2-ecommerce`（buluslan）与 `codexQIYU-image-workflow` 里针对 GPT-Image 系列的提示词工艺，蒸馏成**可直接投喂本软件内置生图**的规则。它约束“怎么写”和“长什么样”，不改变事实与合规边界。

Distilled from the GPT-Image prompting craft in the two upstream repositories, rewritten for the built-in generator of this platform. It governs *how to write* and *how it should look*; it never overrides factual or compliance boundaries.

## 1. 审美基线 / Aesthetic baseline

GPT-Image 系的默认审美是“修过的广告大片”，直接照抄会出 AI 味。要主动把画面拉向真实：

| 维度 | 基线 | 反例（禁） |
|---|---|---|
| 真实感 | 可触的材质、可见的微观结构 | 塑料感、磨皮感、体积光泛滥 |
| 光 | **单一主光源 + 明确方向**，有衰减与投影 | 均匀平光、无影、四角泛光 |
| 色 | 低饱和、同色系、单一强调色 | 高饱和撞色、彩虹渐变、霓虹 |
| 构图 | 非对称、留白 ≥35%，主体偏一侧 | 完全居中对称、塞满画面 |
| 景深 | 50–85mm 视角，f/2.8–f/4 浅景深 | 全景深、广角畸变 |
| 质感细节 | 纸纹、木纹、籽粒碎屑、布褶、微反光 | 光滑无瑕、无环境接触影 |
| 文字 | 少而大、短句、块状排布 | 长段落、小字密排、多字体混用 |

## 2. 五要素骨架 / Five-element skeleton

一条生产级 prompt 是**短生产简报**，不是形容词堆。五要素齐了图才稳：

| 要素 | 写法 | 示例 |
|---|---|---|
| Subject | 主体 + **材质名词** | `matte kraft pouch of sunflower seeds`，不是 `nice package` |
| Material-first | 材质优先于形容词 | `unbleached paper fiber, visible crease` |
| Light | 显式写光位与性质 | `soft north-window light from upper left, gentle falloff` |
| Lens / ratio | 镜头语言 + 构图 | `85mm look, f/2.8, centered-left composition, 40% negative space` |
| Finish | 收尾定风格化程度 | `commercial food photography, natural color, subtle grain` |

**为什么材质优先**：模型对材质名词的像素还原远稳于形容词。`matte ceramic` 给了反射率、颗粒、光泽三重约束，`elegant` 一个约束都没给。

## 3. 反 AI 感六招 / Six anti-AI-tell moves

模型默认输出“统计平均的修图照”，必须显式拉离。按场景选用，**不要全上**。

| 招 | 写法 | 适用 | 不适用 |
|---|---|---|---|
| 设备锚定 | `shot on iPhone 15 Pro` | UGC、买家秀、直播切片、社媒 | 主图、A+、KV |
| 胶片色 | `Kodak Portra 400 feel, subtle grain` | 生活方式、场景图 | 白底主图 |
| 可见瑕疵 | `subtle crease on pouch, a few scattered seeds, faint reflection` | 全部实拍类 | 信息图 |
| 纪实语言 | `candid, unposed, natural moment` | 场景、使用中 | 棚拍主图 |
| 非对称 | `off-center subject, unequal negative space` | 几乎全部 | 尺寸规格图 |
| 自然光衰减 | `light falls off toward the right edge, soft contact shadow` | 几乎全部 | 纯白底 |

**绝对不要写**：`hyperreal`、`8k`、`ultra detailed`、`flawless`、`perfect`、`masterpiece`、`best quality`、`professional photography`（单独出现时）。这些词把输出推向“修图大片”分布，是 AI 味的主要来源。

## 4. 文字渲染 / Text rendering

扩散模型不“写字”，是“画字”，所以规则是**少、大、短、包起来**。

1. **引号包裹 + 显式约束**：`render the text "当季原味" (EXACT, verbatim, no extra characters), appears once, perfectly legible`。
2. **短句优先**：中文每行 ≤8 字，英文单词 ≤1 行；长文案拆成 2–3 个独立文字块，各自写坐标与字号。
3. **逐字母兜底**：英文品牌名 ≥5 字母时用 `"B-U-G-U-N-I-A-O" spelled letter by letter`；中文用逐字分隔“布·谷·鸟”，并给字号下限。
4. **字体描述要具体**：写 `Song-style serif, medium weight` 或 `geometric sans-serif, bold`，不写 `fancy font`。
5. **出图后必校对**：文字错优先 `image_edit` 局部改字，不整张重生成；中文错字率高，交付前逐字 OCR / 目视核对。

## 4.5 版式控制：内置模型与 GPT 的关键差异 / Layout control

GPT-Image 系列对“文字区在画面上半部分空白处”这类**空间指令**遵循度高；内置模型更倾向把文字**画到产品表面上**（因为训练数据里文字多印在包装上）。实测对比：

- 只写 `42% negative space at the top for typography` → 文字被排到包装正面。
- 改成分区 + 否证双写后一次通过：`the upper 42% of the frame is completely empty background reserved for typography` + `text placed only in that empty background, never on the product` + `the pouch surface is completely blank: no text, no logo, no label`。

**固定写法（三句必写）**

1. `LAYOUT:` 明确产品占画面百分比与位置（如 lower 55%, slightly right of center）。
2. `TYPOGRAPHY, placed only in the empty background above the product, never on the product:` 后接逐字文字块。
3. `the package surface is completely blank: no text, no logo, no label` —— 否定句必须单独成句。

**兜底两步法**：文字密集屏（≥4 个文字块）或一次仍串位时，先生成无字场景图，再用 `image_edit` 按“top 18% area / bottom strip”分区排字，一次只加一组文字。这样版式可控，且改字不用重出整张。

## 5. 编辑保真 / Edit fidelity
`image_edit` 只做“最小必要修改”，一次只改一件事：

- 明写**只改什么**：`change only the headline text area; keep packaging, product shape, logo, lighting and background unchanged`。
- 明写**不许动什么**：包装结构、字标、颜色、logo 位置、籽粒分布。
- 改文字时给区域描述（`top 18% area`），不要给模糊的“上面”。
- 局部改完再整体看一遍光比是否断裂。

## 6. 从 GPT 通道到本软件 / Mapping to this platform

| 上游做法 | 本软件落地 |
|---|---|
| `gpt-image-2.5-flare` / `sunburst` 双模型路由 | 统一用 `seedream_5.5`；探索稿与定稿靠“重出 vs 局部改”区分，不切模型 |
| `quality: low/medium/high` | 用尺寸与 prompt 精度控制：草稿 1024 级，定稿 1330×1773（3:4） |
| `imagegen.sh` + `IMAGE_API_KEY` | **不执行**；`image_gen`（文生图）/ `image_edit`（保产品） |
| 英文 prompt + 英文文字 | 主体描述可用英文（模型遵循更稳），**图内中文文字一律写在引号里并逐字列出** |
| Step 7 `compliance_check.py` | 合规仍走 S5 `compliance-rules.md`，脚本不跑 |

## 7. 食物类默认参数 / Food defaults

瓜子、坚果这类高频品类，直接套这组参数起手，再按品牌微调：

- 底色：暖白 `#F7F4EF` 或深炭 `#2B2B28`；同一套图只用一种底色体系
- 光：左上 45° 柔光 + 右侧自然衰减，接触影清晰可见
- 镜头：`85mm look, f/2.8`，俯拍 30–45° 或平视微俯
- 道具：亚麻布、原木托盘、牛皮纸、少量散落籽粒（**不写品牌、不写竞品包装**）
- 质感关键词：`visible paper fiber`、`matte shell with faint sheen`、`a few broken kernels`、`natural color, no saturation boost`
- 文字：主标 6–10 字宋体、副标 4–6 字、单一暖金强调色；单屏文字块 ≤3 个

## 8. 交付前自检 / Pre-delivery check

1. 五要素是否齐全，材质是否点名（不是形容词）。
2. 是否出现禁词；是否只剩平光、无接触影。
3. 留白是否 ≥35%，主体是否非对称。
4. 每个文字块是否是逐字字符串、字号是否可读、是否只出现一次。
5. 产品结构、包装、字标是否与实物/参考一致，没被“美化”改形。
6. 主张类文字（非油炸/零添加/有机）是否有证据支撑，无证据是否已删。
