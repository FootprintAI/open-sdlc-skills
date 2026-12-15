#!/usr/bin/env python3
"""Cases for the skip gate at the top of reviewer/pr.md.

Run:  python3 -I reviewer/gate_test.py      (needs jq)

The jq filter is read out of reviewer/pr.md, so this tests what the skill
says, not a copy. The data is a synthetic GitHub GraphQL response; each case
changes one thing and states whether the gate may skip. A wrong skip hides a
needed review, so every "must review" case matters more than a "may skip".
"""
import copy, json, pathlib, re, subprocess, sys

SKILL = pathlib.Path(__file__).with_name("pr.md").read_text()
BLOCK = SKILL.split("**Before anything else")[1].split("```bash\n")[1].split("\n```")[0]
JQ = BLOCK.split("""jq --arg now "$(date -u +%Y-%m-%dT%H:%M:%SZ)" '""")[1].rsplit("'", 1)[0]

HEAD = "a" * 40
READ, SUBMIT, AFTER = "2026-12-15T06:45:00Z", "2026-12-15T07:00:00Z", "2026-12-15T07:30:00Z"
BODY = f"""## Review

**Verdict:** request changes
**Reviewed:** `{HEAD}` on `main` · round 2 · full (delta over half) · read {READ} · reviewer-x-model
**Not reviewed:** nothing

### Blocking
- **B1** `a.md:1` — x
"""
REC = {"id": "R", "body": BODY, "url": "u", "state": "COMMENTED", "submittedAt": SUBMIT,
       "lastEditedAt": None, "authorAssociation": "MEMBER", "commit": {"oid": HEAD}}
BASE = {"data": {"repository": {"pullRequest": {
    "headRefOid": HEAD, "lastEditedAt": "2026-12-14T00:00:00Z",
    "closingIssuesReferences": {"totalCount": 0, "nodes": []},
    "reviews": {"totalCount": 1, "nodes": [REC]},
    "comments": {"nodes": []},
    "reviewThreads": {"totalCount": 0, "nodes": []},
    "timelineItems": {"nodes": []}}}}}


def gate(data, raw=None):
    r = subprocess.run(["jq", "-c", "--arg", "now", "2026-12-15T08:00:00Z", JQ],
                       input=raw if raw is not None else json.dumps(data),
                       capture_output=True, text=True)
    return json.loads(r.stdout) if r.stdout.strip() else {"skip": False, "none": True}


fails = 0
def case(label, edit, may_skip, check=None):
    global fails
    d = copy.deepcopy(BASE)
    edit(d["data"]["repository"]["pullRequest"], d["data"]["repository"]["pullRequest"]["reviews"]["nodes"][0])
    o = gate(d)
    ok = o["skip"] == may_skip and (check is None or check(o))
    fails += not ok
    why = [k for k, v in o.get("holds", {}).items() if not v]
    print("ok  " if ok else "FAIL", f"skip={o['skip']!s:5}", label, why if not o["skip"] else "")

def rev(**kw):
    return {"id": "x", "body": "", "url": "", "state": "COMMENTED", "submittedAt": AFTER,
            "lastEditedAt": None, "authorAssociation": "MEMBER", "commit": {"oid": HEAD}, **kw}

case("round number comes from the Reviewed line, not other prose",
     lambda p, r: r.update(body=r["body"].replace("## Review\n", "## Review (supersedes round 9)\n", 1)), True,
     lambda o: o["round"] == "2")
case("findings-only record (no Verdict line): may skip; verdict is null",
     lambda p, r: r.update(body=r["body"].replace("**Verdict:** request changes", "**Mode:** findings")), True,
     lambda o: o["verdict"] is None and o["round"] == "2" and o["by"] == "reviewer-x-model")
case("findings record that quotes a verdict line: verdict still null",
     lambda p, r: r.update(body=r["body"].replace("**Verdict:** request changes", "**Mode:** findings") +
                                "\n**Verdict:** approve | request changes | escalate\n"), True,
     lambda o: o["verdict"] is None)
case("a mid-line mention of the verdict label does not hide the real verdict line",
     lambda p, r: r.update(body=r["body"].replace("## Review\n", "## Review (see the **Verdict:** x line)\n", 1)), True,
     lambda o: o["verdict"] == "request changes")
case("quiet, record on head, nothing unread: may skip", lambda p, r: None, True,
     lambda o: (o["verdict"], o["round"], o["by"], o["read_at"]) ==
               ("request changes", "2", "reviewer-x-model", "2026-12-15T08:00:00Z"))
