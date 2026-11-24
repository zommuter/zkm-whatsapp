# Roadmap <!-- fables-turn roadmap v1 -->

Executor-facing task spec. Each item is sized for ONE Sonnet session. Items are
the single source of truth — TODO.md carries only a summary line. Executors tick
checkboxes; only the reviewer adds, removes, or re-scopes items.

Central-ledger mirror: items below reuse the `id:` tokens of their counterparts in
`~/src/zkm/TODO.md` (W-prefix section) where one exists.

## Items

- [ ] [INPUT — meeting] W7: smarter segmentation design note <!-- id:367f -->
  - **Why HARD**: design-only, explicitly GATED — do not start until v1 is live AND
    concrete retrieval pain from day-boundaries exists. Burst/temporal-density or
    per-thread re-segmentation must be additive and MUST NOT rewrite chat-level
    `thread_id`. See `~/src/zkm/docs/meeting-notes/2026-06-03-0952-zkm-whatsapp-scope.md`.
  - **Acceptance**: a design note (docs/), no code.

- [ ] [INPUT — meeting] W11b: heuristic detection of informal "new number" messages <!-- id:bf12 -->
  - **Why HARD**: multi-language pattern judgment, false-positive cost, and a
    human-confirmation flow that does not exist yet; depends on id:w11 landing and on
    the Phase 4 entity alias/synonym design. Gate: id:w11 shipped + at least one real
    missed-number-change case.
  - **Acceptance**: flagging only (never auto-merge identities — see core
    "name is not a UID" policy); proposal doc before implementation.

