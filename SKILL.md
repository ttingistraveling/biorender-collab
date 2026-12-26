---
name: biorender-collab
description: Use with Codex alone or in a team when creating, redesigning, auditing, or exporting BioRender scientific figures, mechanism diagrams, signaling pathways, experimental workflows, or graphical abstracts—especially when coordinating Gemini, Antigravity, and Codex, driving BioRender in Microsoft Edge or BioRender MCP/AI plugins, or preparing BioRender exports for academic PPTs (such as tting-ppt-skill) and journal multi-panel figures.
---

# BioRender 绘图工作流 (`biorender-collab`)

## 选择执行方式

用户指定先用 Codex、只用 Codex，或当前入口为 Codex 且未要求三方时，按 [Codex 单端流程](references/04_codex.md) 执行。由 Codex 读取来源并编写输入，运行 `scripts/codex_workflow.py`，自检、绘图和验收。单端模式不运行下方三方预检，不代签其他角色。已有三方任务继续保留原记录。

用户要求三方协同或由 Antigravity 总控时，执行下列步骤。以下角色和通道约束仅适用于三方模式。

研究方案图使用 `planned` 与 `feeds into` 表示拟开展的步骤。绘制双输入流程、恢复在线任务或交付双语版本时，按 [绘图与交付指南](references/05_delivery.md) 执行。

## 三方协同

以 **Antigravity 为总控与视觉设计师**，串联 **Gemini（信息提炼 + 最终网页/插件执行）** 与 **Codex（独立只读挑刺审核）**，严格按以下 **5 个门禁步骤** 完成顶刊级 BioRender 科研机制图与路线图生产。

**核心铁律（零角色冒充 & 主脑独立裁决）**：
1. **严禁单会话冒充多 Agent**：每一步必须通过真实 CLI / MCP 通道调用对应端，并在 `<project>/.biorender-collab/` 落盘交接产物；任一端无连接、未登录或零额度时显式标记 `BLOCKED` 并输出人工交接包，绝不伪造自动调用。
2. **Codex 只审不改，Antigravity 自主裁决**：Step 3 中 Codex 必须运行于 `-s read-only` 沙箱，仅向 Antigravity 汇报分级问题清单；Step 4 由 Antigravity 独立判断是否采纳（防止盲目堆砌标签、色彩过载或破坏留白）。
3. **浏览器锁死 Microsoft Edge**：网页端操作统一通过 `edge-devtools`（或同源 `--userDataDir=.../Microsoft Edge` 的 DevTools MCP）连接本地已登录的 Microsoft Edge，禁止调用内置 webview，禁止绕过登录/验证码。

---

## Step 0｜环境预检与工作区初始化（必做）

开始前在目标项目目录运行预检脚本（同步检查三方额度、Edge 远程调试连接、`Gemini CLI` 的 `edge-devtools` / `biorender` MCP 状态，并初始化 `.biorender-collab/` 目录与任务板）：

```bash
python3 "<skill-dir>/scripts/biorender_preflight.py" \
  --project "<project-dir>" \
  --conv "<conversation-id>" \
  --title "BioRender 机制图三方协同" \
  --init
```

- 若 `Codex 5h 剩余 < 15%`（外援保底档），严格将 Codex 预算锁定为 **Step 3 单次精审（1 pass）**。
- 若用户希望在右侧栏查看实时进度，运行 `"$HOME/.local/bin/agy-workbench" --conv "<conversation-id>" sync` 刷新 `workbench.html`。

---

## Step 1｜Gemini 信息处理与机制拓扑提炼（只读侦察）

详细规范：[01_mechanism_and_icons.md](references/01_mechanism_and_icons.md)

- **执行者**：`Gemini CLI`（`--approval-mode plan` 严格只读，隔离长文献/草稿上下文）
- **调用模板**：
  ```bash
  "$HOME/.local/bin/agy-workbench" --conv "<conversation-id>" run-gemini \
    -C "<project-dir>" --approval-mode plan --step 1 \
    --out "<project-dir>/.biorender-collab/01_gemini_mechanism_brief.md" \
    "<自包含侦察指令：输入文献/草稿路径 + 提炼证据边界表、亚细胞空间隔室、有向因果边与修饰态、定量参数与出处，控制在 60 行内>"
  ```
