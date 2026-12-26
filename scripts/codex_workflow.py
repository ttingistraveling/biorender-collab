"""Compile a Codex-curated figure brief into a versioned BioRender handoff."""
import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from html import escape
from pathlib import Path

EVIDENCE = {"background": "文献背景", "measured": "本文实测", "hypothesis": "待验证", "planned": "研究计划"}
ACTIONS = {"binds": "binding line without arrowhead", "activates": "activation arrow",
           "inhibits": "blunt T-bar", "translocates": "transport arrow",
           "degrades": "degradation arrow", "leads to": "directional arrow",
           "feeds into": "workflow arrow"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(record, keys):
    require(isinstance(record, dict) and set(record) == set(keys.split()), f"字段应为 {keys}")
    for key, value in record.items():
        if key in ("nodes", "edges"):
            require(isinstance(value, list) and value, f"{key} 需要非空数组")
        else:
            require(isinstance(value, str) and value.strip() == value and value
                    and value.isprintable() and "|" not in value, f"{key} 需要单行有效文本")


def validate(data):
    fields(data, "title focus nodes edges")
    nodes = {}
    for node in data["nodes"]:
        fields(node, "id label space icon")
        key = node["id"]
        require(re.fullmatch("[A-Za-z][A-Za-z0-9_]*", key) and key not in nodes,
                f"非法或重复节点 {key}")
        nodes[key] = node
    require(data["focus"] in nodes, "强调节点不存在")
    seen, used = set(), set()
    for edge in data["edges"]:
        fields(edge, "from to action evidence source")
        a, b, action = edge["from"], edge["to"], edge["action"]
        require(a in nodes and b in nodes, f"边指向未知节点 {a} → {b}")
        require(action in ACTIONS and edge["evidence"] in EVIDENCE, "动作或证据类别无效")
        require((edge["evidence"] == "planned") == (action == "feeds into"),
                "研究计划 planned 需与流程动作 feeds into 配对")
        require((a, b, action) not in seen, f"重复关系 {a} {action} {b}")
        seen.add((a, b, action))
        used.update([a, b])
    require(used == set(nodes), f"孤立节点 {sorted(set(nodes)-used)}")
    return nodes


def compile_pack(data, target):
    nodes = validate(data)
    size = "1920 × 1080 px" if target == "ppt" else "2100 × 1500 px at 300 dpi"
    brief = ["# " + data["title"], "", "|关系|证据|来源|", "|---|---|---|"]
    spec = [f"# {size}", "", "|ID|标签|空间|BioRender 搜索词|色号|", "|---|---|---|---|---|"]
    prompt = [f"Create an editable scientific diagram, {size}, white background.",
              "Arrange compartments in the order listed. Keep a 12% outer margin.",
              "Use only the specified labels. IDs are for reference only. No caption or extra pathways."]
    if any(edge["evidence"] == "planned" for edge in data["edges"]):
        prompt[1] = "Follow the specified positions. Merge parallel inputs at their shared destination. Keep a 12% outer margin."
        prompt.append('Include the heading "Proposed workflow". Workflow arrows indicate planned steps, not measured outcomes. Do not invent data or confirmed binding poses.')
    for key, node in nodes.items():
        color = "#007F79" if key == data["focus"] else "#475569"
        label, space, icon = node["label"], node["space"], node["icon"]
        spec.append(f"|{key}|{label}|{space}|{icon}|{color}|")
        prompt.append(f'{key}: "{label}" in {space}, icon: {icon}, color: {color}.')
    for edge in data["edges"]:
        a, b, action, ev = (edge[k] for k in ("from", "to", "action", "evidence"))
        style = 'dashed with a visible "?"' if ev == "hypothesis" else "solid"
        relation = f"{a} {action} {b}"
        brief.append(f'|{relation}|{EVIDENCE[ev]}|{edge["source"]}|')
        prompt.append(f"{relation}: {style} {ACTIONS[action]}.")
    audit = ["# Codex 单端结构校验", "",
             f"通过。共 {len(nodes)} 个节点、{len(data['edges'])} 条关系。已检查字段、引用、重复边、孤立节点和证据枚举。",
             "未核实来源真实性、跨膜朝向、图标可用性或实际画面。没有独立审稿人参与。"]
    return {"01_mechanism.md": brief, "02_icons.md": spec, "03_checks.md": audit,
            "04_leo.txt": prompt}


def page(data, pack, status, report=None):
    html = ['''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BioRender · Codex</title><style>
body{max-width:960px;margin:5vh auto;padding:0 5%;font:16px/1.65 system-ui;color:#193144;background:#f6f8fa}
b,h2{color:#00736d}section{background:white;padding:1em 1.5em;margin:1em 0;border-radius:12px;overflow:auto}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:.6em;border-bottom:1px solid #dae4e8}
textarea{box-sizing:border-box;width:100%;font:15px/1.6 monospace;padding:1em;border:1px solid #b4cbcd}
</style><body><b>CODEX / BIORENDER</b>''',
            '<h1>'+escape(data["title"])+'</h1>', escape(status)]
    for title, rows in zip(["01　机制与证据", "02　画布与图标", "03　核查范围", "04　Leo 指令"], pack.values()):
        html.append("<section><h2>"+title+"</h2>")
        if rows[0].startswith("#") and rows[2].startswith("|"):
            html.append("<b>"+escape(rows[0][2:])+"</b><table>")
            for i, row in enumerate(rows[2:]):
                if i == 1:
                    continue
                tag = "td" if i else "th"
                html.append("<tr>"+''.join(f"<{tag}>{escape(x)}</{tag}>" for x in row[1:-1].split("|"))+"</tr>")
            html.append("</table>")
        elif rows[0].startswith("#"):
            html.extend("<p>"+escape(x)+"</p>" for x in rows[2:])
        else:
            html.append('<textarea readonly rows="12" onclick="this.select()">'+escape("\n".join(rows))+"</textarea>")
        html.append("</section>")
    if report:
        html.append(f"""<section><h2>05　导出检查 · {report['status']}</h2>
        <p>{report['width']} × {report['height']} px · DPI {escape(str(report['dpi']))}</p>""")
        html.extend("<p>"+escape(msg)+"</p>" for msg in report["errors"] + report["warnings"])
        html.append('<img style="max-width:100%" alt="导出预览" src="'+escape(report["path"])+'"></section>')
    return "\n".join(html+["</body></html>"])


def build(data, project, target, image=None):
    pack = compile_pack(data, target)
    root = project / ".biorender-collab" / "codex"
    root.mkdir(parents=True, exist_ok=True)
    source = json.dumps(data, ensure_ascii=False, indent=2)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        folder = Path(tmp)
        status = "待绘制 · 已生成执行包，未提交至 BioRender"
        result = 0
        report = None
        if image:
            require(image.suffix.lower() in {".jpg", ".jpeg", ".png"}, "只支持 PNG 或 JPEG")
            from check_exported_figure import analyze_image
            name = "export" + image.suffix.lower()
            shutil.copyfile(image, folder / name)
            report = analyze_image(str(folder / name), target, 2)
            report["path"] = name
            status = "本地图像质检 " + report["status"] + " · 画面内容与来源需另行核对"
            result = int(bool(report["errors"]))
            (folder / "05_qa.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
        for name, lines in pack.items():
            (folder / name).write_text("\n".join(lines)+"\n", encoding="utf8")
        (folder / "input.json").write_text(source, encoding="utf8")
        (folder / "index.html").write_text(page(data, pack, status, report), encoding="utf8")
        (folder / "board.md").write_text(f"# {data['title']} · {target}\n\n{status}\n", encoding="utf8")
        hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir())}
        manifest = json.dumps(hashes, indent=2)
        (folder / "manifest.json").write_text(manifest, encoding="utf8")
        dest = root / hashlib.sha256(manifest.encode()).hexdigest()[:16]
        if dest.exists():
            require(all((dest / k).is_file() and hashlib.sha256((dest / k).read_bytes()).hexdigest() == v
                        for k, v in hashes.items()) and (dest / "manifest.json").read_text() == manifest,
                    "原归档有改动，已保护现场。请使用另一项目目录")
        else:
            folder.rename(dest)
    return dest, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--target", choices=["ppt", "journal"], default="ppt")
    parser.add_argument("--image", type=Path)
    args = parser.parse_args()
    try:
        dest, code = build(json.loads(args.brief.read_text(encoding="utf8")),
                           args.project, args.target, args.image)
    except (ValueError, OSError) as exc:
        print(f"输入或归档错误 — {exc}", file=sys.stderr)
        return 2
    print((dest / "board.md").read_text(encoding="utf8").strip())
    print((dest / "index.html").resolve())
    return code


if __name__ == "__main__":
    sys.exit(main())
