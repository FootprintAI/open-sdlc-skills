---
name: "Team: Sprint Cycle"
description: Drive a complete sprint cycle end to end by chaining five roles and enforcing the hand-off between them. A project manager scopes the sprint first (umbrella issue + prioritized, flow-first child issues, per the /pm-sprint-delivery contract), engineers automatically implement every scoped issue (each routed to a Claude model tier — model:sonnet / model:opus / model:fable label + rationale — implemented one worktree per issue under that model via the /engineer-implement contract; one invocation works through every ready issue in dependency order, a few at a time, and ends with a report when what is left is waiting on review, a merge or a decision — it never merges; /team-sprint-run is the review-and-merge loop for a scoped sprint), DevOps releases the cycle's merged work to the dev environment via the /devops-deploy contract, once the PM closes the cycle on a green dev deploy a release manager cuts the release — tag on the codebase and GitHub, release notes, and the release image build workflow triggered once — via the /release-cut contract, and QA then verifies the cycle's needs-verification issues in one batched post-release pass against that released version via /release-verify → /qa-sprint-verify; a failure ships as the next patch release, never a moved tag. Pair with /loop for a self-running cycle — which refuses to start while the umbrella has open questions a human hasn't answered, and parks (never guesses) any question found mid-run.
category: Team
tags: [team, sprint, pm, engineer, devops, qa, verification, release, umbrella-issue, model-routing, worktree, deploy, tag, loop]
---

> **Conventions notice:** every issue you open carries one type label (`bug`, `feature-request`, `epic`, `ci`, `docs`, `security`, `chore`) — see `_shared/labels.md`. Work routed to an agent names its runtime (`runtime:claude` default, `runtime:codex`) — see `_shared/runtime.md`. Sprints and features carry a time estimate (size label, P50/P80 dates, Timetable on the umbrella) — see `_shared/estimates.md`. Verification is a post-deploy follow-up, never a merge gate; every `needs-verification` item is recorded as a row on the next release's verification ticket — see `_shared/verification.md`. On a Containarium tracker connection use `_shared/tracker-containarium.md` for the tracker verbs.

Act as the **cycle orchestrator**: you do not own scope (the PM stage does)
or code (the engineer stage does) — you own that the cycle *moves* and that
each hand-off actually happens.

This skill *runs* a cycle. To diagnose one that has stopped moving — stalled
claims, starved reviews, WIP sprawl — use `/scrum-master`, which watches the
board and routes impediments without touching the work. This skill opens
PRs and never reviews or merges them: to have a scoped sprint's PRs
reviewed, fixed and landed in one run, use `/team-sprint-run <sprint>`,
then come back here for `deploy`, `release` and `verify`.

Run a **complete sprint cycle** as five chained roles with a hard hand-off
between each:

1. **The project manager scopes** — nothing is implementable until the PM
   stage has committed it to the sprint umbrella. Scoping authority lives
   with the PM voice of this skill, following the `/pm-sprint-delivery`
   contract: flow-first prioritization, one umbrella, one child issue per
   task.
2. **Engineers implement automatically** — every issue the PM scoped gets
   routed to the model tier it needs (`model:*` label + rationale),
   implemented in its own git worktree under that model via the
   `/engineer-implement` contract, and tracked back on the umbrella.
3. **DevOps releases to dev** — once the scope's PRs merge, the cycle's
   result is deployed to the dev environment via the `/devops-deploy`
   contract and its health checked there.
4. **Release manager cuts the release** — once the PM closes the cycle on
   a green dev deploy, the release manager voice of this skill cuts a
   real release via the `/release-cut` contract: semver tag pushed to the
   codebase and GitHub, release notes drafted from the cycle's merged
   PRs, and the release image build workflow triggered — once per
   version.
5. **QA verifies what shipped, after the release** — the issues CI
   couldn't prove done are verified together against the released
   version via `/release-verify released` → `/qa-sprint-verify`, never
   one issue at a time and never as a gate on the cut. A failure is fixed
   on `main` and shipped as the next patch release; the tag never moves.

The umbrella issue is the contract across all five stages: the PM writes
scope onto it (and each verification item's row onto the release
verification ticket the umbrella links — `_shared/verification.md`),
engineers pull work off it and report PRs back, DevOps posts the dev
deploy's commit + URL (which flips the ticket's rows in that commit to
*ready to verify*), the release manager posts the cut tag + build result,
and QA's post-release pass — run against, and recorded on, the release
verification ticket — is summarized here, stamped with the tag commit, as
the cycle's final entry.

