# Human review queue <!-- budget: 15 min -->

Judgment calls encoded in red tests — confirm or correct the interpretation.
Max ~10 open boxes; the reviewer prunes resolved ones each review turn.

## id:12d5 — call line wording

Current rendered body line format (roadmap:12d5):

```
«call: incoming voice, missed»
«call: outgoing video, 222s»
```

The ROADMAP flags this as a judgment call. Questions for the reviewer:
1. Is `«call: …»` the right sentinel style (vs `[call: …]` or a plain phrase)?
2. Should "missed" be the exact word for duration==0, or another term (e.g. "not connected", "unanswered")?
3. Should duration be in seconds (`222s`) or formatted (`3:42`)?
4. The `<!-- call_id: … -->` comment (vs `<!-- key_id: … -->`): is that the right marker style for calls?

The `call: {direction, kind, duration}` manifest shape is stable (feeds _reconstitute);
only the rendered string is a judgment call — changing it does not require a schema migration.

## id:bf12 — untyped gate (orphan-scan --shipped, review 2026-07-11)

`W11b: heuristic detection of informal "new number" messages` (`[INPUT — meeting]`)
carries gate vocabulary — "Gate: id:w11 shipped (done) + ≥1 real missed-number-change
case" — but no machine-readable `gated-on:` edge, so `orphan-scan --shipped` reports it
as UNMARKED-GATE. The remaining gate is a **real-world event** (a real missed
number-change surfacing), not an id-dependency, so a typed `gated-on: id:XXXX` edge does
not cleanly apply. Decide: either (a) confirm the gate is external-event and leave it
untyped (accept the advisory), or (b) mint a typed edge/marker if you want the scan to go
quiet. No code action; design-lane item, not executor work.


## id:5a0f -- how far does the token re-mint reach?

`tests/test_ledger_tokens.py` encodes ONE reading of routed:4ede's "mint FRESH ids": the
two archived items get new tokens, every LIVE reference in this repo is re-pointed
(ARCHITECTURE.md, REVIEW_ME.md, convert.py comments, the `# roadmap:` markers in
tests/test_call_log.py and tests/test_number_change.py), while `RELAY_LOG.md` and
`docs/meeting-notes/` keep the old token verbatim as history, and a `re-minted from <old>`
clause stays on each archived item so the old token remains greppable.

Two defensible alternatives it rules out:
1. **Markers only** -- rename just the two own-id markers (the `id:XXXX` HTML comments) and leave every
   prose/code reference pointing at a token nothing owns. Cheapest, and it does satisfy
   the fleet tracker, but it makes the code un-traceable to its item.
2. **Everything, history included** -- rewrite RELAY_LOG.md and the meeting notes too.
   Tidier greps, but it falsifies the record: those entries were written under the old
   token, and RELAY_LOG.md is append-only by `.gitattributes`.

Decide whether the middle reading is right before an executor runs it; the test is the
spec, so correcting the box means correcting the test.

## id:bf7c -- keep the checkpoint-tag migration whole on the owner lane, or split it?

Filed `[INPUT - access]` on the judgment that it cannot be split usefully. The reasoning,
so you can overrule it: the local half (`ckpt-migrate.sh --apply`) does not touch tracked
files at all, it rewrites REFS -- and a relay worktree SHARES `.git` with the main
checkout, so an executor running it would mutate the live ref namespace of a repo that a
relay run is working, outside any merge. The remote half (`git push github --delete`) is
a push, which children never do, and `github` is public so the script refuses it outright.

Alternative: split it into a `[MECHANICAL]` local migration (daemon-run, outside a
worktree) plus an `[INPUT - access]` remote-deletion residue. That is cheap for you only
if the local half is worth automating for one repo; the item is pure hygiene (relay
readers already handle both namespaces), so it was left whole.

## id:3b8a -- ticked as a DECOMPOSED container, not as finished work

C2 closed `3b8a` (human-readable chat paths) with `[x]` + `@container` + a
`children:058c,8040,da9f` edge rather than leaving it open. It had sat `surface` (untagged)
for months and was re-asking for a lane it does not need: seams id:058c and id:8040 are
closed and archived, the live-store run is id:da9f, and the `messaging-spec.md` lock is a
zkm-core item. Nothing in its body was unrepresented by a seam.

