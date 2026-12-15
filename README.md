# open-sdlc-skills

A software team as [Claude Code agent skills](https://docs.claude.com/en/docs/claude-code)
— Product Manager, Software Architect, Project Manager, Scrum Master,
Software Engineer, QA Tester, Code Reviewer, Merge Steward, Technical
Writer, DevOps, Release Manager, and Vulnerability Analyst.

Each skill is one role with its own principles, deliverables, and
guardrails. Together they cover the whole software delivery lifecycle —
from "someone has a problem" to a tagged, deployed, e2e-proven release —
and the whole **software quality management** flow inside it: unit tests,
integration tests, batched verification against the deployed version, e2e
proof, defect reporting, and code review, each with an explicit evidence
gate.

The roles coordinate the way a real team does: through **GitHub issues and
PRs**, and **markdown docs committed in your repo**. There is no hidden
state, no database, no service to run. If you delete every skill tomorrow,
the artifacts they produced are still there and still readable.

Built and used daily by [FootprintAI](https://github.com/FootprintAI) —
these are the skills our own team ships with, not a demo. Licensed under
[Apache 2.0](LICENSE).

**Optimized for [Containarium](https://github.com/FootprintAI/Containarium).**
The delivery roles (deploy, verify, environment setup, issue tracking) are
built around Containarium — isolated per-pass boxes, scoped agent tokens, and
the tracker broker — and they are at their best there. Planning, design,
implementation, review and QA still work on any GitHub or GitLab repo; the
deploy and environment skills assume Containarium.

## Roles

| Role | Skill | What it does |
|------|-------|--------------|
| **Product Manager** | [`/product-define`](product/define.md) | Turns a raw idea or user problem into a PRD: problem with evidence, target user, success metrics, MVP scope, and P0 user stories with testable acceptance criteria. Ruthlessly cuts to the smallest thing worth shipping, then hands the stories off as GitHub issues. |
| **Software Architect** | [`/architect-design`](architect/design.md) | Designs (or reviews) the technical solution. Opinionated stack — Docker, protobuf/gRPC + grpc-gateway, Next.js/React/Tailwind — across three sanctioned languages picked per component and justified in the doc: **Go** for services and CLIs, **Python** for ML/data (where the ecosystem *is* the reason), **TypeScript** for the browser and IO-bound backends. Test-driven design, with every boundary typed *and type-checked in CI* (`go vet` / `mypy --strict` / `tsc --noEmit`; Pydantic and zod parsing external input). Writes the design doc to `docs/architecture/`. |
| **Project Manager** | [`/pm-sprint-delivery`](pm/sprint-delivery.md) | Plans and coordinates weekly sprints. Prioritizes "make the flow work first, optimize next phase"; coordinates everything on a GitHub umbrella issue with linked child issues and weekly progress updates. |
| **Scrum Master** | [`/scrum-master`](scrum/master.md) | Facilitates a sprint that's already running. Rebuilds the board from *evidence* — commits, PRs, CI runs, claim timestamps — rather than status labels, then sorts it by how long each thing has been still. Names every impediment with a type, an owner, and an age (review starvation, stalled claim, broken CI, missing decision), enforces WIP limits, posts the standup on the umbrella issue, and runs the retro at cycle close. Owns *momentum* — never scope, code, or review verdicts. |
| **Team (automated cycle)** | [`/team-sprint-cycle`](team/sprint-cycle.md) | Runs a whole cycle end to end and enforces every hand-off: the PM stage scopes (umbrella + flow-first child issues), engineers implement each scoped issue in its own git worktree under a routed model tier (`model:*` label + rationale), DevOps releases merged work to dev, and once the cycle closes the release manager cuts the release. One invocation works through every ready scoped issue, a few at a time, and stops with one report when what is left is waiting on review, a merge or a decision. Escalates the model tier on stalls, never downgrades; never reviews or merges. Pair with `/loop` for a self-running cycle. |
| **Team (sprint to merged)** | [`/team-sprint-run`](team/sprint-run.md) | Takes one **already-scoped sprint by number** (`#57`, or the week in its title) and drives it to a close in one run. First the gate: every open question on the umbrella, plus the run's own (can an agent merge here? is there CI?), asked in one message and answered by the human. Then the loop, in dependency order: an engineer agent per issue (`/engineer-implement`), a **Fable reviewer in a fresh context** per PR (`/reviewer-pr`), findings and red CI sent back for a bounded number of fix rounds, and each PR landed under `/merge-steward`'s rules once it is approved on its head with CI green. Where branch protection needs an approval an agent cannot give, or the runtime refuses the merge, the PR stops at *ready to land* for a human — a Fable review is never a way around a gate. With a judge (the default) the reviewer posts findings and `/reviewer-judge` decides what goes back to the engineer; `--no-judge` keeps plain reviewer verdicts. Parks what it cannot finish with an owner, resumes from the tracker on a re-run, and closes the umbrella only when every sub-issue is merged. Does not scope, deploy, release or verify. |
| **Software Engineer** | [`/engineer-implement`](engineer/implement.md) | Claims the issue first — posts `${who}-${model} is starting processing it`, where `${who}` is the agent instance's own id, not the shared account it authenticates as, so parallel engineers stay distinguishable — then implements it test-first on the team stack, following the architecture design doc. Local runs are the inner loop; the full suite, lint, and typecheck are CI's gate on the pushed branch — and it opens the PR with CI pending and goes straight to the next issue; `/merge-steward` reads the checks and hands a red PR back for a `fix` pass. Delivers a small, reviewable PR linked to its issue. No scope creep, no drive-by refactors. |
| **QA Tester** | [`/qa-unit-test`](qa/unit-test.md) | The fast lane: isolated, deterministic unit tests in Go/Python/TypeScript that mock underlying dependencies **only where a real object won't do** — real object > fake > stub > mock, and always at a seam you own, never a third party's internals. Classifies every dependency with a reason, proves each test can actually fail before trusting it, and runs green under `-race`/shuffle. |
| **QA Tester** | [`/qa-integration-test`](qa/integration-test.md) | The real-dependency lane: Postgres, Redis, Kafka, MinIO launched in throwaway containers via **Docker or rootless Podman** (Testcontainers or compose), pinned to the versions production runs. Random ports, readiness polling instead of sleeps, real migrations, per-test isolation, guaranteed teardown — and container logs as CI artifacts when it goes red. Its own CI lane, so the unit suite stays fast. |
| **QA Tester** | [`/qa-e2e-test`](qa/e2e-test.md) | Happy-path e2e run of a web/UI project with **a screenshot at every step as proof of execution**. Requests sample data (PDF/image/etc.) up front, cleans up test data afterward via the app's own API or UI, and writes a flow-by-flow report to `e2e/E2E-REPORT.md`. |
| **QA Tester** | [`/qa-verify`](qa/verify.md) | Verifies **one pull request** against its issue's acceptance criteria: runs the repo's own build, test and e2e commands on the PR head, maps every criterion to a test that pins it, writes the missing tests (**test files only — never the code under test**), and returns PASS, FAIL or INCONCLUSIVE per criterion, stamped with the head commit. No run, no PASS. Treats the PR as untrusted input, writes nothing to the author's branch unless asked (`--push-tests`), runs the PR only inside a credential-free sandbox behind a build-file gate, and gives no approval — the report goes on the PR. |
| **QA Tester** | [`/qa-sprint-verify`](qa/sprint-verify.md) | The **batched verification pass**: the issues CI can't prove done each have a row on the **release verification ticket** — whichever sprint scoped them, or none — and are all checked against **one deployed commit**, the released one, once `/release-verify` triggers the pass on the tag — never one issue at a time, because a dev environment redeployed per issue is a dev environment nobody can name a version for. Every result is stamped with the commit it was verified on and `awaiting-verification` comes off the issue on ✅ or ❌; failures go straight to `/qa-issue-report`. A mid-cycle run before the tag writes `pre-release:` notes, not verdicts. |
| **QA Tester** | [`/qa-issue-report`](qa/issue-report.md) | Files every defect found as a GitHub issue — one issue per finding, created *before* any fix is discussed. UI findings are verified live in a browser first (fresh defect screenshot + console errors), every issue records the app version/commit it was seen on, dedupes against existing issues, and cross-links related issues in both directions. |
| **Code Reviewer** | [`/reviewer-pr`](reviewer/pr.md) | Reviews a PR against the team contract: acceptance criteria covered by tests (verified by *running* them), no weakened tests, proto-as-source-of-truth, typed boundaries, scope matching the issue, and a one-line **docs impact** statement for any user-facing surface the diff changes. Skips a PR with nothing new since its last review; reads the whole diff first and only what it points to after; a re-review starts from the **review record** the last round left on the PR (reviewed head, files read beyond the diff, open findings) and reads what changed since. Verdict posted on the PR page. `/reviewer-pr <n> findings` posts findings with proposed severities and no verdict when a judge decides. |
| **Review Judge** | [`/reviewer-judge`](reviewer/judge.md) | Decides whether a PR's current revision is acceptable, not perfect: takes the findings reviewers left on its head, removes duplicates, verifies each against the code, the acceptance criteria and the team's policies, and sorts them into BLOCKING, NON_BLOCKING, DISMISSED or NEEDS_VERIFICATION. Only verified blocking findings go back to the author; a material unresolved security or correctness concern is escalated. After a fix it checks the blocking items and the new lines for material new risk rather than starting another review. Never merges and never bypasses CI or a required human approval. |
| **Merge Steward** | [`/merge-steward`](merge/steward.md) | The seat between "approved" and "merged", run periodically (`/loop 30m /merge-steward run`). Reads the repo's protection rules, stops the line on a red base, triages CI on every open PR (a red head goes back to its author once, failing jobs quoted — engineers don't wait on CI), and lands approved PRs one at a time in dependency order — stack bottoms and blockers first — each merged with its head SHA pinned after CI is green on that exact head. Syncs branches that fell behind; resolves conflicts by class (generated code and lockfiles **regenerated**, append-only lists unioned, semantic conflicts resolved only when both intents are clear — and then sent back for re-review of just the resolution) and hands the rest back to the author with the hunks quoted. Never bypasses protection or a merge queue, never fixes the code it is merging, and never holds a PR for verification — at the merge it only advances the issue's label from `needs-verification` to `awaiting-verification`. |
| **Technical Writer** | [`/writer-docs`](writer/docs.md) | Keeps the README and user manual **true to the shipped commit**. Detects stale docs with evidence rather than instinct: `docs/DOCMAP.md` ties every page to the source paths, routes, commands and figures it describes and the commit it was last verified on, so an audit is a `git diff` of those sources, a re-run of every documented command, a sweep for undocumented routes/flags, and the reviewers' `Docs impact:` lines. Files one `docs` issue per stale page, rewrites from the code (not the old text), and **requests screenshots from `/qa-e2e-test`** via `docs/SCREENSHOTS.md` — each figure captured against a named commit with synthetic data — never hand-made. On a public repo, gap detail (commands not run, surfaces with no page, decisions) goes to a private register, never into public files, issues or PRs. |
| **DevOps** | [`/devops-deploy`](devops/deploy.md) | Deploys git-natively **on Containarium**: commit, push/sync, converge the container to exactly that commit, verify health on the real route, then record the deploy on every open release verification ticket with a row that commit contains, flip those rows ⏳ → 🔍 and open the batched verification window there. Dev before prod; prod is confirmation-gated with a backup. Per-pass `verify-*` containers are deleted only after the results are posted. |
| **DevOps** | [`/devops-containarium-env`](devops/containarium-env.md) | Sets up and *proves* the agent's own runtime — control-plane MCP, CLI and ssh path, build-credential path, committed dev config, permission rules — with a command per capability, so deploy and verification run unattended instead of handing steps back to a human. Credential steps stay with the human. |
| **Release Manager** | [`/release-cut`](release/cut.md) | Cuts a real release once work has merged to `main` with green CI: infers the semver bump and drafts categorized notes from PRs merged since the last tag, tags the codebase and GitHub at the same commit, publishes the GitHub Release, and triggers the release image build — once per version. Confirmation-gated; never moves or force-pushes a tag; a release that fails verification is superseded by a patch release. |
| **Release Manager** | [`/release-verify`](release/verify.md) | Owns the **release verification ticket** (`epic` + `release`): the one home for verification rows, one ticket per pending tag — the *next ticket* where new rows are written, and one per cut tag until its pass finishes. After `/release-cut` tags, `released --tag vX.Y.Z --env <env>` settles which rows shipped by merge-commit ancestry (the rest roll forward), gets every merged `awaiting-verification` issue with no row its row, reads DevOps's record for that commit and triggers the one batched `/qa-sprint-verify` pass against the released version; tracks the results and closes when every item is ✅ on the tag commit or decided by a human. Verification happens after the release, never as a gate on it. |
| **Vulnerability Analyst** | [`/security-cve-iso-issue`](security/cve-iso-issue.md) | Turns an incoming CVE or distribution advisory into **one tracked remediation issue** when the organization runs an ISO/IEC 27001 ISMS. Reads the CVE record and the vendor advisory (news is a pointer, never a source; every claim carries its source and fetch date), classifies the component as **KERNEL** (host-wide, reboot to fix) or **LIBRARY** (upgrade, restart, rebuild images), assesses each fleet with read-only commands — UNKNOWN stays UNKNOWN, never "safe" — and writes the class-specific patch path with a verification command per step. Dedupes by CVE ID, shows the body for confirmation, and files in the product repo with the Annex A 8.8 reference, the ISMS record number, and the policy's due date (30 days CRITICAL/HIGH, 90 otherwise). The issue is its only write. |
| **Coordinator** | [`/coordinator-sync`](coordinator/sync.md) | "Where was I?" across **every open sprint in the org**: reconciles each umbrella from evidence (PRs, CI, deploy records, verification and question rows), then posts one digest on a hub issue — what is **waiting on a human** (batched, with defaults), what **runs on its own**, what is **stalled** — with the exact next command per project. Enforces one active umbrella per repo, one environment per repo shared by all its umbrellas, cross-repo dependencies as open questions; `--advance` ticks each active project once under a global WIP cap. |
| **Coordinator** | [`/coordinator-status`](coordinator/status.md) | Answers "where are we?" by reading each role's artifacts, gates stage advancement on evidence rather than claims, and when a cycle completes, closes it with a retro and re-triggers the next one from the PRD. |

## How the roles chain

Each cycle is a **waterfall** — stages in strict order, each gated on
evidence — and **cycles iterate**: when one closes,
`/coordinator-status cycle` re-triggers the next from the PRD (last cycle's
"optimize" phase becomes a candidate for this cycle's "make it work").

```
/coordinator-status    where are we?            → stage gates, next action, cycle re-trigger
      ↓ (oversees every stage below)
/product-define        what to build & why      → PRD + P0 stories as issues
      ↓
/architect-design      how to build it          → design doc + typed contracts
      ↓
/pm-sprint-delivery    when & who               → umbrella issue, flow-first sprint
      ↓
/scrum-master          why isn't it moving?     → standup, impediments, WIP, retro
      ↓ (runs daily alongside every stage below)
/engineer-implement    build it                 → test-first PRs, one per issue
      ↓
/qa-unit-test          pin the logic            → fast mocked lane, green under -race
/qa-integration-test   pin the boundaries       → real Postgres/Redis in containers
/qa-verify             check the PR             → per-criterion verdict on the PR head
      ↓
/reviewer-pr           check it                 → verified review on the PR page
/reviewer-judge        is it good enough?       → verified blockers only; ends the review loop
      ↓
/merge-steward         land it                  → synced, conflict-resolved, merged in order
      ↓                                            (runs on its own loop)
/devops-deploy         ship it                  → git-native deploy, health verified
      ↓                                            (flips the release ticket's rows to ready)
/qa-sprint-verify      check the batch          → optional pre-release pass: notes on the rows, no verdicts
/qa-e2e-test           prove it works           → screenshots + e2e report
/qa-issue-report       file what broke          → one GitHub issue per defect
/writer-docs           is the manual still true? → stale-doc audit, docs issues, pages + QA figures
      ↓
/release-cut           cut it                   → semver tag + GitHub Release, built once
      ↓
/release-verify        did what shipped work?   → one /qa-sprint-verify pass on the tag commit; a ❌ means a patch release
      ↺
cycle closes → retro → next PRD (waterfall in the small, iterative in the large)
```

`/team-sprint-cycle` automates the PM → engineer → DevOps → release lane of
that chain in one command. `/scrum-master` is its counterpart: the cycle
skill makes work *happen*, the scrum master finds out why it *stopped*.
`/team-sprint-run` is the lane the cycle leaves to other roles — engineer
→ reviewer → merge steward — run as one loop over a single scoped sprint
until its PRs are landed.

The chain is deliberate: the PRD's MVP journey becomes the architect's core
flow, the sprint's Phase 1, and finally QA's happy path — **one journey,
verified at every stage**.

## Quality management, specifically

Quality here is not a review stage bolted on at the end; it's eight
independent evidence gates, each producing an artifact someone else can
check:

| Gate | Skill | Evidence it produces |
|------|-------|----------------------|
| Logic is pinned | `/qa-unit-test` | A fast suite where every test has been *proven able to fail* |
| Boundaries are pinned | `/qa-integration-test` | A suite run against real Postgres/Redis/Kafka at production versions |
| The contract is met | `/reviewer-pr` | A review that ran the tests, not one that read them |
| The product works | `/qa-e2e-test` | A screenshot per step, in a report, against a deployed URL |
| A PR meets its criteria | `/qa-verify` | A per-criterion verdict from a run on the PR head, with the commands and output |
| Deployed-only behavior is checked | `/qa-sprint-verify` | One batched pass per deployed commit, every result naming that commit |
| Defects are tracked | `/qa-issue-report` | One GitHub issue per finding, deduped and cross-linked |
| The manual is true | `/writer-docs` | Every page stamped with the commit it was verified on; stale pages found by diffing their sources, re-running their commands, and sweeping reviews' `Docs impact:` lines |

The recurring rule across all eight: **claims don't pass gates, artifacts
do.** A skill that cannot produce the evidence reports the gate as *not
passed* rather than asserting success.

## Installation

Each skill is a single markdown file at `<namespace>/<name>.md`, invoked as
`/<namespace>-<name>`. To install for Claude Code:

```bash
git clone https://github.com/FootprintAI/open-sdlc-skills.git
cd open-sdlc-skills
for f in */*.md; do
  case "$f" in _shared/*|docs/*) continue;; esac  # not skills
  ns=$(dirname "$f"); name=$(basename "$f" .md)
  mkdir -p ~/.claude/skills/"$ns-$name"
  cp "$f" ~/.claude/skills/"$ns-$name"/SKILL.md
done
# Shared reference files the skills read at runtime (not skills themselves)
mkdir -p ~/.claude/skills/_shared
cp _shared/*.md ~/.claude/skills/_shared/
# Scripts the skills call (not skills; read by no agent)
mkdir -p ~/.claude/skills/_shared/tools
cp tools/review_state.py ~/.claude/skills/_shared/tools/
```

New Claude Code sessions pick the skills up automatically. To install only
some roles, copy just the files you want — the skills reference each other
by name but degrade gracefully when one isn't installed. Keep `_shared/`
alongside them: it holds the tracker mapping (`_shared/tracker.md`: GitHub ↔
GitLab, plus `_shared/tracker-containarium.md` for runs bound to a Containarium
tracker connection) that skills resolve their `gh` / `glab` / Containarium
commands from, and the team conventions every skill points to:

| Notice | Convention |
|---|---|
| [`_shared/labels.md`](_shared/labels.md) | Every issue carries exactly one type label — `bug`, `feature-request`, `epic`, `ci`, `docs`, `security`, `chore` — alongside the workflow labels (`sprint`, `release`, `needs-verification`, `awaiting-verification`, …). |
| [`_shared/runtime.md`](_shared/runtime.md) | Routed issues name their agent runtime (`runtime:claude` default, `runtime:codex`), independent of the `model:*` tier; never a silent fallback; the claim comment carries the runtime and a `Box:` line. |
| [`_shared/estimates.md`](_shared/estimates.md) | Every sprint and feature carries a time estimate: a `size:*` label, P50/P80 ship dates, and a Timetable on the umbrella that is re-forecast at every standup. |
| [`_shared/verification.md`](_shared/verification.md) | Verification is a post-deploy follow-up, never a merge gate: every `needs-verification` item is recorded as a row on the next release's verification ticket (`epic` + `release`) before its PR is approved, its label advances to `awaiting-verification` at merge, and it is checked in one batched pass on the released version. |
| [`_shared/changelog.md`](_shared/changelog.md) | Changelog entries go in one fragment file per PR, never in a shared `CHANGELOG.md` section every open PR edits; the release step assembles them. Removes the per-PR changelog merge conflict. |
| [`_shared/re-review.md`](_shared/re-review.md) | How `/reviewer-pr` re-reviews from the last review record: when the record can be trusted, the delta to read since it, and when to review in full anyway. Loaded only when a record exists. |

## How to use — a worked cycle

Install the skills, open a Claude Code session **in your product's repo**
(the skills read and write *that* repo's docs, issues, and PRs — not this
one), and drive one cycle:

```
# 1. Not sure where things stand? Always safe to start here:
/coordinator-status

# 2. Define what to build (writes docs/product/, files P0 issues)
/product-define let users bulk-import invoices

# 3. Design it (writes docs/architecture/)
/architect-design bulk-import

# 4. Plan the week (creates the sprint umbrella issue)
/pm-sprint-delivery ship bulk-import MVP

# 5. Build one issue at a time (test-first branch + PR per issue)
/engineer-implement #12

# 5b. Back the change with tests (fast lane, then the real-dependency lane)
/qa-unit-test internal/billing
/qa-integration-test repository layer

# 6. Review the PR (runs the tests itself, verdict on the PR page)
/reviewer-pr 20

# 6b. Land approved PRs: sync, resolve conflicts, merge in order
#     (plan first to see what it would do; run it on a loop for a standing queue)
/merge-steward
/merge-steward run

# 7. Deploy the merged commit (dev first; prod asks for confirmation)
/devops-deploy api to dev

# 8. Optional: a pre-release pass on the commit you just deployed
#    (notes on the release verification ticket's rows; the deciding pass is 9b)
/qa-sprint-verify --env dev

# 8b. Provisioned dev just for that pass? Release it once results are posted
/devops-deploy teardown dev

# 8a. Prove it works (screenshots + e2e/E2E-REPORT.md; asks for sample data first)
/qa-e2e-test

# 8b. File everything QA found as linked GitHub issues (dedupes first)
/qa-issue-report e2e/E2E-REPORT.md

# 8c. Is the manual still true on that commit? Audit, then fix a page
#     (the writer asks /qa-e2e-test for the screenshots it needs)
/writer-docs audit --env dev
/writer-docs #31

# 9. Cut the release — semver tag + GitHub Release, built once
/release-cut

# 9b. Verify what shipped, on the released version (a ❌ → fix on main → vX.Y.Z+1)
/release-verify released --tag vX.Y.Z --env dev

# 10. Close the cycle — retro, then the waterfall restarts at the PRD
/coordinator-status cycle
```

Run the scrum master alongside it, daily, for as long as the sprint is open:

```
/scrum-master                  # standup on the umbrella: what moved, what's stuck
/scrum-master impediments      # just the blocked register, routed to owners
/scrum-master retro            # at cycle close
```

Or hand the middle of the cycle to the automation:

```
/team-sprint-cycle ship bulk-import MVP     # PM → engineers → dev deploy → release → post-release verify
/loop 15m /team-sprint-cycle                # ...and keep it running
/loop 30m /merge-steward run                # ...and land what reviewers approve
```

Or, for a sprint that is already scoped, have it built, reviewed and
landed in one run — you answer its open questions at the start and read
what it parked at the end:

```
/team-sprint-run plan 57                    # the questions, the order, whether it can merge here
/team-sprint-run 57                         # gate → implement → Fable review → fix → merge → close
/team-sprint-cycle deploy                   # ...then back to the cycle: dev deploy → release → verify
```

### Tips

- **Lost? Run `/coordinator-status`** — or `/coordinator-sync` when it is
  several projects at once and you want one page of what is waiting on
  you. **`/coordinator-status`** reads the artifacts, tells you
  the current stage, and names the one next command to run.
- **Don't skip stages.** Each skill consumes the previous one's artifact
  (the engineer reads the design doc; QA tests the PRD's MVP journey). Ask
  `/coordinator-status advance` to check a gate instead of guessing.
- **Most role skills have a `review` mode** (`/product-define review`,
  `/architect-design review`) to critique an existing artifact instead of
  creating a new one.
- **Weekly rhythm:** `/pm-sprint-delivery update` posts the progress
  comment on the umbrella issue — run it every week, or wire it to `/loop`.
- **Approved is not merged — the merge steward closes that gap.**
  Engineers never merge their own PRs and reviewers don't merge theirs, so
  `/merge-steward run` on a loop is what lands approved work. A clean sync
  keeps the approval; a conflict it resolved by deciding what the code
  does goes back to `/reviewer-pr` for that resolution only. A red default
  branch stops every merge until it is green again. Put `merge-hold` on a
  PR to keep it out of the queue.
- **`/team-sprint-cycle` or `/team-sprint-run`?** The cycle scopes a
  sprint, opens its PRs, and later deploys, releases and verifies; it
  never reviews or merges. The run takes a scoped sprint and does the
  part in between — implement, Fable review, fix, merge — in one sitting.
  Don't point both at one umbrella at the same time.
- **Prod is never automatic.** `/team-sprint-cycle` stops at dev. Ship to
  prod yourself with `/devops-deploy <service> to prod`, which names the
  exact commit and waits for your confirmation.
- **Verification is batched, not per-issue — and never a merge gate.**
  Issues that need a running environment are flagged at scoping time and
  each get a row on the repo's **release verification ticket**
  (`_shared/verification.md`); their PRs merge and ship as soon as they
  are approved and green, and the issue's label moves from
  `needs-verification` to `awaiting-verification` at the merge.
  Verification follows the release, not the sprint: one deploy of the
  tag makes every row in it checkable, and `/qa-sprint-verify` checks
  them all against that single commit. It's what keeps your dev
  environment on one known version instead of whatever the last person
  needed to check. Work with no open sprint — a one-off issue, a hotfix,
  a CVE issue, something that merged after the sprint closed — has its
  row on the same ticket, and the same pass reads it. An item with no
  row is a requested change from `/reviewer-pr`, not a merge hold —
  `/merge-steward` reads CI and reviews only — and `/release-verify`
  catches any that slipped through before the post-release pass. If you
  provision the environment per pass rather than keep one running, the
  batch is also what keeps it to one provision per release:
  `/devops-deploy teardown dev` releases it once the pass's results are
  posted, never before.
- **Questions are batched too, before auto-pilot.** `/pm-sprint-delivery`
  writes every point an implementer would have to guess onto the
  umbrella's open-questions section, each with the default the agent
  would otherwise assume. `/loop /team-sprint-cycle` won't start while
  any is unanswered, and a question found mid-run parks that issue and
  moves on — the loop never stalls on a human and never answers for one.
  `/team-sprint-run` asks the same rows at its own gate, in one message,
  whether or not it runs under a loop.
  Unanswered past two days, `/scrum-master` escalates it as a missing
  decision; past five, it's a scope call.
- **Stale docs are detected, not noticed.** `/writer-docs` keeps a
  `docs/DOCMAP.md` naming, per page, the source paths, routes, commands
  and figures it describes and the commit it was last verified on. An
  audit diffs those sources since that commit, re-runs every documented
  command in a fresh box, lists routes and flags no page covers, and reads
  the `Docs impact:` line every `/reviewer-pr` review carries. Screenshots
  are requested through `docs/SCREENSHOTS.md` and taken by `/qa-e2e-test`
  against the same deployed commit the sprint was verified on.
- **Skills propose before they act on anything hard to undo** — expect to
  be asked before issues are filed in bulk, scope is cut, or prod is
  touched.

## Adapting them to your team

These skills encode *one* team's opinions — a specific stack, a specific
definition of done, a specific prioritization rule. That's deliberate:
vague skills produce vague work. But the opinions are meant to be edited.

The most common changes:

- **Different stack?** Edit `architect/design.md` — the sanctioned
  languages and default components live there, and every downstream skill
  reads the design doc rather than hardcoding the stack.
- **Different deploy target?** `devops/deploy.md` already dispatches on
  what your repo contains; add your platform to step 2.
- **Different sprint length or ceremony?** `pm/sprint-delivery.md` assumes
  one week and an umbrella issue.

## Contributing

Issues and PRs welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). The most
useful contributions are concrete: a role that's missing, a guardrail that
misfired on a real repo, or a stack the architect skill should know about.

## About

These skills are maintained by **[FootprintAI](https://github.com/FootprintAI)**,
where they run the actual sprint cycle for our own products. That's the
only claim we'd make for them: they're load-bearing somewhere.

We also build **[Containarium](https://containarium.dev)** — an
open-source agent runtime (SSH-native isolation, eBPF egress policy,
Kubernetes and LXC backends, GPU passthrough, MCP-native CLI). It's the
disposable-box layer these skills are built around: the box
`/qa-e2e-test` deploys into, the target `/devops-deploy` ships to, and the
runtime `/devops-containarium-env` sets up and proves.

**The delivery skills assume it.** `/devops-deploy` and
`/devops-containarium-env` are Containarium-specific by design — that is what
lets them hand a verified commit, a per-pass environment, and a scoped agent
token from one role to the next without a human in the loop. The planning,
design, implementation, review and QA skills do not need it and work on any
GitHub or GitLab repo. Containarium is Apache 2.0 too.

## License

[Apache License 2.0](LICENSE) — Copyright FootprintAI, Inc.
