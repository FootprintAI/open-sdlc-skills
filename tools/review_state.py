#!/usr/bin/env python3
"""Where is a pull request in the review loop, and what is the next step?

One GitHub query and a pure function, no model. Run it before spawning a
reviewer or a judge: only `review`, `judge` and `re-judge` need an agent.

    python3 review_state.py <owner/repo> <pr> [--reviewers N] [--no-judge]
                            [--spawned TIME --spawned-head SHA [--reviewer-timeout 30m]]
    python3 review_state.py --data FILE [--reviewers N] [--no-judge]   # a saved response

Prints JSON. `next_action` is one of:
    review    no reviewer record on the head: spawn a reviewer
    wait      fewer reviewer records on the head than --reviewers: spawn nothing
    reviewer-timeout
              the reviewers the runner spawned for this head (--spawned) have
              had --reviewer-timeout (default 30m) and the records are still
              missing: a failed or silent reviewer, the runner's to handle
    judge     records on the head the judge has not seen (none judged, or a
              record newer than the latest judgment): spawn a judge
    re-judge  a judgment exists, but the PR body, a closing issue, the title
              or the base changed after it: spawn a judge as a fix round
    fix       the verdict of record is *request changes*: the engineer's
    human     the verdict of record is *escalate*: a person's
    land      the verdict of record is *approve*, nothing newer: eligible
              (CI, branch protection and the repo's policy are the steward's)

The verdict of record on a head is the latest judgment on it, unless a
reviewer record was posted after that judgment: a later record invalidates a
judgment, it does not supersede it. With --no-judge it is the latest reviewer
verdict. With --spawned (an ISO time) and --spawned-head the script also knows
a reviewer is on the way: until the timeout it answers `wait` where it would
have answered `review`, and after it `reviewer-timeout`; a spawn time for
another head is ignored (a moved head starts a new batch). What to do after a
timeout is the runner's rule (issue #72), not this script's.

The GraphQL query and the skip-gate filter are read out of reviewer/pr.md, so
there is one source for each. Needs `gh` (live mode) and `jq` (the gate).
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

DEFAULT_TIMEOUT = 1800  # seconds

WRITER = ("OWNER", "MEMBER", "COLLABORATOR")
SUBMITTED = ("COMMENTED", "APPROVED", "CHANGES_REQUESTED")
HERE = os.path.dirname(os.path.abspath(__file__))


def skill_text():
    # a repo checkout (tools/ beside reviewer/), or an installed copy
    # (~/.claude/skills/_shared/tools/ beside reviewer-pr/SKILL.md)
    for rel in ("../reviewer/pr.md", "../../reviewer-pr/SKILL.md"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                return fh.read()
    raise SystemExit("review_state.py: the reviewer skill was not found (reviewer/pr.md in a "
                     "checkout, or reviewer-pr/SKILL.md beside _shared/ when installed)")


def gate_parts():
    """(graphql query, jq program) exactly as the skip gate in reviewer/pr.md has them."""
    block = skill_text().split("**Before anything else")[1].split("```bash\n")[1].split("\n```")[0]
    query = block.split("-f query='")[1].split("' |")[0]
    jq = block.split("""jq --arg now "$(date -u +%Y-%m-%dT%H:%M:%SZ)" '""")[1].rsplit("'", 1)[0]
    return query, jq


