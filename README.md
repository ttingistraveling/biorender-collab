# biorender-collab

用 Codex 单独绘制科研机制图、实验流程图和图形摘要，也可由 Gemini、Antigravity 和 Codex 分工完成。支持从原始材料整理证据、生成 Leo 指令、复核画布和检查导出图片。

| 需要做什么 | 从这里开始 | 交付内容 |
| --- | --- | --- |
| 离线整理方案 | [模拟机制图](examples/demo.json) · [双输入研究方案](examples/dual_input.json) | HTML 执行包、来源表、图标清单、英文指令 |
| 用 Codex 实际绘图 | [单端流程](references/04_codex.md) · [BioRender 续接与双语交付](references/05_delivery.md) | 在线预览、可用的编辑链接及核查记录 |
| 三方分工 | [技能入口](SKILL.md) · [Edge 执行](references/03_edge_execution_and_export.md) | 机制简报、蓝图、独立审核、裁决记录及成图 |
| 验收本地 PNG 或 JPEG | [图片检查脚本](scripts/check_exported_figure.py) | 像素、DPI、透明背景、空图和边距检查 |

## Codex 单端快速开始

在 Codex 中说「用 biorender-collab，先由 Codex 根据这份材料做图，交付可编辑图和核查记录」。Codex 负责读材料和填写结构化输入。单端流程无需 Gemini、Antigravity 或 Edge。实际在线绘图取决于可用的 BioRender 连接与账户权限。

在仓库根目录可离线试跑 [模拟数据](examples/demo.json)，不消耗绘图额度。

```bash
python3 scripts/codex_workflow.py examples/demo.json --project . --target ppt
python3 scripts/codex_workflow.py examples/dual_input.json --project . --target ppt
```

打开命令输出的 `index.html`，可查看证据、图标检索词、色号与 Leo 指令。该命令只生成执行包。详见 [输入字段、在线绘图和版本恢复](references/04_codex.md)。

