# 01｜Gemini 机制拓扑提炼与 BioRender 高命中英文词库

本手册指导 **Step 1（Gemini 信息处理）** 的结构化输出格式，以及 **Step 2（Antigravity 图标采购清单）** 的 BioRender 原生英文词库映射。

---

## 1. Step 1 Gemini 机制简报标准模板（`01_gemini_mechanism_brief.md`）

派发给 `Gemini CLI`（`--approval-mode plan`）时，要求严格按以下 4 节输出（总长控制在 40–60 行，高信息密度，零空话）：

```markdown
# 机制拓扑与证据简报：<课题/通路简称>

## 1. 证据边界表（严禁越界）
| 编号 | 科学命题 / 通路连接 | 证据等级（本文实测 / 文献既有 / 待验证假设） | 原始出处（页码/图号/数值） | 绘图表达约束 |
| --- | --- | --- | --- | --- |
| E1 | GalNAc-LYTAC 同时结合胞外 EGFR 与肝细胞表面 ASGPR | 本文实测 (`K_D = 1.8 nM`) | Fig. 2B, p. 4 | 实线双向结合，标注 `K_D` |
| E2 | 内体酸化 (`pH 5.5`) 触发配体解离，ASGPR 循环回膜 | 文献既有 | Ahn et al., Nat Chem Biol (2021) | 实线循环箭头回质膜 |
| H1 | 溶酶体组织蛋白酶裂解环肽连接子释放游离载荷 | 待验证假设 | 实验草稿第 3 节 | 虚线箭头 + `?` 标记，不画成定论 |

## 2. 空间隔室与拓扑层级（按视觉动线排序）
1. `Extracellular Space`（胞外区：游离配体、抗体/偶联物、靶标胞外域）
2. `Plasma Membrane`（质膜双分子层：跨膜受体朝向——N 端胞外/C 端胞内须核准）
3. `Early / Late Endosome`（早/晚内体：腔内 `pH 5.5–6.0` 酸性环境）
4. `Lysosome`（溶酶体：降解碎片）

## 3. 有向因果边清单（唯一逻辑真源）
- `[GalNAc-LYTAC]` —(Binds / Bridges)→ `[EGFR (extracellular)]` + `[ASGPR]` @ Plasma Membrane
- `[Ternary Complex]` —(Clathrin-mediated endocytosis `→`)→ `[Early Endosome]`
- `[Acidic pH 5.5]` —(Dissociates `⇢`)→ `[ASGPR recycles to Plasma Membrane]` + `[EGFR traffics to Lysosome]`
- `[Lysosome]` —(Degrades `⊗`)→ `[EGFR fragments]`

## 4. 必备定量参数与角标
- 仅保留支撑核心机制的 1–3 个关键条件（如 `pH 5.5`、`K_D = 1.8 nM`），其余次要缓冲液参数不入图。
```

---

## 2. BioRender 高命中英文检索词典（Icon Shopping List 速查）

BioRender 搜索框对**简洁、标准解剖/分子通用英文名词**命中率最高；切忌输入长串修饰语或罕见基因别名（先搜通用结构图标，再用文字标签标具体蛋白名，如搜 `receptor tyrosine kinase` 后标 `EGFR`）。

### 2.1 膜结构与亚细胞器（Membranes & Organelles）
| 生物对象 | 首选检索词（Primary Term） | 备选检索词（Fallback Term） | 排版提示 |
| --- | --- | --- | --- |
| 磷脂双分子层 | `phospholipid bilayer` | `cell membrane` / `membraneflat` | 跨膜机制首选直线或微弧双分子层，置底降不透明度 |
| 内吞凹陷 / 网格蛋白 | `clathrin-coated pit` | `endocytosis membrane` | 衔接质膜与早内体过渡 |
| 内体（早/晚） | `endosome` | `vesicle bilayer` | 用柔和浅底圆形区分腔内酸性区 |
| 溶酶体 | `lysosome` | `lytic vesicle` | 内置少量水解酶小点或降解碎片 |
| 线粒体 | `mitochondrion` | `mitochondria cross section` | 涉及铁死亡/ROS/凋亡时用剖面款展示嵴 |
| 细胞核 / 核膜孔 | `nucleus membrane` | `nuclear pore` / `chromatin` | 转录调控仅画底部或右侧局部核膜弧线，省空间 |
| 内质网 / 高尔基体 | `endoplasmic reticulum` | `golgi apparatus` | 置于核膜外侧，低饱和灰蓝/灰绿底 |

