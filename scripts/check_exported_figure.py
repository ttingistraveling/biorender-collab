#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_exported_figure.py: Post-export QA gate for BioRender PNG/JPG figures
before embedding into `tting-ppt-skill` (`assets/`) or journal multi-panel manuscripts.
Checks: resolution/pixel size, aspect ratio, alpha/background uniformity, and
4-edge safe margins (preventing `ASSET_EDGE_CLIPPING`).
"""

import argparse
import json
import os
import sys

try:
    from PIL import Image
except ImportError:
    print("ERROR: Pillow (PIL) is required to inspect exported figures.", file=sys.stderr)
    sys.exit(2)


def analyze_image(path: str, target: str, min_margin_pct: float) -> dict:
    img = Image.open(path)
    width, height = img.size
    mode = img.mode
    dpi = img.info.get("dpi", (None, None))

    rgba = img.convert("RGBA")
    px = rgba.load()

    # Estimate background color from the 4 corner pixels
    corners = [
        px[0, 0],
        px[width - 1, 0],
        px[0, height - 1],
        px[width - 1, height - 1],
    ]
    transparent_corners = sum(1 for c in corners if c[3] < 16)
    is_transparent_bg = transparent_corners >= 3

    avg_bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))

    def is_foreground(r: int, g: int, b: int, a: int) -> bool:
        if is_transparent_bg:
            return a > 20
        if a < 20:
            return False
        dist = abs(r - avg_bg[0]) + abs(g - avg_bg[1]) + abs(b - avg_bg[2])
        return dist > 28

    min_x, min_y = width, height
    max_x, max_y = -1, -1
    step = 2 if min(width, height) > 1200 else 1

    for y in range(0, height, step):
        for x in range(0, width, step):
            r, g, b, a = px[x, y]
            if is_foreground(r, g, b, a):
                if x < min_x:
                    min_x = x
                if y < min_y:
                    min_y = y
                if x > max_x:
                    max_x = x
                if y > max_y:
                    max_y = y

    if max_x < 0:
        margins = {"left_pct": 100.0, "right_pct": 100.0, "top_pct": 100.0, "bottom_pct": 100.0}
    else:
        margins = {
            "left_pct": round(min_x / width * 100.0, 2),
            "right_pct": round((width - 1 - max_x) / width * 100.0, 2),
            "top_pct": round(min_y / height * 100.0, 2),
            "bottom_pct": round((height - 1 - max_y) / height * 100.0, 2),
        }

    # Check bottom-right corner region for typical watermark footprint (informational)
    wm_pixels = 0
    wm_total = 0
    for y in range(int(height * 0.92), height, step):
        for x in range(int(width * 0.72), width, step):
            wm_total += 1
            r, g, b, a = px[x, y]
            if is_foreground(r, g, b, a):
                wm_pixels += 1
    bottom_right_ink_pct = round((wm_pixels / max(wm_total, 1)) * 100.0, 2)

    errors = []
    warnings = []

    min_px_w = 1400 if target == "ppt" else 1050
    if width < min_px_w:
        errors.append(
            f"LOW_RESOLUTION: 宽度仅 {width}px（{target} 目标建议 >= {min_px_w}px，请在 BioRender Export 选择 300 DPI）"
        )

    clipped_edges = [k.replace("_pct", "") for k, v in margins.items() if v < min_margin_pct]
    if clipped_edges:
        errors.append(
            f"ASSET_EDGE_CLIPPING: 前景元素贴近边缘 {clipped_edges} (边距 {margins} < {min_margin_pct}%)，导入 PPT 会触发贴边告警"
        )

    if bottom_right_ink_pct > 1.2:
        warnings.append(
            f"BOTTOM_RIGHT_MARK_DETECTED: 右下角区域检出前景笔迹 ({bottom_right_ink_pct}%)，请人工确认是否为 BioRender 水印或出处角标"
        )

    return {
        "path": os.path.abspath(path),
        "width": width,
        "height": height,
        "aspect_ratio": round(width / max(height, 1), 3),
        "mode": mode,
        "dpi": dpi,
        "transparent_background": is_transparent_bg,
        "estimated_bg_rgb": None if is_transparent_bg else avg_bg,
        "margins_pct": margins,
        "bottom_right_ink_pct": bottom_right_ink_pct,
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="QA exported BioRender figure for PPT or Journal manuscript")
    parser.add_argument("image_path", help="Path to exported PNG/JPG figure")
    parser.add_argument("--target", choices=["ppt", "journal"], default="ppt", help="Downstream target")
    parser.add_argument("--min-margin-pct", type=float, default=2.0, help="Minimum safe outer margin percentage")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()

    if not os.path.exists(args.image_path):
        print(f"ERROR: File not found: {args.image_path}", file=sys.stderr)
        return 2

    res = analyze_image(args.image_path, args.target, args.min_margin_pct)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"[{res['status']}] {res['path']}")
        print(
            f"  尺寸: {res['width']} x {res['height']} px (比例 {res['aspect_ratio']}, DPI={res['dpi']}, "
            f"透明底={res['transparent_background']}, 背景RGB={res['estimated_bg_rgb']})"
        )
        print(f"  四边留白(%): {res['margins_pct']}")
        for e in res["errors"]:
            print(f"  ❌ {e}")
        for w in res["warnings"]:
            print(f"  ⚠️ {w}")
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
