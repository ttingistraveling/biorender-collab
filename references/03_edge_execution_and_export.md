# 03｜Gemini 在 Microsoft Edge 中的 BioRender 绘图执行、截屏验收与导出衔接

本手册基于 Microsoft Edge 中 `app.biorender.com` 真实无障碍树（a11y tree）与 DOM 结构校准，指导 **Step 5** 的双通道执行与下游 PPT / 论文 Figure 交付。

---

## 1. Microsoft Edge 与 BioRender Web 画布真实结构速查

### 1.1 连接前提与工作区路径红线
1. **浏览器连接**：`Gemini CLI`（`edge-devtools` MCP）与 `Antigravity`（`chrome-devtools` MCP）均通过 `--autoConnect "--userDataDir=$HOME/Library/Application Support/Microsoft Edge" --experimentalVision` 直连运行中的 Microsoft Edge。
   - **严禁**在命令行运行 `msedge --remote-debugging-port=9222` 重启浏览器。
   - 若 `list_pages` 报错断连，提示用户在 Microsoft Edge 地址栏打开 `edge://inspect/#remote-debugging` 开启本地远程调试开关即可。
2. **登录与安全边界**：若页面停留在登录页、OAuth 授权页、验证码或付费升级遮罩，**立即停止操作并通知用户在 Edge 窗口手动完成**，严禁尝试绕过。
3. **`filePath` 沙箱红线**：调用 `take_snapshot` 或 `take_screenshot` 传入 `filePath` 时，路径**必须位于当前工作区根目录之内**（统一保存至 `<project-dir>/.biorender-collab/screenshots/`），写往 `/tmp` 或会话外目录会触发 `Access denied`。

### 1.2 `app.biorender.com` 真实工具栏与面板定位映射
在已打开的 BioRender 画布页（`https://app.biorender.com/illustrations/<id>`）执行 `take_snapshot` 后，核心控件按语义名称定位：

- **顶部应用栏（`banner "Application toolbar"`）**：
  - `button "Rename illustration: ..."`：重命名画布（按规范命名为 `<项目简称>_<机制主题>_v1`）；
  - `button "Screenshot canvas"`：BioRender 原生画布快速截屏；
  - `button "Export"`：打开高分辨率 PNG / JPG / PDF / SVG 导出弹窗。
- **左侧主工具栏（`navigation "Tools"`）**：
  - `button "Leo"`：唤出 BioRender 对话式 AI 绘图助手（适合多隔室复杂信号通路对话式生成与改图）；
  - `button "AI Tools"`：唤出 `Generate Editable Figure`（输入完整结构化提示词一次生成 3 套完全可编辑的矢量排版方案）、`Workflows / Protocols / Timelines` 及 `Make Your Own Icon`；
  - `button "Search"`：打开 `complementary "Icons and templates"` 搜索侧栏（内含 `textbox "Search"`、`button "Clear"`，以及过滤标签 `button "All"` / `button "Icons ..."` / `button "Templates ..."`）；
  - `button "Uploads"`：上传本地精确素材（如 **RDKit 绘制的透明底 2D 化学分子/环肽结构 PNG** 或 **PyMOL 蛋白表面图**）；
  - `button "Text"` / `button "Lines"` / `button "Shapes"`：原生文字、实/虚/抑制箭头与隔室背景框。
- **底部状态与画布控制栏**：
  - `button "Resize canvas, current size ..."` 或 `button "Canvas size"`：**第一步必点**，先按 `04_final_locked_spec.md` 锁定画布尺寸；
  - `button "Canvas color"`：设置画布底色（`#FFFFFF` 或 `#FAF9F5`）；
  - `button "Reset"`（缩放百分比文本框右侧）：截屏前点击将画布居中适配视口；
  - `button "Show Grid"` / `button "Show Rulers"`：辅助精细对齐，截屏验收前关闭。

### 1.3 两大关键 DOM / WebGL 陷阱与标准解法
1. **陷阱 A：图标搜索网格在 `take_snapshot` 中不显示生物学名称**
   - 现象：搜索框填入关键词后，`tabpanel` 内的图标按钮在无障碍树里统一显示为 `button "Complex Icon Complex Overlay"` 或 `button "Brush Icon Premium Icon"`。
   - **标准解法**：
     - 首选通过 `button "Leo"` 或 `button "AI Tools" -> Generate Editable Figure` 直接注入 Step 4 锁定的英文结构化提示词，生成模块化可编辑初稿；
     - 单独补搜替换某个图标时：① 先点 `button "Icons ..."` 过滤掉模板；② 用 `evaluate_script` 读取搜索面板内图标缩略图的 `img[alt]` / `[title]` / 坐标，或调用 `take_screenshot` 结合视觉识别选择最匹配的 2D 扁平图标，再点击插入画布。
