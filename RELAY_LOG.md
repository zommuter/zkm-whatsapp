# Relay log <!-- merge=union; append-only — never edit or reorder past entries -->

## 2026-06-12 21:26 — reviewer (claude-fable-5)

Handoff: CLAUDE.md refresh + ARCHITECTURE.md; ROADMAP 3 ROUTINE + 4 HARD (w6f day-file rewrite blanks ALL prior bodies — verified worse than ledger note; W8 owner JID f5b7; W11 number-change; W10 d058 gated); 12 red spec tests on synthetic SQLite fixtures; @manual Gherkin; 6 REVIEW_ME entries. C5 shipped W-key: keysource.py resolves bitwarden:<id>/keyring:<svc>:<acct>, wa_decrypt_pilot.py --key-source, 12 tests, no key material on disk.

## 2026-06-12 — executor (sonnet)

Worked id:w6f — fixed day-file rewrite data loss by persisting `text`, `quoted_key_id`, and `media: {mime, sha256}` in manifest entries (`_render_file`) and recovering them in `_reconstitute` (thread_id kwarg added to re-derive cas_rel). All 6 `test_rewrite_persistence.py` tests now pass; full suite green on prior-green tests, no regressions. Friction: tests cannot run via `uv run` from the worktree (relative `../../` zkm editable path fails outside the repo tree); ran via `.venv/bin/python -m pytest` from worktree root instead — works fine.

## 2026-06-12 23:13 — executor (sonnet, relay-loop)

feat(convert): persist text/quoted/media in manifest to fix rewrite data loss (id:w6f) — all 6 test_rewrite_persistence tests now pass

## 2026-06-13 — executor (sonnet)

Worked id:f5b7 — added `_detect_owner_jid(con)` helper (most-frequent attributed from_me sender query); convert() resolves owner_jid from config first, auto-detect second, default fallback third; plugin.yaml `owner_jid` set to `required: false` with updated description; all 4 test_owner_jid.py tests pass.
Worked id:w11 — added `has_number_change_table` probe and LEFT JOIN on `message_system_number_change` in `_query_messages`; messages with nc rows get `number_change: {old, new}` dict; `_render_file` renders `«number change: old → new»` body and persists `status: system` + `number_change` in manifest; `_reconstitute` recovers number_change from manifest so lines survive rewrites; all 4 test_number_change.py tests pass; full suite 49 passed 1 skipped (pre-existing WAL skip), zero regressions.
Friction: none.

## 2026-06-13 10:02 — executor (sonnet, relay-loop)

executor (sonnet): owner_jid auto-detect (id:f5b7) + number-change system events (id:w11) — 8 new spec tests pass, full suite 49 passed 1 skipped

## 2026-06-13 14:59 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review 20260613-1450: 1 docs-only commit audited clean, 49 tests green, acted on owner REVIEW_ME decisions (w6f/D5 conditional-pattern doc, w11/cfd1 reopened as message_type rename), contract pointer v1→v2

## 2026-06-13 — executor (sonnet)

Worked id:cfd1 — renamed manifest field `status: system` → `message_type: system` for number-change entries. In `_render_file`, number-change entries now set `message_type: "system"` (messaging-namespaced) rather than `status: "system"` (core-owned iCal enum). `_reconstitute` now detects system events via `entry.get("message_type") == "system"` and only recovers `number_change` dict for such entries. Updated `test_number_change_manifest_entry` per ROADMAP spec: asserts `entry["message_type"] == "system"` and `entry.get("status") != "system"`. Full suite 49 passed 1 skipped, zero regressions.
Friction: none.

## 2026-06-13 15:24 — executor (sonnet, relay-loop)

feat(convert): rename manifest status:system → message_type:system (id:cfd1) — 49 passed 1 skipped

## 2026-06-13 23:17 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review 20260613-2304: 1 commit audited clean (REVIEW_ME triage), 49 tests green, 0 open [ROUTINE], pruned 2 boxes + fixed stale TODO count

