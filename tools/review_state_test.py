#!/usr/bin/env python3
"""Run:  python3 -I tools/review_state_test.py   (the gate cases need jq)"""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import review_state as rs  # noqa: E402

HEAD, OLD = "a" * 40, "b" * 40
T = lambda n: f"2026-12-15T{n:02d}:00:00Z"  # noqa: E731


def node(body, at, sha=HEAD, assoc="MEMBER", state="COMMENTED", edited=None, i=[0]):
    i[0] += 1
    return {"id": f"R{i[0]}", "body": body, "url": f"u{i[0]}", "state": state, "submittedAt": at,
            "lastEditedAt": edited, "authorAssociation": assoc, "commit": {"oid": sha}}


def findings(at, sha=HEAD, **kw):
    return node(f"## Review\n\n**Mode:** findings\n**Reviewed:** `{sha}` on `main` · round 1 · full "
                f"· read {T(1)} · r1\n**Not reviewed:** nothing\n", at, sha, **kw)


def verdict_record(v, at, sha=HEAD, **kw):
    return node(f"## Review\n\n**Verdict:** {v}\n**Reviewed:** `{sha}` on `main` · round 1 · full "
                f"· read {T(1)} · r1\n**Not reviewed:** nothing\n", at, sha, **kw)


def judgment(v, at, sha=HEAD, judged=None, **kw):
    return node(f"## Judgment\n\n**Verdict:** {v}\n**Then:** none\n**Judged:** `{judged or sha}` "
                f"· judgment 1 · j1\n", at, sha, **kw)


def pr(*reviews, head=HEAD, edited=None, timeline=()):
    return {"data": {"repository": {"pullRequest": {
        "headRefOid": head, "lastEditedAt": edited,
        "closingIssuesReferences": {"totalCount": 0, "nodes": []},
        "reviews": {"totalCount": len(reviews), "nodes": list(reviews)},
        "comments": {"nodes": []}, "reviewThreads": {"totalCount": 0, "nodes": []},
        "timelineItems": {"nodes": list(timeline)}}}}}


def act(data, **kw):
    return rs.analyze(data, None, **kw)["next_action"]


class Judge(unittest.TestCase):
    def test_no_records_means_review(self):
        self.assertEqual(act(pr()), "review")

    def test_one_findings_record_goes_to_the_judge(self):
        self.assertEqual(act(pr(findings(T(2)))), "judge")

    def test_barrier_waits_for_every_expected_reviewer(self):
        self.assertEqual(act(pr(findings(T(2))), reviewers=2), "wait")
        self.assertEqual(act(pr(findings(T(2)), findings(T(3))), reviewers=2), "judge")

    def test_barrier_does_not_block_once_judged(self):
        d = pr(findings(T(2)), judgment("approve", T(3)))
        self.assertEqual(act(d, reviewers=2), "land")

    def test_judgment_verdicts_map_to_actions(self):
        for v, want in (("approve", "land"), ("request changes", "fix"), ("escalate", "human")):
            r = rs.analyze(pr(findings(T(2)), judgment(v, T(3))))
            self.assertEqual((r["next_action"], r["verdict_of_record"]), (want, v))

    def test_a_later_reviewer_record_invalidates_the_judgment(self):
        # #52: a reviewer approve after a judgment must not land the PR
        d = pr(findings(T(2)), judgment("request changes", T(3)), verdict_record("approve", T(4)))
        r = rs.analyze(d)
        self.assertEqual((r["next_action"], r["verdict_of_record"]), ("judge", None))
        d = pr(findings(T(2)), judgment("approve", T(3)), findings(T(4)))
        self.assertEqual(act(d), "judge")

    def test_input_edits_after_the_judgment_force_a_rejudge(self):
        d = pr(findings(T(2)), judgment("approve", T(3)), edited=T(5))
        self.assertEqual(act(d), "re-judge")
        d = pr(findings(T(2)), judgment("approve", T(3)), edited=T(1))
        self.assertEqual(act(d), "land")
        d = pr(findings(T(2)), judgment("approve", T(3)),
               timeline=[{"__typename": "RenamedTitleEvent", "createdAt": T(6)}])
        self.assertEqual(act(d), "re-judge")

    def test_a_moved_head_ignores_judgments_and_records_on_the_old_one(self):
        d = pr(findings(T(2), OLD), judgment("approve", T(3), OLD), head=HEAD)
        self.assertEqual(act(d), "review")
        d = pr(findings(T(2), OLD), judgment("approve", T(3), OLD), findings(T(4)), head=HEAD)
        self.assertEqual(act(d), "judge")

    def test_untrusted_or_malformed_reviews_do_not_count(self):
        self.assertEqual(act(pr(findings(T(2)), judgment("approve", T(3), assoc="NONE"))), "judge")
        self.assertEqual(act(pr(findings(T(2)), judgment("approve", T(3), state="PENDING"))), "judge")
        self.assertEqual(act(pr(findings(T(2)), judgment("approve", T(3), edited=T(4)))), "judge")
        # stamped on the head but naming another commit
        self.assertEqual(act(pr(findings(T(2)), judgment("approve", T(3), judged=OLD))), "judge")
        # "## Judgment" quoted mid-line in a reviewer record is not a judgment
        quoted = node("## Review\n\n**Mode:** findings\n**Reviewed:** `%s` x\nsee ## Judgment above\n" % HEAD, T(3))
        self.assertEqual(act(pr(quoted)), "judge")

    def test_a_reviewer_verdict_without_a_judgment_goes_to_the_judge(self):
        self.assertEqual(act(pr(verdict_record("approve", T(2)))), "judge")