# the head, the record, its state
case("head moved", lambda p, r: p.update(headRefOid="b" * 40), False)
case("no record", lambda p, r: p["reviews"].update(nodes=[]), False)
case("record by a non-writer", lambda p, r: r.update(authorAssociation="NONE"), False)
case("record dismissed", lambda p, r: r.update(state="DISMISSED"), False)
case("record pending", lambda p, r: r.update(state="PENDING", submittedAt=None), False)
case("record body edited in place", lambda p, r: r.update(lastEditedAt=AFTER), False)
case("record names another commit than stamped", lambda p, r: r.update(commit={"oid": "c" * 40}), False)
case("no read time (older format)", lambda p, r: r.update(body=r["body"].replace(f"read {READ} · ", "")), False)
case("read time after it was submitted", lambda p, r: r.update(body=r["body"].replace(READ, "2026-12-15T15:00:00Z")), False)
# The read time is the reviewer's own claim: one equal to the submit time is taken at its word.
case("read time equal to submit time, edit 5 min earlier (a claim, believed)",
     lambda p, r: (r.update(body=r["body"].replace(READ, SUBMIT)), p.update(lastEditedAt="2026-12-15T06:55:00Z")), True)
# what the record says it did not review
case("Not reviewed: part listed", lambda p, r: r.update(body=r["body"].replace("nothing", "the last 40 lines")), False)
case("Not reviewed: 'nothing except …'", lambda p, r: r.update(body=r["body"].replace("nothing", "nothing except hunks 3-5")), False)
case("Not reviewed: 'nothing new to read' then a list", lambda p, r: r.update(body=r["body"].replace("nothing", "nothing new to read this round, but not run:")), False)
case("finding quotes the phrase", lambda p, r: r.update(body=r["body"].replace("nothing", "the diff").replace("- **B1** `a.md:1` — x", "- **B1** says '**Not reviewed:** nothing' wrongly")), False)
case("Not reviewed: 'Nothing.' (capital, period)", lambda p, r: r.update(body=r["body"].replace("nothing", "Nothing.")), True)
# activity after the read time (anything counts)
case("PR body edited after read", lambda p, r: p.update(lastEditedAt=AFTER), False)
case("PR body edited between read and submit", lambda p, r: p.update(lastEditedAt="2026-12-15T06:50:00Z"), False)
case("PR body edited 1 min before read (clock margin)", lambda p, r: p.update(lastEditedAt="2026-12-15T06:44:00Z"), False)
case("PR body edited 5 min before read", lambda p, r: p.update(lastEditedAt="2026-12-15T06:40:00Z"), True)
case("title renamed", lambda p, r: p["timelineItems"]["nodes"].append({"__typename": "RenamedTitleEvent", "createdAt": AFTER}), False)
case("base retargeted", lambda p, r: p["timelineItems"]["nodes"].append({"__typename": "BaseRefChangedEvent", "createdAt": AFTER}), False)
case("issue linked", lambda p, r: p["timelineItems"]["nodes"].append({"__typename": "ConnectedEvent", "createdAt": AFTER}), False)
case("closing issue edited", lambda p, r: p["closingIssuesReferences"].update(totalCount=1, nodes=[{"lastEditedAt": AFTER, "comments": {"nodes": []}}]), False)
case("closing issue commented", lambda p, r: p["closingIssuesReferences"].update(totalCount=1, nodes=[{"lastEditedAt": None, "comments": {"nodes": [{"createdAt": AFTER}]}}]), False)
case("closing issue untouched for weeks", lambda p, r: p["closingIssuesReferences"].update(totalCount=1, nodes=[{"lastEditedAt": "2026-11-01T00:00:00Z", "comments": {"nodes": [{"createdAt": "2026-11-02T00:00:00Z"}]}}]), True)
case("any PR comment after read", lambda p, r: p["comments"]["nodes"].append({"createdAt": AFTER}), False)
case("many PR comments after read", lambda p, r: p["comments"]["nodes"].extend([{"createdAt": AFTER}] * 5), False)
case("PR comment before read", lambda p, r: p["comments"]["nodes"].append({"createdAt": "2026-12-14T00:00:00Z"}), True)
case("later review (comment type) 'B1 disputed'", lambda p, r: p["reviews"]["nodes"].append(rev(body="B1 is disputed")), False)
case("later review by an outsider", lambda p, r: p["reviews"]["nodes"].append(rev(authorAssociation="NONE")), False)
case("later writer review naming another sha", lambda p, r: p["reviews"]["nodes"].append(rev(body="**Reviewed:** x", commit={"oid": "d" * 40})), False)
case("inline reply from someone else", lambda p, r: p["reviewThreads"].update(totalCount=1, nodes=[{"comments": {"nodes": [{"createdAt": AFTER, "pullRequestReview": {"id": "other"}}]}}]), False)
case("the record's own inline comments", lambda p, r: p["reviewThreads"].update(totalCount=1, nodes=[{"comments": {"nodes": [{"createdAt": AFTER, "pullRequestReview": {"id": "R"}}]}}]), True)
# limits of what one call can see
case("101 review threads", lambda p, r: p["reviewThreads"].update(totalCount=101), False)
case("21 closing issues", lambda p, r: p["closingIssuesReferences"].update(totalCount=21), False)
case("101 reviews", lambda p, r: p["reviews"].update(totalCount=101), False)
# a failed or empty call never skips
print("ok  " if not gate(None, raw='{"errors":[{"message":"x"}],"data":null}')["skip"] else "FAIL", "GraphQL error: never skip")
print("ok  " if gate(None, raw="").get("none") else "FAIL", "empty output: never skip")
sys.exit(1 if fails else 0)
