#!/usr/bin/env python3
"""CI drift guard for the generated llms.txt catalogue (t_f99c4c82)."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERATOR = ROOT / "scripts" / "gen_llms.py"


class LlmsDriftTest(unittest.TestCase):
    def test_generator_temp_output_matches_committed_catalogue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            generated = Path(tmp) / "llms.txt"
            result = subprocess.run(
                [sys.executable, str(GENERATOR), "--output", str(generated)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(generated.is_file(), "generator wrote no temp catalogue")
            self.assertEqual(
                generated.read_bytes(),
                (ROOT / "llms.txt").read_bytes(),
                "llms.txt differs from the generator output; run scripts/gen_llms.py",
            )

    def test_generator_rejects_unknown_output_path(self) -> None:
        result = subprocess.run(
            [sys.executable, str(GENERATOR), "--output", "/definitely/not/a/writable/target/llms.txt"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)

    def test_locale_sections_have_51_matching_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            generated = Path(tmp) / "llms.txt"
            result = subprocess.run(
                [sys.executable, str(GENERATOR), "--output", str(generated)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            text = generated.read_text(encoding="utf-8")
            sections = re.split(r"(?m)^## ", text)[1:]
            self.assertEqual(len(sections), 4)
            for lang, prefix in (("DE", ""), ("EN", "en/"), ("FR", "fr/"), ("IT", "it/")):
                with self.subTest(lang=lang):
                    self.assertTrue(sections[("DE", "EN", "FR", "IT").index(lang)].startswith(f"{lang} (51 guides)\n"))
                body = sections[("DE", "EN", "FR", "IT").index(lang)]
                links = re.findall(r"\]\((https://steuerberatung\.ch/[^)]+)\)", body)
                self.assertEqual(len(links), 51)
                for url in links:
                    self.assertTrue(url.startswith(f"https://steuerberatung.ch/{prefix}"), url)


if __name__ == "__main__":
    unittest.main(verbosity=2)