若要验收图片或运行测试，先在 Python 3.9+ 环境安装 Pillow。

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 scripts/check_exported_figure.py figure.png --target journal --json
```

双输入示例将 DEL 富集信号和靶标结构同时送入 AI 设计，再依次展示库外候选、无 DNA 标签合成和拟开展的亲和力测定。示例只包含模拟研究计划，不含真实实验数据。

## 三方协同流程

1. **Step 1｜Gemini 信息处理与机制拓扑提炼**（[01_mechanism_and_icons.md](references/01_mechanism_and_icons.md)）
   - 由 `Gemini CLI` 在 `--approval-mode plan` 只读沙箱中消化论文 PDF 或实验草稿；
   - 强制分离**本文实测事实**、**文献既有背景**与**待验证假设（虚线 `?`）**，输出空间隔室清单与有向因果边至 `01_gemini_mechanism_brief.md`。
2. **Step 2｜Antigravity 顶刊绘图蓝图与执行指令设计**（[02_blueprint_and_audit.md](references/02_blueprint_and_audit.md)）
   - 由 `Antigravity` 设计画布尺寸、视觉动线（`35%–40%` 呼吸留白 + `≥ 12%` 防贴边安全距）、BioRender 高命中英文 `Icon Shopping List`、与 `tting-ppt-skill` 同步的单强调色学术色盘、去 AI 味文案与 `Leo / Generate Editable Figure` 英文生成指令，输出 `02_antigravity_drawing_spec.md`。
3. **Step 3｜Codex 四维独立只读审核并汇报**（[02_blueprint_and_audit.md](references/02_blueprint_and_audit.md)）
   - 由 `Codex CLI` 在 `-s read-only` 沙箱中从**跨膜/内体生物学拓扑、BioRender 可检索性、单强调色与零副文案红线、下游画幅匹配度**四个维度挑刺，只向 Antigravity 输出 `P0 / P1 / P2` 分级报告 `03_codex_audit_report.md`，绝不擅自改稿。
4. **Step 4｜Antigravity 自主裁决与指令定稿**（[02_blueprint_and_audit.md](references/02_blueprint_and_audit.md)）
   - 由 `Antigravity` 独立逐条裁决 `ACCEPT / PARTIAL / REJECT`（必改 `P0` 科学拓扑硬伤；主动驳回堆砌旁路分子、添加解释性副行小字或彩虹配色等建议），输出 `04_antigravity_decision_log.md` 与唯一锁定指令 `04_final_locked_spec.md`。
5. **Step 5｜Gemini 在 Microsoft Edge 执行绘图 + 截屏验收与导出质检**（[03_edge_execution_and_export.md](references/03_edge_execution_and_export.md)）
   - 双通道自适应：优先由 `Gemini CLI`（`--approval-mode yolo`）通过 `edge-devtools` MCP（及可选官方 BioRender MCP）操控已打开的 Microsoft Edge BioRender 画布，内置针对 BioRender 图标网格无障碍树与 HTML5 `<canvas>` 的实测避坑策略；受限时无缝降级输出一键执行包；
   - 导出后通过 `scripts/check_exported_figure.py` 检查像素宽度、空白图与四边留白，300 DPI 元数据在期刊模式强制检查，PPT 模式仅提示（避免 `ASSET_EDGE_CLIPPING`），直通 `tting-ppt-skill` 的 `assets/` 或论文排版。

## 目录结构

- [SKILL.md](SKILL.md)：单端与三方模式选择、执行步骤及审核要求
- `references/`
  - [01_mechanism_and_icons.md](references/01_mechanism_and_icons.md)：机制简报模板、BioRender 高命中英文图标检索词典、标准箭头与修饰角标语义
  - [02_blueprint_and_audit.md](references/02_blueprint_and_audit.md)：画布规格、学科低饱和单强调色色盘、Leo 提示词配方、Codex 四维审核与主脑裁决表
  - [03_edge_execution_and_export.md](references/03_edge_execution_and_export.md)：Microsoft Edge 中 `app.biorender.com` 真实控件映射、两大 DOM/WebGL 陷阱解法与下游导出桥接
  - [04_codex.md](references/04_codex.md) 单端输入格式、版本保存与校验
  - [05_delivery.md](references/05_delivery.md) 研究方案画法、在线任务恢复和双语交付
- `scripts/`
  - [codex_workflow.py](scripts/codex_workflow.py) 离线执行包生成与归档
  - [biorender_preflight.py](scripts/biorender_preflight.py)：环境与三方额度预检 + `.biorender-collab/` 任务板初始化
  - [check_exported_figure.py](scripts/check_exported_figure.py)：导出成图分辨率、背景透明度与四边防贴边自动质检

## 安装与配置

### 1. 安装 Codex 单端技能

适合首次安装。已有克隆时在原仓库内执行 `git pull --ff-only`。三方模式才需要另外配置 Gemini 和 Edge。

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/ttingistraveling/biorender-collab.git ~/.codex/skills/biorender-collab
python3 -m pip install -r ~/.codex/skills/biorender-collab/requirements.txt
```

### 2. 可选的三端共享安装

以下方式与单端安装二选一。

```bash
git clone https://github.com/ttingistraveling/biorender-collab.git ~/Desktop/skill/biorender-collab
pip3 install -r ~/Desktop/skill/biorender-collab/requirements.txt

mkdir -p ~/.gemini/config/skills ~/.agents/skills ~/.codex/skills
ln -sfn ~/Desktop/skill/biorender-collab ~/.gemini/config/skills/biorender-collab
ln -sfn ~/Desktop/skill/biorender-collab ~/.agents/skills/biorender-collab
ln -sfn ~/Desktop/skill/biorender-collab ~/.codex/skills/biorender-collab
```

### 3. 为 `Gemini CLI` 挂载 Microsoft Edge DevTools MCP（macOS）

先在 Microsoft Edge 地址栏访问 `edge://inspect/#remote-debugging` 开启本地调试开关，再执行：

```bash
gemini mcp add -s user --trust \
  --description "Microsoft Edge DevTools MCP for BioRender web canvas" \
  edge-devtools npx -- -y chrome-devtools-mcp@latest \
  --autoConnect \
  "--userDataDir=$HOME/Library/Application Support/Microsoft Edge" \
  --experimentalVision
```

运行预检确认三端与 Edge 全部就绪：

```bash
python3 ~/Desktop/skill/biorender-collab/scripts/biorender_preflight.py --project .
```

## License

[MIT](LICENSE)
