# 02｜Antigravity 绘图指令规范、Codex 四维审核与主脑裁决准则

本手册覆盖 **Step 2（Antigravity 设计指令）**、**Step 3（Codex 只读挑刺）** 与 **Step 4（Antigravity 独立裁决）**。

---

## 1. Step 2 Antigravity 绘图蓝图标准结构（`02_antigravity_drawing_spec.md`）

### 1.1 画布尺寸与下游场景对齐表
| 下游目标场景 | 推荐 BioRender 画布尺寸 | 背景设置 | 最小字号红线 | 标题规则 |
| --- | --- | --- | --- | --- |
| `tting-ppt-skill` 单主图页 | `12 x 6.75 in` 或 `10 x 5.625 in` (`16:9`) | `#FFFFFF`（导出后 `multiply_onto_paper` 融于 `#FAF9F5` / `#FCFBF8`）或直设 `#FAF9F5` | `≥ 14 pt` | **不放图内总标题**（由 PPT 页眉承载） |
| `tting-ppt-skill` 双栏/左文右图页 | `7.5 x 6.5 in`（近 `4:3` 竖稳构图） | `#FFFFFF` 或透明底 PNG | `≥ 14 pt` | **不放图内总标题** |
| 期刊单栏 Figure 子图 (`1-column`) | `3.5 x 2.6 in` (`89 mm` 宽) | `#FFFFFF` (`300–600 DPI` / PDF / SVG) | `7–9 pt` Arial / Helvetica | 仅保留子图外角标 `a / A`，图内无横幅标题 |
| 期刊通栏 Figure / Graphical Abstract | `7.2 x 3.6 in` (`183 mm` 宽) | `#FFFFFF` | `8–10 pt` | 无冗余标题与口号式底栏 |

### 1.2 学科色盘同步（与 `tting-ppt-skill` 无缝一致，严禁彩虹配色）
每张 BioRender 图只选 **1 套色盘**，严格遵守 **「70% 留白与浅灰隔室 + 20% 冷静主通路色 + ≤ 10% 唯一突破强调色」**：

| 学科方向 | 隔室浅底色 | 对照/失活冷灰 | 主通路深色 (`Primary`) | 唯一核心突破强调色 (`Accent`) |
| --- | --- | --- | --- | --- |
| 药学 / 环肽 / 靶向降解 (`plant_synbio` 默认) | `#EEF2F0` | `#B8C0BE` | 松烟墨绿 `#2F4540` | 陶土暖橙 `#D97757` |
| 结构生医 / 细胞信号 (`biomed`) | `#EBF1F3` | `#BCC6CA` | 深池青蓝 `#1E4D5C` | 珊瑚砖红 `#B54A3A` |
| 计算化学 / AI 分子设计 (`comp_chem`) | `#ECEFF4` | `#C2C7D0` | 深群青蓝 `#1B365D` | 赭石赤陶 `#C45B3A` |
| 临床医学 / 肿瘤免疫 (`clinical_immuno`) | `#F3ECEE` | `#C9BFC2` | 深勃艮第 `#5A2328` | 松针青绿 `#2E5B6B` |
| 纳米材料 / 递送系统 (`materials_ai`) | `#EDF0F4` | `#C4CAD2` | 岩灰深蓝 `#24292E` | 钴蓝强调 `#2B6CB0` |
| 神经科学 / 交叉综述 (`neuro_interdisciplinary`) | `#EFEFF4` | `#C5C5D0` | 静谧靛蓝 `#2E3454` | 莫兰迪红 `#C0564B` |

> **强调色纪律**：全图只能把 `Accent` 赋给**真正的核心干预分子或关键转折步骤**（例如你设计的 `GalNAc-LYTAC` 配体簇，或新发现的变构口袋），靶蛋白、细胞膜、内体、背景细胞器一律用 `Primary` 或低饱和冷灰/浅底，绝不给每个蛋白分配不同鲜艳颜色！

### 1.3 画布文案清洗铁律（零 AI 腔）
1. **禁止双行解释套娃**：节点只写名称或 `名称 + 关键定量条件`（如 `Early Endosome (pH 5.5)`），严禁下方跟一行小字解释“酸性环境促使复合物解离”。
2. **禁止拼接符号与前缀**：零 `·` 中点链、零 `类别：内容` 冒号标签、零并列 `01/02/03` 编号（仅真正的时序步骤 `Step 1 → Step 2 → Step 3` 可标序号，或直接靠单向箭头表达顺序）。
3. **字体与角标规范**：英文论文图统一 `Arial` 或 `Helvetica`；嵌入中文学术 PPT（`tting-ppt-skill`）时中文标签用清晰印刷字体、英文/基因/数值用 `Times New Roman` 或统一无衬线，化学式与离子的上下标（`Ca²⁺` / `H⁺` / `K_D`）规范书写。

