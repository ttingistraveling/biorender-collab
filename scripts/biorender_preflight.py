#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
biorender_preflight.py: Environment & 3-Agent capability preflight + workspace
initializer for the `biorender-collab` workflow (Gemini + Antigravity + Codex + Microsoft Edge).
"""

import argparse
import json
import os
import shutil
import re
import socket
import subprocess
import sys
from datetime import datetime
from typing import Any, Dict


def run_capture(cmd, timeout: int = 8) -> tuple:
    try:
        res = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=timeout,
        )
        return res.returncode, (res.stdout or "").strip()
    except Exception as exc:
        return 1, str(exc)


def check_edge_status() -> Dict[str, Any]:
    edge_app = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"
    active_port = os.path.expanduser(
        "~/Library/Application Support/Microsoft Edge/DevToolsActivePort"
    )
    rc_pgrep, out_pgrep = run_capture(["pgrep", "-f", "Microsoft Edge.app/Contents/MacOS/Microsoft Edge"])
    port_num = None
    if os.path.exists(active_port):
        try:
            with open(active_port, "r", encoding="utf-8", errors="ignore") as fp:
                first = fp.readline().strip()
                if first.isdigit():
                    port_num = int(first)
        except Exception:
            pass
    listening = False
    if port_num and 0 < port_num <= 65535:
        try:
            with socket.create_connection(("127.0.0.1", port_num), timeout=1):
                listening = True
        except OSError:
            pass
    return {
        "port_listening": listening,
        "installed": os.path.exists(edge_app),
        "running": rc_pgrep == 0 and bool(out_pgrep),
        "devtools_active_port_file": os.path.exists(active_port),
        "devtools_port": port_num,
        "ready": os.path.exists(edge_app) and (rc_pgrep == 0) and listening,
    }


def mcp_connected(output: str, name: str) -> bool:
    clean = re.sub(r"\x1b\[[0-9;]*m", "", output)
    pattern = rf"^[^\w-]*{re.escape(name)}(?=[:\s]).*?\bConnected\b"
    return any(re.search(pattern, line, re.I) and
               not re.search(r"\bnot\s+connected\b", line, re.I)
               for line in clean.splitlines())


def check_gemini_mcp() -> Dict[str, Any]:
    gemini_bin = os.path.expanduser("~/.local/bin/gemini")
    if not os.path.exists(gemini_bin):
        gemini_bin = shutil.which("gemini") or ""
    if not gemini_bin:
        return {"installed": False, "edge_devtools_connected": False, "biorender_mcp_connected": False, "raw": "gemini binary not found"}

    rc, out = run_capture([gemini_bin, "mcp", "list"], timeout=12)
    edge_ok = rc == 0 and mcp_connected(out, "edge-devtools")
    biorender_ok = rc == 0 and mcp_connected(out, "biorender")
    return {
        "installed": True,
        "binary": gemini_bin,
        "rc": rc,
        "edge_devtools_connected": edge_ok,
        "biorender_mcp_connected": biorender_ok,
        "raw": out,
    }


def check_codex_and_quota(conv_id: str) -> Dict[str, Any]:
    codex_bin = os.path.expanduser("~/.local/bin/codex")
    if not os.path.exists(codex_bin):
        codex_bin = shutil.which("codex") or ""
    wb_bin = os.path.expanduser("~/.local/bin/agy-workbench")
    quota_out = ""
    if os.path.exists(wb_bin):
        cmd = [wb_bin]
        if conv_id:
            cmd.extend(["--conv", conv_id])
        cmd.append("quota")
        _, quota_out = run_capture(cmd, timeout=8)
    single_pass_only = ("保底" in quota_out) or ("仅留关键终审" in quota_out)
    return {
        "codex_installed": bool(codex_bin),
        "codex_binary": codex_bin,
        "workbench_installed": os.path.exists(wb_bin),
        "quota_summary": quota_out,
        "codex_single_pass_budget": single_pass_only,
    }


def init_collab_dir(project_dir: str, title: str, conv_id: str) -> str:
    collab_dir = os.path.join(project_dir, ".biorender-collab")
    os.makedirs(os.path.join(collab_dir, "screenshots"), exist_ok=True)
    os.makedirs(os.path.join(collab_dir, "exports"), exist_ok=True)

    board_path = os.path.join(collab_dir, "board.md")
    if not os.path.exists(board_path):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        board_md = f"""# BioRender 三方协同任务板：{title}

- 创建时间：{now}
- 会话 ID：`{conv_id or "待填写"}`
- 项目目录：`{project_dir}`