- **必含四要素产出（`01_gemini_mechanism_brief.md`）**：
  1. **证据边界表**：严格区分 `本文实测事实`、`文献既有背景` 与 `待验证假设`（假设边必须标注虚线/问号语义，严禁画成既成定论）；
  2. **空间隔室清单**：明确从外到内或从左到右的解剖/亚细胞分区（如 `Extracellular Space → Plasma Membrane → Early Endosome → Lysosome`）；
  3. **有向因果拓扑**：每条边标明 `主体 —[动作类型: Activation → / Inhibition ⊣ / Translocation ⇢ / Degradation ⊗ / Transcription ↱]→ 客体` 及修饰态（`P`, `Ub`, `pH`, 构象变化）；
  4. **角标与出处**：需保留的关键数值（如 `K_D`, `IC50`, `pH 5.5`）及论文图号出处。
- **门禁**：无悬空分子节点、无因果方向歧义、假设与实测已显式分离。

---

## Step 2｜Antigravity 设计顶刊绘图蓝图与执行指令（主脑设计）

详细规范：[02_blueprint_and_audit.md](references/02_blueprint_and_audit.md)

- **执行者**：`Antigravity`（先同步工作台状态：`agy-workbench --conv "<conversation-id>" step 2 --owner Antigravity --status running --action "设计 BioRender 绘图蓝图与可执行指令"`）
- **必含六模块产出（`<project-dir>/.biorender-collab/02_antigravity_drawing_spec.md`）**：
  1. **画布与交付规格**：明确下游用途（嵌入 `tting-ppt-skill` 幻灯片 / 期刊 Figure 子图 / Graphical Abstract）、精确画布尺寸（如 `16:9` 幻灯片用 `12 x 6.75 in` 或 `10 x 5.625 in`；单栏期刊图 `3.5 x 2.8 in`）、底色（纯白 `#FFFFFF` 供 `multiply` 融纸，或暖纸色 `#FCFBF8` / `#FAF9F5`）。
  2. **空间分区与动线骨架**：锁定视觉阅读动线（左→右时间/通路演进，或上→下跨膜转导），保证 `35%–40%` 呼吸留白与四周 `≥ 12%` 安全边距（杜绝下游 `ASSET_EDGE_CLIPPING`）。
  3. **BioRender 英文图标采购清单（Icon Shopping List）**：逐个实体给出 `BioRender 高命中英文主检索词`、`备选检索词`、`筛选标签（Icons / Templates）`、`状态角标` 与 `所在分区`（高频词库见 [01_mechanism_and_icons.md](references/01_mechanism_and_icons.md)）。
  4. **克制学术色盘与箭头规范**：绑定唯一一套学科色盘（与 `tting-ppt-skill` 6 大双色主题及 Nature P1–P7 同步）：**1 个冷静主通路色 + 冷灰背景/对照色 + 全图最多 1 个核心突破强调色**（严禁五颜六色彩虹配图）。
  5. **去 AI 味画布文案表**：
     - **零解释性副行小字**（严禁在节点名下再挂一行灰色解释）；
     - 禁用 `·`、`:` 标签前缀、并列 `01/02` 编号及宣传套话；中英文与数字单位间留半角空格；
     - 若下游嵌入已有页眉标题的 PPT 页面，**画布内部不再重复放置大标题**。
  6. **Step 5 Gemini 可执行指令块**：同时给出 ① 可直接投入 BioRender `Leo` / `Generate Editable Figure` 的英文结构化生成指令；② 分步画布调整与图标替换清单。
- **门禁**：六模块齐全、强调色不超过 1 处核心机制突破、所有检索词均为标准英文生物医学名词。

---

## Step 3｜Codex 独立只读审核并汇报给 Antigravity（只审不改）