### 1.4 BioRender `Leo` / `Generate Editable Figure` 英文指令构造配方
BioRender 内置 AI 生成器（`Leo` 与 `AI Tools -> Generate Editable Figure`）对**空间分区 + 左到右顺序 + 明确实体与箭头动作 + 简洁留白要求**响应最佳。指令必须写成一段结构清晰的英文正向描述：

```text
Create an editable 2D scientific mechanism figure on a clean white canvas (<WIDTH> x <HEIGHT> in, landscape layout with generous outer margins):
- Spatial zones from left to right (or top to bottom): [Zone 1: ...], [Zone 2: ...], [Zone 3: ...].
- Step 1 ([Zone 1]): [Entity A] binds [Entity B] and [Entity C] on the [compartment]...
- Step 2 ([Zone 2]): Arrow showing [process, e.g., clathrin-mediated endocytosis] into [compartment]...
- Step 3 ([Zone 3]): Inside [compartment], [condition] causes [branch A: recycling arrow back to membrane] and [branch B: degradation inside lysosome].
- Style & palette: Flat 2D publication vector style (Nature Reviews aesthetic), muted teal-green (#2F4540) for primary receptors, neutral gray (#B8C0BE) for membranes and vesicles, warm terracotta (#D97757) strictly on [focal molecule], concise 1-3 word labels only, zero explanatory paragraphs, zero title banner.
```

---

## 2. Step 3 Codex 只读四维审核清单（`03_codex_audit_report.md`）

Codex 在 `-s read-only` 模式下逐项核查以下 4 个维度，输出结构化分级报告：

1. **科学拓扑与生物学真实性（权重最高，违规计 `P0`）**
   - 跨膜受体/糖蛋白拓扑朝向是否正确（例如内吞进入内体后，原本朝向胞外的配体结合域必须朝向**内体腔内 lumen**，绝不能翻到胞质侧！）；
   - 激活（`→`）与抑制（`⊣`）极性是否与 `01_gemini_mechanism_brief.md` 100% 一致；
   - 待验证假设是否误用实线画成了已证实机制；数值、单位与出处是否准确。
2. **BioRender 检索可执行性与构图防撞（计 `P1`）**
   - `Icon Shopping List` 中是否存在 BioRender 搜不到的生僻缩写而未配通用结构检索词；
   - 动线是否存在不必要的长跨度交叉箭头（可通过左右对调两个受体或将循环箭头走上方弧线消除交叉）；
   - 单张画布独立图标组是否超过 `12–15` 组导致拥挤。
3. **顶刊视觉克制与文案红线（硬红线违规计 `P0`，微调计 `P1`）**
   - 是否出现解释性副行小字、`·` / `:` AI 标签、并列数字编号；
   - 是否使用了超过 1 种高饱和强调色或刺眼纯黄/荧光色；
   - 若目标是嵌入带页眉的 PPT，是否误留了重复的图内大标题。
4. **下游导出契合度（计 `P1` / `P2`）**
   - 画幅长宽比与目标 PPT 图区或期刊栏宽是否匹配；四周是否预留 `≥ 12%` 呼吸边距防贴边裁切。

---

## 3. Step 4 Antigravity 自主裁决准则（`04_antigravity_decision_log.md`）

Antigravity 收到 `03_codex_audit_report.md` 后，**绝不全盘照单全收**，按下列标准逐条裁决：

| Codex 意见类型 | Antigravity 默认裁决 | 处理方式 |
| --- | --- | --- |
| 指出跨膜朝向反了、箭头正负号反了、内体腔内外画反、假设越界 | **`ACCEPT`（必改）** | 立即修正 `04_final_locked_spec.md` 拓扑描述与检索备注 |
| 指出某个生僻蛋白名在 BioRender 难搜到，建议换更准的通用结构词 | **`ACCEPT`（采纳）** | 更新 `Icon Shopping List` 主检索词 |
| 指出两条箭头交叉，建议调整分支走向（如回收走上弧、降解走右直） | **`ACCEPT`（采纳）** | 优化空间动线指令 |
| 建议“补充更多上下游旁路分子/辅因子使机制更全面” | **`REJECT`（驳回）** | 理由：非本文核心证据链，加入会稀释视觉焦点并压缩 `35%` 留白红线 |
| 建议“为每个箭头或名词增加一行详细文字说明帮助读者理解” | **`REJECT`（驳回）** | 理由：违反零解释副文案红线；详细说明应留在论文 Figure Legend 或口头讲稿中 |
| 建议“用红、绿、蓝、紫分别区分四个并列蛋白” | **`REJECT`（驳回）** | 理由：违反单强调色纪律，保持主色 + 冷灰 + 唯一突破点亮色 |
