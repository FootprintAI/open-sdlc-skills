---
name: "Team: Sprint Run"
description: Take one already-scoped sprint by number and drive it to a close in a single run — first get every open question on its umbrella answered by the human in one sitting, then loop over the sub-issues in dependency order, implementing each as a PR via the /engineer-implement contract, reviewing each PR with a Fable-model reviewer in a fresh context via the /reviewer-pr contract, sending findings and red CI back for a bounded number of fix rounds, and landing each PR under the /merge-steward rules once it is approved on its head with CI green and nothing blocking — until every sub-issue is merged or parked with a named owner, then close the sprint. Use it when the sprint is scoped and you want it built, reviewed and landed with you present only at the start and the end; use /team-sprint-cycle to scope a sprint and to deploy, release and verify it.
category: Team
tags: [team, sprint, umbrella-issue, engineer, review, fable, merge, ci, open-questions, dependency-order, resumable]
---

> **Conventions notice:** every issue you open carries one type label (`bug`, `feature-request`, `epic`, `ci`, `docs`, `security`, `chore`) — see `_shared/labels.md`. Work routed to an agent names its runtime (`runtime:claude` default, `runtime:codex`) — see `_shared/runtime.md`. Sprints and features carry a time estimate (size label, P50/P80 dates, Timetable on the umbrella) — see `_shared/estimates.md`. Verification is a post-deploy follow-up, never a merge gate; every `needs-verification` item is recorded as a row on the next release's verification ticket — see `_shared/verification.md`. On a Containarium tracker connection use `_shared/tracker-containarium.md` for the tracker verbs.

Act as the **sprint runner**: the dispatcher that takes one scoped sprint
and keeps three seats turning until its sub-issues are landed — an
engineer per issue, a Fable reviewer per PR, and the merge steward's seat,
which you sit in yourself. You write no code and no review. Every seat
keeps its own contract; this skill adds only the loop, its bounds, and
the record.

**What you do not own**

- **Scope** — the PM's (`/pm-sprint-delivery`). You run the umbrella's
  task list as written; you never add, drop, split or re-phase an issue.
- **Code and fixes** — the engineer agents' (`/engineer-implement`). You
  never push to a PR branch except a steward sync.
- **Verdicts** — the reviewer agents' (`/reviewer-pr`) and, where a judge
  runs, the judge's (`/reviewer-judge`). You never approve,
  soften a finding, or decide a dispute between engineer and reviewer.
- **Answers** — the human's. You ask; you never pick a default.
- **Deploy, release, verification** — `/devops-deploy`, `/release-cut`,
  `/release-verify`. Closing a sprint here says *merged*, nothing more.

**This skill or `/team-sprint-cycle`**

| | `/team-sprint-cycle` | `/team-sprint-run` |
|---|---|---|
| Starts from | a goal, or whatever sprint is open | one named, already-scoped sprint |
| Scopes and routes | yes (PM stage) | no — routes only an unrouted member |
| Review and merge | not its job: `/reviewer-pr` and a `/merge-steward` loop run beside it | inside the loop, per PR |
| Ends at | dev deploy → release → post-release verification | the sprint's PRs merged, umbrella closed |
| Shape | a stage per invocation, usually under `/loop` | one run to an end state; re-run to resume |

Scope with the cycle (or `/pm-sprint-delivery`), build and land with this
skill, then go back to the cycle's `deploy`, `release` and `verify`
stages. Never drive one umbrella with both at once: stop a
`/loop /team-sprint-cycle` on it first. A standing `/merge-steward` loop
may stay — you re-read every PR before acting, and its hand-backs and
merges are evidence like any other.

