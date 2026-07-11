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

- [ ] [INPUT — meeting] live-store migration + zkm-stt path lockstep — (M3 relane 2026-07-11: MEETING) <!-- id:da9f -->
  - **Status 2026-06-26**: gate MET (id:058c + id:8040 both shipped) and tooling landed —
    `scripts/migrate_by_id.sh` (commit 8cadb6e): dry-run-by-default, idempotent flat→by-id
    `git mv` + trigger pause/resume + `zkm convert whatsapp` regen of the by-name view. Still
    `[HARD — hands]`: needs the live `~/knowledge` `--apply` run AND the zkm-stt by-id path
    change in lockstep (do stt FIRST so voice notes don't silently skip/double-transcribe).
  - **Seam of** id:3b8a. **Gated on** id:058c + id:8040 shipping. **Hands** (touches the
    user's `~/knowledge` store + cross-repo coordination — not CI-runnable).
  - **Acceptance**: one-time `git mv chat/whatsapp/<tid>/ → chat/whatsapp/by-id/<tid>/` across
    the existing store (history-preserving), regenerate the by-name view, and verify zkm-stt
    still resolves voicemail-transcript CAS paths against the new `by-id/` root (land the
    zkm-stt change in lockstep so neither repo breaks the other). The `messaging-spec.md`
    layout change is a SEPARATE zkm-core item (already in `~/src/zkm/TODO.md`), not this one.
  - **Why HARD — hands**: live user-store mutation + a cross-repo (zkm-stt) dependency that
    must be coordinated; no red test (verified by the migration journey, not a unit test).