2. **陷阱 B：主画布（`main "Canvas"`）为 HTML5 `<canvas>` 渲染层**
   - 现象：已摆上画布的受体、箭头和文字不是独立 DOM 节点，无法在 `take_snapshot` 里按 `uid` 逐个点选。
   - **标准解法**：
     - 上传 RDKit 化学结构（`Uploads` -> `upload_file`）、改画布尺寸、执行 `Leo` 对话式布局修改均可直接由 `Gemini CLI` 自动完成；
     - 涉及画布内部元素的精细拖拽对齐、换色或旋转时，每步操作必须配合 `take_screenshot` 视觉坐标校验；若多对象微调通过鼠标更高效，立即输出下方**通道 B 精修清单**交用户在 Edge 中 1 分钟微调，随后截屏回传验收。

---

## 2. 通道 A vs 通道 B 执行规程

### 2.1 通道 A：`Gemini CLI` 自动操控 Edge / BioRender MCP
若用户已额外配置 BioRender 官方远程 MCP（`https://mcp.services.biorender.com/mcp`），可先检索账号内既有模板或生成初稿深链并在 Edge 打开；随后由 `Gemini CLI`（`--approval-mode yolo`）通过 `edge-devtools` 执行：
1. `list_pages` 找到 `app.biorender.com` 标签页（若仅打开首页则进入目标画布或新建画布）；
2. 调整 `Canvas size` 与标题命名；
3. 若有本地 RDKit 分子式或精确素材，通过 `Uploads` 上传；
4. 打开 `Leo` 或 `AI Tools -> Generate Editable Figure`，填入 `04_final_locked_spec.md` 中的英文生成指令生成可编辑矢量初稿；或按 `Icon Shopping List` 逐项检索添置核心图标；
5. 点击底部 `Reset` 适配视图，调用 `take_screenshot` 保存至 `<project-dir>/.biorender-collab/screenshots/canvas_v1.png`，在 `05_gemini_execution_log.md` 如实记录已完成动作与需微调位置。

### 2.2 通道 B：Edge 端 Gemini 侧边栏 / BioRender 手动执行包（受限无缝降级）
当遇到未授权弹窗、AI 点数不足或需精细手动排布时，输出以下可直接复制的单页执行包（不编造“已自动完成”）：

```markdown
### BioRender 一键执行包（已锁定版 v1）
1. **画布设置**：尺寸 `<W x H in>`｜底色 `<HEX>`｜文件命名 `<Name>`
2. **Leo / Generate Editable Figure 英文指令（直接粘贴）**：
   ```text
   <04_final_locked_spec.md 中的英文指令块>
   ```
3. **核心图标替换与检索词（Icons 标签下搜索）**：
   - `<实体 1>` → 搜索 `<Primary Term>`（备选 `<Fallback>`）→ 设色 `<HEX>`
   - ...
4. **完成后请保持 Edge 标签页打开**，回复“已就绪”，我将直接读取画布高清截图做顶刊级四维复核与导出质检。
```

---

## 3. 成图视觉复核与下游导出衔接（PPT / 期刊 Figure）

### 3.1 Antigravity 截屏四维复核（最多 1–2 轮微调闭环）
读取 `screenshots/canvas_v*.png` 后逐项核对：
1. **科学方向与极性**：跨膜蛋白朝向、内体腔内外拓扑、激活 `→` 与抑制 `⊣` 是否零差错；
2. **视觉层级与留白**：核心干预分子是否为唯一暖色/高对比视觉锚点，四周是否保留充足呼吸边距；
3. **文字可读性**：无压线碰撞、无孤字折行、无多余解释小字、无重复大标题；
4. **水印与导出权限**：检查左下角/右下角是否带有 `Created with BioRender.com` 水印（免费版带水印、学术订阅版可导出无水印出版级 `300 DPI` PNG/PDF/SVG——如实提示用户订阅导出权限与发表授权函要求，绝不自行裁剪篡改版权水印）。

### 3.2 下游交付桥接规范
导出文件落盘后，先运行自动成图检查：
```bash
python3 "<skill-dir>/scripts/check_exported_figure.py" \
  "<exported-file.png>" --target ppt
```
- **衔接 `tting-ppt-skill`**：
  - 将检查通过的高清 PNG 放入 PPT 项目的 `assets/fig_mechanism.png`；
  - 若为纯白底 `#FFFFFF` 且采用 `#FCFBF8` / `#FAF9F5` 暖纸底色，在 `build_deck.py` 中使用 `tk.multiply_onto_paper("assets/fig_mechanism.png", pal)` 无缝融于纸面；
  - 若为并排流程/器材子图，使用 `tk.place_picture_baseline(...)` 对齐可见轮廓底边。
- **衔接论文多子图 Figure（`Figure 1A–F`）**：
  - 优先导出 `PDF / SVG` 矢量或 `600 DPI` 无损 PNG；
  - 确保缩放至目标期刊栏宽（单栏 `85–89 mm`，双栏 `175–183 mm`）后，图中等效字号稳定在 `7–9 pt` 之间且线宽不低于 `0.5 pt`。
