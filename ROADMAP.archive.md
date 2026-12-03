# ROADMAP archive
- [x] Fix day-file rewrite data loss: persist text/quoted/media in manifest [ROUTINE] <!-- id:w6f -->
  - **Acceptance**: When a new same-day message triggers a day-file rewrite, all
    previously written body lines survive byte-identically: text bodies, `↩ (re: …)`
    reply prefixes, and `[media: <mime> → <cas_rel>]` lines. Mechanism: `messages:`
    manifest entries persist `text` (omit for media/revoked), `quoted_key_id` (omit
    when none) and `media: {mime, sha256}` (omit when no media); `_reconstitute()`
    rebuilds full message dicts from them; the media CAS path is re-derived as
    `chat/whatsapp/<tid>/originals/_objects/<sha[:2]>/<sha[2:]>`. Old manifests
    without the new keys must still load without error (bodies stay blank — healing
    pre-existing files is OUT of scope). Revoked entries must NOT persist text.
  - **Tests**: `tests/test_rewrite_persistence.py` — `test_rewrite_preserves_text_body`,
    `test_rewrite_preserves_reply_prefix`, `test_rewrite_preserves_media_line`,
    `test_manifest_media_entry_has_mime_and_sha256`,
    `test_manifest_text_persisted_except_revoked`,
    `test_old_manifest_without_new_keys_still_loads` — all `# roadmap:w6f`, all 6
    currently RED
  - **Done-check**: `uv run pytest tests/test_rewrite_persistence.py`
  - **Context**: `convert.py:_render_file` (manifest construction), `_reconstitute`,
    `_load_existing_manifest`. See ARCHITECTURE.md "Day-file rewrite" for the chosen
    fix direction and rejected alternatives. Verified data loss 2026-06-12 (worse than
    the central-ledger media-only framing). Keep determinism: identical re-runs still
    return `[]`.
- [x] W8: auto-detect owner_jid from the DB when config omits it [ROUTINE] <!-- id:f5b7 -->
  - **Acceptance**: `owner_jid` becomes optional. When absent from config, derive it:
    `SELECT user || '@' || server FROM jid WHERE _id = (SELECT sender_jid_row_id FROM
    message WHERE from_me=1 AND sender_jid_row_id IS NOT NULL GROUP BY
    sender_jid_row_id ORDER BY COUNT(*) DESC LIMIT 1)`. Explicit config always
    overrides the derived value. If underivable (no qualifying rows), fall back to the
    current default `owner@s.whatsapp.net`. Update `plugin.yaml` (`owner_jid`
    `required: false`, description mentions auto-detection) and README.
  - **Tests**: `tests/test_owner_jid.py` — `test_owner_jid_derived_when_config_absent`,
    `test_owner_jid_derivation_picks_most_frequent_sender`,
    `test_plugin_yaml_owner_jid_optional` (all RED) +
    `test_owner_jid_fallback_when_underivable` (already-green regression guard for
    the fallback branch) — all `# roadmap:f5b7`. Explicit-config override is guarded
    by the pre-existing `test_convert_owner_jid_in_participants`.
  - **Done-check**: `uv run pytest tests/test_owner_jid.py`
  - **Context**: `convert.py:convert` (config read), new helper `_detect_owner_jid(con)`.
    The shared conftest db has only `sender_jid_row_id=NULL` for `from_me` rows; the
    test file builds its own db copy with an attributed from_me row.
