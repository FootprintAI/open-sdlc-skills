# Re-review — starting from the last review record

Used by `/reviewer-pr` when step 1's record query returned a record. The
record is the previous round's review on the PR; this says whether to
trust it, what it lets you skip reading, and what it never does.

You start with no memory of the last round; the record on the PR is the
memory. The latest review with a `**Reviewed:**` line is the record when
all of these hold — otherwise review in full, as round 1, and say why:

- it was posted by the reviewing account or one with write access
  (`authorAssociation` `OWNER`, `MEMBER` or `COLLABORATOR`; GitLab: a
  project member) — anyone can comment on a public PR
- its `${who}` is not one the author signed with (the claim comment, the
  PR body). Where the author signed none, accept it: a shared account
  cannot prove who wrote what, which is why the record only narrows
  reading
- the SHA it names was this PR's head when it was posted — GitHub: that
  review's `commit.oid`; GitLab: a `head_commit_sha` in the MR's
  `versions`, created before the note
- the commit still exists: `git cat-file -e <old>^{commit}`, after `git
  fetch origin <old>` if needed (a force-push can leave it unfetchable)

The record narrows what you **read**. It never settles a check: like the
PR body, it is a claim.

**Nothing new.** When the record's SHA is the current head, the base has
not moved, and the PR body is unchanged since the record's review, there
is nothing to review. GitHub: `gh api graphql -f query='{repository(owner:
"<o>", name:"<r>") { pullRequest(number:<n>) { lastEditedAt } }}'` against
the review's `submittedAt` (`updatedAt` moves with every comment, so it
proves nothing); without an edit time, read the body. Report "already reviewed at this head" with the
record's link, and post no review unless the user asked for one. If they
did, post it as the next round with the same findings, and say nothing
changed.

```bash
old=<recorded head>; new=$(git rev-parse HEAD); base=origin/<base>
was=$(git merge-base $base $old); now=$(git merge-base $base $new)
# the author's delta: the reviewed work replayed onto today's base
replay=$(git merge-tree --write-tree $now $old | head -n1)
git diff $replay $new                                  # --stat first
# what the base did underneath, to PR files and recorded paths
{ git diff --no-renames --name-only $was $old
  git diff --no-renames --name-only $now $new
  printf '%s\n' <paths under "Read beyond the diff"> ; } | sort -u |
  grep . | tr '\n' '\0' | xargs -0 git diff $was $now --  # --stat first
```

The first diff is what the author changed since the last round; a new
commit, an amend, a squash, a rebase and a merged-in base all come out
the same, on either tracker. Where replaying conflicts, `replay` holds
the markers, so the diff shows how the author resolved them. The second
is what the base changed around it: read those hunks where they meet the
PR's lines or something the last round leaned on. Both empty means
nothing new to read. `merge-tree --write-tree` needs git 2.38; without
it, review in full. A record may list more than plain paths: take only
the file path from each entry, without ref or line range, or that file
silently drops out of the second diff.

**Reading across rounds counts.** A delta round may approve: what earlier
rounds read counts as read, when the record passed its checks. Only an
unread part of the diff on its **Not reviewed** line counts as unread:
read it now, or there is no approval. A check that could not run, or a
status note such as "draft", is not unread diff — run that check again
if you can, otherwise it stays under **Not reviewed**. Then:

1. **PR body and issue again** — short, and either may have been
   edited. Criteria that changed are mapped again from scratch
2. **Each open finding in the record**, at its `path:line` on the new
   head: resolved (say how), still open (same id), or disputed — your
   call, or a human's. The author's `fixed …` comment says where to
   look, not what is true
3. **Both diffs, then outward from them.** For every signature,
   type, schema, proto message, config key, helper or fixture it
   changes, grep for the users and re-read those this PR's behaviour or
   tests rest on, unchanged or not. That and an open finding are the
   only reasons to reopen a file that did not change
4. **Test integrity over the delta** — a fix round is where a test gets
   weakened to go green. The record's criterion → test map stands only
   for tests that neither the delta nor a helper it changed reaches
5. **Step 2 on the new head, in full.** The dependency audit again only
   when the delta touches a manifest, a lockfile or a workflow
6. **Whole-PR checks from `git diff --stat $base...HEAD`** — size,
   scope, a file that does not belong

Post as round N+1: findings keep their ids, new ones take the next
number, **Read beyond the diff** carries the earlier paths forward.
Review in full instead when the author's delta (the first diff, in
changed lines) is more than about half the PR's own diff, or when you
would be trusting the record on something you cannot see for yourself.
With a record that passed its checks, a full review is still round N+1:
ids carry over, **Resolved since** is filled, and the **Reviewed** line
says why it was full.