If you read the parent box as "the user can browse chats by name in the real store", that
is NOT true yet and the open seam is id:da9f -- say so and the parent can be reopened with
the container marker alone (untick, keep `@container`), which also keeps it out of the
backlog scans.

## id:3ba0e4 -- is `ruff check .` a repo-wide gate, or stays per-file?

`CLAUDE.md` states the lint policy as `uv run ruff check <files>` -- "keep YOUR files
clean", i.e. per-file discipline. `ruff check .` over the whole repo reports 18 findings
(16 E501, 2 I001, 2 UP031), all byte-identical at the 2026-10-23 window ref, so they are
accumulated debt and not this window's work. The 2026-11-24 review filed id:3ba0e4
`[ROUTINE]` to clear them, which presumes you want the repo-wide gate.

Decide: (a) keep id:3ba0e4 as filed (one mechanical reflow pass, then `ruff check .`
stays green and becomes a real gate), or (b) keep the policy per-file and drop the item --
the findings are cosmetic and no test depends on them. Do NOT resolve it by raising
`line-length`; the item forbids that explicitly. The item is left DISPATCHABLE on purpose,
so an executor may land the reflow before you read this: it is a reversible whitespace /
import-order pass, and the durable question here is only whether `ruff check .` stays
enforced afterwards.

**Status 2026-12-03 (review):** the reflow LANDED (commit 425320b, id:3ba0e4 closed and
archived) and `~/src/zkm/.venv/bin/python -m ruff check .` now prints `All checks passed!`
with the config untouched (`line-length = 100`, `select = ["E", "F", "I", "UP"]`); the
pre-window test files still pass against the new tree (resurrection check). So only
half (a)/(b) is left: `CLAUDE.md` still states the policy per-file, so say whether that
line should become `uv run ruff check .` (repo-wide gate, now cost-free) or stay per-file.
The reviewer did not edit the policy line: that wording is the owner's call.

## TODO.md prose-length findings -- the ratchet has no baseline here (review 2026-10-23)

- [ ] **12 NEW relay-doctor findings, all one class: TODO.md item prose over the 500-char
  budget on 5 lines -- id:3b8a (406-char title), id:367f (286), id:bf12 (321), id:5a0f
  (878, 955 chars unshrinkable), id:bf7c (1189, 1284 unshrinkable).** Not a regression from
  this window's work: each line was *rewritten* this window (lane tags added, two items
  ingested from the cross-project inbox), and `todo-conformance.sh`'s grammar ratchet is
  INERT in this repo (persisting id:ddb9 -- no baseline), so every rewritten long-prose item
  reports as a NEW shape finding. The id:55f6 line-shrink mechanism (`docs/ledger-notes/<id>.md`
  + `tools/ledger-shrink.py`) is not installed here, and the two biggest lines are
  `length-unshrinkable` -- the shrinker would refuse them -- so there is no safe auto-fix.
  Decide: adopt the shrink mechanism for this repo, baseline the ratchet as-is, or accept
  these as advisory. See them with
  `~/.claude/skills/relay/scripts/relay-doctor.sh "$(pwd)"`. No code action.

- [ ] **205 persisting relay-doctor findings present (not re-boxed); revisit when convenient** -- updated 2026-12-03; ids: id:ddb9, id:2d17, id:058c, id:8040, id:da9f, id:3b8a, id:c0a4, id:367f, id:bf12, id:4b8e, id:8d67, id:cb22, id:5a0f, id:8206, id:bf7c, id:ba95, id:6065, id:9298, id:1eca, id:2e1f, id:ff9f, id:6d47, id:ee573c, id:7739d6, id:d67f, id:726d, id:1c35, id:4194f5, id:a7652e, id:62bb, id:eadb, id:0a0b, id:d14465, id:3f7e, id:5761, id:4ae4f3, id:cba1, id:3519bd, id:de8d, id:1581b5, +11 more; 99 without an id; see them in full: `~/.claude/skills/relay/scripts/relay-doctor.sh "$(pwd)"` (review.md 4b, owner-ratified 2026-10-08, decision 33) <!-- relay-doctor-persisting -->