- [x] W11a: render message_system_number_change as system-event lines [ROUTINE] <!-- id:w11 -->
  - **Acceptance**: When a `message_system_number_change` table exists
    (`message_row_id, old_jid_row_id, new_jid_row_id`), messages joined to it render as
    `«number change: <old_jid> → <new_jid>»` body lines (same `[HH:MM] sender: … <!--
    key_id: … -->` framing) and their manifest entries carry `status: system` plus
    `number_change: {old: <old_jid>, new: <new_jid>}` so the line survives rewrites
    (`_reconstitute` rebuilds it). Absent table → behaviour unchanged (probe via
    `_table_exists`, same pattern as `message_quoted`). Informal "here's my new number"
    text heuristics are explicitly OUT of scope (separate item id:bf12).
  - **Tests**: `tests/test_number_change.py` — `test_number_change_rendered_in_body`,
    `test_number_change_manifest_entry`, `test_number_change_survives_rewrite`
    (all RED) + `test_no_number_change_table_is_harmless` (already-green regression
    guard for the absent-table branch) — all `# roadmap:w11`
  - **Done-check**: `uv run pytest tests/test_number_change.py`
  - **Context**: `convert.py:_query_messages` (add probed LEFT JOIN), `_render_file`,
    `_reconstitute`. Synthetic schema defined in the test file. Relates to entity
    alias linking (Phase 4) — emit nothing entity-shaped yet.
- [x] W11a-fix: rename manifest `status: system` → `message_type: system` [ROUTINE] <!-- id:71bf -->
  - re-minted from cfd1 on 2026-10-23 (routed:4ede): the old token collided with zkm's distinct cfd1.
  - **Why reopened**: 2026-06-13 owner review decision (frontmatter-schema mtg) on the
    W11a REVIEW_ME box. The `«number change»` rendering is accepted, but the chosen
    `status: system` manifest value collides with the core-owned iCal lifecycle `status:`
    enum (calendar plugin). `status:` must stay core-owned/enum; the WhatsApp
    system-event marker moves to a messaging-namespaced field `message_type: system`.
  - **Acceptance**: in `convert.py:_render_file`, number-change entries write
    `message_type: "system"` instead of `status: "system"` (non-system messages keep
    `status: sent`/`revoked` unchanged); `_reconstitute` reads `message_type` to rebuild
    the line; the `«number change: <old> → <new>»` body rendering is byte-identical to
    today. Update `tests/test_number_change.py::test_number_change_manifest_entry`
    (currently asserts `entry["status"] == "system"`) to assert
    `entry["message_type"] == "system"` and that `status` is not `"system"`.
  - **Tests**: `tests/test_number_change.py` (modify the manifest-entry assertion; the
    other three w11 tests stay green) — `# roadmap:w11x`
  - **Done-check**: `uv run pytest tests/test_number_change.py`
  - **Context**: central-ledger counterpart is `~/src/zkm/TODO.md` id:cfd1 (the
    cross-plugin D2/D3 schema-namespacing item, which also reconciles
    `messaging-spec.md`). This roadmap item is the zkm-whatsapp slice only; the
    `messaging-spec.md` reconciliation lives in the zkm core repo (`~/src/zkm/TODO.md` id:cfd1).
- [x] W-key: resolve WhatsApp backup key from Bitwarden CLI or OS keyring [HARD — strong model] <!-- id:w-key -->
  - **Done**: 2026-06-12 relay handoff C5 — `keysource.py` + pilot `--key-source` +
    `plugin.yaml` `backup_key_source`; 12 hermetic tests in `tests/test_keysource.py`
    (fake `bw`/`secret-tool` on PATH). Two judgment calls queued in REVIEW_ME.md.
  - **Why HARD**: secret-handling surface — scheme syntax, error taxonomy and
    validation strictness are judgment calls; touches the fetch-role boundary
    (pilot script) rather than `convert()`.
  - **Acceptance**: `keysource.py:resolve_backup_key(source)` resolves
    `bitwarden:<item-id>` via `bw get password <item-id>` and
    `keyring:<service>:<account>` via `secret-tool lookup service <service> account
    <account>`; validates the result is exactly 64 hex chars (whitespace-stripped,
    case preserved); raises `KeySourceError` on unknown scheme, malformed source,
    missing binary, non-zero exit, or invalid key material (message never contains the
    key). `scripts/wa_decrypt_pilot.py` gains a `--key-source` alternative to the
    key-file argument. `plugin.yaml` documents optional `backup_key_source`.
    Hermetic tests via fake `bw`/`secret-tool` executables on PATH — no real secrets.
  - **Done-check**: `uv run pytest tests/test_keysource.py`