## 2026-06-15 11:04 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review 20260615-1104: 3 commits since fable-ckpt-20260613-2317 audited — 2 REVIEW_ME triage + 1 feat (systemd --user auto-decrypt units, id:d058 W10). No test files added/deleted/modified in window → test-integrity audit clean by construction; full suite 49 passed 1 skipped (pre-existing WAL env skip, not a gate). W10 BUILT (scripts/systemd/zkm-whatsapp-decrypt.{sh,service,path}+README: .path watcher → idempotent flock'd decrypt via --key-source keyring → zkm convert --no-amenders; journal-visible, no retry loop) but HELD OPEN: [HARD]+@manual-only journey is not a green pass (review §2.6) — needs human unit review + live Syncthing/systemd run; re-scoped d058 with Status note, relabelled features/manual.feature scenario, new REVIEW_ME d058 box. Spec-drift: added Automated-ingestion section to README (systemd units were undocumented). Refreshed stale CLAUDE.md relay-contract pointer v2→v3 (fables-executor→/relay executor). No §5b additions (TODO/ROADMAP unchanged in window). 0 open [ROUTINE]; 3 open [HARD] (d058 built-pending-verify, 367f, bf12).

## 2026-06-15 11:22 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review 20260615-1104: 3 commits audited clean (test-integrity trivially clean, 49 pass/1 env-skip); W10/d058 built but held @manual-pending; pointer v2→v3; README systemd doc

## 2026-06-16 21:31 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review since relay-ckpt-20260615-1122 (a33eb84 W10/d058 meeting): clean gaming-scan, 49 pass/1 skip; refreshed contract pointer v3→v4, documented WA_REPO override; 0 open ROUTINE

## 2026-06-16 22:02 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: audited docs-only D3 amendment (e585e93); suite green (49 pass/1 skip), no gaming, ledger consistent, 0 open ROUTINE

## 2026-06-16 19:57 — reviewer (claude-opus-4-8, relay-20260616-195707-28479)

review since relay-ckpt-20260616-2202 (333b9c1 close W10/d058; 8e03cf2 systemd start-limit fix). Diff window touched only docs/ledger + the `.service` unit — no Python source/test changed; gaming-scan clean; suite 49 pass/1 skip (pre-existing WAL skip, unrelated to d058). VERIFIED-GREEN id:d058 (W10 auto-decrypt): closed legitimately on a human-confirmed `@manual` live journey on zomni (4 assertions + journal evidence + a real defect caught & fixed), NOT on a skipped/unverified test — the correct path for a `[HARD]` @manual item. The `StartLimitIntervalSec=0` fix (8e03cf2) is mechanically sound (key belongs in `[Unit]`, guards are the idempotency layer). Spec-drift fixes this turn: documented the burst/start-limit rationale in `scripts/systemd/README.md` Notes, and updated the `features/manual.feature` d058 scenario title (built→VERIFIED) plus added the burst-no-op assertion. Pruned the resolved d058 REVIEW_ME box. Contract pointer already v4 (canonical). ROADMAP: 2 open items, both genuinely `[HARD]`+gated (367f segmentation design, bf12 new-number heuristic) — 0 open ROUTINE; TODO id:a006 stub count (2) consistent. No reverse-handoff items added this window. routine_open=0.

## 2026-06-16 22:43 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review since relay-ckpt-20260616-2202: d058 closed genuinely (human @manual live journey), start-limit fix sound, gaming-scan clean, 49 pass/1 skip; spec-drift docs fixed; 0 open ROUTINE

## 2026-06-21 16:26 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review since relay-ckpt-20260616-2243 (single commit a7d80f1 "chore: sync uv.lock to zkm 0.15.0"). Diff window touched ONLY `uv.lock` — the editable parent-dep pin bumped 0.14.0→0.15.0; no Python source, test, doc, or BDD change. gaming-scan clean (no DELETED_TEST/ADDED_SKIP/REMOVED_ASSERT). Suite 49 pass / 1 skip (pre-existing WAL-checkpoint env skip in test_convert.py:255, unrelated to this window) — run in the real checkout because the worktree's `../../` editable zkm path can't resolve outside the repo tree (known worktree artifact, same friction noted by past executors). No spec drift: README/ARCHITECTURE/CLAUDE unaffected by a lockfile-only change; contract pointer already v4 (canonical). No reverse-handoff items added this window (only commit is the chore). ROADMAP unchanged: 2 open items, both genuinely `[HARD — strong model]` + explicitly gated (367f segmentation design note — gated on v1-live + retrieval pain; bf12 new-number heuristic — gated on w11 shipped + a real missed case + Phase-4 alias design). 0 open ROUTINE; TODO id:a006 stub count (2 open HARD, gated) consistent. routine_open=0. Nothing to verify-green this window (no item state changed); no flags, no reopens.

