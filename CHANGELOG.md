# Changelog

<!-- DERIVED at relay integrate from existing relay state (report.summary + worked ids) by
     relay/scripts/changelog-append.sh (id:b8fa). Newest release first; never hand-edit or
     reorder past buckets. RELEASE-bucketed by version (## vX.Y.Z — DATE): the reviewer's bump
     at integrate (id:e647) supplies the version. Started from now; history is NOT backfilled
     (per-close tags are unrecoverable). Design: dotclaude-skills
     docs/meeting-notes/2026-07-17-1541-semver-trigger-and-fleet-changelog.md (D2/D4). -->

## v0.9.1 -- 2026-12-03

- review: id:3ba0e4 verified genuinely green (81 pass/1 skip + ruff clean, resurrection check of the 4 pre-window test files passes, no noqa/config loosening); id:5a0f spec confirmed own-block-keyed so the archive hop cannot re-red it; refreshed the CLAUDE.md contract pointer v28->v29 and its retired skill-load body; SKIPPED-TIER: bdd -- features/manual.feature @manual-only, behave not importable; 0 new relay-doctor findings (205 persisting); 6 open items all owner-lane, routine_open=0 (id:3ba0e4)

## v0.9.0 -- 2026-12-03

- id:3ba0e4: cleared 18 ruff findings by reflow; ruff clean, pytest 81 passed / 1 skipped (id:3ba0e4)

## v0.8.2 -- 2026-11-24

- review: window closed nothing (72/76 commits are uv.lock cascades); id:5a0f spec re-verified green incl. resurrection check; ruff tier is NOT clean (18 findings, byte-identical at the 2026-10-23 window ref whose log says "ruff clean") -> filed id:3ba0e4 [ROUTINE] + REVIEW_ME box; fixed the CLAUDE.md worktree-pytest gotcha (prescribed venv has no pytest) and contract pointer v26->v28; 81 pass/1 skip, bdd skip recorded; routine_open=1 [id:5a0f,3ba0e4] (id:5a0f,3ba0e4)

## v0.8.1 -- 2026-10-23

- review: id:5a0f/12d5/71bf/3b8a verified green; fixed the id:5a0f spec that archive-done.sh turned red (path-keyed scope -> own-block exemption, 9fba321); 81 pass/1 skip + ruff clean, bdd tier @manual-only (skip recorded); 0 ROUTINE open (id:5a0f,12d5,71bf,3b8a)

## v0.8.0 -- 2026-10-23

- id:5a0f: re-minted zkm-whatsapp tokens 5e19->12d5 and cfd1->71bf; tests/test_ledger_tokens.py green, full suite 81 passed 1 skipped (id:5a0f)

## v0.7.1 -- 2026-10-23

- handoff C1-C4: all 3 surface items settled (3b8a container-closed, 5a0f -> [ROUTINE] + 9-case RED spec, bf7c -> [INPUT - access]), da9f re-laned meeting->access, contract pointer v11->v26; 75 pass / 1 skip / 6 expected-red (id:3b8a,5a0f,bf7c,da9f)

## 2026-08-11

- handoff C1-C4: relay pointer v6→v11; resolved id:a006 P4 status roll-up; no new ROUTINE work (all items INPUT-gated), suite 72 pass/1 skip (id:a006)
