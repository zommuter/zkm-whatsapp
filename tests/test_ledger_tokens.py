"""Red spec for id:5a0f -- re-mint this repo's two zkm-homonym ledger tokens.

Owner ruling routed:4ede (2026-09-01, dotclaude-skills tracker id:cb22 shape S4): the
tokens ``5e19`` and ``cfd1`` each name a DIFFERENT item in zkm and in zkm-whatsapp. The
zkm side stays; this repo re-mints, because both of its sides are closed and archived.

These are not behaviour tests -- they are the executable form of id:5a0f's acceptance,
and they stay afterwards as a regression guard against re-introducing either homonym.
RED until id:5a0f lands. See ROADMAP.md id:5a0f.

What makes the spec non-trivial, and why there are five cases rather than one: a naive
"delete every occurrence" pass would satisfy a bare absence check while destroying the
records. Two classes of occurrence MUST survive, and the new token must actually
propagate into the live references, so absence alone is never enough.

Scope, by file class:

* IN SCOPE (live references, must point at the new token): ``ARCHITECTURE.md``,
  ``REVIEW_ME.md``, ``README.md``, ``CLAUDE.md``, ``ROADMAP.archive.md``, the Python
  sources, ``plugin.yaml``, ``scripts/``, ``tests/``.
* OUT OF SCOPE (history, or the work's own description -- leave verbatim):
  ``RELAY_LOG.md`` (append-only), ``docs/`` (meeting notes record what was decided
  under the token at the time), ``TODO.md`` / ``ROADMAP.md`` (they describe THIS item
  and must name the old tokens), ``*.archive.md`` other than ROADMAP's,
  ``CHANGELOG.md``, ``uv.lock``.
* ALLOWED ANYWHERE: a line citing the zkm side (it contains ``zkm/TODO.md``), a
  ``re-minted from`` provenance clause, and id:5a0f's OWN item block wherever it lives.

Why that last exemption is keyed to the block and not to a path (reviewer, 2026-10-23):
id:5a0f's acceptance text has to name ``5e19`` and ``cfd1`` -- that IS the work. The
list above exempted ``ROADMAP.md`` for exactly that reason, but ``archive-done.sh``
MOVES a closed item into ``ROADMAP.archive.md``, which is in scope, so the relay's own
archive hop turned this spec red two commits after the executor left it green (measured:
``ROADMAP.archive.md:264`` and ``:266`` after commit ea66f61). The exemption therefore
follows the item, keyed by its TITLE so a token rename cannot hide it.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]

OLD_TOKENS = {"call_log": "5e19", "message_type": "cfd1"}

# The two archived items, keyed by a title substring that does NOT contain their token.
ARCHIVED_ITEMS = {
    "call_log": "call-log ingest: render WhatsApp calls",
    "message_type": "W11a-fix: rename manifest",
}

IN_SCOPE_FILES = (
    "ARCHITECTURE.md",
    "REVIEW_ME.md",
    "README.md",
    "CLAUDE.md",
    "ROADMAP.archive.md",
    "plugin.yaml",
    "convert.py",
    "state.py",
    "keysource.py",
)
IN_SCOPE_GLOBS = ("tests/*.py", "scripts/*.py", "scripts/*.sh", "scripts/systemd/*")

OWN_ID_RE = re.compile(r"<!--\s*id:([0-9a-f]{4}(?:[0-9a-f]{2})?)\s*-->")
TOKEN_RE = re.compile(r"[0-9a-f]{4}(?:[0-9a-f]{2})?")


def _in_scope_paths() -> list[Path]:
    paths = [REPO / name for name in IN_SCOPE_FILES]
    for pattern in IN_SCOPE_GLOBS:
        paths.extend(sorted(REPO.glob(pattern)))
    return [p for p in paths if p.is_file()]


def _line_is_exempt(line: str) -> bool:
    """A zkm-side citation and a re-mint provenance clause may name the old token."""
    return "zkm/TODO.md" in line or "re-minted from" in line


# id:5a0f's own item block: its acceptance text necessarily names both retired tokens.
# Keyed by title substring (not by token) so a rename cannot hide it, and resolved in
# BOTH roadmap files because `archive-done.sh` moves the item on close.
SELF_DESCRIPTION_TITLE = "re-mint this repo's two zkm-homonym ledger tokens"


def _self_description_linenos(path: Path) -> set[int]:
    """1-based line numbers of id:5a0f's own item block in ``path``, empty if absent."""
    if path.name not in ("ROADMAP.md", "ROADMAP.archive.md"):
        return set()
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(
        (
            i
            for i, line in enumerate(lines)
            if SELF_DESCRIPTION_TITLE in line and line.startswith("- [")
        ),
        None,
    )
    if start is None:
        return set()
    end = start + 1
    while end < len(lines) and not lines[end].startswith("- ["):
        end += 1
    return set(range(start + 1, end + 1))