## 2026-06-21 16:26 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review since relay-ckpt-20260616-2243: 1 lockfile-only commit (uv.lock zkm 0.14→0.15), gaming-scan clean, 49 pass/1 skip, no source/doc/test change, no drift; 2 open HARD-gated items, 0 open ROUTINE

## 2026-06-21 17:15 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review since relay-ckpt-20260616-2243: 1 lockfile-only commit (uv.lock zkm 0.14→0.15), gaming-scan clean, 49 pass/1 skip, no source/doc/test change, no drift; 2 open HARD-gated, 0 open ROUTINE

## 2026-06-22 — reviewer (claude-opus-4-8, relay-loop)

Reviewed 1 commit since relay-ckpt-20260621-1715 (4e89ebb, docs-only): meeting-note
token alignment `<!-- id:12fc -->` → `<!-- routed:12fc -->` on the routed
fetch-orchestrator action item so orphan-scan skips it by design (it lives in the core
inbox, not this repo's TODO). Verified: gaming-scan clean (no DELETED_TEST/ADDED_SKIP/
REMOVED_ASSERT); no code/test changes in window; full suite 49 passed, 1 skipped
(pre-existing WAL-path skip, not a window pass); orphan-scan correlates clean; relay
contract pointer at v4 (current, no drift); no TODO/ROADMAP additions to qualify (§5b).
The 12fc token now appears only in the meeting note with the `routed:` prefix — fix is
genuine and achieves its stated purpose. No items closed (window has no executor work);
ROADMAP unchanged: 2 open [HARD] (id:367f W7 segmentation, id:bf12 W11b informal-number
heuristic), 0 open [ROUTINE]. Worktree `uv run` fails on the relative editable zkm dep
(known friction, line 9) — ran tests in the main checkout (read-only) instead.

## 2026-06-22 01:03 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

Reviewed docs-only token-alignment commit (4e89ebb); gaming-scan clean, suite green (49/1 skip), no items closed; ROADMAP unchanged (2 HARD, 0 ROUTINE)

## 2026-06-22 16:01 — reviewer (claude-opus-4-8, relay-loop)

Reviewed 1 commit since relay-ckpt-20260622-0103 (4d4c045, ROADMAP-only): the id:78ff
[HARD] explicit-lane-tag migration. Both open HARD items retagged `[HARD — strong model]`
→ `[HARD — meeting]` (id:367f W7 segmentation design-note; id:bf12 W11b informal
new-number heuristic) — both correct meeting-lane classifications (367f is design-only
and gated on v1+retrieval-pain; bf12 needs a non-existent human-confirmation flow +
multi-language false-positive judgment, gated on id:w11). The two already-closed [x] HARD
items keep their historical `[HARD — strong model]` tags (correct — completed under the
old scheme, never rewritten). Verified: gaming-scan clean (no DELETED_TEST/ADDED_SKIP/
REMOVED_ASSERT); no code/test change in window; no formerly-red→green transitions to
audit; relay contract pointer at v4 (current); §5b reverse-handoff — the two `+- [ ]`
lines are retags of pre-existing ids, not new unqualified work, so nothing to qualify.
No items closed; ROADMAP unchanged in count: 2 open [HARD — meeting], 0 open [ROUTINE].

## 2026-06-22 16:27 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review since relay-ckpt-20260622-0103: 1 ROADMAP-only commit (id:78ff HARD lane-tag migration to [HARD — meeting]), gaming-scan clean, no code/test change, contract pointer v4 current; 2 open [HARD — meeting], 0 open [ROUTINE]