- [ ] [INPUT — access] **stray `REVIEW.md` in the Syncthing inbox drop-zone.** A real `zkm index` run surfaced `inbox/whatsapp/74db2fc1dacb72d1/REVIEW.md` in `$ZKM_STORE` — `inbox/` is the Syncthing drop zone, not chat data, and the `74db2fc1…` leaf is a thread_id, so this looks like a misplaced relay/review artifact deposited where convert source files land. **Investigate:** what wrote a `REVIEW.md` under `inbox/whatsapp/<thread_id>/`, whether other such files exist, and whether it should be deleted, relocated to `chat/whatsapp/by-id/`, or gitignored. Not a code bug — a store-hygiene/provenance question. Filed 2026-06-29 (from the index-crash session). — (M3 relane 2026-07-11: ACCESS) <!-- id:c0a4 -->
  - **Why INPUT — access**: needs a live look at the actual `$ZKM_STORE` contents (the
    user's real inbox tree) to determine provenance — not reproducible/verifiable from
    a worktree checkout alone.
  - **Acceptance**: a written finding on what produced the file and whether other
    instances exist, plus a decision (delete / relocate to `chat/whatsapp/by-id/` /
    gitignore) executed on the live store.

- [ ] [INPUT — meeting] **`--full-resweep` (D6)** — watermark-less re-sweep to heal pre-fix blanked bodies with persisted manifest text (frontmatter-schema-vocabulary follow-on). **/meeting candidate (2026-07-02 Fable recheck):** the 2026-06-13 "new flag" decision predates the W13 `reprocess()` hook (id:4b8e) — reconcile the mechanism (extend `reprocess()` vs a separate flag) and the heal SOURCE (pre-w6f manifests carry no `text`, so healing needs a DB re-query within backup retention, not manifest text) before promoting to ROADMAP. <!-- id:8d67 -->
  - **Why HARD — meeting**: the mechanism (extend `reprocess()` vs. a separate flag)
    and the heal source (DB re-query vs. manifest text) are both open design
    questions that predate a later hook (id:4b8e) — needs reconciliation before
    an executor can implement it.
  - **Acceptance**: a design note resolving mechanism + heal source; ROADMAP item(s)
    sized off it once decided.

- [ ] [INPUT - access] live-store migration + zkm-stt path lockstep -- (M3 relane 2026-07-11: MEETING; re-laned ACCESS 2026-10-23 -- the open work is a live-store run plus cross-repo coordination, not a design question) <!-- id:da9f -->
  - **Status 2026-06-26**: gate MET (id:058c + id:8040 both shipped) and tooling landed —
    `scripts/migrate_by_id.sh` (commit 8cadb6e): dry-run-by-default, idempotent flat→by-id
    `git mv` + trigger pause/resume + `zkm convert whatsapp` regen of the by-name view. Still
    owner-lane: needs the live `~/knowledge` `--apply` run AND the zkm-stt by-id path
    change in lockstep (do stt FIRST so voice notes don't silently skip/double-transcribe).
  - **Seam of** id:3b8a. **Gated on** id:058c + id:8040 shipping. **Hands** (touches the
    user's `~/knowledge` store + cross-repo coordination — not CI-runnable).
  - **Acceptance**: one-time `git mv chat/whatsapp/<tid>/ → chat/whatsapp/by-id/<tid>/` across
    the existing store (history-preserving), regenerate the by-name view, and verify zkm-stt
    still resolves voicemail-transcript CAS paths against the new `by-id/` root (land the
    zkm-stt change in lockstep so neither repo breaks the other). The `messaging-spec.md`
    layout change is a SEPARATE zkm-core item (already in `~/src/zkm/TODO.md`), not this one.
  - **Why INPUT - access**: live user-store mutation + a cross-repo (zkm-stt) dependency that
    must be coordinated; no red test (verified by the migration journey, not a unit test).

- [ ] [INPUT - access] migrate this repo's 33 legacy relay checkpoint tags out of `refs/tags` <!-- id:bf7c -->
  - **Why INPUT - access**: the local half is a script run, but completion requires
    DELETING tags on the `github` remote, i.e. a push. Relay children never push, and
    `ckpt-migrate.sh` REFUSES a remote it cannot prove private -- `github` is
    `git@github.com:zommuter/zkm-whatsapp.git`, public. Deciding-and-executing a remote
    tag deletion is the owner's, so no executor can close this.
  - **Acceptance**: `git for-each-ref 'refs/tags/relay-ckpt-*' 'refs/tags/fable-ckpt-*'`
    prints nothing locally AND on every remote handled; the 33 checkpoints live under
    `refs/relay/ckpt/` so `git describe --tags` reports a release, not a checkpoint.
  - **Done-check**: `~/.claude/skills/relay/scripts/ckpt-migrate.sh .` (dry run, expect 0
    conflicts; exit 3 = conflicts, stop), then `--apply --remote origin`; then on github,
    after checking every name matches
    `^refs/tags/(relay|fable)-ckpt-[0-9]{8}-[0-9]{4}(-[0-9]+)?$`,
    `git push github --delete <tags>` (owner-approved fleet-wide 2026-10-01).
  - **Context**: `TODO.md` id:bf7c carries the full inbound brief (routed:c13a from
    dotclaude-skills, id:8206). Hygiene only -- relay readers handle both namespaces, so
    nothing is broken while this is open.

- [ ] [ROUTINE] clear the 18 pre-existing `ruff check` findings <!-- id:3ba0e4 -->
  - **Why ROUTINE**: mechanical reflow, no behaviour change. 16 are E501 (7 in
    `convert.py`, 9 across `tests/`), 2 are `I001` import order (`tests/test_convert.py`,
    `tests/test_media.py`, both `--fix`-able), 2 are `UP031` percent-format in
    `tests/test_call_log.py`. Reflow only; never widen `line-length` to make the check
    pass, and never touch an assertion while rewrapping a test line.
  - **Acceptance**: `ruff check .` exits 0 with the repo's current config
    (`line-length = 100`, `select = ["E", "F", "I", "UP"]`, unchanged), and the pytest
    suite is still 81 passed / 1 skipped.
  - **Done-check**: `~/src/zkm/.venv/bin/python -m ruff check . --output-format concise`
    prints `All checks passed!` (currently: `Found 18 errors.` -- this is the red spec),
    then `~/src/zkm/.venv/bin/python -m pytest -q`.
  - **Context**: the 2026-10-23 review recorded "ruff clean" in `RELAY_LOG.md` and in its
    summary; re-measured 2026-11-24 the tier reports 18 errors, and every one is
    byte-identical at that review's own window ref
    (`awk 'length>100'` counts per file: `convert.py` 7 then and now,
    `tests/test_media_root.py` 5, `tests/test_call_log.py` 1, `tests/test_convert.py` 1),
    so the claim came from a file-scoped run, not from a clean repo. Filed by the
    2026-11-24 review.