详细规范：[02_blueprint_and_audit.md](references/02_blueprint_and_audit.md)

- **执行者**：`Codex CLI`（强制 `-s read-only` 沙箱，禁止修改任何规格文件）
- **调用模板**：
  ```bash
  "$HOME/.local/bin/agy-workbench" --conv "<conversation-id>" run-codex \
    -s read-only -C "<project-dir>" --step 3 \
    --out "<project-dir>/.biorender-collab/03_codex_audit_report.md" \
    "Goal: Audit 02_antigravity_drawing_spec.md against 01_gemini_mechanism_brief.md and source facts.
  Scoped Files: .biorender-collab/01_gemini_mechanism_brief.md, .biorender-collab/02_antigravity_drawing_spec.md (READ-ONLY).
  Check 4 dimensions: (1) Biological/topological accuracy & hypothesis boundary; (2) BioRender icon searchability & arrow-crossing/crowding risk; (3) Palette restraint (<=1 accent) & copy redlines (zero subtext/colons/middle-dots); (4) Target size/DPI/PPT-or-Figure fit.
  Output Format: Concise findings grouped strictly into P0 (Must-Fix Scientific/Hard Redline), P1 (Layout/Icon Searchability Improvement), P2 (Optional Polish), with exact section references. Do NOT rewrite files."
  ```
- **阻塞处理**：若 `Codex CLI` 无额度或断连，立即标记 `BLOCKED`，向用户输出可复制的审阅交接包，不冒充已审。

---

## Step 4｜Antigravity 自主裁决与指令定稿（主脑判断）

详细规范：[02_blueprint_and_audit.md](references/02_blueprint_and_audit.md)

- **执行者**：`Antigravity`（同步工作台 `step 4 --owner Antigravity`）
- **裁决原则（拒绝盲从）**：
  - **`P0`（科学拓扑错误、受体朝向穿模、实测/假设混淆、文案硬红线违规）**：必须 `ACCEPT` 并修正；
  - **`P1`（更准的 BioRender 英文检索词、减少箭头交叉的分区微调）**：择优 `ACCEPT` 或 `PARTIAL`；
  - **触发以下任一特征的建议一律 `REJECT`**：要求增加解释性副文案/图内长段落、增加第 2–3 种高饱和强调色、塞入与主结论无关的旁路分子导致留白 `< 35%`、在并列模块上加 `01/02/03` 编号。
- **必含产出**：
  1. `<project-dir>/.biorender-collab/04_antigravity_decision_log.md`：逐条列出 Codex 意见编号、`ACCEPT / PARTIAL / REJECT` 裁决与一句话理由；
  2. `<project-dir>/.biorender-collab/04_final_locked_spec.md`：合并采纳项后的**唯一锁定执行指令**。
- **门禁**：所有 `P0` 已清零；裁决单完整可追溯；重审仅限科学主拓扑改动 `> 30%` 且总轮数 `≤ 2`。

---

## Step 5｜Gemini 执行 Edge 网站/插件绘图 + 视觉复核与导出衔接

详细规范：[03_edge_execution_and_export.md](references/03_edge_execution_and_export.md)