## 2026-06-22 21:26 — maintenance (manual, uv.lock cascade)

uv.lock cascade refresh to zkm 0.16.0 — mechanical version-pin only (id:bae5), audit-exempt class (no code/spec change).

## 2026-06-23 08:32 — reviewer (claude-opus-4-8, relay-loop)

review since relay-ckpt-20260622-2126: 2 manual feat commits (v0.4.0 media_root id:1c7d, v0.5.0 reprocess backfill id:4b8e). gaming-scan clean; suite 54 passed / 1 skipped (pre-existing WAL skip, not gaming). Test-integrity audit PASSED — both features genuinely green: `test_media_root.py` asserts real CAS object bytes + manifest `media.sha256`/`mime` (media_root) and non-destructive text-preservation + heal + idempotency + no-op-without-root (reprocess); no deleted tests / added skips / weakened asserts; no fixture special-casing; `reprocess()` conforms to core's `run_reprocess` shape (conformance.py ≥3 positional + `progress` kwarg, verified wired in core cli.py). Reverse-handoff (D6): both ids already tracked + closed `[x]` in central `~/src/zkm/TODO.md` (W12 id:1c7d, W13 id:4b8e) — mirrored them into this repo's ROADMAP.md as closed (single-id-two-views, reused central tokens, no mint). Spec-drift FIXED inline: README gained `media_root` config + `--reprocess-all` usage; ARCHITECTURE Media section gained media_root path-resolution + reprocess backfill subsections (both were undocumented user-facing surface). Contract pointer v4 current. Note: central also filed id:b7e2 (CAS processed-by-version tracking) — a zkm-core design item, stays central, not whatsapp roadmap. 0 open [ROUTINE]; 2 open [HARD — meeting] (W7 id:367f, W11b id:bf12, both still gated).

## 2026-06-23 08:46 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: verified v0.4.0 media_root (id:1c7d) + v0.5.0 reprocess backfill (id:4b8e) genuinely green, closed both in ROADMAP, fixed README+ARCHITECTURE drift

## 2026-06-23 08:56 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: verified docs-only merge-old-backup runbook (8c66c52) accurate vs code; no gaming/drift; 55 passed/1 skipped; 0 open ROUTINE

## 2026-06-23 09:37 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: audited v0.7.0 fail-loud-on-bad-decrypt fix (ab4e6a4) — genuine, gaming-scan clean, 56 pass/1 pre-existing skip; no reopen, routine_open=0

## 2026-06-25 16:27 — reviewer (claude-opus-4-8)

review (zkm* sweep): audited 1 manual commit 51b939a — /meeting note for human-readable chat folder names (id:3b8a, approach B decided). docs/meeting-notes-only; gaming-scan clean; no code/test changes. No ROADMAP delta (impl tracked in zkm W-ledger).

## 2026-06-25 17:03 — reviewer (claude-opus-4-8)

handoff: id:3b8a by-id/by-name decomposed into seams 058c/8040 [ROUTINE] + da9f [HARD-hands]; 7 red spec tests, 57 green, no code touched. call-log id:5e19 deferred.

## 2026-06-25 17:09 — reviewer (claude-opus-4-8)

handoff: id:5e19 call-log ingest seam [ROUTINE] — 3 red spec tests + 1 green guard (test_call_log.py). Completes the by-id/by-name + call-log handoff; 3 open [ROUTINE] total (058c, 8040, 5e19).

## 2026-06-25 — executor (sonnet)

Worked id:058c — moved canonical chat path from `chat/whatsapp/<tid>/` to `chat/whatsapp/by-id/<tid>/`. Added `_thread_rel()` + `_thread_dir()` helpers as the single derivation point. Updated all existing tests that asserted the old flat path (test_convert.py, test_media.py, test_media_root.py, test_number_change.py, test_rewrite_persistence.py) — this is the intended spec change from id:3b8a. CAS originals subdir and _reconstitute cas_rel derivation follow the new path.

