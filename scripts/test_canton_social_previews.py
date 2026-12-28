#!/usr/bin/env python3
"""Canton social-preview regression gate (t_7cab2aed).

Checks all 104 shipped canton pages and runs the real generator in a temporary
copy to prove future output carries the same absolute preview metadata.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OG_IMAGE = '<meta property="og:image" content="https://steuerberatung.ch/assets/logo-512.png">'
TWITTER_CARD = '<meta name="twitter:card" content="summary_large_image">'


def canton_pages(root: Path) -> list[Path]:
    pages = []
    for lang in ("", "en", "fr", "it"):
        directory = root / lang / "kanton" if lang else root / "kanton"
        pages.extend(sorted(directory.glob("*.html")))
    return pages


def assert_previews(pages: list[Path], test: unittest.TestCase, base: Path = ROOT) -> None:
    test.assertEqual(len(pages), 104)
    for page in pages:
        relative = page.relative_to(base).as_posix()
        with test.subTest(relative=relative):
            head = page.read_text(encoding="utf-8").split("</head>", 1)[0]
            test.assertEqual(head.count(OG_IMAGE), 1)
            test.assertEqual(head.count(TWITTER_CARD), 1)


class CantonSocialPreviewTest(unittest.TestCase):
    def test_all_104_published_canton_pages_have_both_preview_tags(self):
        assert_previews(canton_pages(ROOT), self)

    def test_generator_emits_both_tags_for_all_104_outputs(self):
        with tempfile.TemporaryDirectory(prefix="canton-preview-") as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            shutil.copy2(ROOT / "scripts" / "gen_canton_pages.py", root / "scripts" / "gen_canton_pages.py")
            shutil.copytree(ROOT / "data", root / "data")
            run = subprocess.run(
                [sys.executable, str(root / "scripts" / "gen_canton_pages.py")],
                cwd=root,
                text=True,
                capture_output=True,
                timeout=60,
            )
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("canton pages written: 104", run.stdout)
            assert_previews(canton_pages(root), self, root)


if __name__ == "__main__":
    unittest.main(verbosity=2)
