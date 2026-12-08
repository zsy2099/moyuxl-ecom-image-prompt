# GPT-Image 提示词逻辑 + 2026 顶级电商审美 / Prompt logic & 2026 aesthetic baseline

**只借两样东西：GPT-Image 2.x 的提示词组织方式，和 2026 年头部电商的视觉标准。模型不用它的** —— 本软件固定使用内置 `seedream_5.5`（当前可用的最新最强档），出图走 `image_gen` / `image_edit`，不接任何外部端点、不配 key。

Borrow only two things: the prompt organization of GPT-Image 2.x and the 2026 top-tier e-commerce visual standard. **The model is not borrowed** — this platform uses the built-in `seedream_5.5` via `image_gen` / `image_edit`, with no external endpoint or key.

**审美不是套风格**：先看产品物理属性（材质、表面、尺度），再看购买场景（什么时候、在哪儿、和谁），最后用 2026 趋势层校正。同一 SKU 换场景换光换色温，产品结构与字标不变。

---

## 1. 2026 审美基线 / 2026 aesthetic baseline

### 1.1 双层图模型（Dual-layer）

2026 年头部店铺不再争论“白底还是场景”，而是把一套图拆成两层<RichMediaReference>["https://orauria.com/posts/visual-commerce-2026-white-background"]</RichMediaReference>：

| 层 | 作用 | 画面要求 |
|---|---|---|
| Layer 1 事实层 | 首图 / 主图槽位 1，过审与比价 | 纯净中性底、颜色准确、结构准确、标签清晰、边缘干净；白底要真白（#FFFFFF，不偏蓝不偏灰），影要柔但有 |
| Layer 2 故事层 | 槽位 2–8、广告、社媒 | 4–8 张场景族，同一个买家时刻、**同一套光逻辑**，含细节微距与尺度参照 |

硬规则：**一个 SKU 只允许一个世界**。场景族里光位、色温、道具材质必须一致，允许变的只有景别和动作；“一张好看但光是另一个方向”的图直接判废。

### 1.2 减法审美（Attention detox）

2026 的高级的做法是“算过的随意”，不是堆道具<RichMediaReference>["https://airphoto.jp/blog/photo-119"]</RichMediaReference>：

- 道具**最多一件**，且必须是“用过的状态”（半杯水、翻开的书、散落几粒），不是全新摆拍。
- 留白当主角：主体占比 35%–55%，留白 ≥35%。
- **不消灭影子**：侧光 / 半逆光，保留长影与光斑，用光影交代时间感（清晨 / 午后）。
- 质感靠清晰度而非磨皮：亚麻的粗、纸的纤维、壳的微光、果仁的油润，都要能看见。
- 修图只做“让人想摸”，不做“比实物更好看”——过度锐化和纹理幻觉会带来退货<RichMediaReference>["https://www.colorexpertsbd.com/blog/current-trends-in-ecommerce-product-photos/"]</RichMediaReference>。

### 1.3 极简有机（Minimalist organic）

木质、石材、亚麻、牛皮纸这类**原材料质感**作为唯一场景语言，配大面积柔光和柔和过渡<RichMediaReference>["https://www.designkit.com/blog/lifestyle-product-photography-trends"]</RichMediaReference>。适合食品、家居、个护。特征是：低饱和、同色系、单一强调色（暖金 / 鼠尾草绿 / 陶土红择一）。

---

## 2. 提示词结构 / Prompt structure

GPT-Image 2.x 的官方写法是“**先定义交付物，再按标签分段，最后写约束**”，不用迷信特殊语法<RichMediaReference>["http://www.shturl.cc/02b610dfc0ce94a6e55e87bfe96b10e1"]</RichMediaReference>。落到本软件，固定七段：