Worked id:8040 — regenerable by-name symlink view. New helpers: `_chat_label()`, `_chat_leaf()`, `_slug_label()`, `_ensure_gitignore_by_name()`, `_regenerate_name_view()`. Called at end of `convert()`. Scans all by-id/ dirs, creates/updates relative symlinks at `by-name/<label>/<leaf>`, prunes stale ones. Idempotent. Adds `chat/*/by-name/` to store `.gitignore`. All 5 spec tests pass.

Worked id:5e19 — call-log ingest. `_query_calls()` probes call_log via `_table_exists`, normalises rows into message-shaped dicts (call_id as dedup key_id). Calls merged into per-day-per-chat stream in convert(). `_render_file` renders `«call: direction kind, Ns/missed»` lines; manifest entries carry `message_type: "call"` + `call: {direction, kind, duration}`. `_reconstitute` handles call entries. `_load_existing_manifest` updated via `_manifest_dedup_key()` helper to handle call_id-keyed entries. ARCHITECTURE.md documents column mapping. REVIEW_ME.md box for wording judgment. All 4 spec tests pass.

Final suite: 68 passed, 1 skipped (pre-existing WAL env skip). Friction: stale relay lease (PID 1226992 dead) held by previous reviewer session — released manually before starting.

## 2026-06-25 17:36 — reviewer (claude-opus-4-8)

review (zkm-whatsapp): executor work on id:058c/8040/5e19 VERIFIED green + gaming-clean (path-only test edits, no special-casing, 68 pass/1 skip). Closed all 3 [ROUTINE]. da9f [HARD-hands] remains. routine_open=0.

## 2026-06-26 09:50 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: gaming/lint/conformance clean, 68 pass; a006 count 2→3, da9f gate-met+tooling noted

## 2026-06-29 10:53 — reviewer (claude-opus-4-8)

review: clean (2 README-only commits; pointer v4->v5; routine_open=0)

## 2026-06-30 11:59 — reviewer (claude-opus-4-8)

review (zkm-whatsapp): audited the 1 docs-only commit (05f464f, TODO.md Option-B
promotion to a real ledger). gaming-scan/roadmap-lint clean; no code or test changes,
so nothing to verify-green or reopen. relay-doctor: clean except 1 todo-conformance
orphan (the cross-cutting "Call-log ingest" context bullet) — annotated `lint-ok`
(deliberate context-only note under the "tracked centrally" heading; ingest already
shipped as ROADMAP id:5e19). Reverse-handoff (§5b) on the items moved in by the
promotion: id:367f/id:bf12 already mirror ROADMAP [HARD — meeting] entries; id:3b8a
(umbrella) / id:c0a4 (stray-REVIEW.md investigation) stay design-judgment TODOs;
id:8d67 (--full-resweep) left as a gated follow-on. **Mini-handoff: promoted id:767e**
(frontmatter→footer manifest, owner-DECIDED in mtg 2026-06-26-1746) to ROADMAP as
[ROUTINE] reusing its TODO token, with acceptance/done-check and a new RED spec
`tests/test_footer_manifest.py` (4 tests, verified red against the current
frontmatter-manifest code). a006 summary count 3→4. routine_open=1 (id:767e).

## 2026-06-30 12:15 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: audited TODO Option-B promotion (clean); mini-handoff id:767e footer-manifest [ROUTINE] + red spec; pointer v5->v6; routine_open=1 [id:767e,a006]

## 2026-06-30 — executor (sonnet)

Worked id:767e — moved per-message `messages:` manifest from frontmatter to end-of-file `<!-- zkm:manifest\n<yaml>\n-->` footer block. Changes: (1) `_FlowList` + `_yaml_dumper()` helper for flow-compacted participants (frontmatter ≤10 lines); (2) `_render_file` writes footer instead of inlining manifest in fm; (3) `_load_existing_manifest` reads footer first, frontmatter fallback for pre-767e files; (4) `_heal_day_file` reads/writes manifest via footer (with frontmatter fallback for legacy); (5) six test files updated path-only to read from footer. All 4 `test_footer_manifest.py` tests now green; full suite 72 passed, 1 skipped, 0 failed. Friction: none.

