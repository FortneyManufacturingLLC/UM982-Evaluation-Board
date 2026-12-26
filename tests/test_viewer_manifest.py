# SPDX-License-Identifier: GPL-3.0-only
"""Check generated viewer identity without running CAD or model generation."""
import ast
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ViewerManifestTests(unittest.TestCase):
    def test_generator_preserves_project_identity(self):
        source = ROOT / "tools" / "generate_um982_viewer_assets.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        assignment = next(
            node for node in tree.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "manifest"
                    for target in node.targets)
        )
        fields = dict(zip(
            (ast.literal_eval(key) for key in assignment.value.keys),
            assignment.value.values,
        ))
        manifest = json.loads((ROOT / "viewer.json").read_text(encoding="utf-8"))
        self.assertEqual(ast.literal_eval(fields["page"]), manifest["page"])
        self.assertEqual(ast.literal_eval(fields["brand"]), manifest["brand"])
        readme_assignment = next(
            node for node in tree.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "readme"
                    for target in node.targets)
        )
        bundle = next(item for item in manifest["downloads"]
                      if item["id"] == "carrier_bundle")
        self.assertEqual(ast.literal_eval(readme_assignment.value), bundle["readme"])
        self.assertTrue(bundle["readme"].startswith("AgOpenNexus\n"))
        for key in ("wordmark", "favicon"):
            self.assertTrue((ROOT / manifest["brand"][key]).is_file())


if __name__ == "__main__":
    unittest.main()
