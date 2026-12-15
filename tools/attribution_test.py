#!/usr/bin/env python3
"""Run:  python3 -I tools/attribution_test.py

Skills name no model in what an agent signs: the model is configured per run
(`--reviewer-model`, `--judge-model`), so a hardcoded `<who>-fable` would
attribute a Sonnet review to Fable.
"""
import glob
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Attribution(unittest.TestCase):
    def test_no_hardcoded_model_in_a_signature_placeholder(self):
        bad = []
        for path in sorted(glob.glob(os.path.join(ROOT, "*", "*.md"))):
            with open(path, encoding="utf-8") as fh:
                for n, text in enumerate(fh, 1):
                    if "<who>-fable" in text:
                        bad.append(f"{os.path.relpath(path, ROOT)}:{n}")
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
