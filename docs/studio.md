# A desk organizer you can repair

A musician wants a tray for pencils and a removable insert for small accessories. An insert that looks narrow enough can still jam. Can someone at a different workshop see why, change one piece and rebuild it years later?

These are proposed demonstration steps across the [six published windows](quests.md). The existing 31 contracts, task IDs, prerequisites and path limits remain authoritative. The organizer steps are separate maintainer work. They grant no claim, release or completion. For the test commands below, use the [demo checkout](../README.md) from #35. With its virtual environment active, install the development dependencies from the repository root.

```sh
python -m pip install -e '.[dev]'
```

Run the focused tests below, then run `pytest`.

## Wave 1 · Write down what must fit

Start with the opening, insert and tolerance in [the example](../README.md). Map a request to explicit assumptions using the same units and lineage principles as MC-60. Ask the assistant for a wider insert. Reject an unexplained unit or quantity and retain the original. Review only design inputs and their tests. No CAD yet.

## Wave 2 · Compare two choices

Run `design.compare` on two candidate widths. Show storage width gained and worst total gap lost, both in mm. Link each value to a source as in MC-65. First break an input reference. Review the comparison and errors without writing files.

## Wave 3 · Challenge the suggestion

Use `fit.check` on 79.8 mm with an 80 mm opening and ±0.2 mm on each piece. Expect a 0.2 mm deficit. Correct to 79.4 mm for 0.2 mm clearance. A failed suggestion must never replace a manual edit. This one-axis example illustrates the reporting discipline of MC-74. Its four sensor checks remain separate.

## Wave 4 · Reopen both parts

Export editable OpenSCAD, STEP exchange geometry and a 3MF prototype from one accepted design. First compare the opening and insert with a native reader. Confirm two closed solids, units, reproducible output and an editable parameter. Measure the interior span at mid-length and mid-height in each imported model. A single section cannot establish fit everywhere. Stop on invalid geometry. MC-68–75 retain their enclosure, KiCad and native verification work. No physical result follows from a valid file.

## Wave 5 · Recover from a sourcing failure

Run `quote.draft` with an unavailable material. Compare two offline scenarios, quantity breaks and a proposed alternative. Recheck fit after a change. Review a materials CSV and draft request with unknowns visible. Use MC-61 and MC-79 as references for provenance. No contact, live pricing, purchase or order.

## Wave 6 · Learn from a failed example

Record the revision, both observed widths, instrument, source and uncertainty. First replay a synthetic pair whose predicted gap passes while the example observation fails. Reject a stale observation. Save the correction as a new proposal and retain the rejected version. Require fresh evidence for the new revision. Compare the package on a clean machine as in MC-83 and MC-85. Never upgrade a fixture to physical evidence.

## Review the organizer drafts

For the first three steps, run `pytest tests/test_feedback.py tests/test_agent_review.py`. For the last three, run `pytest tests/test_prototype.py tests/test_quotes.py tests/test_packet.py tests/test_rebuild.py`. Check the [six example requests](https://github.com/thepianistdirector/matter-commons/blob/813701af2dfd950352f33bbecd9debf72a2cde3e/docs/agent.md) with `pytest tests/test_studio_protocol.py`. The [walkthrough](https://github.com/thepianistdirector/matter-commons/blob/813701af2dfd950352f33bbecd9debf72a2cde3e/docs/feedback.md) uses hypothetical data.

## One operation, several clients

Keep one typed operation contract for the module, CLI, application API and local MCP tools. Local analysis works offline. An assistant can request a calculation and return a bounded proposal. A human previews the diff, checks the base revision, accepts or rejects it and can reopen the prior file. Read access does not authorize edits. Protect manual changes on every path.

Give Codex, Claude Code, Antigravity, T3 Code and other compatible clients the same tests before claiming support. Without MCP, export only selected Markdown, versioned JSON and editable domain files. Offer a cost-only view for Folio and a proposed run for Patchwork. No dependency on either. Keep sign-in with each client. An embedded or hosted model needs its own supported provider, explicit authorization, a disclosed price and a visible failure state. No token forwarding or automatic remote fallback.

## Measure what changed

Record elapsed time to a first successful physical build, rejected quotes and their reasons, material waste per revision and costs by quantity. Report sample counts and missing observations. Designers can contribute parameterized parts, workshops can describe capabilities and makers can document measured deviations. Keep fabrication and supplier evidence private unless separately approved.