def fetch(repo, pr):
    owner, name = repo.split("/", 1)
    query, _ = gate_parts()
    out = subprocess.run(["gh", "api", "graphql", "-F", f"o={owner}", "-F", f"r={name}",
                          "-F", f"n={pr}", "-f", f"query={query}"],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def run_gate(data, now=None):
    _, jq = gate_parts()
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = subprocess.run(["jq", "-c", "--arg", "now", now, jq], input=json.dumps(data),
                       capture_output=True, text=True)
    return json.loads(r.stdout) if r.stdout.strip() else None


def line(body, label):
    m = re.search(r"(?:^|\n)\*\*" + re.escape(label) + r":\*\*[ \t]*([^\n]+)", body or "")
    return m.group(1).strip() if m else None


def trusted(r):
    return (r.get("authorAssociation") in WRITER and r.get("state") in SUBMITTED
            and r.get("submittedAt") and not r.get("lastEditedAt"))


def classify(r):
    """('record', mode, verdict) | ('judgment', None, verdict) | None for one review node."""
    if not trusted(r):
        return None
    body, oid = r.get("body") or "", (r.get("commit") or {}).get("oid") or ""
    if re.search(r"(?:^|\n)## Judgment\b", body):
        judged = (line(body, "Judged") or "").strip("` ").split()[0:1]
        if judged and judged[0].strip("`") == oid:
            return ("judgment", None, norm(line(body, "Verdict")))
        return None
    if re.search(r"(?:^|\n)\*\*Reviewed:\*\*", body) and oid and oid in body:
        findings = re.search(r"(?:^|\n)\*\*Mode:\*\* findings", body)
        return ("record", "findings" if findings else "verdict",
                None if findings else norm(line(body, "Verdict")))
    return None


def norm(v):
    v = (v or "").lower()
    for word in ("request changes", "approve", "escalate"):
        if v.startswith(word):
            return word
    return None


def parse_duration(text):
    m = re.fullmatch(r"(\d+)([smh])", (text or "").strip())
    if not m:
        raise ValueError(f"not a duration like 90s, 30m or 2h: {text!r}")
    return int(m.group(1)) * {"s": 1, "m": 60, "h": 3600}[m.group(2)]


def parse_time(text):
    try:
        return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        raise ValueError(f"not an ISO time like 2026-12-15T10:00:00Z: {text!r}")


def activity_times(pr):
    out = [pr.get("lastEditedAt")]
    for issue in (pr.get("closingIssuesReferences") or {}).get("nodes") or []:
        out.append(issue.get("lastEditedAt"))
        out += [c.get("createdAt") for c in (issue.get("comments") or {}).get("nodes") or []]
    out += [n.get("createdAt") for n in (pr.get("timelineItems") or {}).get("nodes") or []]
    return [t for t in out if t]


def analyze(data, gate=None, reviewers=1, no_judge=False, spawned=None, spawned_head=None,
            timeout=DEFAULT_TIMEOUT, now=None):
    pr = data["data"]["repository"]["pullRequest"]
    head = pr["headRefOid"]
    records, judgments = [], []
    for r in (pr.get("reviews") or {}).get("nodes") or []:
        c = classify(r)
        if not c or (r.get("commit") or {}).get("oid") != head:
            continue
        item = {"url": r.get("url"), "at": r["submittedAt"], "kind": c[0], "mode": c[1], "verdict": c[2]}
        (judgments if c[0] == "judgment" else records).append(item)
    records.sort(key=lambda x: x["at"])
    judgments.sort(key=lambda x: x["at"])
    last_j = judgments[-1] if judgments else None
    newer = [x for x in records if last_j and x["at"] > last_j["at"]]
    inputs_changed = bool(last_j and any(t > last_j["at"] for t in activity_times(pr)))

    base = {"head": head, "records_on_head": len(records), "judgments_on_head": len(judgments),
            "latest_judgment": last_j and {"verdict": last_j["verdict"], "url": last_j["url"]},
            "reviewers_expected": reviewers, "judge": not no_judge,
            "records_newer_than_judgment": len(newer), "inputs_changed_since_judgment": inputs_changed,
            "gate_skip": bool(gate and gate.get("skip"))}

    def out(action, why, verdict=None):
        return {**base, "verdict_of_record": verdict, "next_action": action, "why": why}

    waited = None
    if spawned and (spawned_head is None or spawned_head == head):
        waited = int(((now or datetime.now(timezone.utc)) - spawned).total_seconds())
        base.update({"spawned": spawned.strftime("%Y-%m-%dT%H:%M:%SZ"), "waited_seconds": waited,
                     "reviewer_timeout_seconds": timeout})

    def pending(why):
        """Once a reviewer is known to be on the way: `wait`, then `reviewer-timeout`."""
        if waited is None:
            return None
        if waited >= timeout:
            return out("reviewer-timeout", f"{why}; the reviewer spawned {waited}s ago has not posted (timeout {timeout}s)")
        return out("wait", f"{why}; a reviewer spawned {waited}s ago is within its {timeout}s")

    def by_verdict(v, source):
        return {"approve": ("land", f"{source} approves; nothing newer"),
                "request changes": ("fix", f"{source} requests changes"),
                "escalate": ("human", f"{source} escalates")}.get(v)

    if no_judge:
        verdicts = [x for x in records if x["mode"] == "verdict"]
        if not records:
            return pending("no reviewer record on the head") or out("review", "no reviewer record on the head")
        if not verdicts:
            return out("review", "only findings records on the head, and no judge to decide")
        v = verdicts[-1]["verdict"]
        a = by_verdict(v, "the latest reviewer verdict")
        return out(a[0], a[1], v) if a else out("review", "latest reviewer verdict is unreadable")

    if not records and not last_j:
        why = "no reviewer record and no judgment on the head"
        return pending(why) or out("review", why)
    if last_j and not newer:
        if inputs_changed:
            return out("re-judge", "the PR body, a closing issue, the title or the base changed after the judgment")
        a = by_verdict(last_j["verdict"], "the judgment")
        return out(a[0], a[1], last_j["verdict"]) if a else out("judge", "the judgment's verdict is unreadable")
    if last_j and newer:
        return out("judge", f"{len(newer)} reviewer record(s) posted after the judgment invalidate it")
    if len(records) < reviewers:
        why = f"{len(records)} of {reviewers} reviewer records on the head"
        return (pending(why) if waited is not None and waited >= timeout else None) or out("wait", why)
    return out("judge", f"{len(records)} reviewer record(s) on the head, none judged")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("repo", nargs="?")
    ap.add_argument("pr", nargs="?")
    ap.add_argument("--data", help="a saved GraphQL response instead of a live query")
    ap.add_argument("--reviewers", type=int, default=1)
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--spawned", help="ISO time (2026-12-15T10:00:00Z) the reviewers for this head were spawned")
    ap.add_argument("--spawned-head", help="the head the reviewers were spawned for; another head ignores --spawned")
    ap.add_argument("--reviewer-timeout", default="30m", help="how long a spawned reviewer may take (default 30m)")
    ap.add_argument("--now", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    try:
        timeout = parse_duration(args.reviewer_timeout)
        spawned = parse_time(args.spawned) if args.spawned else None
        now = parse_time(args.now) if args.now else None
    except ValueError as e:
        ap.error(str(e))
    if args.data:
        with open(args.data, encoding="utf-8") as fh:
            data = json.load(fh)
    elif args.repo and args.pr:
        data = fetch(args.repo, args.pr)
    else:
        ap.error("give <owner/repo> <pr> or --data FILE")
    print(json.dumps(analyze(data, run_gate(data), args.reviewers, args.no_judge, spawned,
                             args.spawned_head, timeout, now), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
