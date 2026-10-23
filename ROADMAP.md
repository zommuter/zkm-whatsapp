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

- [ ] [ROUTINE] re-mint this repo's two zkm-homonym ledger tokens <!-- id:5a0f -->
  - **Acceptance**: this repo's two ARCHIVED items in `ROADMAP.archive.md` -- "call-log
    ingest: render WhatsApp calls into the per-chat-day transcript" (today `id:5e19`) and
    "W11a-fix: rename manifest `status: system` -> `message_type: system`" (today
    `id:cfd1`) -- each carry a FRESH 4-hex own-id marker, minted with
    `~/.claude/skills/meeting/append.sh new-id .` (mint it, never invent one), and every
    LIVE reference in this repo to the old token points at the new one: `ARCHITECTURE.md`,
    `REVIEW_ME.md`, `convert.py` comments, and the `# roadmap:` markers plus module
    docstring in `tests/test_call_log.py` / `tests/test_number_change.py`. Two kinds of
    occurrence STAY: a line citing the zkm side (`~/src/zkm/TODO.md id:5e19` / `id:cfd1`)
    is a different item and must not be rewritten, and each archived item gains a
    `re-minted from <old> on <YYYY-MM-DD> (routed:4ede)` provenance clause so the old
    token stays greppable. `RELAY_LOG.md`, `docs/`, `TODO.md`, `ROADMAP.md` and
    `CHANGELOG.md` are HISTORY or the work's own description: leave them verbatim.
  - **Tests**: `tests/test_ledger_tokens.py` (`# roadmap:5a0f`) -- currently RED
  - **Done-check**: `~/src/zkm/plugins/zkm-whatsapp/.venv/bin/python -m pytest
    tests/test_ledger_tokens.py` green, then the full suite the same way (`uv run
    pytest` cannot resolve zkm from a relay worktree -- see CLAUDE.md Gotchas)
  - **Context**: the owner ruling is on `TODO.md` id:5a0f (routed:4ede, 2026-09-01):
    sibling-but-distinct work, NOT one thread, so no typed edge to zkm and the zkm side is
    left untouched. Both zkm-whatsapp sides are closed and archived, so re-minting here
    disturbs no live work. Why it matters: one token naming two different items across
    repos is a class-A homonym and blocks the fleet tracker import
    (dotclaude-skills id:cb22).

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