- [x] W10: auto-decryption trigger from Syncthing inbox [HARD — strong model] <!-- id:d058 -->
  - **Status 2026-06-15**: BUILT (commit 718f10b) — `scripts/systemd/`
    `zkm-whatsapp-decrypt.{sh,service,path}` + README serve as the design note and
    install artifacts: `.path` unit watches the synced backup dir, oneshot wrapper
    decrypts via `wa_decrypt_pilot.py --key-source keyring:…` → atomic-rename into
    `source_db` → `zkm convert whatsapp --no-amenders`; idempotency via a
    newer-than guard, `flock`'d, failures surface in the journal (oneshot, no retry
    loop).
  - **CLOSED 2026-06-16**: live `@manual` journey run on zomni (Syncthing +
    `systemd --user`). All 4 assertions verified: (1) fresh crypt15 → decrypt +
    `zkm convert whatsapp` once (real run, 71 files); (2) unchanged db → no-op;
    (3) bad key → exit 1, journal, no loop, nothing partial written; (4) original
    crypt15 untouched. Trigger-fires-on-real-delivery proven from the 06:33 journal.
    Live journey ALSO caught a real defect: the `.path` watcher died on the first
    Syncthing burst (`start-limit-hit` — 5 no-op fires/sec tripped systemd's default
    rate-limiter), silently stopping the watcher. Fixed: `StartLimitIntervalSec=0`
    on the `.service` (safe — flock + newer-than guard are the idempotency mechanism;
    commit 8e03cf2), burst-tested (8 rapid starts, watcher stays active, zero
    start-limit-hit). Decryption's long-term home is the `zkm fetch whatsapp` recipe
    (see meeting note); this wrapper is the verified prototype until then.
  - **Why HARD**: machine state (systemd `.path` unit or inotify hook on zomni),
    secret access at trigger time (depends on id:w-key, now available), and a
    checksum gate to avoid re-decrypting unchanged `.crypt15` files — not
    executor-runnable in CI. Gate: design note first; unit files reviewed by the
    human before install.
  - **Acceptance**: updated `msgstore.db.crypt15` landing in
    `~/knowledge/inbox/whatsapp/` triggers decryption (key via
    `resolve_backup_key`) and optionally `zkm convert whatsapp`; unchanged
    crypt15 (checksum match) is a no-op; failures surface visibly (journal), never
    loop. Manual journey: `features/manual.feature` "Auto-decryption trigger".