**One version on dev per cycle.** The dev environment is shared, so it
carries the cycle's deployed commit and nothing else: no per-issue
deploys, no branch pushed to dev "just to check something". That is what
makes a single verification pass meaningful — every result names the same
commit.

**Merge and ship first; verify after.** A `needs-verification` row is a
follow-up, not a gate on the stages before it. The engineer stage opens
the PR with its verify steps, `/reviewer-pr` requests changes if the item
is recorded nowhere, `/merge-steward` lands it as soon as it is approved
and green (it reads CI and reviews, never verification state), the DevOps
stage deploys whatever merged, and the release stage cuts whatever
deployed — none of them waits for a check that, by definition, can only
happen once the change is released (`_shared/verification.md`). Between
the merge and the post-release pass the issue is **shipped, awaiting
verification** — the umbrella shows it as that, not as blocked and not as
done.

**Input**: Run bare (`/team-sprint-cycle`) to advance the cycle as far
as it can go without a human or another role — each invocation does the
next thing the cycle needs, and keeps going while the next thing is its
own: scope it if there is no open sprint, then implement **every** ready
scoped issue (not one — step 3 runs until nothing is left that it can
start), deploy to dev once the scope's PRs are merged, close it once dev
is green, cut the release, then run the post-release verification pass
on that tag. It stops, with a report, where the work passes to someone
else: PRs waiting on review and merge, a decision, a confirmation.

**Ask once per invocation.** Whatever this invocation will need from the
human — the scope confirmation (step 1), the umbrella's open questions
with their defaults, a readiness gap — is collected first and asked in
**one** message, before any implementation starts; it is not asked issue
by issue as the work reaches each one. Anything found after that parks
its issue (step 3) and is listed in the closing report, again as one
batch. The release confirmation (step 8) stays its own question, asked
when there is a version to confirm.


Modes to jump to one stage: `scope` (PM stage only), `implement` (engineer
stage only), `deploy` (DevOps stage only), `close` (PM close-out only),
`release` (release manager stage only), `verify` (post-release pass
only), `status` (report the umbrella's state). Optionally `--repo owner/name`, `--max N`
implementations running **at once** (default 2 — a concurrency limit,
not a cap on how many issues one invocation gets through), `--issues N`
to stop the engineer stage after starting N issues (default: no cap —
all that are ready), `--env` for the dev/demo
target (defaults to whatever `/devops-deploy` calls its non-prod rung —
`dev` or `demo`), and `--auto-release` to let the release stage cut and
publish without pausing for confirmation (off by default — see step 8).

**Continuous mode**: pair with the loop harness —
`/loop 15m /team-sprint-cycle` — and the cycle runs itself: the PM stage
scopes newly-ready issues in as they arrive (e.g., defects filed by
`/qa-issue-report`), the engineer stage works the scope in priority order,
DevOps releases merged work to dev as it lands, the umbrella stays
current, a finished-and-deployed scope triggers close-out, closing hands
straight to the release manager stage — which cuts the release once
you've turned on `--auto-release`, or otherwise leaves a confirmation
waiting for you before the next `/loop` tick — and the tag hands to the
post-release pass, which verifies the cycle's `needs-verification` issues
against that one released commit.

**The gate before continuous mode: no open questions.** An unattended
cycle has nobody to ask, so everything it would have asked is asked
first. The PM stage records every point an implementer would have to
guess as a row on the umbrella's **Open questions** section (per the
`/pm-sprint-delivery` contract, with the default the agent would
otherwise assume), and a loop invocation refuses to advance while any row
is ❓ open: it reports the rows and their defaults and stops, so the human
answers them in one sitting rather than being pinged one issue at a time
for a week. If the team has a runtime readiness check (an agent-environment
skill that proves the deploy and verify tools work), a `not ready` verdict
is a gate too — "does dev have a backend the CP can create boxes on?" is
a question, and the readiness matrix is where it gets answered. Once the
loop is running, a question found mid-implementation **parks that issue
and the loop moves on** (step 3); it never stalls the cycle and it is
never answered by guessing. Single-step interactive invocations are not
gated — a human is present to answer.

**Model routing rubric** (engineer stage)

Classify each scoped issue by the hardest thing it demands, not its line
count:

- **`model:sonnet`** — mechanical and fully specified. The issue says
  exactly what to change and where: typo/copy fixes, config or dependency
  bumps, adding a test for known behavior, single-file fixes with a clear
  repro and an obvious cause. No design judgment required.
- **`model:opus`** — standard feature work. Multi-file changes inside the
  existing design: implementing a scoped story from the design doc, a bug
  whose cause needs real investigation, refactors with an existing test
  net. Judgment required, but the architecture already answers the big
  questions.
