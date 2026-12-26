import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from biorender_preflight import mcp_connected
from codex_workflow import build, validate
from check_exported_figure import analyze_image


class Workflow(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/demo.json").read_text(encoding="utf8"))
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.file = self.root / "test.png"
        self.img = Image.new("RGBA", (1400, 1202), "white")

    def check(self, target="ppt", dpi=300):
        self.img.save(self.file, dpi=(dpi, dpi))
        return analyze_image(str(self.file), target, 2)

    def test_scoped_connection(self):
        for text in ["edge-devtools: Disconnected\nother: Connected",
                     "other-edge-devtools: Connected", "edge-devtools: Not Connected"]:
            self.assertFalse(mcp_connected(text, "edge-devtools"))
        self.assertTrue(mcp_connected("✓ edge-devtools: npx - Connected", "edge-devtools"))

    def test_bad_inputs(self):
        for field, value in [("source", ""), ("to", "Z"), ("evidence", "guess"), ("action", "unknown")]:
            edge = self.data["edges"][0]
            old, edge[field] = edge[field], value
            with self.assertRaises(ValueError):
                validate(self.data)
            edge[field] = old
        self.data["edges"].pop()
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_duplicate(self):
        self.data["nodes"].append(self.data["nodes"][0])
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_pack(self):
        self.data["title"] = "<script>demo</script>"
        dest, code = build(self.data, self.root, "ppt")
        self.assertEqual(code, 0)
        self.assertNotIn("<script>", (dest / "index.html").read_text())
        self.assertIn('dashed with a visible "?" blunt T-bar', (dest / "04_leo.txt").read_text())
        self.assertEqual(build(self.data, self.root, "ppt")[0], dest)
        self.assertNotEqual(build(self.data, self.root, "journal")[0], dest)
        (dest / "04_leo.txt").write_text("local edit")
        with self.assertRaises(ValueError):
            build(self.data, self.root, "ppt")

    def test_blank(self):
        self.assertIn("EMPTY_FIGURE", self.check()["errors"][0])

    def test_odd_pixel(self):
        self.img.putpixel((1399, 501), (0, 0, 0, 255))
        self.assertIn("ASSET_EDGE_CLIPPING", self.check()["errors"][0])

    def test_dpi(self):
        self.img.paste("black", (200, 200, 800, 800))
        self.assertEqual(self.check("journal")["status"], "PASS")
        self.assertEqual(self.check("journal", 72)["status"], "FAIL")
        self.assertTrue(self.check("ppt", 72)["warnings"])

    def test_proposed_workflow(self):
        data = json.loads((ROOT / "examples/dual_input.json").read_text(encoding="utf8"))
        folder, code = build(data, self.root, "ppt")
        self.assertEqual(code, 0)
        prompt = (folder / "04_leo.txt").read_text(encoding="utf8")
        self.assertIn("Proposed workflow", prompt)
        self.assertEqual(prompt.count("feeds into Model:"), 2)
        self.assertNotIn("示例方案", prompt)
        self.assertIn("研究计划", (folder / "01_mechanism.md").read_text(encoding="utf8"))
        for action, evidence in [("activates", "planned"), ("feeds into", "measured")]:
            data["edges"][0].update(action=action, evidence=evidence)
            with self.assertRaises(ValueError):
                validate(data)

    def test_alpha(self):
        self.img = Image.new("RGBA", (1400, 800))
        self.img.paste("black", (200, 200, 800, 600))
        report = self.check()
        self.assertTrue(report["transparent_background"])
        self.assertEqual(report["status"], "PASS")

    def test_archive_qa(self):
        self.img.save(self.file)
        folder, rc = build(self.data, self.root, "journal", self.file)
        self.assertEqual(rc, 1)
        self.assertIn("EMPTY_FIGURE", (folder / "index.html").read_text())
        self.assertTrue((folder / "05_qa.json").exists())
        self.img.paste("black", (200, 200, 800, 800))
        self.img.save(self.file, dpi=(300, 300))
        new, rc = build(self.data, self.root, "journal", self.file)
        self.assertNotEqual(folder, new)
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
