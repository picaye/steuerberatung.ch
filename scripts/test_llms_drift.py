#!/usr/bin/env python3
"""CI drift guard for the generated llms.txt catalogue (t_f99c4c82)."""
from __future__ import annotations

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