def _archived_item_block(title_substring: str) -> list[str]:
    """The archived item's own line plus its indented continuation lines."""
    lines = (REPO / "ROADMAP.archive.md").read_text(encoding="utf-8").splitlines()
    start = next(
        (i for i, line in enumerate(lines) if title_substring in line and line.startswith("- [")),
        None,
    )
    assert start is not None, (
        f"archived item {title_substring!r} not found in ROADMAP.archive.md -- the spec "
        "identifies the item by TITLE precisely so a token rename cannot hide it; if the "
        "title changed, fix this spec, do not delete the item"
    )
    block = [lines[start]]
    for line in lines[start + 1 :]:
        if line.startswith("- ["):
            break
        block.append(line)
    return block


def _new_token(key: str) -> str:
    own = OWN_ID_RE.search(_archived_item_block(ARCHIVED_ITEMS[key])[0])
    assert own is not None, (
        f"the archived {key} item lost its `<!-- id:XXXX -->` marker entirely; the item "
        "must carry a FRESH token, not none"
    )
    return own.group(1)


@pytest.mark.parametrize("key", sorted(OLD_TOKENS))
def test_archived_item_carries_a_fresh_token(key: str):  # roadmap:5a0f
    new = _new_token(key)
    assert new != OLD_TOKENS[key], (
        f"the archived {key} item still owns the homonym token {OLD_TOKENS[key]} -- mint a "
        "fresh one with `~/.claude/skills/meeting/append.sh new-id .` (never invent a token)"
    )
    assert TOKEN_RE.fullmatch(new), f"{new!r} is not a lowercase 4- or 6-hex token"


def test_the_two_fresh_tokens_are_distinct_and_collide_with_nothing():  # roadmap:5a0f
    new = {key: _new_token(key) for key in OLD_TOKENS}
    assert new["call_log"] != new["message_type"], (
        "both archived items were given the SAME token -- that trades a cross-repo homonym "
        "for an in-repo one"
    )
    ledgers = ("ROADMAP.md", "ROADMAP.archive.md", "TODO.md", "TODO.archive.md")
    for key, token in new.items():
        owners = [
            f"{name}:{n}"
            for name in ledgers
            for n, line in enumerate((REPO / name).read_text(encoding="utf-8").splitlines(), 1)
            if (m := OWN_ID_RE.search(line)) and m.group(1) == token
        ]
        assert len(owners) == 1, (
            f"the fresh {key} token {token} owns {len(owners)} ledger lines ({owners}) -- "
            "it must own exactly its one archived item"
        )


@pytest.mark.parametrize("key", sorted(OLD_TOKENS))
def test_no_live_reference_keeps_the_old_token(key: str):  # roadmap:5a0f
    old = OLD_TOKENS[key]
    violations = []
    for path in _in_scope_paths():
        if path.name == "test_ledger_tokens.py":
            continue  # this spec names the old tokens by definition
        own_description = _self_description_linenos(path)
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if n in own_description:
                continue
            if old in line and not _line_is_exempt(line):
                violations.append(f"{path.relative_to(REPO)}:{n}: {line.strip()[:120]}")
    assert not violations, (
        f"live references still name the retired token {old}:\n" + "\n".join(violations)
    )


@pytest.mark.parametrize(
    ("key", "expected_in"),
    [
        ("call_log", ("REVIEW_ME.md", "tests/test_call_log.py", "convert.py", "ARCHITECTURE.md")),
        ("message_type", ("convert.py", "tests/test_number_change.py", "ARCHITECTURE.md")),
    ],
)
def test_the_fresh_token_actually_propagates(  # roadmap:5a0f
    key: str, expected_in: tuple[str, ...]
):
    """Deleting the references instead of renaming them must NOT pass."""
    token = _new_token(key)
    missing = [
        name
        for name in expected_in
        if token not in (REPO / name).read_text(encoding="utf-8")
    ]
    assert not missing, (
        f"the fresh {key} token {token} does not appear in {missing} -- the old references "
        "were dropped rather than re-pointed, so the item is no longer traceable from the "
        "code and docs that implement it"
    )


@pytest.mark.parametrize("key", sorted(OLD_TOKENS))
def test_the_archived_item_records_its_provenance(key: str):  # roadmap:5a0f
    block = "\n".join(_archived_item_block(ARCHIVED_ITEMS[key]))
    assert "re-minted from" in block and OLD_TOKENS[key] in block, (
        f"the archived {key} item does not record `re-minted from {OLD_TOKENS[key]} on "
        "<YYYY-MM-DD> (routed:4ede)` -- without it the old token is ungreppable and every "
        "RELAY_LOG / meeting-note mention of it becomes a dead end"
    )