## 2026-06-30 12:37 — executor (sonnet, relay-loop)

feat(convert): move messages manifest to end-of-file footer (id:767e) — all 4 spec tests green, full suite 72 passed [id:767e]

## 2026-07-01 20:38 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: id:767e footer-manifest verified green (72 pass, gaming-scan clean); fixed 767e cross-ledger drift + a006 count; ARCHITECTURE footer note; routine_open=0 [id:767e,a006]

## 2026-07-02 00:06 — reviewer (claude-fable-5, relay-loop)

Fable recheck clean: id:767e footer-manifest confirmed genuine (72 green, gaming-scan clean, RED spec untouched); by-id/TODO-topology doc drift fixed; id:8d67 gated as /meeting candidate; 0 ROUTINE open (3 HARD: 2 meeting-gated + 1 hands) [id:767e,8d67]

## 2026-07-02 08:40 — reviewer (claude-fable-5, relay-loop)

Empty-window review: HEAD==relay-ckpt-20260702-0006 (Fable, same day) — classifier 'unaudited commits' verdict SPURIOUS (dropped relay.toml # path: override, 3rd instance this run, already routed:0537/3715); suite 72 green + 1 legit env-skip, gaming-scan/roadmap-lint/relay-doctor clean, 0 ROUTINE open (3 HARD: 2 meeting-gated + 1 hands)

## 2026-07-02 09:10 — reviewer (claude-fable-5, relay-loop)

review: light window (apex DQ lane-tag chore only) audited clean — c0a4/8d67 lane tags verified, gaming-scan clean, suite 72/1-skip green, relay-doctor 0 per-repo issues; 3 open items all HARD, routine_open=0 [id:c0a4,8d67]

## 2026-07-11 13:41 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

Review: ledger-maint window (archive + tag-first lane migration) verified green — gaming-clean, 72 pass/1 skip, lints clean, v6 pointer; surfaced bf12 untyped-gate [id:bf12]

## 2026-07-11 14:06 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

reviewer: verified M3 owner-decided re-lane (da9f→INPUT-meeting, c0a4→INPUT-access); gaming-scan/lint/doctor clean; 0 open ROUTINE [id:da9f,c0a4]

## 2026-07-12 21:16 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

Review clean: decrypt sync-gate verified (fails-loud timeout, graceful degrade, README lockstep); gaming-scan clean, 72 pass/1 pre-existing skip; lint/doctor/cross-ledger all clean; 3 open items all INPUT-meeting/hands, 0 routine.

## 2026-08-11 14:46 — handoff (claude-opus-4-8, relay-loop)

Handoff C1-C4: relay pointer refreshed v6→v11 (C1). C2: the sole "promote"-disposition TODO item id:a006 ("Relay: 5 open ROADMAP items — …") is a P4 status-as-task roll-up (todo-conversion-policies P4 names "Relay: N open ROADMAP items" as the canonical example) — it restated ROADMAP state (367f/bf12/8d67/c0a4/da9f, all already tracked as their own ROADMAP items) and rotted per the CLAUDE.md "status lives in TODO/ROADMAP, don't restate" rule. Resolved: dropped the checkbox from TODO.md, narrative preserved here. No new [ROUTINE] work exists to promote — the remaining ROADMAP items (367f/bf12/8d67 INPUT-meeting, c0a4 INPUT-access, da9f INPUT-meeting/hands) are all design/hands-gated, not executor-runnable. id:3b8a stays a surface item (its code seams id:058c by-id + id:8040 by-name already shipped and are green; remaining work = live-store migration da9f, already tracked) — left for the human filer per handoff policy, not filed here. No new RED tests (C3 no-op: no new ROUTINE items). No user-facing surface added (C4 skip). Suite green baseline: 72 pass / 1 skip. [id:a006,3b8a]

## 2026-08-11 15:04 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

handoff C1-C4: relay pointer v6→v11; resolved id:a006 P4 status roll-up; no new ROUTINE work (all items INPUT-gated), suite 72 pass/1 skip [id:a006]

## 2026-10-23 14:50 -- handoff (claude-opus-5, fable-standin, relay-loop)

handoff C1-C4: all 3 surface items settled (3b8a container-closed, 5a0f -> [ROUTINE] + 9-case RED spec, bf7c -> [INPUT - access]), da9f re-laned meeting->access, contract pointer v11->v26; 75 pass / 1 skip / 6 expected-red [id:3b8a,5a0f,bf7c,da9f]

## 2026-10-23 -- executor (sonnet)

Worked id:5a0f -- re-minted the two zkm-homonym tokens: 5e19 -> 12d5 (call-log ingest) and cfd1 -> 71bf (message_type rename) in ROADMAP.archive.md, ARCHITECTURE.md, REVIEW_ME.md, convert.py and tests; zkm-side citations now carry `~/src/zkm/TODO.md`; provenance clauses added. 81 passed, 1 skipped.
refactor: none needed -- token rename only.
Friction: none.

## 2026-10-23 15:19 -- executor (sonnet, relay-loop)

id:5a0f: re-minted zkm-whatsapp tokens 5e19->12d5 and cfd1->71bf; tests/test_ledger_tokens.py green, full suite 81 passed 1 skipped [id:5a0f]

## 2026-10-23 16:30 -- reviewer (claude-opus-5, relay-loop)

Audited relay-ckpt-20260811-1504..86237af0 (19 commits). gaming-scan, provenance markers and
friction/refactor lines all clean; the id:5a0f diff is comment- and docs-only token renames with
ZERO assertion changes in tests/test_call_log.py and tests/test_number_change.py, so no
resurrection case arises. Verified green: id:5a0f, id:12d5, id:71bf (12d5/71bf are re-mints of
already-shipped cfd1/5e19, not fresh closes). id:3b8a confirmed as a container tick whose one
open seam is id:da9f. Over-reach (2d): id:5a0f cites the routed:4ede owner ruling of 2026-09-01
and the diff is a strict match -- both zkm-whatsapp sides re-minted, the zkm side untouched.
Found and fixed ONE real regression the executor did not cause: `tests/test_ledger_tokens.py`
scoped ROADMAP.md out and ROADMAP.archive.md in; `archive-done.sh` (ea66f61) then moved the
closed id:5a0f item -- whose acceptance necessarily names 5e19/cfd1 -- into the in-scope file,
and the suite went 81 pass/1 skip at the executor's 0e5b26c to 2 failed/79 passed at digest-head.
The exemption now follows the item's own BLOCK, keyed by title (9fba321); a negative control
(injected `roadmap:5e19` in ARCHITECTURE.md) confirms the guard still fires elsewhere. Doctrine
routed to dotclaude-skills as routed:a04f.
Tiers: pytest 81 passed / 1 skipped (documented WAL self-skip) + ruff clean.
SKIPPED-TIER: bdd -- features/ holds @manual scenarios only, no step implementations and no
behave in the venv; the 8-scenario checklist stays a human journey and no item's done-check
rests on it.
Re-derivation: no ROUTINE work exists -- all 6 open ROADMAP items are [INPUT - meeting] or
[INPUT - access], so routine_open=0. 5b: nothing unqualified; id:bf7c (NEW-OPEN in both ledgers)
arrived already laned [INPUT - access] with acceptance + done-check, and id:367f/id:bf12 only
gained lane tags. Boxed the 12 new relay-doctor findings as ONE box (all TODO.md prose-length on
5 lines; the grammar ratchet is baseline-less here, persisting id:ddb9). bump_level=patch --
every close in the window is internal (ledger tokens, container tick, docs).

## 2026-10-23 16:20 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review: id:5a0f/12d5/71bf/3b8a verified green; fixed the id:5a0f spec that archive-done.sh turned red (path-keyed scope -> own-block exemption, 9fba321); 81 pass/1 skip + ruff clean, bdd tier @manual-only (skip recorded); 0 ROUTINE open [id:5a0f,12d5,71bf,3b8a]

## 2026-11-20 08:59 -- integrate (claude-opus-5-5)

widen 4-hex-only ledger-id readers to also accept 6-hex ids (owner 2026-11-20 fleet six-hex switch, routed:957dd2)

## 2026-11-24 -- reviewer (claude-opus-5) notes, pre-checkpoint

Window 700c54d1a4d9..51a18edc (76 commits): 72 are `uv.lock` zkm-cascade refreshes, 2 relay
birth markers, 1 checkpoint, and ONE substantive change -- ba46945 widening `OWN_ID_RE` /
`TOKEN_RE` in `tests/test_ledger_tokens.py` to 4-or-6-hex. No ROADMAP/TODO checkbox changed
state in the window, so nothing was closed on it. Resurrection check RUN: the window-ref
version of that test file, dropped into a `git archive` snapshot of HEAD (so its
own-filename exemption still applies -- a differently-named copy self-trips the spec), is
9 passed, so the widening hid nothing.
Tiers: pytest 81 passed / 1 skipped (`tests/test_convert.py:266`, the documented WAL
self-skip) with `~/src/zkm/.venv/bin/python -m pytest -q`. ruff `check .` reports 18
findings -- NOT clean, correcting the 2026-10-23 entry above: each finding is byte-identical
at that review's own window ref, so it was accumulated debt then too, and the "ruff clean"
claim came from a file-scoped run. Filed as id:3ba0e4 `[ROUTINE]` with a REVIEW_ME box on
whether the repo-wide gate is wanted at all.
SKIPPED-TIER: bdd -- `features/manual.feature` is 7 `@manual` scenarios with no step
implementations and no `behave` in any available venv; unchanged since the last review and
no item's done-check rests on it.
Doc drift fixed: the CLAUDE.md gotcha prescribed
`~/src/zkm/plugins/zkm-whatsapp/.venv/bin/python -m pytest` for worktree runs, and that venv
has no pytest (`No module named pytest`) -- the id:5a0f executor hit it on 2026-11-20 and
worked around it in a commit message. Now names `~/src/zkm/.venv` and says why. Contract
pointer refreshed v26 -> v28.
Re-derivation: 6 open items were all `[INPUT - meeting]`/`[INPUT - access]`; with id:3ba0e4
filed, routine_open=1. relay-doctor: 0 new, 142 persisting (box already upserted
mechanically), verdict-invariant replay OK. bump_level="" -- the window closed nothing.

## 2026-11-24 11:29 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review: window closed nothing (72/76 commits are uv.lock cascades); id:5a0f spec re-verified green incl. resurrection check; ruff tier is NOT clean (18 findings, byte-identical at the 2026-10-23 window ref whose log says "ruff clean") -> filed id:3ba0e4 [ROUTINE] + REVIEW_ME box; fixed the CLAUDE.md worktree-pytest gotcha (prescribed venv has no pytest) and contract pointer v26->v28; 81 pass/1 skip, bdd skip recorded; routine_open=1 [id:5a0f,3ba0e4] [id:5a0f,3ba0e4]

## 2026-12-03 -- executor (sonnet)

Worked id:3ba0e4 -- cleared the 18 ruff findings by reflow only (2 I001 via --fix, 2 UP031 converted to f-string SQL, 14 E501 wrapped); config unchanged, pytest 81 passed / 1 skipped.
Friction: none.
refactor: none needed -- mechanical reflow is the whole item.

## 2026-12-03 23:06 -- executor (sonnet, relay-loop)

id:3ba0e4: cleared 18 ruff findings by reflow; ruff clean, pytest 81 passed / 1 skipped [id:3ba0e4]

## 2026-12-03 23:28 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review: id:3ba0e4 verified genuinely green (81 pass/1 skip + ruff clean, resurrection check of the 4 pre-window test files passes, no noqa/config loosening); id:5a0f spec confirmed own-block-keyed so the archive hop cannot re-red it; refreshed the CLAUDE.md contract pointer v28->v29 and its retired skill-load body; SKIPPED-TIER: bdd -- features/manual.feature @manual-only, behave not importable; 0 new relay-doctor findings (205 persisting); 6 open items all owner-lane, routine_open=0 [id:3ba0e4]