```text
DELIVERABLE: 用途 + 画幅 + 平台，例：天猫详情页第 3 屏，3:4，竖版
SCENE: 环境、时间、背景材质、氛围
SUBJECT: 主体 + 材质名词 + 状态（不是形容词）
DETAILS: 必须看见的微观细节（纤维、褶皱、籽粒、油光、接触影）
LIGHT: 光源性质 + 方向 + 衰减 + 色温
LENS: 焦段观感 + 景深 + 视角（俯拍 30–45° / 平视微俯）
TEXT: 逐字字符串（引号内）+ 位置 + 字体 + 字号关系 + 只出现一次
CONSTRAINTS: 不许出现的东西（水印、多余文字、logo、竞品包装、变形）
```

写不满七段不是问题，**缺 SCENE / LIGHT / CONSTRAINTS 才是问题**——这三段缺失是“发灰、发平、乱加字”的主因。

### 2.1 材质优先原则

`matte kraft paper with visible fiber` 给了反射率、颗粒、光泽三重约束；`premium` 一个约束都没给。所有主体描述先问一句：**材质名词写了吗？**

### 2.2 光的写法

不写光 = 模型给平光。必须写三件事：**性质**（柔光 / 硬光 / 半逆光）、**方向**（左上 45°、右侧逆光）、**衰减**（向右侧渐弱、接触影清晰）。这是拉开“高级”和“淘宝图”的第一变量。

---

## 3. 文字与版式 / Text and layout

### 3.1 文字渲染

- 逐字写在引号里：`render the text "当季原味" (EXACT, verbatim, no extra characters)`。
- 中文每行 ≤8 字；英文长词逐字母拼：`"B-U-G-U-N-I-A-O" spelled letter by letter`。
- 字体写具体：`Song-style serif, medium weight` / `geometric sans-serif, bold`。
- 加一句 `appears once, perfectly legible`，再补 `no extra text`。
- 出图后逐字核对；错字用 `image_edit` 局部改，不整张重出。

### 3.2 版式分区（内置模型必写三句）

GPT 系列对“文字放在上方空白”这类空间指令遵循度高；内置模型倾向把文字印到产品上。实测有效的写法：

1. `LAYOUT: product occupies lower 55%, slightly right of center`
2. `TYPOGRAPHY, placed only in the empty background above the product, never on the product:`
3. `the package surface is completely blank: no text, no logo, no label`

仍串位就两步走：先出无字场景图 → `image_edit` 按 `top 18% area` / `bottom strip` 分区排字，一次一组。

---

## 4. 反 AI 感 / Anti-AI-tell

模型默认输出“修过的广告大片”，要主动拉回真实：

| 招 | 写法 | 适用 |
|---|---|---|
| 设备锚定 | `shot on iPhone 15 Pro` | UGC、买家秀、社媒 |
| 胶片微颗粒 | `Kodak Portra 400 feel, subtle grain` | 生活方式、场景族 |
| 可见瑕疵 | `one soft crease on the pouch, a few broken kernels` | 实拍类全部 |
| 纪实语言 | `candid, unposed` | 使用中场景 |
| 非对称 | `off-center, unequal negative space` | 几乎全部 |
| 保留影 | `long soft shadow to the right, light falls off toward the edge` | 几乎全部 |

**禁写**：`hyperreal`、`8k`、`ultra detailed`、`flawless`、`perfect`、`masterpiece`、`best quality`、单独的 `professional photography`。这些词把画面推向修图大片分布。

---

## 5. 编辑保真 / Edit fidelity

`image_edit` 只做最小必要修改，一次一件：

- 明写改什么：`change only the headline text area`。
- 明写保什么：`keep packaging geometry, label position, product color, lighting direction and background unchanged`。
- 明写不许加什么：`no added props, no added text, no logo`。
- 改完检查光比是否断裂、产品是否被“美化”改形。

---

## 6. 映射到本软件 / Mapping

| 上游能力 | 本软件做法 |
|---|---|
| GPT-Image-2.6 Flare / Sunburst 双模型 | **不用**；统一 `seedream_5.5`，探索稿与定稿靠“重出 vs 局部改”区分 |
| `quality: low/medium/high` | 用尺寸与 prompt 精度控制：草稿 1024 级，定稿 1330×1773（3:4） |
| `imagegen.sh` + key | **不执行**；`image_gen` / `image_edit` |
| 英文 prompt | 主体描述用英文（遵循更稳），图内中文逐字写引号 |
| `compliance_check.py` | 不跑；合规走 S5 `compliance-rules.md` |

