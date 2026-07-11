# Human review queue <!-- budget: 15 min -->

Judgment calls encoded in red tests — confirm or correct the interpretation.
Max ~10 open boxes; the reviewer prunes resolved ones each review turn.

## id:5e19 — call line wording

Current rendered body line format (roadmap:5e19):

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