class NoJudge(unittest.TestCase):
    def test_the_latest_reviewer_verdict_decides(self):
        for v, want in (("approve", "land"), ("request changes", "fix"), ("escalate", "human")):
            self.assertEqual(act(pr(verdict_record(v, T(2))), no_judge=True), want)
        d = pr(verdict_record("request changes", T(2)), verdict_record("approve", T(3)))
        self.assertEqual(act(d, no_judge=True), "land")

    def test_nothing_or_only_findings_means_review(self):
        self.assertEqual(act(pr(), no_judge=True), "review")
        self.assertEqual(act(pr(findings(T(2))), no_judge=True), "review")


class Installed(unittest.TestCase):
    def test_runs_from_the_installed_layout(self):
        # ~/.claude/skills/_shared/tools/review_state.py with the reviewer at
        # ~/.claude/skills/reviewer-pr/SKILL.md (not a repo checkout)
        import json
        import shutil
        import subprocess
        import tempfile
        here = os.path.dirname(os.path.abspath(__file__))
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(os.path.join(t, "_shared", "tools"))
            os.makedirs(os.path.join(t, "reviewer-pr"))
            shutil.copy(os.path.join(here, "review_state.py"), os.path.join(t, "_shared", "tools"))
            shutil.copy(os.path.join(here, "..", "reviewer", "pr.md"), os.path.join(t, "reviewer-pr", "SKILL.md"))
            data = os.path.join(t, "d.json")
            with open(data, "w") as fh:
                json.dump(pr(), fh)
            r = subprocess.run([sys.executable, "-I", os.path.join(t, "_shared", "tools", "review_state.py"),
                                "--data", data], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["next_action"], "review")


class Gate(unittest.TestCase):
    def test_the_skill_query_and_filter_can_be_read(self):
        query, jq = rs.gate_parts()
        self.assertIn("reviews(last:100)", query)
        self.assertIn("holds", jq)

    def test_the_gate_runs_on_synthetic_data(self):
        now = "2026-12-15T23:00:00Z"
        quiet = rs.run_gate(copy.deepcopy(pr(findings(T(2)))), now)
        self.assertTrue(quiet["skip"])          # a clean, quiet record on the head
        edited = rs.run_gate(copy.deepcopy(pr(findings(T(2)), edited=T(5))), now)
        self.assertFalse(edited["skip"])        # the PR was edited after it was read
        self.assertFalse(rs.run_gate(copy.deepcopy(pr()), now)["skip"])


if __name__ == "__main__":
    unittest.main()