---

## 7. 从产品与场景推导审美 / Derive aesthetics from product & scenario

审美不是套风格，是**从产品物理属性与购买场景推出来的结论**。固定顺序：

1. **物理属性**：形状、尺度、材质、表面（哑光 / 反光 / 透明）、颜色跨度 → 决定光型与镜头。
   高反光与透明要压反光保一条高光带；粗糙哑光要靠侧光打质感；小颗粒散装要俯拍 + 浅景深 + 少量散落。
2. **购买场景**：什么时候吃、和谁、在哪儿 → 决定色温、环境、道具、构图。
   早餐与办公是 5000–5500K 的清爽侧窗光；夜里追剧是 3000–3400K 的单点暖灯 + 压暗；送礼是 4000K 的对称留白。
3. **品类视觉语法**：这个品类买家真正要看什么（食品看壳纹与油润、茶看叶片与水痕、器具看高光与几何、家居看织物纹理与褶皱）。
4. **2026 趋势层**（可调，不是必须）：双层图、减法审美、极简有机、诚实细节。趋势只用来校正“过时感”，不能覆盖前三步的物理事实。
5. **约束层**：品牌色、平台尺寸与规则、合规主张、禁止出现的元素。

**矩阵与脚本**：`references/aesthetic-matrix.json` 收录 7 个品类 × 5 个场景的参数（底、色温、光、镜头、构图、道具上限、材质词、避坑）；`scripts/aesthetic_profile.py` 按品类与场景现场推出参数并生成七段式提示词骨架：

```bash
python3 scripts/aesthetic_profile.py --list
python3 scripts/aesthetic_profile.py --category 坚果炒货 --scene 追剧夜 --platform 抖音
python3 scripts/aesthetic_profile.py --category 茶叶 --scene 早餐办公 --json
```

**判断标准**：同一品牌、同一产品，换场景就该换光与色温（夜场要暖、要暗、要生活痕迹；早餐要亮、要净、要秩序），但**产品结构、包装、字标、品牌色不许变**。这就是“一套图一个世界，不同场景不同房间”。

未收录的品类按上面五步自行推导，并把结论写进项目执行稿，不只依赖矩阵。

---

## 8. 食品类起手参数（矩阵默认值，可被第 7 节覆盖） / Food starting point

下面是矩阵对“坚果炒货 × 早餐办公”的默认取值，换场景以 `aesthetic_profile.py` 的输出为准：

- 底色：暖白 `#F7F4EF` 或深炭 `#2B2B28`；一套图只用一种体系
- 光：左上 45° 柔光（大柔光箱），右侧自然衰减，长影向右，接触影清晰
- 镜头：`85mm look, f/2.8`，俯拍 30–45°
- 道具：亚麻布 / 原木托盘 / 牛皮纸，**最多一件**，其余用“散落几粒”代替
- 质感词：`visible paper fiber`、`matte shell with faint sheen`、`a few broken kernels`、`natural color, no saturation boost`
- 文字：主标 6–10 字宋体、副标 4–6 字、单一暖金强调色、单屏文字块 ≤3

---

## 9. 交付前九条硬指标 / Nine hard checks

1. 材质名词是否点名，是否只是形容词。
2. 光是否有方向、有衰减、有接触影（不是平光）。
3. 留白 ≥35%，主体是否非对称。
4. 道具是否 ≤1 件，是否有“用过的状态”。
5. 色彩是否 ≤3 色、是否同色系、是否单一强调色。
6. 场景族内光位与色温是否一致（一个 SKU 一个世界）。
7. 每个文字块是否逐字、只出现一次、字号可读、≤3 块。
8. 产品结构 / 包装 / 字标是否与实物一致，是否被过度锐化或改形。
9. 主张类文字（非油炸 / 零添加 / 有机）是否有证据，无证据是否已删。