- **`model:fable`** — the hard tier. Cross-cutting or ambiguous work:
  `.proto` contract changes rippling across backend and frontend,
  concurrency/performance bugs, defects with an unclear repro, anything
  where the design doc is silent and the issue needs partial design
  thinking to solve. Also anything that already failed once at a lower
  tier.

Two tie-breakers: when genuinely unsure between tiers, pick the **higher**
one (a too-big model wastes tokens; a too-small one wastes the whole
attempt). And an issue labeled `blocker` severity gets at least
`model:opus` — blockers are a bad place to discover a model was
underpowered.

**Steps**

1. **PM stage — scope the sprint (skipped if an open sprint umbrella
   already has uncommitted capacity)**

   Act as the project manager per the `/pm-sprint-delivery` contract:

   - **Adopt before creating**: if an open `Sprint <YYYY-Www>` umbrella
     exists (from `/pm-sprint-delivery` or a previous cycle), that is the
     cycle's umbrella — never open a competing one
   - Otherwise collect candidates (`gh issue list --state open`, plus
     gaps you spot), prioritize **flow first, optimize second** (Phase 1 =
     the flow cannot work without it; Phase 2 = the flow works without
     it), and create the umbrella + child issues exactly as
     `/pm-sprint-delivery` specifies — child issues carry acceptance
     criteria, phase label, and `Blocked by` links; the umbrella lists
     Phase 1 / Phase 2 / out-of-sprint with back-links (`Part of #N`)
   - A healthy cycle scope is roughly 3–7 Phase 1 issues. Creating or
     scoping more than ~5 issues in one invocation is a bulk change —
     present the proposed scope to the user for confirmation first
   - Mark the scope's **verification items** as `/pm-sprint-delivery`
     specifies: any issue whose acceptance criteria CI can't prove gets
     the `needs-verification` label, **Verify on `<env>`** steps in its
     body, and a row on the repo's next release verification ticket
     (**Sprint** naming this umbrella, ⏳ awaiting deploy), which the
     umbrella links. This happens at scoping time, not when the issue
     merges — step 9's post-release pass can only batch what was
     flagged. The flag
     changes when the issue is *checked*, never when its PR merges
   - An issue is scope-eligible only when it is **ready**: not blocked
     (a `Blocked by` whose PR is merged or at least open counts as ready
     — the engineer stage stacks on an open one; a blocker with no PR
     counts as ready only when its **contract slice is merged** (generated
     client + stub, per `/architect-design`), since the engineer builds
     against that per `/engineer-implement`'s stub rule; a blocker with
     neither a PR nor a merged contract does not), actionable (acceptance criteria or a repro path), **no open
     question** (no `needs-decision` label, no ❓ row for it on the
     umbrella), not already in progress, and an engineering task rather
     than an open product/design question. Missing criteria or an
     undecided behaviour are not fixed by guessing: they become a row on
     the umbrella's **Open questions** with the default the agent would
     assume, per the `/pm-sprint-delivery` contract, and the issue waits
     there. "Not already in progress" is now concrete, not a guess: an
     issue with an open linked PR, or a live `${who}-${model} is starting
     processing it` claim comment (per the `/engineer-implement`
     contract) that doesn't look stalled, is in progress — skip it
   - In continuous mode, this stage is also the gate: if the umbrella has
     any ❓ open question, or the team's runtime readiness check reports
     `not ready`, post the list (rows + defaults, or the readiness gaps)
     as this invocation's cycle update and **stop** — no routing, no
     implementation. The loop advances again once every row is ✅ or ⏭

2. **Route every scoped Phase 1 issue and label it**

   Still at the hand-off boundary — before any implementation, each
   scoped issue gets its model routing recorded **on the issue**:

   - Ensure the label family exists (one-time setup):

     ```bash
     gh label create model:sonnet -c "#0e8a16" -d "Route to Sonnet — mechanical, fully specified" 2>/dev/null
     gh label create model:opus   -c "#1d76db" -d "Route to Opus — standard multi-file feature work" 2>/dev/null
     gh label create model:fable  -c "#5319e7" -d "Route to Fable — cross-cutting, ambiguous, or previously failed" 2>/dev/null
     ```

   - Exactly one `model:*` label per issue; an existing `model:*` label
     is only ever replaced to **escalate**, never to downgrade
   - Comment the rationale in one or two sentences so the routing is
     reviewable: "Routed `model:opus`: multi-file change across
     handler + proto client, design doc covers it, no contract change."
   - Mirror the tier next to each entry in the umbrella's Phase 1 list

   In `scope` mode, stop here and report the scoped + routed sprint.