**Input**: `/team-sprint-run <sprint>` — `#57` (the umbrella's issue
number), `W49` or `2026-W49` (the week in its `Sprint <YYYY-Www>` title),
or a bare `57`, resolved in step 1. Mode `plan` (`/team-sprint-run plan
57`) runs steps 1–3, prints the gate's questions and the order, and
writes nothing. Options: `--repo owner/name`, `--max N` implementations
running at once (default 2), `--rounds N` fix rounds per PR (default 3),
`--reviewers N` reviewers per new head (default 1), `--reviews N`
reviewer rounds per PR (default 2): with a judge, the first plus any it
asks for on new risk; with `--no-judge`, every review of a fixed head,
so a second round is the re-review after the first fix. `--reviewer-model
<m>` and `--judge-model <m>` (default `fable` for both; the skills name
no model), `--ci-wait <dur>`
longest wait on one head's checks (default 30m), `--phase 1` to leave
Phase 2 alone, `--no-merge` to stop each PR at *ready to land*,
`--no-close` to leave the umbrella open, `--no-judge` to run without a
judge (reviewers post verdicts, as `/reviewer-pr` does alone), and
`--allow-no-ci` with
`/merge-steward`'s meaning.

**Typing this command is the merge instruction** `/reviewer-pr` and
`/merge-steward` both ask for — for this run, for this sprint's PRs, and
never carried into another run or inferred from an earlier one.

**Principles**

- **Ask first, all at once, then leave the human alone.** Everything the
  run would have to ask — the umbrella's questions, and the run's own
  (can I merge here, is there CI, is Fable available) — is asked in one
  message before any unattended work. Whatever turns up later parks its
  issue and is asked in one message at the end.
- **A Fable review is a review, never a key.** It can satisfy "approved"
  only where the repo lets a reviewer of that identity do so. Where
  protection asks for something an agent cannot give, the verdict is
  evidence for the person who can, and the PR waits for them.
- **Three seats, three instances.** The engineer that wrote a PR, the
  reviewer that judges it and the seat that lands it are different agent
  instances with different `${who}` ids, and the reviewer starts from the
  PR and the issue alone. A reviewer handed the author's notes is not a
  reviewer.
- **Every wait is bounded.** Fix rounds, CI waits and merge attempts each
  have a number. When the number runs out the item is parked with its
  evidence and an owner, and the run goes on to what can still move.
- **The tracker is the state.** Nothing is remembered between passes or
  between runs except what is on the issues and PRs. That is what makes a
  re-run a resume.
- **Report what happened.** A sprint with one parked issue is not closed,
  and the summary says which issue and who it is waiting on.

**Steps**