- [x] W12: media_root config — resolve relative msgstore media paths → CAS [ROUTINE] <!-- id:1c7d -->
  - **Done**: 2026-06-23 (v0.4.0, commit d8ba5a7). msgstore.db stores media as paths
    relative to the WhatsApp data dir; `_handle_media` checked `.exists()` against cwd so
    relative paths never resolved → media silently skipped (bare `[media: <mime>]`, no CAS
    bytes / no `media.{mime,sha256}` manifest), starving the stt-wa amender. New optional
    `media_root` config anchors relative `file_path` under the on-disk `Media/` tree
    (`_resolve_media_path`); `_handle_media` returns stored/not-found and `convert()` logs a
    missing-media summary (no longer silent); `except Exception: pass` replaced with a logged
    per-item warning (`exc_info`) — a real store failure is now distinct from "file absent".
  - **Tests**: `tests/test_media_root.py::test_media_root_resolves_relative_path_to_cas`,
    `::test_without_media_root_relative_path_unresolved` — assert real CAS object bytes +
    manifest `media.sha256`/`mime`. GREEN, verified this review (genuine impl, no gaming).
  - **Done-check**: `uv run pytest tests/test_media_root.py`
  - **Context**: central-ledger counterpart `~/src/zkm/TODO.md` W12 id:1c7d. Unblocks the
    STT chain (`zkm convert stt-wa` needs the CAS'd voice notes + manifest).
- [x] W13: reprocess() media backfill for existing day-files [ROUTINE] <!-- id:4b8e -->
  - **Done**: 2026-06-23 (v0.5.0, commit 70cf4ee). Non-destructive `reprocess()` hook
    (`zkm convert whatsapp --reprocess-all`, candidates passed by core `run_reprocess`)
    heals already-ingested day-files still carrying bare `[media: <mime>]` placeholders.
    Surgical, NOT a re-render: re-derives media from the DB by `key_id`, CASes any
    not-yet-stored file (via `media_root`), and patches ONLY the manifest `media:` entry +
    the matching `[media: …]` body line — message text and everything else preserved
    byte-for-byte (safe on pre-w6f files that don't persist text; a full re-render would
    blank them). Idempotent (skips messages already carrying `media.sha256`),
    watermark-independent, no-op+warn without `media_root`.
  - **Tests**: `tests/test_media_root.py::test_reprocess_backfills_media_non_destructively`
    (text preserved + media healed: manifest sha256 + body cas_rel + CAS object),
    `::test_reprocess_is_idempotent`, `::test_reprocess_without_media_root_is_noop`. GREEN,
    verified this review.
  - **Done-check**: `uv run pytest tests/test_media_root.py`
  - **Context**: central-ledger counterpart `~/src/zkm/TODO.md` W13 id:4b8e. Conforms to
    core's `reprocess(store_path, config, existing, *, progress)` shape (conformance.py).
- [x] W: move day-file `messages:` manifest from frontmatter → end-of-file footer [ROUTINE] <!-- id:767e -->
  - **Mini-handoff** (review reverse-handoff, D6): promoted from `TODO.md` id:767e on
    2026-06-30 — design DECIDED by owner in
    `~/src/zkm/docs/meeting-notes/2026-06-26-1746-day-file-frontmatter-footer-manifest.md`
    (D1–D6). Single-id-two-views: this is the zkm-whatsapp execution slice of that note;
    telegram (id:ac55) + core-docs (id:2b0b/68fc/03ae) seams stay in the central ledger.
  - **Why ROUTINE**: approach is decided (footer block, NOT a sidecar), single-file,
    in-plugin code change; the byte-identical-re-emit + reconstitution invariants are
    already test-pinned (w6f), so the spec is mechanically checkable.
  - **Acceptance**: in `convert.py:_render_file`, the unbounded per-message `messages:`
    manifest leaves the frontmatter and is written as an end-of-file
    `<!-- zkm:manifest\n<yaml>\n-->` footer block (deterministic key order, invisible when
    rendered). The frontmatter keeps only the light fields (`source/date/tags/thread_id/
    chat_jid/chat_name?/processor/processor_version`) + `participants:` inline,
    flow-compacted → a short-chat day-file frontmatter is **≤10 lines**. The manifest field
    SET is unchanged (w6f `text`/`quoted_key_id`/`media` stay — out of scope to alter).
    `_load_existing_manifest` (`:411-440`) + `_reconstitute` (`:1006-1080`) read the footer,
    with a **frontmatter fallback** so a pre-change day-file (manifest still in frontmatter)
    loads losslessly and heals to a footer on its next rewrite — zero message loss.
    `assert_reemit_identical` stays green; determinism preserved (identical re-run returns
    `[]`).
  - **Tests**: `tests/test_footer_manifest.py` — `test_manifest_lives_in_footer_not_frontmatter`,
    `test_short_chat_frontmatter_at_most_10_lines`, `test_footer_manifest_survives_rewrite_losslessly`,
    `test_pre_change_frontmatter_manifest_heals_on_rewrite` (all `# roadmap:767e`, all 4
    currently RED, verified red 2026-06-30). The existing `tests/test_rewrite_persistence.py`
    `_frontmatter()` helpers will need their read-locus moved to the footer once the manifest
    relocates — update them path-only (assertions intact), not by deletion.
  - **Done-check**: `uv run pytest tests/test_footer_manifest.py tests/test_rewrite_persistence.py`
  - **Context**: `convert.py:_render_file` (`:442-562`, manifest construction + the `fm`
    dict at `:503-514` that currently inlines `"messages": manifest`), `_load_existing_manifest`
    (`:411-440`), `_reconstitute` (`:1006-1080`). Mirror nothing cross-plugin here — the
    telegram migration is a separate central-ledger item (id:ac55).
- [x] by-id canonical: move the chat store path under `by-id/` [ROUTINE] <!-- id:058c -->
  - **Done** 2026-06-25 (f458cea), verified review: gaming-clean, 5 existing test files updated path-only (assertions intact), `_thread_rel()`/`_thread_dir()` single derivation point; full suite 68 green.
  - **Seam of** id:3b8a (meeting 2026-06-25 human-readable-chat-folder-names; umbrella in
    `~/src/zkm/TODO.md`). See ARCHITECTURE.md "Folder naming".
  - **Acceptance**: day files are emitted at `chat/whatsapp/by-id/<thread_id>/<YYYY-MM-DD>.md`
    (was `chat/whatsapp/<thread_id>/…`); the media CAS root and originals subdir move with it
    (`chat/whatsapp/by-id/<tid>/originals/_objects/<aa>/<rest>`); the existing-file scan that
    `_load_existing_manifest`/`_reconstitute` walks reads from the new location. `thread_id`
    value, dedup (key_id), watermark keying, and determinism (identical re-run returns `[]`)
    are all UNCHANGED — only the on-disk path prefix gains `by-id/`. Existing layout tests
    that assert the bare `chat/whatsapp/<tid>/` path (e.g. `test_convert_per_chat_day_layout`,
    `test_convert_thread_id_in_path`, and the `.glob` locators in `test_convert.py`) are
    updated to the `by-id/` path as part of this item — that is the intended spec change
    from id:3b8a, not gaming. NO migration of an existing real store here (that is id:da9f).
  - **Tests**: `tests/test_by_id_layout.py` — `test_day_files_emitted_under_by_id`,
    `test_thread_id_dir_lives_under_by_id` (both `# roadmap:058c`, currently RED) +
    `test_determinism_preserved_under_by_id` (green regression guard).
  - **Done-check**: `uv run pytest tests/test_by_id_layout.py tests/test_convert.py`
  - **Context**: `convert.py:452-454` (out_dir), `:753` (cas_rel), `:851` (originals subdir),
    `_load_existing_manifest`. Keep the path prefix in ONE derivation so id:8040 + id:da9f reuse it.
- [x] by-name view: regenerable human-readable symlink tree [ROUTINE] <!-- id:8040 -->
  - **Done** 2026-06-25 (2fc3350), verified review: `_regenerate_name_view()` scans by-id/ each run (idempotent), `_chat_label`/`_chat_leaf` helpers, `_ensure_gitignore_by_name()`; outcome-based tests green (symlinks resolve into by-id/).
  - **Seam of** id:3b8a. **Depends on** id:058c (the view targets `by-id/<tid>/`).
  - **Acceptance**: each convert run (re)generates `chat/whatsapp/by-name/<label>/<leaf>`
    relative symlinks pointing to the canonical `by-id/<tid>/` dir. `<label>` derived
    mechanically: group `chat_name`/subject, DM contact `name`; fallbacks `«group»`
    (unnamed group) / phone number (nameless DM); slug-sanitised (strip `/`, NUL, leading
    dots; UTF-8/emoji kept). `<leaf>` = phone number for DMs, group-short-id for groups —
    leaf uniqueness lets a number-changed or same-named contact coexist as distinct symlinks
    with NO merge claim (no identity guessing — Layer-2/NER is out of scope). The view is
    idempotent: regenerating over an existing tree yields byte-identical links and stale
    links for removed threads are pruned. `chat/*/by-name/` is added to the store `.gitignore`
    (created if absent) — the view is derived, never committed.
  - **Tests**: `tests/test_name_view.py` — `test_by_name_symlink_resolves_to_by_id`,
    `test_group_label_from_subject`, `test_dm_leaf_is_phone_number`,
    `test_by_name_is_gitignored`, `test_view_regeneration_idempotent` (all `# roadmap:8040`, RED).
  - **Done-check**: `uv run pytest tests/test_name_view.py`
  - **Context**: new pure helpers `_chat_label(...)` / `_chat_leaf(...)` (unit-testable) +
    `_regenerate_name_view(store_path)` called at the end of `convert()`. Reuse the `by-id/`
    path prefix from id:058c. chat_name/participants are already in frontmatter to derive from.
- [x] call-log ingest: render WhatsApp calls into the per-chat-day transcript [ROUTINE] <!-- id:12d5 -->
  - re-minted from 5e19 on 2026-10-23 (routed:4ede): the old token collided with zkm's distinct 5e19.
  - **Done** 2026-06-25 (e1ccadc), verified review: probed `call_log`, calls render + `message_type:"call"` manifest (dedup via `_manifest_dedup_key`, rebuilt by `_reconstitute`); REVIEW_ME box added for line wording; ARCHITECTURE documents the real column mapping. **NOTE (whatsapp ingest only)**: the cross-cutting call/voice-event *rendering convention* for `messaging-spec.md` (telegram/signal/threema) is the remaining half of zkm-core `~/src/zkm/TODO.md` id:5e19 — NOT closed by this.
  - Central-ledger counterpart `~/src/zkm/TODO.md` id:5e19 (W call-log ingest). The plugin
    today reads only `message` (+quoted/media/number-change); the `call_log` table is untouched.
  - **Acceptance**: probe `call_log` via `_table_exists` (same pattern as `message_quoted` /
    `message_system_number_change`). For each call row, render a deterministic system-style
    body line in the day file of the chat-with-that-jid (call day in the configured tz),
    framed like other system events, conveying: **direction** (incoming/outgoing from
    `from_me`), **kind** (voice/video from `video_call`), and **duration-or-missed**
    (`duration` seconds; a not-connected call → "missed"). The manifest entry is keyed by the
    call's stable id (`call_id`), carries `message_type: "call"` (messaging-namespaced, NOT
    `status:` — roadmap:71bf) plus `call: {direction, kind, duration}` so the line survives a
    day-file rewrite (`_reconstitute` rebuilds it). Calls merge into the per-day message
    stream sorted by `(timestamp, id)`; dedup on `call_id`. Absent `call_log` table →
    behaviour unchanged. Determinism preserved (identical re-run returns `[]`). The exact
    line WORDING is a judgment call → leave a `REVIEW_ME.md` box. **Cross-cutting**: the
    call/voice-event *rendering convention* belongs in `docs/messaging-spec.md` (zkm core,
    separate item) so telegram/signal/threema inherit one shape — THIS item is the whatsapp
    *ingest* only.
  - **Tests**: `tests/test_call_log.py` — `test_connected_call_rendered`,
    `test_missed_call_rendered`, `test_call_manifest_entry_message_type` (RED) +
    `test_no_call_log_table_is_harmless` (green regression guard) — all `# roadmap:12d5`.
    Synthetic `call_log` schema is defined in the test (the W11a number-change precedent);
    the implementer confirms/maps the REAL columns against a decrypted msgstore.db and
    documents the mapping in ARCHITECTURE.md (`call_result`/`video_call`/`duration` semantics).
  - **Done-check**: `uv run pytest tests/test_call_log.py`
  - **Context**: `convert.py:_query_messages` (add a probed `call_log` read merged into the
    per-day stream), `_render_file`, `_reconstitute`. Mirror the
    `message_system_number_change` (id:w11) integration shape end-to-end.

- [x] [ROUTINE] re-mint this repo's two zkm-homonym ledger tokens <!-- id:5a0f -->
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

- [x] [ROUTINE] clear the 18 pre-existing `ruff check` findings <!-- id:3ba0e4 -->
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
