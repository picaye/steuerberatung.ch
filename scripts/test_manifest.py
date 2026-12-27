#!/usr/bin/env python3
"""Web app manifest regression (t_2b6a298b)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest.webmanifest"
ROOT_TEMPLATES = ["index.html", "en/index.html", "fr/index.html", "it/index.html", "rechner.html"]


class ManifestTest(unittest.TestCase):
    def test_manifest_is_valid_json_with_required_fields(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for field in ("name", "short_name", "start_url", "theme_color", "icons"):
            self.assertIn(field, data, field)
        self.assertTrue(data["icons"], "manifest ships no icon")
        for icon in data["icons"]:
            self.assertTrue(icon["src"].startswith("/"), icon["src"])
            self.assertTrue((ROOT / icon["src"].lstrip("/")).is_file(), icon["src"])

    def test_every_root_template_links_the_manifest(self):
        missing = []
        for tpl in ROOT_TEMPLATES:
            text = (ROOT / tpl).read_text(encoding="utf-8")
            if not re.search(r'<link rel="manifest" href="/manifest.webmanifest">', text):
                missing.append(tpl)
            if not re.search(r'<meta name="theme-color" content="#0f7a52">', text):
                missing.append(tpl + ":theme-color")
        self.assertEqual(missing, [], "templates without manifest/theme-color head tags")

    def test_pages_workflow_publishes_the_manifest(self):
        workflow = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertRegex(workflow, r"cp [^\n]*manifest\.webmanifest[^\n]*dist/",
                         "pages.yml dist build does not copy manifest.webmanifest")


if __name__ == "__main__":
    unittest.main(verbosity=2)