- **双通道自适应执行（执行者：`Gemini`）**：
  - **通道 A（默认首选｜本地 `Gemini CLI` 驱动已连接的 Microsoft Edge `edge-devtools` MCP 或 `biorender` MCP）**：
    - 前置确认：Edge 已打开且已登录 `app.biorender.com`（若处于登录页/验证码/付费弹窗，立即暂停请用户在 Edge 窗口完成后继续，严禁绕过）。
    - **关键 CLI 参数**：Step 5 必须显式传 `--approval-mode yolo`（默认 `plan` 模式会拦截 MCP 点击与输入），并将所有快照/截图 `filePath` 落在 `<project-dir>/.biorender-collab/screenshots/` 内（工作区外路径会被 MCP 拒绝访问）：
      ```bash
      "$HOME/.local/bin/agy-workbench" --conv "<conversation-id>" run-gemini \
        -C "<project-dir>" --approval-mode yolo --step 5 \
        --out "<project-dir>/.biorender-collab/05_gemini_execution_log.md" \
        "<读取 .biorender-collab/04_final_locked_spec.md，通过 edge-devtools MCP 在 Microsoft Edge 的 BioRender 画布设定尺寸、调用 Leo / AI Tools -> Generate Editable Figure 或 Icons 面板搭建画布，点击 Reset 缩放后保存高清画布截图至 .biorender-collab/screenshots/canvas_v1.png 并汇报完成项与待微调项>"
      ```
  - **通道 B（受限降级｜浏览器端 Gemini 侧边栏 / BioRender AI 手动执行包）**：
    - 当 `Gemini CLI` 额度耗尽、BioRender AI 点数受限、或 WebGL `<canvas>` 内多图标精细拖拽需人工微调时，输出标准化的 **《Edge 端 Gemini / BioRender 一键执行包》**（含画布尺寸、Leo 英文指令、逐图标检索词与色号表），待执行后读取画布截图进入同款视觉验收。
- **Antigravity 画面视觉验收与导出质检（必做闭环）**：
  1. Antigravity 用 `read_file` 亲眼检查 `.biorender-collab/screenshots/canvas_v*.png`（或通过 `chrome-devtools` 对当前 Edge 页 `take_screenshot`），核查科学朝向、箭头极性、配色克制度与留白；如需微调，可定向发出 1 次补丁指令。
  2. 导出图片落盘至 `<project-dir>/.biorender-collab/exports/`（或 PPT 项目的 `assets/`）后，运行成图质检脚本：
     ```bash
     python3 "<skill-dir>/scripts/check_exported_figure.py" \
       "<exported-png-path>" --target ppt
     ```
  3. 确认无四边贴边裁切（`ASSET_EDGE_CLIPPING`）、分辨率达标、水印状态明确后，执行 `agy-workbench --conv "<conversation-id>" done --summary "BioRender 机制图协同绘制与验收完成"` 并向用户交付成图与规格归档链接。

---

## 常见失误与反合理化红线表

| 常见借口 / 典型幻觉 | 真实后果 | 强制纠正动作 |
| --- | --- | --- |
| “时间紧 / Codex 额度紧，直接画完再让 Codex 看一眼就行” | 违背先审指令再动工的顺序，画布推倒重来更费时 | 严格先在 Step 3 对 `02_antigravity_drawing_spec.md` 做 1 次只读精审，Step 4 裁决后再进 Step 5 |
| “Step 5 直接跑默认 `agy-workbench run-gemini`” | `run-gemini` 默认 `--approval-mode plan` 只读，所有浏览器点击/填表全部失败 | Step 1 用 `--approval-mode plan`；Step 5 必须显式加 `--approval-mode yolo` |
| “在 Edge 里运行 `msedge --remote-debugging-port=9222` 重启浏览器” | macOS 无 `msedge` 命令且会冲掉用户已打开的 Edge 会话 | 复用运行中 Edge 的 `--autoConnect`（`edge://inspect/#remote-debugging` + `DevToolsActivePort`） |
| “`take_snapshot` 搜图标英文名直接 `click`” | BioRender 图标网格在无障碍树中统一显示为 `"Complex Icon Complex Overlay"`，按名字找必败 | 先点 `Icons` 标签过滤，再用 `Leo` / `AI Tools` 成图，或结合 `evaluate_script` / `take_screenshot` 定位图标 |
| “截图保存到 `/tmp` 或 `brain/.../scratch`” | 触发 DevTools MCP `Access denied: path is not within workspace roots` | 所有 `filePath` 必须落在当前 `<project-dir>/.biorender-collab/screenshots/` 内 |
| “Codex 提了 10 条建议全部照改” | 塞满次要蛋白和注释小字，彻底毁掉顶刊留白与单强调色焦点 | Step 4 必须由 Antigravity 逐条做 `ACCEPT / PARTIAL / REJECT` 独立判断 |
