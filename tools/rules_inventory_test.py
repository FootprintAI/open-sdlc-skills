#!/usr/bin/env python3
"""Run:  python3 -I tools/rules_inventory_test.py"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules_inventory as ri  # noqa: E402

RULE_A = "You must never push to the branch of a pull request that someone else owns."
RULE_B = "Do not merge a change while required checks are red on the head commit."


def git(root, *args):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True, env=env)


class Inventory(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.root = self._t.name
        os.makedirs(os.path.join(self.root, "pm"))
        self.skill = os.path.join(self.root, "pm", "sprint.md")
        self.write(f"# Sprint\n\nIntro text here.\n\n- {RULE_A}\n- {RULE_B}\n")
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")

    def tearDown(self):
        self._t.cleanup()

    def write(self, text):
        with open(self.skill, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(ri.main(list(args)), 0)
        return out.getvalue()

    def test_finds_rule_sentences_and_skips_code_blocks_and_plain_prose(self):
        self.write(f"Intro text that has no rule in it at all, just prose.\n\n{RULE_A}\n\n"
                   "```\nnever inside a code block, which is ignored entirely here\n```\n")
        rows = {s for _, s in ri.worktree(self.root)}
        self.assertEqual(rows, {RULE_A.lower()})

    def test_unchanged_tree_loses_nothing(self):
        out = self.run_cli("diff", "HEAD", "--root", self.root)
        self.assertIn("lost verbatim 0 | new 0", out)

    def test_removed_rule_is_reported_lost(self):
        self.write(f"# Sprint\n\n- {RULE_A}\n")
        out = self.run_cli("diff", "HEAD", "--root", self.root)
        self.assertIn("lost verbatim 1 | new 0", out)
        self.assertIn("lost: [pm/sprint.md] do not merge a change", out)

    def test_reworded_rule_is_lost_and_new(self):
        self.write(f"# Sprint\n\n- {RULE_A}\n- Never merge a change while required checks are red.\n")
        out = self.run_cli("diff", "HEAD", "--root", self.root)
        self.assertIn("lost verbatim 1 | new 1", out)

    def test_only_one_level_down_markdown_is_read(self):
        os.makedirs(os.path.join(self.root, "pm", "deep"))
        with open(os.path.join(self.root, "pm", "deep", "x.md"), "w") as fh:
            fh.write(RULE_A + "\n")
        with open(os.path.join(self.root, "README.md"), "w") as fh:
            fh.write(RULE_B + "\n")
        files = {rel for rel, _ in ri.worktree(self.root)}
        self.assertEqual(files, {"pm/sprint.md"})


if __name__ == "__main__":
    unittest.main()