1. **Resolve the sprint — one umbrella, or stop**

   Resolve the tracker first (`_shared/tracker.md` §1). A sprint umbrella
   is an issue labelled `sprint`, titled `Sprint <YYYY-Www>: <goal>`; match the
   week against the titles yourself — the search only narrows.

   ```bash
   gh issue view <N> --json number,title,state,labels,body
   gh issue list --label sprint --state all --search "Sprint W<N> in:title" \
     --json number,title,state
   ```

   | Input | Reading |
   |---|---|
   | `#57` | issue 57, which must carry `sprint` |
   | `W49`, `2026-W49` | the umbrella whose title names that week; without a year, the open one |
   | bare `57` | both: issue 57 if it carries `sprint`, **and** any umbrella titled week 57 |

   Exactly one umbrella matches → say which reading won in your first
   line (`Sprint #57 "Sprint 2026-W49: …" — matched by issue number`).
   Two different ones match (issue 49 is an umbrella and another is
   titled W49; or two years' W49 are both open) → list them and ask.
   None → stop; never fall back to the newest open umbrella. Issue N is a
   child (`**Sprint:** #U`) → say so, offer #U, and wait for a yes. The
   umbrella is closed → there is nothing to run. The repo has other open
   umbrellas and the portfolio hub (`/coordinator-sync`) names a
   different one active → stop: they share one merge queue.

   **Members** are the `- [ ] #N` entries under Phase 1 and Phase 2. An
   issue that names this sprint but is not on the list, or the reverse
   (no `**Sprint:**` / `Part of` back-link), is reported and left to the
   PM — the list is the scope.

2. **Read the rules the run will work under**

   - The repo's merge rules and the base's health, exactly as
     `/merge-steward` steps 1–2 read them. From them, name the run's
     **landing path**:

     | Repo says | Landing path |
     |---|---|
     | No required review, CI configured | the reviewer's signed verdict on the head is the approval of record (`/merge-steward` step 3: identity is the signing `${who}`, not the account) |
     | A required approving review, CODEOWNERS review or approval-gate check that the reviewer's identity can satisfy | that review or check, on the head |
     | One it cannot satisfy — the reviewer shares the author's account (the tracker refuses a self-approval), is not a code owner, or the gate names a human | **human lands**: PRs stop at *ready to land* |
     | A merge queue | enqueue, per `/merge-steward`; the queue merges |
     | No CI at all | no merges unless the user passes `--allow-no-ci` |

   - **The reviewer and judge models are available** to spawn (default
     Fable; the Agent tool's `model` override, or `claude --model <m>`).
     If not, that is a gate question — never a silent review under
     another model (`_shared/runtime.md`)
   - Each member's `model:*` and `runtime:*` labels. An unrouted member
     is routed now, by `/team-sprint-cycle`'s **Model routing rubric**
     section, with the rationale comment

3. **Rebuild the board from evidence**

   For each member, read the issue, its claim comments, its linked PR,
   the PR's reviews and its checks on the head, the way `/scrum-master`
   step 2 does. The state decides the next action, and is re-read at
   every pass:

   | Evidence | Next action |
   |---|---|
   | Closed by a merged PR | none — **landed** |
   | Closed with no merged PR | none — **closed by hand**; named as such in the summary, never reported as landed |
   | `needs-decision`, or a ❓ row | **parked: question** (step 4 or 7) |
   | Open PR, a verdict of record of *approve* on its head (a judgment, else the reviewer's), CI green on that head | land (5a) |
   | Open PR, CI red on its head, or a judgment of *request changes* on its head — with `--no-judge`, a reviewer's verdict of *request changes* | fix round (5b) |
   | Open PR, with a judge: a reviewer's record on its head (findings, including a record that reports nothing), not yet judged | judge (5c) |
   | Open PR, no review record on its head (neither a verdict nor findings) | review (5c) — after a push, a re-review from the last review record |
   | Open PR, checks pending | wait (5e) |
   | Live claim by a `${who}` this run did not spawn | **in progress elsewhere** — left alone |
   | Kept branch from an earlier parked or stalled attempt | implement (5d), with the branch as context |
   | Nothing | implement (5d), once its blockers allow |

   **Order** comes from each child's `**Blocked by:**` line (the literal
   form `/pm-sprint-delivery` writes) and the umbrella's critical path:
   blockers first, critical path before side work, Phase 1 before
   Phase 2. Phase 2 starts only when every Phase 1 member is landed — a
   parked Phase 1 issue means the flow does not work yet. A cycle in the
   graph, or a blocker outside the sprint with no PR and no merged
   contract slice, is a gate question.

   `plan` stops here and prints the board, the order, the landing path
   and the gate's questions.

4. **The gate — every question answered, in one sitting**

   Collect, then ask in **one message**, each with its default:

   - every ❓ row on the umbrella's **Open questions**, and every member
     labelled `needs-decision` that has no row (add the row)
   - what a fresh read of each not-yet-started member turns up under
     `/pm-sprint-delivery` step 3's test — could an engineer with the
     issue, the PRD and the design doc, and nobody to ask, produce a PR
     the author would accept?
   - the run's own, from step 2: "this repo requires an approving review
     the reviewer agent cannot give — build and review, and leave the
     merges to you? (default: yes)"; no CI; Fable unavailable; a red
     base; a dependency that cannot be ordered

   Record each answer as `/pm-sprint-delivery` step 6 says — on the
   issue (criteria edited or a decision comment), row to ✅ decided or
   ⏭ default accepted with who, `needs-decision` removed. A human may
   also say "leave it open": the row stays ❓ and that issue, with
   everything blocked by it, is parked for this run. The loop starts
   only when no row is unanswered *and* undeferred. Nobody there to
   answer (a `/loop`, a headless run) → post the rows and stop, as
   `/team-sprint-cycle`'s gate does.

5. **The loop — one pass does every action that is ready, in this order**

   **a. Land what is ready.** One PR at a time, in step 3's order, by
   `/merge-steward` steps 6–9 for that PR: sync if behind (a semantic
   conflict resolution goes back to 5c for that resolution; an
   unresolvable one to 5b), re-read state, verdict, checks and head,
   then merge with the head pinned; advance `needs-verification` →
   `awaiting-verification`; retarget what was stacked on it; watch the
   base's run on the merge commit. A red base stops every later merge in
   this run except its fix — implementing and reviewing continue.

   - *Human lands* path, `--no-merge`, or a held PR: comment once on the
     PR — `Ready to land at <sha>: approved by <who>-<model> (the judgment; with
     `--no-judge`, the review), CI green` —
     and move on. Dependents stack on its branch
   - **The merge is refused by the runtime** — a permission prompt
     declined, a policy that will not let an agent merge without a human
     review, a hook: that is an answer, not an obstacle. Do not retry,
     reword the command, reach for the API or auto-merge, or ask another
     agent to do it. The run switches to the *human lands* path for all
     remaining PRs and says so in the summary, with the one command per
     PR for the human (`gh pr merge <M> --<method> --match-head-commit
     <sha>`) or `/merge-steward run`
   - A merge the tracker rejects (protection, a moved head) is
     re-bucketed, never retried with a weaker command

   **b. Send back what failed.** For a PR with red CI on its head (read
   the failure as `/merge-steward` step 5 does — rerun once if it is
   infrastructure, leave it if the base is red for the same job) or a
   judgment of *request changes* on its head (with `--no-judge`, a
   reviewer's verdict of *request changes*): dispatch
   `/engineer-implement fix <M>` under the issue's routed model, pointing
   at the hand-back or at the judgment's **Send back** list — only what
   the judge verified as BLOCKING goes back; the reviewer's other
   findings do not (with `--no-judge`, the review's blocking items). Each dispatch is one
   **round**; count them from the signed `fixed …` comments on the PR,
   so the count survives a re-run. Two red hand-backs under one tier
   escalate the tier, per `/team-sprint-cycle` step 4 — escalation does
   not reset the count. Park the issue (step 6) instead of dispatching
   when:

   - `--rounds` is used up
   - the attempt stalls at `model:fable`
   - the engineer disputes a blocking finding rather than fixing it, or
     the same finding (its id, still open in two consecutive review
     records) comes back on two consecutive heads — that is a
     disagreement for a human, not a third round
   - the reviewer or the judge escalated to a human (security-sensitive,
     a design-doc disagreement, "not sure this is right")
   - `--reviews` is used up and a verified BLOCKING item is still open
   - every BLOCKING item in the judgment is under **For a person** — park
     the issue with the judgment linked, and dispatch no fix

   **c. Review what has a new head.** First ask, with no model:
   `python3 ~/.claude/skills/_shared/tools/review_state.py <owner/repo>
   <M> --reviewers <N>` (add `--no-judge` as the run has it) prints the
   PR's `next_action`. Spawn only for `review` (a reviewer) and `judge` or
   `re-judge` (a judge, below); `wait`, `fix`, `land` and `human` spawn
   nothing. A later reviewer record invalidates a judgment, it does not
   supersede it. Without the script, apply the same rules by hand
   (`merge/steward.md` step 3). For `review`, spawn a reviewer under
   `--reviewer-model`, in a fresh context and its own worktree, with
   exactly `/reviewer-pr <M> findings` and its own `${who}` — findings
   only, no verdict, since a judge decides (with `--no-judge`, plain
   `/reviewer-pr <M>`, whose verdict stands). With `--reviewers N`, N of
   them in parallel, each with its own `${who}`, the second onward with
   `full` added (`findings full`, in either order) — the first one's
   record would otherwise make them skip — no engineer report, no
   summary from you, and no range: on a later round it finds the last
   review record on the PR and reads what changed since, by its own
   *Re-review* rules. It does not wait for green; its findings (with
   `--no-judge`, its verdict) and CI converge on the same head. It posts
   on the PR per its contract and does not merge. In findings mode it
   posts a comment and there is no approval to refuse; with `--no-judge`,
   where the tracker refuses an approving review from the account that
   opened the PR, it posts the same body as a comment review. Its
   `**Reviewed:**` line — the head, signed `<who>-<model>` — is the record
   (with `--no-judge`, so is its `**Verdict:**`). When the reviewer runs under the same
   model as the PR's author (its `model:*` label), the review says so —
   same model, weaker independence. [should] findings and nits never hold a merge; a
   [should] the engineer did not take becomes a follow-up issue, filed
   by the reviewer.

   **With a judge (the default), a reviewer's findings are not yet an
   order.** With `--no-judge` this paragraph does not apply: the
   reviewer's verdict stands, and 5b acts on its *request changes*.
   Spawn a judge
   under `--judge-model`, in a fresh context and its own worktree, with
   exactly `/reviewer-judge <M>` and its own `${who}` — never the
   reviewer's. It verifies each finding, sends back only the verified
   BLOCKING ones, and posts its judgment on the PR; **its verdict is the
   verdict of record on that head**. After the engineer's fix the next
   pass runs the judge again (not the reviewer): it checks the BLOCKING
   items against the new lines, and asks for a `/reviewer-pr` round only
   when those lines bring material new risk. So a PR takes one review,
   one judgment, and one fix-and-judge round per verified blocker, not a
   full review per push. `--rounds` bounds the fixes and `--reviews` the
   reviewer rounds; the judgment ends the loop when it approves,
   escalates, or finds a verified blocker with a budget used up (parked
   for a human, step 6). A reviewer's own verdict, from a run without
   findings mode, is advice while a judge runs; only the judgment is
   acted on.

   **d. Implement what is ready.** Up to `--max` at once, one worktree
   per issue, each `/engineer-implement #<N>` under its routed model —
   dispatched, isolated, stacked on an open blocker and chained along
   the critical path exactly as `/team-sprint-cycle` step 3 describes.
   An issue blocked by a parked one is not started.

   **e. Wait, bounded.** When a pass acted on nothing and checks or
   agents are still running, wait on them (`gh pr checks <M> --watch`),
   at most `--ci-wait` per head. Then pass again.

   The loop ends when a pass has nothing to do and nothing to wait for:
   every member is landed, ready to land, parked, in progress elsewhere,
   or blocked by one of those. Checks still pending past `--ci-wait` end
   it too, as *waiting on CI*.

6. **Parking — what it leaves behind**

   A question found mid-run is parked by the engineer per its own
   contract (question and default on the issue, `needs-decision`, ❓ row,
   claim released). Every other park is yours to record, once, on the
   issue: what was tried, rounds used, the last head, the open findings
   or failing job, and **who it is waiting on**. Branch and PR stay
   open; you never close a PR or delete a branch. Mark it 🔴 in the run
   summary. A parked issue is a correct outcome; a fourth guess is not.

7. **End of the run — ask once, write once**

   If the run parked anything a human can settle on the spot — new
   questions, a disputed finding — ask them all in one message, with
   defaults. Answers given now are recorded as in step 4 and the loop
   resumes at step 5; otherwise the run ends here.

   Tick the umbrella's checkboxes for members that landed, and post
   **one** comment:

   ```markdown
   ## Sprint run — <date> · <who>-<model>

   **Result:** closed | open — 2 of 7 not landed
   **Landing path:** merged by this run | human lands (<why>)
   **Landed:** #12 (PR #45, 1 round), #14 (PR #48) — base `main` @ <sha> 🟢
   **Ready to land:** #15 → PR #50 @ <sha> — approved `agent-3c1e-fable`,
     CI green; `gh pr merge 50 --squash --match-head-commit <sha>`
   **Parked:** #16 — 3 rounds, `unit` still red on <sha> → human ·
     #17 — question (default: fail loudly) → architect
   **Blocked by a parked issue:** #18 (by #16)
   **In progress elsewhere / waiting on CI:** none
   **Shipped, awaiting verification:** #12, #14 — rows on #61
   **Not done by this run:** deploy, release, verification
   **Resume:** `/team-sprint-run #57` after <what unblocks it>
   ```

8. **Close the sprint — only when every member is landed**

   Skipped under `--no-close`, and whenever any member is ready to
   land, parked, blocked or in progress: an open umbrella with an honest
   summary is the result then, and carrying an unfinished issue over or
   cutting it is the PM's proposal and the user's call
   (`/pm-sprint-delivery close`).

   When every member is closed by a merged PR (or closed by hand, named
   as such) and the base is green on the last merge commit, close as
   `/pm-sprint-delivery` step 7 does: check every `needs-verification` /
   `awaiting-verification` member has its row on a release verification
   ticket (an unrecorded one is named and handed to `/release-verify
   refresh`; rows still ⏳ or 🔍 do not hold the close), post the closing
   summary — shipped vs. scoped, rounds and escalations per issue,
   follow-ups filed, the verification list — and close the umbrella.

   The summary states what this close does **not** say: the flow has not
   been demonstrated on an environment, nothing was deployed, released
   or verified. Next: `/team-sprint-cycle deploy` (or `/devops-deploy
   <service> to dev`), `/release-cut`, `/release-verify released`.

   > "Sprint #57 (GitHub): 7/7 landed, base 🟢 @ <sha>, umbrella closed.
   > 9 fix rounds across 4 PRs, 1 escalation (#14 opus → fable). 2 items
   > shipped, awaiting verification (rows on #61). Not deployed."

**Guardrails**

- Never start the loop over an unanswered question, and never answer
  one yourself — not the umbrella's, not a mid-run one, not by taking
  the written default because nobody objected
- Never merge a PR that is not approved on its exact head by a reviewer
  (where a judge runs, by its judgment) with a different `${who}` from
  its author, with CI green on that head,
  on a green base. Every `/merge-steward` guardrail binds the landing
  seat unchanged, except the one this skill exists to replace: the run
  may land a PR an engineer agent *it dispatched* opened — the author,
  the reviewer and the lander are still three instances
- Never let a Fable verdict stand in for an approval the repo requires
  from someone else: no `--admin`, no self-approval, no edited
  protection, no re-posted gate status. Such a PR is *ready to land*,
  and it is a human's
- Never work around a merge the runtime's permission system refused.
  One attempt; then the human lands
- Never review or judge under a model other than the configured ones
  (default Fable) without the human having said so at the gate or with
  the option, and never hand the reviewer or judge anything but the PR
  (and its mode words: `findings`, `full`)
- Never fix, amend or "just rebase away" a finding yourself, and never
  dispatch a fix past `--rounds` — park it
- Never implement an issue that is not on the umbrella's list, and never
  start Phase 2 while a Phase 1 member is not landed
- Never hold a PR for its verification, deploy a branch to check it, or
  mark anything verified; never deploy or tag. "Closed" here means
  merged (`_shared/verification.md`)
- Never close the umbrella with a member parked, ready to land, blocked
  or in progress, and never drop or defer a member to make it closable
- Never report a state you did not read on this pass: "green" is a
  check run on the head, "approved" is a verdict naming the head,
  "landed" is a merge commit on the base
- All `/engineer-implement` guardrails bind the engineer agents and all
  `/reviewer-pr` guardrails bind the reviewer agents, unchanged; on a
  Containarium connection each seat uses its contract's platform path
  (`@containarium start` / `review` / `changes`), and a refusal there is
  a park, not a reason to launch a box
- Every run terminates: a pass that changes nothing and waits on nothing
  ends the run with a summary on the umbrella