| 步骤 | 任务 ID | 阶段目标 | 负责 Agent | 预期产物 | 状态 |
| --- | --- | --- | --- | --- | --- |
| Step 1 | `BR-01` | 文献/草稿机制拆解与证据边界提炼 | `Gemini CLI` (`plan` 只读) | `01_gemini_mechanism_brief.md` | `TODO` |
| Step 2 | `BR-02` | 顶刊构图分区、图标清单、色盘与绘图指令设计 | `Antigravity` | `02_antigravity_drawing_spec.md` | `TODO` |
| Step 3 | `BR-03` | 四维独立只读挑刺审核并汇报给 Antigravity | `Codex CLI` (`read-only`) | `03_codex_audit_report.md` | `TODO` |
| Step 4 | `BR-04` | 主脑逐条裁决 (`ACCEPT/PARTIAL/REJECT`) 并锁定指令 | `Antigravity` | `04_antigravity_decision_log.md` / `04_final_locked_spec.md` | `TODO` |
| Step 5 | `BR-05` | Microsoft Edge 网站/插件执行绘图、截屏复核与导出质检 | `Gemini` + `Antigravity` | `05_gemini_execution_log.md` / `screenshots/` / `exports/` | `TODO` |
"""
        with open(board_path, "w", encoding="utf-8") as fp:
            fp.write(board_md)

    wb_bin = os.path.expanduser("~/.local/bin/agy-workbench")
    if os.path.exists(wb_bin) and conv_id:
        run_capture(
            [
                wb_bin,
                "--conv",
                conv_id,
                "start",
                "--mode",
                "complex",
                "--title",
                title,
                "--step",
                "1",
                "--owner",
                "Gemini CLI",
                "--action",
                "BioRender 三方协同流水线已就绪，准备进入 Step 1 机制提炼",
            ],
            timeout=6,
        )
    return collab_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight check & workspace initializer for biorender-collab")
    parser.add_argument("--project", default=".", help="Target project workspace directory")
    parser.add_argument("--conv", default="", help="Antigravity conversation ID for agy-workbench sync")
    parser.add_argument("--title", default="BioRender 科研机制图协同绘制", help="Task board title")
    parser.add_argument("--init", action="store_true", help="Initialize .biorender-collab/ directory and board.md")
    parser.add_argument("--json", action="store_true", help="Output raw JSON report")
    args = parser.parse_args()

    project_dir = os.path.abspath(args.project)
    edge = check_edge_status()
    gem = check_gemini_mcp()
    cdx = check_codex_and_quota(args.conv)

    collab_dir = ""
    if args.init:
        os.makedirs(project_dir, exist_ok=True)
        collab_dir = init_collab_dir(project_dir, args.title, args.conv)

    report = {
        "project_dir": project_dir,
        "collab_dir": collab_dir or os.path.join(project_dir, ".biorender-collab"),
        "edge": edge,
        "gemini_cli": gem,
        "codex_and_workbench": cdx,
        "step5_recommended_channel": (
            "Channel A (Gemini CLI -> edge-devtools MCP auto-execution)"
            if (edge["ready"] and gem["edge_devtools_connected"])
            else "Channel B (Copyable Edge/BioRender Execution Pack; enable edge://inspect/#remote-debugging for Channel A)"
        ),
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print("=== BioRender 三方协同环境预检报告 ===")
    print(f"项目工作区: {project_dir}")
    if collab_dir:
        print(f"协同归档区: {collab_dir} (已初始化 board.md / screenshots / exports)")
    print(
        f"1. Microsoft Edge 状态: {'READY' if edge['ready'] else 'NEEDS_ATTENTION'} "
        f"(已安装={edge['installed']}, 运行中={edge['running']}, DevTools端口={edge['devtools_port'] or '未检出'})"
    )
    print(
        f"2. Gemini CLI 状态: {'READY' if gem['installed'] else 'MISSING'} "
        f"(edge-devtools MCP={'Connected' if gem['edge_devtools_connected'] else 'Disconnected'}, "
        f"biorender MCP={'Connected' if gem['biorender_mcp_connected'] else '未配置/可选'})"
    )
    print(
        f"3. Codex CLI 状态: {'READY' if cdx['codex_installed'] else 'MISSING'} "
        f"(审计预算={'单次精审保底 (1 pass)' if cdx['codex_single_pass_budget'] else '标准只读精审'})"
    )
    if cdx["quota_summary"]:
        for ln in cdx["quota_summary"].splitlines():
            print(f"   {ln}")
    print(f"4. Step 5 推荐执行通道: {report['step5_recommended_channel']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