### 2.2 受体、蛋白、多肽与靶向偶联物（Proteins, Peptides & Conjugates）
| 生物对象 | 首选检索词（Primary Term） | 备选检索词（Fallback Term） | 排版提示 |
| --- | --- | --- | --- |
| 受体酪氨酸激酶 (EGFR/HER2) | `receptor tyrosine kinase` | `dimeric receptor` / `transmembrane receptor` | 注意胞外结合域与胞内激酶域方向 |
| GPCR 七次跨膜受体 | `GPCR` | `7-transmembrane receptor` | 搭配 `G protein` (`alpha/beta/gamma`) |
| 凝集素/去唾液酸糖蛋白受体 (ASGPR) | `lectin receptor` | `trimeric receptor` / `transmembrane receptor` | 三聚体糖识别域朝向胞外/内体腔内！ |
| 单克隆抗体 / ADC / LYTAC 骨架 | `IgG antibody` | `antibody-drug conjugate` / `bispecific antibody` | Fab 端对准抗原表位，Fc 或连接子挂配体 |
| 环肽 / 多肽配体 | `cyclic peptide` | `peptide chain` / `linear peptide` | 复杂真实化学结构优先由 RDKit 导出透明 PNG 上传 (`Uploads`) |
| 糖簇 / GalNAc 配体 | `GalNAc` | `monosaccharide` / `glycan` | 三触角 `Tri-GalNAc` 可用 3 个黄色/陶土色六边形/方形糖单元组合 |
| PROTAC / 分子胶 / E3 连接酶 | `ubiquitin ligase complex` | `proteasome` / `PROTAC` | 搭配 `ubiquitin` 小圆标连串 (`polyubiquitin`) |
| 降解产物 / 蛋白碎片 | `degraded protein` | `peptide fragments` | 置于溶酶体或蛋白酶体出口 |

### 2.3 核酸、基因编辑与纳米递送（Nucleic Acids & Delivery）
| 生物对象 | 首选检索词（Primary Term） | 备选检索词（Fallback Term） | 排版提示 |
| --- | --- | --- | --- |
| 双链 DNA / 启动子转录区 | `DNA double helix` | `gene promoter` / `transcription start site` | 转录激活配直角折线箭头 `↱` |
| mRNA / siRNA / ASO | `mRNA` | `siRNA` / `single stranded RNA` | 注意 5' 帽与 poly(A) 尾语义 |
| 脂质纳米粒 (LNP) / 脂质体 | `lipid nanoparticle` | `liposome` / `micelle` | 剖面款可展示内部包裹的核酸或小分子 |
| 外泌体 / 细胞外囊泡 | `exosome` | `extracellular vesicle` | 表面可插靶向肽或膜蛋白 |

### 2.4 实验器材与动物/临床模型（Assays & In Vivo Workflows）
| 生物对象 | 首选检索词（Primary Term） | 备选检索词（Fallback Term） | 排版提示 |
| --- | --- | --- | --- |
| 小鼠给药模型 | `mouse` | `mouse injection` / `xenograft mouse` | 注意尾静脉 (`IV`)、腹腔 (`IP`)、皮下瘤位置 |
| 微孔板 / 高通量筛选 | `96-well plate` | `384-well plate` / `microplate` | 搭配移液器 `pipette` 或酶标仪 `plate reader` |
| 质谱 / 色谱 / 流式 / SPR | `mass spectrometer` | `flow cytometer` / `HPLC` | 仪器图标保持同一底边基线水平对齐 |

---

## 3. 标准箭头与修饰角标语义（严禁混用）

- **激活 / 催化 / 下游促进**：实线单向锐箭头（`→`，线宽 `1.5–2 pt`）
- **抑制 / 阻断 / 拮抗**：实线平头 T 型端（`⊣` / blunt bar end，严禁用普通箭头加红叉代替标准抑制线）
- **空间转位 / 内吞运输 / 循环回膜**：平滑弧线或长虚线单向箭头（`⇢`）
- **转录激活 / 基因表达上调**：启动子位点直角折线箭头（`↱`）旁配细小上箭头 `↑`
- **待验证假设 / 推测旁路**：短虚线 + 线上小号 `?`
- **翻译后修饰角标**：`P`（磷酸化）、`Ub`（泛素化）、`Ac`（乙酰化）、`Me`（甲基化）统一用小号实心圆标贴靠修饰位点，全图字号与圆径一致。