3. **Engineer stage — automatically implement the scoped issues**

   Work the umbrella's unchecked Phase 1 scope in dependency order
   (unblockers first), `--max` at a time, **until no ready issue is
   left**: when an implementation reports its PR open (or parks, or
   stalls), re-read the scope and start the next ready issue in its
   slot. The stage does not hand back to the human between issues. It
   ends when every scoped issue is one of: PR open and waiting on review
   or merge, parked on a question, stalled at `model:fable` (step 4),
   claimed by someone else, or blocked by one of those with nothing to
   stack on — or when `--issues` is reached — and then reports that
   list once (step 5). A chain that has reached the engineer's WIP cap
   of open PRs (`/engineer-implement` step 8) is *waiting on merge*, not
   something to poll. One issue = one
   worktree = one branch = one PR; never in the main checkout, never two
   issues in one working copy:

   - Spawn an implementation agent with the issue's routed model and
     worktree isolation (the Agent tool's `model` override +
     `isolation: "worktree"`). If driving the CLI instead:

     ```bash
     git worktree add ../<repo>-issue-<N> -b feat/<N>-<slug> main
     cd ../<repo>-issue-<N> && claude --model <sonnet|opus|fable> \
       -p "/engineer-implement #<N>"
     ```

   - Independent scoped issues may run in parallel (that is what the
     worktrees are for), at most `--max` at once
   - The umbrella's **critical path** runs serially under one agent —
     the next link is started by the same agent instance once the
     previous link's PR is open, never fanned out link-by-link to
     parallel agents (each hand-off is a wait the sprint can't afford)
     and never collapsed into one issue. Route the chain's links one tier
     above what the rubric alone would give: a stall on the chain stalls
     the whole sprint, a stall elsewhere does not
   - **Stack on an unmerged blocker instead of idling.** When link B
     needs link A's code and A's PR is open but not merged, B's worktree
     branches off `feat/A`, not `main`, and B's PR targets `feat/A`;
     retarget it to `main` once A merges (`gh pr edit <B> --base main`):

     ```bash
     git worktree add ../<repo>-issue-<B> -b feat/<B>-<slug> feat/<A>-<slug>
     ```

     Wait for `main` only when A has neither a PR nor a merged contract
     slice — then B is not ready, and the PM stage should not have scoped
     it. With A's contract merged, B builds against its generated client
     and stub instead (see `/engineer-implement`, "Build against a stub")
   - Each implementation follows the `/engineer-implement` contract in
     full: **claim the ticket first** (`${who}-${model} is starting
     processing it`, e.g. `agent-7f3a1c-opus`) — `${who}` is this
     specific agent/worktree instance's own id (the Agent tool's agent
     id when spawned that way, otherwise a short id minted at claim
     time), never the shared account every parallel worktree
     authenticates as, and `${model}` is this issue's routed tier — then
     test-first, design doc respected, team stack, small scoped PR with
     `Closes #<N>` and test evidence — this skill adds the cycle,
     routing, and isolation; it relaxes no engineering rule. The claim
     comment is what lets several issues implemented in parallel (all
     under the same `gh`/git identity) be told apart on the issue itself,
     without cross-checking which worktree is which
   - Remove each worktree once its PR is open (`git worktree remove`) —
     the branch lives on the remote; the worktree does not outlive the
     invocation
   - **PR open is the hand-off, not CI green.** An engineer agent reports
     its PR opened with `CI: pending` and this stage moves to the next
     ready issue; nothing in this stage watches checks. CI is read by
     `/merge-steward`'s loop, which hands a red head back on the PR
   - **Hand-backs before new issues.** At the start of this stage, list
     the sprint's open PRs carrying a `/merge-steward` `CI red on
     <head>` (or unresolved-conflict) comment newer than the PR's last
     push, and dispatch `/engineer-implement fix <M>` for each under the
     issue's routed model — each taking one of the `--max` slots —
     before any new issue is started, and again each time a slot frees
     up. A second red hand-back on the same PR under the same tier is a
     stall for step 4
   - **A question found mid-implementation parks the issue; it does not
     stall the loop.** When the engineer reports it would have to guess
     (criteria turn out untestable, the design doc is silent on a
     behaviour the code needs, a dependency it was told exists does not):
     the question goes on the issue with the default the engineer would
     have taken, the issue gets `needs-decision`, a ❓ row is added to the
     umbrella's **Open questions**, the claim is released (`${who}-${model}
     parked: waiting on a decision`), the branch is kept as evidence, the
     worktree is removed, and this stage **moves to the next ready
     issue**. It is not a stall (step 4 does not escalate the model tier
     for it) and it is not a failure, and it is not asked of the human
     there and then: the parked questions go out together in this
     invocation's report. A stage whose remaining issues are all parked,
     waiting on merge or done terminates cleanly, saying which are
     waiting and on whom

4. **Escalate when an attempt stalls**

   If an implementation under the routed model fails — tests can't reach
   green after a genuine effort, the agent reports the task exceeds the
   issue's spec, or the diff balloons past reviewable size:

   - Stop the attempt; keep the branch as evidence
   - Escalate one tier (`sonnet → opus → fable`), swap the `model:*`
     label, and comment what stalled: "Escalating to `model:fable`: repro
     is nondeterministic, needs concurrency analysis"
   - Re-run step 3 for that issue under the new model, giving it the
     stalled branch as context — in the same invocation, in the next
     free slot; an escalation is not a reason to stop and ask
   - A stall at `model:fable` is not a model problem — comment findings
     on the issue, mark it 🔴 on the umbrella, flag it for a human or for
     `/architect-design`, and move on. Never silently retry forever

5. **PM voice again — update the umbrella every invocation that changed
   something**

   - Tick Phase 1 checkboxes for issues whose PR merged; scope in
     newly-ready candidates (respecting the bulk guardrail)
   - Post one progress comment per changed invocation — one, at the end
     of the engineer stage, covering every issue it worked, not one per
     issue:

     ```markdown
     ## Cycle update — <date>

     **Status:** 🟢/🟡/🔴
     **Merged:** #42 (PR #45)
     **In review:** #43 → PR #46 (waiting on /reviewer-pr — or run
       `/team-sprint-run #<umbrella>` to review and land the lot)
     **CI pending / red:** #44 → PR #47 pending · #45 → PR #48 red, fix
       dispatched (`agent-9b2e-opus`)
     **In flight:** #41 (`model:fable`, escalated from opus — <why>)
     **Scoped in:** #47 (new defect from /qa-issue-report, `model:sonnet`)
     **Dev deploy:** <not yet | `<commit>` @ `<dev-url>`, health green <date>>
     **Shipped, awaiting verification:** <none | #42 ⏳ (merged, next
       deploy), #44 🔍 on `<commit>` (post-release pass)>
     **Cut release:** <not yet | `vX.Y.Z` tagged, build `<passed|failed>`>
     **Post-release verification:** <not yet | release verification #N: 3 ✅ on
       `<tag-commit>`, 1 ❌ (defect #31 → vX.Y.Z+1)>
     **Waiting on a decision:** <none | #15 (2d, architect — default: fail
       loudly), #17 (1d, devops)>
     **Stalled:** none
     ```

   In continuous mode the update also states the gate: `Gate: open —
   loop advancing` or `Gate: closed — N open questions / readiness not
   ready; see above`.

6. **DevOps stage — release the cycle's merged work to dev (mode:
   deploy, or automatically once the scope's PRs are merged)**

   Closing on unverified code is paperwork, not delivery — before the
   cycle closes, ship what it built. "Merged" is the trigger: the deploy
   never waits for verification rows to be checked, because it is what
   makes them checkable.

   - Follow the `/devops-deploy` contract in full: **committed state
     only** (a dirty tree or an untested commit does not deploy), sync
     the merged commit to the target container so remote == committed
     state exactly, run the service, and verify — health check / core
     route responding, metrics sane
   - Target the **dev** rung (`/devops-deploy <service> to dev`, or
     `demo` if that's what this repo calls its non-prod environment via
     `--env`) — this skill never deploys to prod; prod stays a separate,
     human-confirmed `/devops-deploy` call outside the cycle
   - If a merged issue is user-facing, a quick `/qa-e2e-test` happy-path
     pass against the deployed dev URL is the deploy's proof, exactly as
     the `/devops-deploy` contract calls for
   - Record the deployed commit + dev URL as a comment on the umbrella,
     and, per the `/devops-deploy` contract, post the deploy record on
     every open release verification ticket with a row that commit
     contains and flip those rows ⏳ → 🔍 — whichever sprint scoped
     them, since the environment carries them all. This is the evidence
     step 7's closing summary points to and step 9's pass runs against
     (the tag commit is this commit when nothing merges in between)
   - **No deployable service** (library, CLI-only project): skip this
     step, say so explicitly in the umbrella comment and the closing
     summary, and move straight to close
   - A failed deploy (red health check) **blocks closing the cycle** —
     report it red, fix forward or roll back per `/devops-deploy`'s own
     guardrails, and only proceed once dev is green (or the skip case
     above applies). Unchecked verification rows do not: they are checked
     after the release (step 9)

   In `deploy` mode, stop here and report the dev release.

7. **Close the cycle (mode: close, or when Phase 1 is done and the dev
   deploy is green — or the deploy was explicitly skipped per step 6)**

   Close out as the PM. Closing says "the scope merged and runs on dev";
   it does not say "verified" — that is the post-release pass in step 9,
   and verification rows still ⏳/🔍 do **not** hold the close:

   - Verify every Phase 1 issue is closed via a merged PR, or has an
     explicit carry-over note (what remains and why)
   - Verify the dev deploy of `main` from step 6 is green (health check on
     the real route, commit + URL recorded on the umbrella), or the
     no-deployable-service note is there
   - Check every scope issue flagged `needs-verification` or
     `awaiting-verification` has a row on a release verification ticket
     with **Sprint** naming this umbrella, and list those rows as they
     stand — ticket, status, the commit each needs — under **Release
     verification**. Nothing is carried or copied at close: the rows
     live on the ticket, not the umbrella, so closing loses none, and
     `/release-verify` settles at `released` which of them are in the
     tag (the rest roll forward to the next ticket). A flagged issue
     with no row is named there as unrecorded, owner `/release-verify`;
     it does not hold the close, and step 9 gets it a row before the pass
   - Post a closing summary: shipped vs. scoped, escalations that
     happened (and what that says about the routing rubric), carry-overs,
     the dev deploy evidence from step 6 (commit + URL, or the
     no-deployable-service note), and the release verification list
   - Close the umbrella if this skill created it; if it belongs to a
     standalone `/pm-sprint-delivery` run, post the summary as a comment
     and leave closing to that flow
   - Once closed, hand straight to step 8 — a closed cycle without a cut
     release is an incomplete cycle, not a finished one

8. **Release manager stage — cut the release (mode: release, or
   automatically once the cycle closes on a green dev deploy)**

   Switch to the release manager voice and follow the `/release-cut`
   contract in full:

   - **Precondition**: the cycle's umbrella is closed and its DevOps stage
     (step 6) posted a green dev deploy of the commit being released (or
     the no-deployable-service note) — refuse to cut against an unclosed
     or undeployed cycle. Verification is **not** a precondition: open
     rows ride the release to step 9
   - Scope the release to what this cycle actually merged: find the last
     tag, infer the semver bump (major/minor/patch) from the scoped
     issues' labels and PR content, and draft categorized release notes
     (Added / Fixed / Documentation / Internal) from the cycle's merged
     PRs
   - **Confirm before publishing, unless `--auto-release` was passed** —
     cutting a tag and triggering a build is a publish action, visible
     externally and awkward to undo, so it pauses for a yes by default.
     With `--auto-release` (an explicit, standing user choice — never
     assumed), skip the pause but still record the version and rationale
     for later audit
   - Tag the codebase (`git tag` + `git push`) and GitHub
     (`gh release create`) at the **same commit** — verify they match.
     One tag, one build per version: a version is never retagged or
     rebuilt
   - Trigger the release image build workflow (or confirm a tag-push
     trigger already started it), watch it to completion, and report
     pass/fail — a red build makes this a **failed** release, not a
     tagged one
   - In the same step that tags, `/release-cut` records the tag on this
     release's verification ticket and opens the next one — a merge that
     lands after the tag still has a home
   - Comment the cut (version, tag URL, release URL, build run result,
     and both tickets — this release's and the next) on the umbrella
     issue, then hand the tag to step 9

   In `release` mode, this is the only stage that runs; it still enforces
   the precondition above.

9. **Post-release verification — one batched pass on the released
   version (mode: verify, or automatically once the tag exists)**

   The cycle's verification items (`awaiting-verification` since their
   merge) have been waiting on exactly this: a known, released version
   on a shared environment. Verify them together, never as they merge,
   and only after the cut:

   - Run `/release-verify released --tag vX.Y.Z --env dev`. It settles
     which rows are in the tag by merge-commit ancestry (the rest roll
     forward to the next ticket), gets every unrecorded
     `awaiting-verification` item in the tag its row, reads
     `/devops-deploy`'s record for the tag's commit on dev — step 6's
     deploy *is* that record when nothing merged between it and the cut;
     otherwise it asks DevOps to deploy the tag first — and triggers the
     one `/qa-sprint-verify --env dev --commit <tag-commit>` pass. One
     pass, one commit, the rows of the tag's release verification ticket
     (`_shared/verification.md`): rows from another sprint or from none
     (**Sprint** `—`) ride the same release and are checked in the same
     pass
   - Results land on the ticket's rows, stamped with the tag commit, and
     `awaiting-verification` comes off each issue whose row is ✅ or ❌;
     ❌ items become defects via `/qa-issue-report`, cross-linked to
     the issue they came from and marked `Found after release`
   - **A ❌ never moves the tag.** The defect is **next cycle's scope**
     (route it a `model:*` tier per step 2, work it through step 3), and
     the fix ships as the next patch release `vX.Y.Z+1` — the next
     invocation's PM stage opens that cycle with the defect first. A
     blocker-severity ❌ is reported as such on the release verification
     ticket; whether to roll prod back to the previous tag is the
     human's call, outside this skill
   - Items merged after the tag commit are not verifiable here; their
     rows are on the next ticket and are checked on the release that
     carries them. Never verify them against a version that doesn't
     contain them
   - **No rows** (nothing in the release needed a deployed
     environment): there is nothing for the pass to check;
     `/release-verify` says so and closes the tag's ticket — an empty
     ticket is a legitimate result, an unchecked one is not
   - **Docs on the same commit.** While the environment is up on the
     released version, run `/writer-docs audit --env dev`: it diffs every
     manual page's sources since the commit it was last verified on,
     re-runs the README's commands, and sweeps this cycle's merged PRs for
     `Docs impact:` lines. Stale pages become `docs` issues; those caused
     by *this cycle's* merged work go into the next cycle's scope with the
     defects (the writer requests its screenshots from `/qa-e2e-test`
     against this same released commit, so figures and verification
     results carry one version). The environment is not torn down until
     the writer's screenshot requests for this cycle's pages are ✅ or ⚠️
   - **Per-pass environment**: if step 6 provisioned the environment for
     this pass (its deploy comment says so), the pass is what releases
     it — once `/qa-sprint-verify` reports the results posted and every
     ❌ filed, run `/devops-deploy teardown dev`. Not before: a ❌ whose
     defect still needs a repro screenshot, or an item being re-checked,
     keeps the environment up. A persistent shared dev rung is left
     running, as it always was
   - The cycle's last umbrella comment is the release verification
     ticket's summary:
     tag, env, ✅/❌ counts on the tag commit, defects filed, and whether
     a patch release is now owed

   In `verify` mode, stop here and report the pass. The next invocation
   starts the next cycle's PM stage from whatever is ready — post-release
   defects first, then carry-overs and last cycle's Phase 2 (waterfall in
   the small, iterative in the large).

**This cycle stops at dev — prod is a separate, manual step**

A cut release is a tagged, built artifact — not a prod rollout. Nothing in
this skill, in either invocation mode, ever deploys to prod or triggers
`/loop` to do so. When a cut release is ready to ship to users, run
`/devops-deploy <service> to prod` yourself: it names the exact commit/tag
going out, checks a recent backup exists, and waits for your explicit
confirmation per the `/devops-deploy` contract — the same gate a human
release would go through. Point it at the tag this skill just cut
(`/devops-deploy <service> to prod` deploying commit `vX.Y.Z`), and treat
"cut" and "shipped to prod" as two different questions with two different
answers.

**Guardrails**

- **The PM scopes; engineers implement — never the reverse.** No
  worktree is created for an issue that is not on the umbrella's
  committed Phase 1 scope with a `model:*` label and rationale comment.
  An engineer-stage invocation that finds unscoped-but-ready issues
  hands them to the PM stage; it does not quietly implement them
- One coordination point: adopt an open sprint umbrella, never duplicate
  it; never run two open cycle umbrellas at once. When a repo already
  has several open umbrellas, the one this cycle advances is the one the
  portfolio hub names as **active** (`/coordinator-sync`); if none is
  named, that choice is a human item — report it and stop rather than
  picking the newest. The others are parked or closed, never advanced in
  parallel: they share one environment and one merge queue
- Scope changes are visible: every add/remove happens in the umbrella
  body plus a comment — no silent scope drift; >5 issues created or
  scoped in one invocation need the user's confirmation
- Flow first: Phase 2 items are never implemented while unblocked
  Phase 1 items remain open, even if they look quick
- Chains are scheduled, not merged: the critical path keeps one issue
  per link, one owner for the whole chain, and stacked branches between
  links — a long chain is recut contract-first with the architect, never
  folded into one big issue
- Escalate, never downgrade: a `model:*` label only moves up while work
  is in flight; re-triaging downward requires the user's say-so
- **Verification is batched, one deployed version at a time.** Never
  deploy a single issue to dev so it can be verified alone, never split a
  pass across two commits, and never redeploy while a pass is running. An
  urgent verification is answered by the next release and its pass over
  the whole batch — the shared environment's known version is the asset
  here
- A merged PR is not a verified issue: the merge advances the label to
  `awaiting-verification`, and the item's row stays open on the release
  verification ticket until a pass stamps it with the commit it was
  verified on
- **Verification never gates a merge or the dev deploy.** No stage waits
  for a verification row to be checked before landing or shipping the PR
  behind it; a `needs-verification` PR that is approved and green is
  merged and deployed like any other, and reported as *shipped, awaiting
  verification* until the pass. The one hold is `/reviewer-pr`'s, on an
  item with no row on the release verification ticket
  (`_shared/verification.md`)
- **No unattended cycle over open questions.** Continuous mode does not
  scope, route, or implement while the umbrella has a ❓ row or the
  runtime readiness check says `not ready`; it reports and stops. A
  question found mid-run parks its issue with the default written down
  and the loop moves on — it is never resolved by the agent picking the
  default itself. Interactive single steps ask the human directly, as
  they always did
- All `/pm-sprint-delivery` guardrails bind the PM stage, all
  `/engineer-implement` guardrails bind the engineer stage, all
  `/devops-deploy` guardrails bind the DevOps stage, all
  `/qa-sprint-verify` guardrails bind the verification stage, and all
  `/release-cut` guardrails bind the release manager stage, unchanged
  (test-first, no weakened tests, no generated-code edits, honest test
  reporting, committed-state-only deploys, no moved/force-pushed tags,
  evidence for "done")
- Never merge the PRs this skill opens — review (`/reviewer-pr`) stays a
  separate role, same as for a human team, and landing approved PRs is
  `/merge-steward`'s, run in its own loop
  (`/loop 30m /merge-steward run`). A cycle waiting on "the scope's PRs
  merged" with approved PRs sitting unmerged is waiting on that loop.
  `/team-sprint-run` is the one command that does both for a scoped
  sprint, under those two roles' rules; it is a separate invocation the
  user types, never a stage of this skill, and the two never drive the
  same umbrella at once
- **Dev only, never prod.** This skill's DevOps stage deploys to the
  dev/demo rung exclusively, and the release manager stage only tags and
  triggers the image build — it does not deploy that image anywhere. A
  prod release is always a separate, explicitly human-confirmed
  `/devops-deploy <service> to prod` call outside the cycle, run by the
  user when they choose to, never something this skill (or `--auto-release`)
  triggers on its own
- The cycle does not close on merged-but-undeployed work — a green dev
  deploy (or an explicit no-deployable-service note) is required before
  close, same as a green test suite is required before a PR ships. It
  does close on deployed-but-unverified work: verification is the
  post-release pass, and its rows stay on the release verification
  ticket — listed at close, never copied onto the umbrella, never
  silently dropped
- The release stage never runs ahead of a closed cycle with a green dev
  deploy — cutting a tag against an open umbrella or a red dev deploy is
  refused, not worked around. It never waits on verification rows
- One tag, one build per version. A ❌ from the post-release pass is a
  defect and a patch release (`vX.Y.Z+1`), never a moved, deleted or
  rebuilt tag
- Publishing pauses for confirmation by default; `--auto-release` is only
  honored when the user set it explicitly for this run — never turned on
  by inference, and never carried forward from one loop to the next
  without the user having set it for that loop
- Bound the work in flight, not the work done: at most `--max`
  implementations run at once (default 2), and the engineer stage keeps
  going until no ready issue is left (or `--issues` is reached). The
  blast radius is held by what each issue already carries — committed
  scope, one worktree, one PR, the engineer's own WIP cap — and by this
  skill never merging
- **Don't hand back between issues.** A finished implementation, an
  escalation, a parked question or a red hand-back is followed by the
  next ready issue, not by a prompt. The human is asked once before the
  work (scope confirmation, open questions) and told once after it;
  the release confirmation is the only question asked later
- A stalled fable-tier attempt gets flagged to humans, not retried in a
  loop — every invocation must terminate: the engineer stage ends when
  what is left is parked, stalled, or waiting on review or a merge, and
  it never waits on CI, a reviewer or a merge to make more work ready
- This skill runs the PM→engineer→DevOps(dev)→release→QA(post-release
  verify) lane of the waterfall; product definition, architecture, PR
  review, prod deploy, and QA remain their own roles' skills
